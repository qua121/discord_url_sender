"""Link entity representing a URL with name and value."""
from dataclasses import dataclass


@dataclass
class Link:
    """Represents a link with a name and URL."""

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

        return True, ""
