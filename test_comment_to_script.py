import io
import json
import os
import secrets
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import comment_to_script as tool

SAMPLE = Path(__file__).with_name("sample.json").read_text(encoding="utf-8")
INPUT = Path(__file__).with_name("sample.txt")


class CommentToScriptTest(unittest.TestCase):
    def test_sample_has_four_lines_and_shots(self):
        expected = [(s["say"], s["show"]) for s in json.loads(SAMPLE)["scenes"]]
        self.assertEqual(len(expected), 4)
        self.assertEqual(tool.parse(SAMPLE), expected)

    def test_answer_in_a_code_fence_is_read(self):
        self.assertEqual(tool.parse(f"```json\n{SAMPLE}\n```"), tool.parse(SAMPLE))

    def test_wrong_scene_count_is_refused(self):
        scenes = json.loads(SAMPLE)["scenes"]
        for wrong in (scenes[:-1], scenes + scenes[:1]):
            with self.assertRaises(ValueError):
                tool.parse(json.dumps({"scenes": wrong}))

    def test_missing_or_empty_parts_are_refused(self):
        for field in ("say", "show"):
            for value in (None, "", "   ", 42):
                data = json.loads(SAMPLE)
                scene = data["scenes"][2]
                if value is None:
                    del scene[field]
                else:
                    scene[field] = value
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    tool.parse(json.dumps(data))

    def run_cli(self, arg):
        with patch("sys.argv", ["comment_to_script.py", arg]), redirect_stdout(io.StringIO()) as out:
            tool.main()
        return out.getvalue()

    def test_demo_reads_comment_and_fits_video(self):
        with patch.object(tool, "urlopen") as send:
            lines = self.run_cli("--demo").splitlines()
            send.assert_not_called()
        self.assertEqual(lines[0], "Sample output, prepared in advance. No API call.")
        self.assertIn(INPUT.read_text(encoding="utf-8").splitlines()[0], lines[1])
        self.assertLessEqual(len(lines), 22)
        self.assertLessEqual(max(map(len, lines)), 60)

    def test_one_request_holds_input_and_key_and_returns_demo_script(self):
        reply = json.dumps({"choices": [{"message": {"content": SAMPLE}}]}).encode()
        key = secrets.token_hex()
        with patch.dict(os.environ, {"GMI_API_KEY": key}, clear=True):
            with patch.object(tool, "urlopen", return_value=io.BytesIO(reply)) as send:
                script = self.run_cli(str(INPUT))
        send.assert_called_once()
        request = send.call_args.args[0]
        self.assertEqual(request.get_header("Authorization"), f"Bearer {key}")
        body = json.loads(request.data)
        self.assertEqual(body["messages"][1]["content"], INPUT.read_text(encoding="utf-8").strip())
        self.assertEqual(script, self.run_cli("--demo").split("\n", 1)[1])


if __name__ == "__main__":
    unittest.main()
