import pytest

from yt_transcript.video import parse_id

VALID_CASES = [
    ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ"),
    ("https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=42s", "dQw4w9WgXcQ"),
    ("https://www.youtube.com/watch?v=dQw4w9WgXcQ&list=PL123&index=2", "dQw4w9WgXcQ"),
    ("https://youtu.be/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
    ("https://youtu.be/dQw4w9WgXcQ?t=42", "dQw4w9WgXcQ"),
    ("https://youtube.com/shorts/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
    ("https://www.youtube.com/shorts/dQw4w9WgXcQ?feature=share", "dQw4w9WgXcQ"),
    ("https://www.youtube.com/embed/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
    ("https://www.youtube.com/embed/dQw4w9WgXcQ?start=10", "dQw4w9WgXcQ"),
    ("dQw4w9WgXcQ", "dQw4w9WgXcQ"),
    ("aA_1-2b3C4D", "aA_1-2b3C4D"),
]

INVALID_CASES = [
    "",
    "   ",
    "not a url",
    "https://www.youtube.com/watch?v=short",
    "https://www.youtube.com/watch?v=waytoolongvideoid",
    "https://example.com/watch?v=dQw4w9WgXcQ",
    "https://youtu.be/",
    "12345678901!",
    None,
]


@pytest.mark.parametrize("url,expected", VALID_CASES)
def test_parse_id_valid(url, expected):
    assert parse_id(url) == expected


@pytest.mark.parametrize("bad", INVALID_CASES)
def test_parse_id_invalid(bad):
    with pytest.raises(ValueError):
        parse_id(bad)
