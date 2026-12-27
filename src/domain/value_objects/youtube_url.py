"""YouTube URL value object."""
import re
from typing import Optional
from urllib.parse import parse_qs, urlparse


class YouTubeURL:
    """Value object for YouTube URLs with thumbnail support."""

    YOUTUBE_HOSTS = {
        "youtube.com",
        "www.youtube.com",
        "m.youtube.com",
        "music.youtube.com",
        "gaming.youtube.com",
    }
    SHORT_URL_HOSTS = {"youtu.be", "www.youtu.be"}

    # Paths followed by a video ID, such as /shorts/VIDEO_ID
    VIDEO_PATHS = {"shorts", "live", "embed"}

    # Anything after the 11 characters is ignored
    VIDEO_ID_PATTERN = re.compile(r'[a-zA-Z0-9_-]{11}')

    # Thumbnail URL template
    THUMBNAIL_URL_TEMPLATE = "https://img.youtube.com/vi/{video_id}/maxresdefault.jpg"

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

        match = self.VIDEO_ID_PATTERN.match(self._find_video_id_part())
        if match:
            self._video_id = match.group()

        return self._video_id

    def _find_video_id_part(self) -> str:
        """Find the part of the URL that should hold the video ID.

        Returns:
            Text starting with the video ID, empty if this is not a YouTube video URL
        """
        has_scheme = re.match(r'https?://', self.url, re.IGNORECASE)
        try:
            parsed = urlparse(self.url if has_scheme else f"//{self.url}")
        except ValueError:  # Malformed host, such as "https://[broken"
            return ""

        segments = parsed.path.strip("/").split("/")

        if parsed.hostname in self.SHORT_URL_HOSTS:
            return segments[0]

        if parsed.hostname in self.YOUTUBE_HOSTS:
            if segments == ["watch"]:
                return parse_qs(parsed.query).get("v", [""])[0]
            if segments[0] in self.VIDEO_PATHS and len(segments) > 1:
                return segments[1]

        return ""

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
