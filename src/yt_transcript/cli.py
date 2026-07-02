"""Command-line interface for downloading YouTube transcripts."""

import argparse
import sys
from typing import Optional

from yt_transcript import transcript
from yt_transcript.video import parse_id


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="yt-transcript",
        description="Download a YouTube video transcript as JSON.",
    )
    parser.add_argument("url", help="YouTube URL or 11-character video ID.")
    parser.add_argument(
        "--out",
        default="./out",
        help="Output directory (default: ./out).",
    )
    parser.add_argument(
        "--lang",
        action="append",
        dest="languages",
        default=None,
        metavar="LANG",
        help="Preferred language code; repeatable. Default: API default.",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        video_id = parse_id(args.url)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    try:
        segments = transcript.fetch(video_id, languages=args.languages)
        path = transcript.save(args.out, video_id, segments)
    except Exception as exc:  # noqa: BLE001 - surface any fetch/save failure cleanly
        print(f"Error: could not download transcript: {exc}", file=sys.stderr)
        return 1

    print(path)
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
