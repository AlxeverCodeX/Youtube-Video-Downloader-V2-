"""Custom exceptions for yt_downloader."""


class YtDownloaderError(Exception):
    """Base exception for all yt_downloader errors."""


class InvalidFormatError(YtDownloaderError):
    """Raised when the requested output format isn't supported."""


class FetchError(YtDownloaderError):
    """Raised when metadata or format info can't be fetched for a URL."""


class DownloadFailedError(YtDownloaderError):
    """Raised when the actual download/conversion fails."""
