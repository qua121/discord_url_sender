"""Webhook configuration entity."""
import re
from dataclasses import dataclass
from typing import ClassVar


@dataclass
class WebhookConfig:
    """Represents Discord webhook configuration."""

    # https://discord.com/api/webhooks/{id}/{token}, also on the other Discord hosts and
    # with an API version such as /api/v10/. Options such as ?wait=true may follow.
    URL_PATTERN: ClassVar[re.Pattern] = re.compile(
        r"https://(?:(?:ptb\.|canary\.)?discord|discordapp)\.com"
        r"/api(?:/v[0-9]+)?/webhooks/[0-9]+/(?P<token>[A-Za-z0-9_-]+)/?(?:\?\S*)?"
    )

    webhook_url: str

    def validate(self) -> tuple[bool, str]:
        """Validate webhook configuration.

        Returns:
            tuple: (is_valid, error_message)
        """
        if not self.webhook_url or not self.webhook_url.strip():
            return False, "Webhook URL cannot be empty"

        if not self.URL_PATTERN.fullmatch(self.webhook_url):
            return False, "Invalid Discord webhook URL format"

        return True, ""

    def hide_token(self, text: str) -> str:
        """Hide the token of the webhook URL in a text that is shown to the user.

        Anyone who knows the token can post to the channel.
        """
        match = self.URL_PATTERN.fullmatch(self.webhook_url)
        return text.replace(match["token"], "***") if match else text
