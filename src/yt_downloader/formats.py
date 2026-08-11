"""Translates a simple user-facing format choice into yt-dlp options."""

from __future__ import annotations

from .exceptions import InvalidFormatError

# Containers yt-dlp/ffmpeg can reliably mux video+audio into.
VIDEO_CONTAINERS = {"mp4", "webm", "mkv", "mov", "avi"}
AUDIO_FORMATS = {"mp3", "m4a", "wav", "flac", "opus"}

# Recognized quality caps, mapped to max pixel height.
QUALITY_HEIGHTS = {
    "2160p": 2160,
    "4k": 2160,
    "1440p": 1440,
    "1080p": 1080,
    "720p": 720,
    "480p": 480,
    "360p": 360,
    "240p": 240,
    "144p": 144,
}


def _video_format_selector(quality: str | None) -> str:
    """Build a yt-dlp -f selector string, optionally capped by quality."""
    if not quality or quality.lower() == "best":
        return "bestvideo+bestaudio/best"

    key = quality.lower().strip()
    if key not in QUALITY_HEIGHTS:
        supported = ", ".join(sorted(QUALITY_HEIGHTS, key=QUALITY_HEIGHTS.get))
        raise InvalidFormatError(
            f"Unsupported quality '{quality}'. Supported: {supported}, best"
        )

    height = QUALITY_HEIGHTS[key]
    return f"bestvideo[height<={height}]+bestaudio/best[height<={height}]"


def build_ydl_opts(
    fmt: str,
    out_template: str,
    cookies_from_browser: str | None = None,
    cookies_file: str | None = None,
    quality: str | None = None,
) -> dict:
    """Build the yt-dlp options dict for a given user-facing format.

    Args:
        fmt: one of "best", a video container (mp4/webm/mkv/...),
             or an audio format (mp3/m4a/wav/...).
        out_template: yt-dlp output filename template.
        cookies_from_browser: optional browser name ("chrome", "firefox",
            "edge", "brave", etc.) to pull cookies from live, for videos
            that require sign-in / bot-check. Not usable on Windows with
            newer Chromium browsers due to DPAPI encryption issues.
        cookies_file: optional path to a Netscape-format cookies.txt file,
            exported via a browser extension. More reliable fallback when
            cookies_from_browser fails.
        quality: optional resolution cap for video downloads, e.g. "1080p",
            "720p", "4k". Ignored for audio-only formats. Defaults to best
            available quality if not given.

    Returns:
        dict suitable for passing straight to yt_dlp.YoutubeDL().
    """
    fmt = fmt.lower().strip()

    if fmt == "best":
        opts = {
            "format": _video_format_selector(quality),
            "outtmpl": out_template,
            "merge_output_format": "mp4",
        }
    elif fmt in AUDIO_FORMATS:
        opts = {
            "format": "bestaudio/best",
            "outtmpl": out_template,
            "postprocessors": [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": fmt,
                    "preferredquality": "192",
                }
            ],
        }
    elif fmt in VIDEO_CONTAINERS:
        opts = {
            "format": _video_format_selector(quality),
            "outtmpl": out_template,
            "merge_output_format": fmt,
        }
    else:
        supported = sorted(VIDEO_CONTAINERS | AUDIO_FORMATS | {"best"})
        raise InvalidFormatError(
            f"Unsupported format '{fmt}'. Supported: {', '.join(supported)}"
        )

    if cookies_from_browser:
        # yt-dlp expects a tuple like ("chrome",) or ("firefox", "default")
        opts["cookiesfrombrowser"] = (cookies_from_browser,)

    if cookies_file:
        opts["cookiefile"] = cookies_file

    return opts
