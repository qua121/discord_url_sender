"""Discord message entity."""
from dataclasses import dataclass, field
from typing import ClassVar, List, Optional
from .link import Link, find_url_error
from ..value_objects.youtube_url import YouTubeURL


@dataclass
class DiscordMessage:
    """Represents a Discord message with embeds."""

    # Limits of a message and its embed in the Discord API
    MAX_CONTENT_LENGTH: ClassVar[int] = 2000
    MAX_TITLE_LENGTH: ClassVar[int] = 256
    MAX_DESCRIPTION_LENGTH: ClassVar[int] = 4096
    MAX_LINKS: ClassVar[int] = 25
    MAX_EMBED_LENGTH: ClassVar[int] = 6000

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
            # This app sends links, so it never notifies anyone (@everyone, roles, users)
            "allowed_mentions": {"parse": []},
            "embeds": [embed]
        }

    def validate(self) -> tuple[bool, str]:
        """Validate message data.

        Returns:
            tuple: (is_valid, error_message)
        """
        if not self.username or not self.username.strip():
            return False, "Username cannot be empty"

        channel_url = self.channel_url.strip()  # Optional
        error = find_url_error(channel_url) if channel_url else ""
        if error:
            return False, f"Channel URL {error}"

        if not self.embed_title or not self.embed_title.strip():
            return False, "Embed title cannot be empty"

        if self.embed_color < 0 or self.embed_color > 16777215:
            return False, "Embed color must be between 0 and 16777215"

        # Discord removes the spaces around each text before it checks the limits
        for label, text, limit in [
            ("Channel URL", channel_url, self.MAX_CONTENT_LENGTH),
            ("Embed title", self.embed_title.strip(), self.MAX_TITLE_LENGTH),
            ("Embed description", self.embed_description.strip(), self.MAX_DESCRIPTION_LENGTH),
        ]:
            if len(text) > limit:
                return False, f"{label} must be {limit} characters or fewer (now {len(text)})"

        if not self.links:
            return False, "At least one link is required"

        if len(self.links) > self.MAX_LINKS:
            return False, f"A message can have up to {self.MAX_LINKS} links (now {len(self.links)})"

        for number, link in enumerate(self.links, start=1):
            is_valid, error = link.validate()
            if not is_valid:
                return False, f"Link {number}: {error}"

        texts = [self.embed_title, self.embed_description]
        for link in self.links:
            texts += [link.name, link.url]
        total = sum(len(text.strip()) for text in texts)
        if total > self.MAX_EMBED_LENGTH:
            return False, (f"Title, description and links must be {self.MAX_EMBED_LENGTH} "
                           f"characters or fewer in total (now {total})")

        return True, ""
