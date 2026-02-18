# Tennis Analytics PoC

Detect tennis match highlights (Aces, Winners, Long Rallies, Break Points, Net Plays, Celebrations) from video using Google Gemini 1.5 Pro, and generate a compiled highlight reel.

## Prerequisites

- Python 3.10+
- [ffmpeg](https://ffmpeg.org/download.html) installed and on PATH
  - Windows: `winget install ffmpeg` or download from https://ffmpeg.org
- A [Google AI Studio](https://aistudio.google.com/) API key for Gemini

## Setup

```bash
# Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Add your API key
# Edit .env and replace the placeholder with your actual key
```

## Usage

Place your MP4 clips in `data/videos/`, then run:

```bash
# Analyze a video and generate all outputs (JSON, CSV, highlight reel)
python main.py --video my_match.mp4

# Data only, no highlight reel
python main.py --video my_match.mp4 --no-video

# Custom padding (seconds of context around each event)
python main.py --video my_match.mp4 --padding 3

# Choose output format
python main.py --video my_match.mp4 --format json
```

### CLI Options

| Flag | Default | Description |
|------|---------|-------------|
| `--video` | (required) | Filename of the MP4 in `data/videos/` |
| `--format` | `both` | Output format: `json`, `csv`, or `both` |
| `--padding` | `5` | Seconds of context before/after each detected event |
| `--no-video` | `false` | Skip highlight reel generation |

## Output

Results are saved to `data/results/`:

- `{video}_YYYYMMDD_HHMMSS.json` -- structured event data
- `{video}_YYYYMMDD_HHMMSS.csv` -- spreadsheet-friendly format
- `{video}_highlights.mp4` -- compiled highlight reel

## Project Structure

```
TennisAnalytics/
  main.py                 # CLI entry point
  src/
    config.py             # Environment & settings
    prompts.py            # Gemini prompt templates
    analyzer.py           # Video upload & AI analysis
    clipper.py            # ffmpeg highlight reel generator
    exporter.py           # JSON/CSV output
    loaders/
      base.py             # Abstract video loader
      local_loader.py     # Local file loader
  data/
    videos/               # Input video clips
    results/              # AI output files
```
