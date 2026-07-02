# yt-transcript

A small Python tool to download a YouTube video's transcript and save it as JSON.

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Usage

```bash
yt-transcript "https://youtu.be/dQw4w9WgXcQ"
yt-transcript "https://www.youtube.com/watch?v=dQw4w9WgXcQ" --out ./out
yt-transcript dQw4w9WgXcQ --lang de --lang en
```

Accepted URL forms:

- `https://www.youtube.com/watch?v=VIDEOID` (extra `&t=`, `&list=` params allowed)
- `https://youtu.be/VIDEOID` (with `?t=`)
- `https://youtube.com/shorts/VIDEOID`
- `https://www.youtube.com/embed/VIDEOID`
- a bare 11-character ID (`[A-Za-z0-9_-]{11}`)

The transcript is written to `<out>/<video_id>/transcript.json`:

```json
{
  "video_id": "dQw4w9WgXcQ",
  "segment_count": 123,
  "segments": [
    { "start": 0.0, "duration": 1.5, "text": "..." }
  ]
}
```

## Development

Test-driven; run the suite with:

```bash
python -m pytest -v
```

Tests never touch the network — the transcript API is injected/mocked.
