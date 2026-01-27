"""Webhook repository interface."""
from abc import ABC, abstractmethod
from ..entities.webhook_config import WebhookConfig
from ..entities.discord_message import DiscordMessage


class WebhookRepository(ABC):
    """Abstract repository for Discord webhook operations."""

    @abstractmethod
    def send_message(self, config: WebhookConfig, message: DiscordMessage) -> tuple[bool, str, int]:
        """Send a message to Discord webhook.

        Args:
            config: Webhook configuration
            message: Discord message to send

        Returns:
            tuple: (success, response_text, status_code)
        """
        pass
