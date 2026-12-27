# Comment to Script

Give it a viewer comment and a few facts for your reply. It writes a 20-second TikTok script with four timed lines, each paired with a shot you can film on your phone.

![Demo](demo.gif)

## Try it without a key

```sh
python3 comment_to_script.py --demo
```

The demo reads a sample comment and a prepared reply. It needs Python 3.10 or newer and runs offline.

## Use your own comment

Get a key at https://console.gmicloud.ai and replace `your-key` below. Put the comment on the first line of `sample.txt` and any notes on the following lines.

```sh
export GMI_API_KEY=your-key
python3 comment_to_script.py sample.txt
```

You can also pass another text file. Each run sends one paid request to GMI Cloud. The default model is `google/gemini-3.5-flash-lite`. Pick another with `--model`.

## What was tested

I tested the demo and a full run against a local stand-in for GMI Cloud. No paid GMI request was made.

Made for [Outnumber](https://useoutnumber.com), where you rent TikTok accounts on real US devices that post your content on schedule.
