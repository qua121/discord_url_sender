"""Message draft entity."""
import re
from dataclasses import dataclass
from .webhook_config import WebhookConfig


@dataclass
class MessageDraft:
    """The message input as typed, which may be incomplete or invalid.

    It has no webhook URL, because anyone who knows that URL can post to the channel.
    """

    channel_url: str
    username: str
    embed_title: str
    embed_description: str
    embed_color: str
    links: list[tuple[str, str]]  # (name, url)

    def find_webhook_url(self) -> str:
        """Say which input has a webhook URL in it by mistake, empty if none has."""
        inputs = [
            ("Channel URL", self.channel_url),
            ("Username", self.username),
            ("Embed Title", self.embed_title),
            ("Embed Description", self.embed_description),
            ("Embed Color", self.embed_color),
        ]
        for number, link in enumerate(self.links, start=1):
            inputs += [(f"Link {number}", text) for text in link]

        for label, text in inputs:
            if re.search(WebhookConfig.URL_PATTERN.pattern, text, re.IGNORECASE):
                return label
        return ""
