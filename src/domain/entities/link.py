"""Link entity representing a URL with name and value."""
import re
from dataclasses import dataclass
from typing import ClassVar
from urllib.parse import urlsplit


def find_url_error(url: str) -> str:
    """Say what is wrong with a URL, to follow the name of its input field.

    Args:
        url: URL without spaces around it

    Returns:
        str: Error, empty if the URL can be used
    """
    if not url.lower().startswith(("http://", "https://")):
        return "must start with http:// or https://"

    if re.search(r"\s", url):
        return "cannot contain spaces or line breaks"

    try:
        host = urlsplit(url).hostname
    except ValueError:  # Malformed host, such as "https://[broken"
        host = None
    return "" if host else "has no valid host name"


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
            return False, "Name cannot be empty"

        if not self.url or not self.url.strip():
            return False, "URL cannot be empty"

        url = self.url.strip()
        error = find_url_error(url)
        if error:
            return False, f"URL {error}"

        # Discord removes the spaces around each text before it checks the limits
        for label, text, limit in [
            ("Name", self.name.strip(), self.MAX_NAME_LENGTH),
            ("URL", url, self.MAX_URL_LENGTH),
        ]:
            if len(text) > limit:
                return False, f"{label} must be {limit} characters or fewer (now {len(text)})"

        return True, ""
