# Reel Studio Kit — upgraded local edition

A local-first starter for turning a short narration script and your visuals into a vertical MP4.

## Features
- Free Edge TTS voice generation (internet required)
- Timed captions from word-boundary events
- FFmpeg 1080x1920 vertical video assembly
- Gentle image push-in, burned-in subtitles, optional background music
- Output validation and setup/diagnostic scripts

## Requirements
Python 3.10+ and FFmpeg/ffprobe on PATH. Edge TTS needs internet access.

## Setup
macOS: `brew install ffmpeg && bash scripts/setup.sh`
Ubuntu/Debian: `sudo apt install ffmpeg python3-venv && bash scripts/setup.sh`
Windows: install Python and FFmpeg, then run `scripts\\setup.bat`.

## Create a reel
Add 3–8 JPG/PNG/WebP images to `assets/visuals/`, then run:

```bash
python scripts/make_reel.py --script examples/demo-english.txt --images assets/visuals --language english --output output/demo.mp4
```

Roman Urdu:
```bash
python scripts/make_reel.py --script examples/demo-roman-urdu.txt --images assets/visuals --language roman-urdu --output output/demo-urdu.mp4
```

English voice: `en-US-AriaNeural`. Roman Urdu uses Hindi neural voice `hi-IN-MadhurNeural` as a free fallback; pronunciation can vary.

## Limits
This kit does not automatically research topics, fetch stock footage, generate visuals, or publish to social platforms. Supply your own script and licensed visuals/music. Review pronunciation, facts, and rights before posting.
