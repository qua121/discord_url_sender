"""Link entity representing a URL with name and value."""
from dataclasses import dataclass
from typing import ClassVar


@dataclass
class Link:
    """Represents a link with a name and URL."""

    # Limits of an embed field in the Discord API
    MAX_NAME_LENGTH: ClassVar[int] = 256
    MAX_URL_LENGTH: ClassVar[int] = 1024

    name: str
    url: str

    def to_dict(self) -> dict:
        """Convert to dictionary format for Discord API."""
        return {
            "name": self.name,
            "value": self.url,
            "inline": False
        }

    def validate(self) -> tuple[bool, str]:
        """Validate link data.

        Returns:
            tuple: (is_valid, error_message)
        """
        if not self.name or not self.name.strip():
            return False, "Link name cannot be empty"

        if not self.url or not self.url.strip():
            return False, "Link URL cannot be empty"

        if not self.url.startswith(("http://", "https://")):
            return False, "Link URL must start with http:// or https://"

        # Discord removes the spaces around each text before it checks the limits
        for label, text, limit in [
            ("Link name", self.name.strip(), self.MAX_NAME_LENGTH),
            ("Link URL", self.url.strip(), self.MAX_URL_LENGTH),
        ]:
            if len(text) > limit:
                return False, f"{label} must be {limit} characters or fewer (now {len(text)})"

        return True, ""
