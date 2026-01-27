"""YouTube URL value object."""
import re
from typing import Optional


class YouTubeURL:
    """Value object for YouTube URLs with thumbnail support."""

    # YouTube URL patterns
    PATTERNS = [
        r'(?:https?://)?(?:www\.)?youtube\.com/watch\?v=([a-zA-Z0-9_-]{11})',
        r'(?:https?://)?(?:www\.)?youtube\.com/live/([a-zA-Z0-9_-]{11})',
        r'(?:https?://)?(?:www\.)?youtube\.com/embed/([a-zA-Z0-9_-]{11})',
        r'(?:https?://)?youtu\.be/([a-zA-Z0-9_-]{11})',
    ]

    # Thumbnail URL template
    THUMBNAIL_URL_TEMPLATE = "https://img.youtube.com/vi/{video_id}/maxresdefault.jpg"
    # Fallback thumbnail (if maxresdefault doesn't exist)
    THUMBNAIL_URL_FALLBACK = "https://img.youtube.com/vi/{video_id}/hqdefault.jpg"

    def __init__(self, url: str):
        """Initialize YouTube URL.

        Args:
            url: YouTube URL string
        """
        self.url = url
        self._video_id: Optional[str] = None

    @property
    def video_id(self) -> Optional[str]:
        """Extract video ID from URL.

        Returns:
            Video ID if found, None otherwise
        """
        if self._video_id is not None:
            return self._video_id

        for pattern in self.PATTERNS:
            match = re.search(pattern, self.url)
            if match:
                self._video_id = match.group(1)
                return self._video_id

        return None

    @property
    def is_youtube_url(self) -> bool:
        """Check if URL is a valid YouTube URL.

        Returns:
            True if valid YouTube URL, False otherwise
        """
        return self.video_id is not None

    @property
    def thumbnail_url(self) -> Optional[str]:
        """Get thumbnail URL for this video.

        Returns:
            Thumbnail URL if video ID found, None otherwise
        """
        if not self.video_id:
            return None

        return self.THUMBNAIL_URL_TEMPLATE.format(video_id=self.video_id)

    @property
    def fallback_thumbnail_url(self) -> Optional[str]:
        """Get fallback thumbnail URL (lower resolution).

        Returns:
            Fallback thumbnail URL if video ID found, None otherwise
        """
        if not self.video_id:
            return None

        return self.THUMBNAIL_URL_FALLBACK.format(video_id=self.video_id)

    @staticmethod
    def extract_video_id(url: str) -> Optional[str]:
        """Extract video ID from YouTube URL (static method).

        Args:
            url: YouTube URL

        Returns:
            Video ID if found, None otherwise
        """
        youtube_url = YouTubeURL(url)
        return youtube_url.video_id

    @staticmethod
    def get_thumbnail_url(url: str) -> Optional[str]:
        """Get thumbnail URL from YouTube URL (static method).

        Args:
            url: YouTube URL

        Returns:
            Thumbnail URL if valid YouTube URL, None otherwise
        """
        youtube_url = YouTubeURL(url)
        return youtube_url.thumbnail_url
