import json

import pytest

from yt_transcript import cli, transcript

FAKE_SEGMENTS = [
    {"start": 0.0, "duration": 1.0, "text": "hi"},
]


def test_main_happy_path(tmp_path, monkeypatch, capsys):
    captured_args = {}

    def fake_fetch(video_id, languages=None):
        captured_args["video_id"] = video_id
        captured_args["languages"] = languages
        return FAKE_SEGMENTS

    monkeypatch.setattr(cli.transcript, "fetch", fake_fetch)

    code = cli.main(
        ["https://youtu.be/dQw4w9WgXcQ", "--out", str(tmp_path)]
    )

    assert code == 0
    assert captured_args["video_id"] == "dQw4w9WgXcQ"
    assert captured_args["languages"] is None

    out_file = tmp_path / "dQw4w9WgXcQ" / "transcript.json"
    assert out_file.exists()
    data = json.loads(out_file.read_text(encoding="utf-8"))
    assert data["segment_count"] == 1

    stdout = capsys.readouterr().out
    assert str(out_file) in stdout


def test_main_passes_languages(tmp_path, monkeypatch):
    seen = {}

    def fake_fetch(video_id, languages=None):
        seen["languages"] = languages
        return FAKE_SEGMENTS

    monkeypatch.setattr(cli.transcript, "fetch", fake_fetch)

    code = cli.main(
        ["dQw4w9WgXcQ", "--out", str(tmp_path), "--lang", "de", "--lang", "en"]
    )
    assert code == 0
    assert seen["languages"] == ["de", "en"]


def test_main_invalid_url(tmp_path, capsys):
    code = cli.main(["not-a-valid-url", "--out", str(tmp_path)])
    assert code != 0
    err = capsys.readouterr().err
    assert err.strip() != ""
    assert "not-a-valid-url" in err or "Error" in err


def test_main_fetch_error(tmp_path, monkeypatch, capsys):
    def boom(video_id, languages=None):
        raise RuntimeError("Subtitles are disabled for this video")

    monkeypatch.setattr(cli.transcript, "fetch", boom)

    code = cli.main(["dQw4w9WgXcQ", "--out", str(tmp_path)])
    assert code != 0
    err = capsys.readouterr().err
    assert "disabled" in err
