# yt-downloader

> This is a rewrite of my earlier
> [Youtube-Video-Downloader](https://github.com/AlxeverCodeX/Youtube-Video-Downloader)
> (a Streamlit web app). That version worked for basic downloads but had no
> handling for YouTube's sign-in/bot-check walls. This rewrite moves to a
> proper installable CLI package, adds cookie-based authentication, quality
> selection, and typed error handling. See [CHANGELOG.md](./CHANGELOG.md)
> for the full list of changes.

A simple CLI to download YouTube videos to local storage, in whatever format
and quality you need. Built as a thin, well-organized wrapper around
[yt-dlp](https://github.com/yt-dlp/yt-dlp).

## Features

- Download video in `mp4`, `webm`, `mkv`, `mov`, or `avi`
- Extract audio-only as `mp3`, `m4a`, `wav`, `flac`, or `opus`
- Cap resolution with `--quality` (144p up to 4K) to avoid pulling huge files
  you don't need
- Preview available formats/qualities before downloading with `--list-formats`
- Cookie support for sign-in-gated or bot-check-gated videos, either live
  from an installed browser or from an exported `cookies.txt` file

## Requirements

- Python 3.9+
- [ffmpeg](https://ffmpeg.org/) on your PATH — required to merge separate
  audio/video streams and to convert audio formats
  - macOS: `brew install ffmpeg`
  - Ubuntu/Debian: `sudo apt install ffmpeg`
  - Windows: `winget install ffmpeg`
- (Recommended) [deno](https://deno.com/) on your PATH — yt-dlp uses it to
  solve YouTube's JS challenges for some formats
  - Windows: `winget install DenoLand.Deno`

## Install

From the project root:

```bash
pip install -e .
```

This reads `pyproject.toml`, installs `yt-dlp` as a dependency, and puts a
`ytdl` command on your PATH.

**If the `ytdl` command isn't found after installing** (common on Windows
when the Python Scripts folder isn't on PATH), run it as a module instead:

```bash
python -m yt_downloader.cli --help
```

Everything below works the same either way — just swap `ytdl` for
`python -m yt_downloader.cli`.


### Troubleshooting the install
 
**`ModuleNotFoundError: No module named 'yt_downloader'`**
 
This means Python can't find the package from wherever your terminal
currently is. Two fixes:
 
1. **Quick fix — run it from inside `src/`.** Python automatically looks
   in the current folder for modules, so if you `cd` into `src/` first,
   it'll find `yt_downloader/` directly without needing an install:
```bash
   cd yt-downloader/src
   python -m yt_downloader.cli "URL" --out ~/Desktop --quality 720p --cookies-from-browser firefox
```
2. **Proper fix — reinstall from the project root** so you can run the
   command from anywhere, not just from inside `src/`:
```bash
   cd yt-downloader
   python -m pip install -e . --force-reinstall --no-deps
```
   Then confirm it's registered: `python -m pip show yt-downloader`
 


## Usage

```bash
ytdl "https://youtube.com/watch?v=..."                       # best quality, mp4
ytdl "https://youtube.com/watch?v=..." --format webm
ytdl "https://youtube.com/watch?v=..." --format mp3          # audio only
ytdl "https://youtube.com/watch?v=..." --quality 1080p       # cap resolution
ytdl "https://youtube.com/watch?v=..." --out ~/Downloads
ytdl "https://youtube.com/watch?v=..." --list-formats        # preview, no download
```

### All flags

| Flag | Description |
|---|---|
| `--format` | `best` (default), `mp4`, `webm`, `mkv`, `mov`, `avi`, `mp3`, `m4a`, `wav`, `flac`, `opus` |
| `--quality` | Cap video resolution: `144p`, `240p`, `360p`, `480p`, `720p`, `1080p`, `1440p`, `2160p`, `4k`. Ignored for audio formats. Default: best available |
| `--out` | Output directory. Default: current directory |
| `--list-formats` | List available formats/qualities instead of downloading |
| `--cookies-from-browser` | Pull cookies live from a browser (`chrome`, `firefox`, `edge`, `brave`, etc.) to bypass sign-in / bot-check walls |
| `--cookies` | Path to an exported `cookies.txt` file (Netscape format) — more reliable fallback, see below |

## Handling YouTube sign-in / bot-check errors

Some videos (live streams, age-restricted, or just randomly rate-limited
requests) return a `Sign in to confirm you're not a bot` error. Fix this by
passing your browser's YouTube session as cookies:

```bash
ytdl "https://youtube.com/watch?v=..." --cookies-from-browser firefox
```

**Known issue on Windows:** `--cookies-from-browser` fails with
`Failed to decrypt with DPAPI` on Chrome, Brave, Edge, and other
Chromium-based browsers. This is a yt-dlp/Windows/Chromium encryption
compatibility issue, not a bug in this tool — Firefox stores cookies
differently and is unaffected. See
[yt-dlp#10927](https://github.com/yt-dlp/yt-dlp/issues/10927) for details.

**Workarounds, in order of preference:**

1. Use `--cookies-from-browser firefox` if you have Firefox installed and
   logged into YouTube.
2. Otherwise, export cookies manually with a browser extension like
   [Get cookies.txt LOCALLY](https://chromewebstore.google.com/detail/get-cookiestxt-locally/cclelndahbckbenkjhflpdbgdldlbecc),
   save the file as `cookies.txt`, and pass it with `--cookies cookies.txt`.

Either way, close the browser first — the cookie store may be locked while
the browser is running.

## Project layout

```
yt-downloader/
├── pyproject.toml
├── README.md
└── src/
    └── yt_downloader/
        ├── __init__.py
        ├── cli.py          # argument parsing, entry point (`ytdl`)
        ├── core.py         # download / list-formats logic
        ├── formats.py      # maps format + quality choice -> yt-dlp options
        └── exceptions.py   # custom error types
```

Kept as a real installable package rather than one script so each concern
is separate and testable: `cli.py` only parses arguments, `formats.py` only
builds yt-dlp option dicts, `core.py` only talks to yt-dlp, and errors are
typed exceptions instead of bare strings.

## A note on legality

Downloading YouTube videos generally violates YouTube's Terms of Service
unless it's your own content, content under a permissive license (e.g.
Creative Commons), or otherwise falls under fair use in your jurisdiction.
Use responsibly.
