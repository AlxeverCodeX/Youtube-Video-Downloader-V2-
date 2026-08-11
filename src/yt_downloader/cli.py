"""Command-line entry point: `ytdl`."""

from __future__ import annotations

import argparse
import sys

from .core import download, print_formats
from .exceptions import YtDownloaderError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ytdl",
        description="Download a YouTube video to local storage.",
    )
    parser.add_argument("url", help="YouTube video URL")
    parser.add_argument(
        "--format",
        default="best",
        help="Output format: best, mp4, webm, mkv, mov, avi, mp3, m4a, wav, flac, opus. "
        "Default: best",
    )
    parser.add_argument(
        "--out",
        default=".",
        help="Output directory. Default: current directory",
    )
    parser.add_argument(
        "--list-formats",
        action="store_true",
        help="List available formats/qualities instead of downloading",
    )
    parser.add_argument(
        "--cookies-from-browser",
        default=None,
        metavar="BROWSER",
        help="Pull cookies from a browser (chrome, firefox, edge, brave, etc.) "
        "to bypass YouTube sign-in/bot-check walls. The browser must be "
        "closed, or use a profile that's currently logged into YouTube. "
        "Note: fails on Windows with newer Chromium browsers (DPAPI issue) "
        "- use --cookies instead in that case.",
    )
    parser.add_argument(
        "--cookies",
        default=None,
        metavar="FILE",
        help="Path to a cookies.txt file (Netscape format), exported via a "
        "browser extension. More reliable than --cookies-from-browser on "
        "Windows.",
    )
    parser.add_argument(
        "--quality",
        default=None,
        metavar="RES",
        help="Cap video resolution: 144p, 240p, 360p, 480p, 720p, 1080p, "
        "1440p, 2160p (or '4k'). Ignored for audio formats. Default: best "
        "available.",
    )
    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.list_formats:
            print_formats(args.url, args.cookies_from_browser, args.cookies)
        else:
            dest = download(
                args.url,
                args.format,
                args.out,
                args.cookies_from_browser,
                args.cookies,
                args.quality,
            )
            print(f"\nDone. Saved to: {dest}")
    except YtDownloaderError as e:
        print(f"\nError: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
