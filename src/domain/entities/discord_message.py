"""Discord message entity."""
from dataclasses import dataclass, field
from typing import List, Optional
from .link import Link
from ..value_objects.youtube_url import YouTubeURL


@dataclass
class DiscordMessage:
    """Represents a Discord message with embeds."""

    username: str
    channel_url: str
    embed_title: str
    embed_description: str
    embed_color: int
    links: List[Link] = field(default_factory=list)
    enable_youtube_thumbnails: bool = True

    def _detect_youtube_thumbnail(self) -> Optional[str]:
        """Detect YouTube URL in links and return thumbnail URL.

        Returns:
            Thumbnail URL if YouTube link found, None otherwise
        """
        if not self.enable_youtube_thumbnails:
            return None

        for link in self.links:
            youtube_url = YouTubeURL(link.url)
            if youtube_url.is_youtube_url:
                return youtube_url.thumbnail_url

        return None

    def to_payload(self) -> dict:
        """Convert to Discord webhook payload format.

        Returns:
            dict: Discord webhook payload
        """
        fields = [link.to_dict() for link in self.links]

        # Build embed object
        embed = {
            "title": self.embed_title,
            "description": self.embed_description,
            "color": self.embed_color,
            "fields": fields
        }

        # Add YouTube thumbnail if detected
        thumbnail_url = self._detect_youtube_thumbnail()
        if thumbnail_url:
            embed["thumbnail"] = {
                "url": thumbnail_url
            }

        return {
            "content": self.channel_url if self.channel_url else None,
            "username": self.username,
            "embeds": [embed]
        }

    def validate(self) -> tuple[bool, str]:
        """Validate message data.

        Returns:
            tuple: (is_valid, error_message)
        """
        if not self.username or not self.username.strip():
            return False, "Username cannot be empty"

        if not self.embed_title or not self.embed_title.strip():
            return False, "Embed title cannot be empty"

        if self.embed_color < 0 or self.embed_color > 16777215:
            return False, "Embed color must be between 0 and 16777215"

        if not self.links:
            return False, "At least one link is required"

        for link in self.links:
            is_valid, error = link.validate()
            if not is_valid:
                return False, error

        return True, ""
