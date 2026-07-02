"""Parse YouTube video IDs from URLs or bare IDs."""

import re
from urllib.parse import parse_qs, urlparse

_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")

# URL path prefixes that are immediately followed by the video id.
_PATH_PREFIXES = ("/shorts/", "/embed/", "/v/")

_YOUTUBE_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
}
_SHORT_HOSTS = {"youtu.be", "www.youtu.be"}


def _valid(candidate: str) -> str:
    if _ID_RE.match(candidate):
        return candidate
    raise ValueError(f"Could not extract a valid YouTube video ID from: {candidate!r}")


def parse_id(url_or_id: str) -> str:
    """Extract the 11-character video ID from a URL or bare ID.

    Raises ValueError if the input is empty or does not contain a valid ID.
    """
    if not isinstance(url_or_id, str):
        raise ValueError(f"Expected a string, got: {type(url_or_id).__name__}")

    text = url_or_id.strip()
    if not text:
        raise ValueError("Empty input; no video ID provided.")

    # Bare ID (no scheme, no slash).
    if "/" not in text and "?" not in text and "." not in text:
        return _valid(text)

    parsed = urlparse(text)
    host = parsed.netloc.lower()
    path = parsed.path

    # youtu.be/<id>
    if host in _SHORT_HOSTS:
        return _valid(path.lstrip("/"))

    if host in _YOUTUBE_HOSTS:
        # watch?v=<id>
        query = parse_qs(parsed.query)
        if "v" in query and query["v"]:
            return _valid(query["v"][0])
        # /shorts/<id>, /embed/<id>, /v/<id>
        for prefix in _PATH_PREFIXES:
            if path.startswith(prefix):
                return _valid(path[len(prefix):].split("/")[0])

    raise ValueError(f"Unrecognised YouTube URL or ID: {url_or_id!r}")
