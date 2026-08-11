"""Core download and metadata-listing logic."""

from __future__ import annotations

from pathlib import Path

import yt_dlp

from .exceptions import DownloadFailedError, FetchError
from .formats import build_ydl_opts


def _base_opts(
    cookies_from_browser: str | None, cookies_file: str | None
) -> dict:
    opts = {"quiet": True}
    if cookies_from_browser:
        opts["cookiesfrombrowser"] = (cookies_from_browser,)
    if cookies_file:
        opts["cookiefile"] = cookies_file
    return opts


def list_formats(
    url: str,
    cookies_from_browser: str | None = None,
    cookies_file: str | None = None,
) -> list[dict]:
    """Return raw format metadata for a video, without downloading."""
    opts = _base_opts(cookies_from_browser, cookies_file)
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)
    except yt_dlp.utils.DownloadError as e:
        raise FetchError(f"Could not fetch formats for {url}: {e}") from e

    return info.get("formats", [])


def print_formats(
    url: str,
    cookies_from_browser: str | None = None,
    cookies_file: str | None = None,
) -> None:
    opts = _base_opts(cookies_from_browser, cookies_file)
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)
    except yt_dlp.utils.DownloadError as e:
        raise FetchError(f"Could not fetch formats for {url}: {e}") from e

    print(f"\nAvailable formats for: {info.get('title')}\n")
    for f in info.get("formats", []):
        note = f.get("format_note") or ""
        ext = f.get("ext")
        res = f.get("resolution") or "audio only"
        fid = f.get("format_id")
        size = f.get("filesize") or f.get("filesize_approx")
        size_mb = f"{size / 1_000_000:.1f}MB" if size else "?"
        print(f"  id={fid:<8} ext={ext:<6} res={res:<12} {note:<10} {size_mb}")


def download(
    url: str,
    fmt: str,
    out_dir: str,
    cookies_from_browser: str | None = None,
    cookies_file: str | None = None,
    quality: str | None = None,
) -> Path:
    """Download a video/audio and return the destination directory."""
    dest_dir = Path(out_dir).expanduser()
    dest_dir.mkdir(parents=True, exist_ok=True)
    out_template = str(dest_dir / "%(title)s.%(ext)s")

    ydl_opts = build_ydl_opts(
        fmt, out_template, cookies_from_browser, cookies_file, quality
    )

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
    except yt_dlp.utils.DownloadError as e:
        raise DownloadFailedError(str(e)) from e

    return dest_dir.resolve()
