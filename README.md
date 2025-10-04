# YouTube Video Extractor

Extract frames and transcripts from YouTube videos for multimodal analysis (e.g., emotion detection, sarcasm classification).

## Features

- **Frame Extraction**: Extract frames at configurable FPS using ffmpeg
- **YouTube Subtitles**: Download official subtitles when available (fast)
- **Whisper Transcription**: Transcribe audio locally using Whisper when subtitles aren't available
- **Multiple Output Formats**: SRT and JSONL formats for easy integration with NLP/CV pipelines

## Installation

### 1. Install ffmpeg (required)

**macOS:**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt-get install ffmpeg
```

**Windows:**
Download from [ffmpeg.org](https://ffmpeg.org/download.html)

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

## Usage

### Basic usage

Extract everything (subtitles, transcript, and frames):

```bash
python extract.py "https://www.youtube.com/watch?v=uiIVxF_WQXk"
```

### Custom output directory

```bash
python extract.py "https://www.youtube.com/watch?v=uiIVxF_WQXk" -o ./my_output
```

### Extract frames at 2 FPS

```bash
python extract.py "https://www.youtube.com/watch?v=uiIVxF_WQXk" --fps 2.0
```

### Skip subtitle extraction (only Whisper + frames)

```bash
python extract.py "https://www.youtube.com/watch?v=uiIVxF_WQXk" --no-subtitles
```

### Skip Whisper transcription (only subtitles + frames)

```bash
python extract.py "https://www.youtube.com/watch?v=uiIVxF_WQXk" --no-whisper
```

### Only extract frames (no transcription)

```bash
python extract.py "https://www.youtube.com/watch?v=uiIVxF_WQXk" --no-subtitles --no-whisper
```

### Use different Whisper model size

```bash
python extract.py "https://www.youtube.com/watch?v=uiIVxF_WQXk" --whisper-model medium
```

Available models: `tiny`, `base`, `small` (default), `medium`, `large-v3`

### Auto-detect language

```bash
python extract.py "https://www.youtube.com/watch?v=uiIVxF_WQXk" --lang auto
```

## Output Structure

```
output/
├── subtitles/
│   ├── captions.srt          # SRT format (if YouTube subtitles available)
│   └── captions.jsonl        # JSON Lines format
├── transcript/
│   ├── transcript.srt        # Whisper transcription (SRT)
│   └── transcript.jsonl      # Whisper transcription (JSONL)
└── frames/
    ├── frame_0001.jpg        # Extracted frames
    ├── frame_0002.jpg
    ├── ...
    └── metadata.txt          # Frame extraction metadata
```

## Integration with Multimodal Pipeline

### Example: Sarcasm Detection + Emotion Recognition

```python
import json
import cv2
from pathlib import Path

# Load transcript
transcript = []
with open("output/transcript/transcript.jsonl") as f:
    for line in f:
        transcript.append(json.loads(line))

# Load frames
frames_dir = Path("output/frames")
frames = sorted(frames_dir.glob("frame_*.jpg"))

# Sync frames with transcript by timestamp
# Each frame at fps=1.0 represents 1 second
for i, frame_path in enumerate(frames):
    timestamp = i  # seconds

    # Find corresponding text
    text = next(
        (seg["text"] for seg in transcript
         if seg["start"] <= timestamp <= seg["end"]),
        ""
    )

    # Load frame
    img = cv2.imread(str(frame_path))

    # Run your models:
    # - CNN emotion detection on img
    # - LSTM/BERT sarcasm detection on text
    # - Fuse features for final classification

    print(f"Frame {i} @ {timestamp}s: {text}")
```

### JSONL Format

Each line is a JSON object with:

```json
{"start": 0.0, "end": 3.5, "text": "¡Qué golazo increíble!"}
{"start": 3.5, "end": 7.2, "text": "El portero ni lo vio venir."}
```

- `start`: Start time in seconds
- `end`: End time in seconds (or `start + duration`)
- `text`: Transcribed or subtitle text

## Command-line Options

```
usage: extract.py [-h] [-o OUTPUT] [--fps FPS] [--no-subtitles] [--no-whisper]
                  [--no-frames] [--whisper-model {tiny,base,small,medium,large-v3}]
                  [--lang LANG]
                  url

positional arguments:
  url                   YouTube video URL

optional arguments:
  -h, --help            show this help message and exit
  -o OUTPUT, --output OUTPUT
                        Output directory (default: ./output)
  --fps FPS             Frames per second to extract (default: 1.0)
  --no-subtitles        Skip subtitle extraction from YouTube
  --no-whisper          Skip Whisper transcription
  --no-frames           Skip frame extraction
  --whisper-model {tiny,base,small,medium,large-v3}
                        Whisper model size (default: small)
  --lang LANG           Language for transcription (default: es, use 'auto' for
                        auto-detection)
```

## Performance Tips

1. **Whisper model selection:**
   - `tiny`: Fastest, lowest accuracy (~1GB RAM)
   - `small`: Good balance (default, ~2GB RAM)
   - `medium`: Better accuracy (~5GB RAM)
   - `large-v3`: Best accuracy (~10GB RAM)

2. **GPU acceleration:**
   - Install CUDA toolkit if you have an NVIDIA GPU
   - `faster-whisper` will automatically use GPU if available

3. **Frame extraction:**
   - Lower FPS (0.5-1.0) for static scenes
   - Higher FPS (2.0-5.0) for action/sports content

## License

MIT
