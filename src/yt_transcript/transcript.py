"""Fetch, serialise, and persist YouTube transcripts."""

import json
import os
from typing import Any, Optional


def _default_client():
    """Build the real youtube-transcript-api client.

    Imported lazily so the rest of the module (and tests using an injected
    client) never require the network dependency at import time.
    """
    from youtube_transcript_api import YouTubeTranscriptApi

    return YouTubeTranscriptApi()


def _snippet_value(snippet: Any, key: str):
    if isinstance(snippet, dict):
        return snippet[key]
    return getattr(snippet, key)


def _normalize(snippet: Any) -> dict:
    return {
        "start": float(_snippet_value(snippet, "start")),
        "duration": float(_snippet_value(snippet, "duration")),
        "text": str(_snippet_value(snippet, "text")),
    }


def fetch(
    video_id: str,
    languages: Optional[list[str]] = None,
    client: Optional[Any] = None,
) -> list[dict]:
    """Fetch a transcript and normalise it to ``{start, duration, text}`` dicts.

    ``client`` is a dependency-injection seam: pass a fake in tests to avoid
    hitting the network. It must expose ``fetch(video_id, languages=...)``.
    """
    if client is None:
        client = _default_client()

    # Only pass ``languages`` when explicitly requested so the underlying API
    # applies its own default (it does not accept ``None``).
    if languages is None:
        raw = client.fetch(video_id)
    else:
        raw = client.fetch(video_id, languages=languages)
    return [_normalize(snippet) for snippet in raw]


def to_json(video_id: str, segments: list[dict]) -> str:
    """Serialise segments to pretty JSON with a stable envelope shape."""
    payload = {
        "video_id": video_id,
        "segment_count": len(segments),
        "segments": segments,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def save(out_dir: str, video_id: str, segments: list[dict]) -> str:
    """Write ``<out_dir>/<video_id>/transcript.json`` and return its path."""
    target_dir = os.path.join(out_dir, video_id)
    os.makedirs(target_dir, exist_ok=True)
    path = os.path.join(target_dir, "transcript.json")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(to_json(video_id, segments))
    return path
