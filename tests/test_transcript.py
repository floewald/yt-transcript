import json
from types import SimpleNamespace

from yt_transcript import transcript


class FakeClient:
    """Stand-in for youtube_transcript_api.YouTubeTranscriptApi().

    Records the arguments it was called with and returns canned snippets.
    """

    def __init__(self, snippets):
        self._snippets = snippets
        self.calls = []

    def fetch(self, video_id, languages=None):
        self.calls.append((video_id, languages))
        return self._snippets


SAMPLE_SEGMENTS = [
    {"start": 0.0, "duration": 1.5, "text": "Hello"},
    {"start": 1.5, "duration": 2.0, "text": "world"},
]


def test_fetch_normalizes_dict_snippets():
    client = FakeClient(
        [
            {"text": "Hello", "start": 0.0, "duration": 1.5},
            {"text": "world", "start": 1.5, "duration": 2.0},
        ]
    )
    result = transcript.fetch("vid12345678", client=client)
    assert result == SAMPLE_SEGMENTS
    assert client.calls == [("vid12345678", None)]


def test_fetch_normalizes_object_snippets():
    # Newer youtube-transcript-api yields objects with attributes.
    client = FakeClient(
        [
            SimpleNamespace(text="Hello", start=0.0, duration=1.5),
            SimpleNamespace(text="world", start=1.5, duration=2.0),
        ]
    )
    result = transcript.fetch("vid12345678", client=client)
    assert result == SAMPLE_SEGMENTS


def test_fetch_passes_languages():
    client = FakeClient([])
    transcript.fetch("vid12345678", languages=["de", "en"], client=client)
    assert client.calls == [("vid12345678", ["de", "en"])]


def test_fetch_coerces_types():
    client = FakeClient([{"text": "hi", "start": "3", "duration": "2"}])
    result = transcript.fetch("vid12345678", client=client)
    assert result == [{"start": 3.0, "duration": 2.0, "text": "hi"}]


def test_to_json_shape():
    out = transcript.to_json("vid12345678", SAMPLE_SEGMENTS)
    data = json.loads(out)
    assert data["video_id"] == "vid12345678"
    assert data["segment_count"] == 2
    assert data["segments"] == SAMPLE_SEGMENTS
    # Pretty-printed (indented).
    assert "\n  " in out


def test_save_writes_file(tmp_path):
    path = transcript.save(str(tmp_path), "vid12345678", SAMPLE_SEGMENTS)
    expected = tmp_path / "vid12345678" / "transcript.json"
    assert path == str(expected)
    assert expected.exists()
    data = json.loads(expected.read_text(encoding="utf-8"))
    assert data["segment_count"] == 2
    assert data["segments"] == SAMPLE_SEGMENTS


def test_save_creates_nested_dirs(tmp_path):
    nested = tmp_path / "a" / "b" / "c"
    path = transcript.save(str(nested), "vid12345678", SAMPLE_SEGMENTS)
    assert (nested / "vid12345678" / "transcript.json").exists()
    assert path.endswith("vid12345678/transcript.json")
