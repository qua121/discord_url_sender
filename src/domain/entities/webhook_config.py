"""Webhook configuration entity."""
from dataclasses import dataclass


@dataclass
class WebhookConfig:
    """Represents Discord webhook configuration."""

    webhook_url: str

    def validate(self) -> tuple[bool, str]:
        """Validate webhook configuration.

        Returns:
            tuple: (is_valid, error_message)
        """
        if not self.webhook_url or not self.webhook_url.strip():
            return False, "Webhook URL cannot be empty"

        if not self.webhook_url.startswith("https://discord.com/api/webhooks/"):
            return False, "Invalid Discord webhook URL format"

        return True, ""
