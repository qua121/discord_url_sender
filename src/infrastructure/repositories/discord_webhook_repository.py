"""Discord webhook repository implementation."""
from domain.repositories.webhook_repository import WebhookRepository
from domain.entities import WebhookConfig, DiscordMessage
from infrastructure.http.discord_client import DiscordClient


class DiscordWebhookRepository(WebhookRepository):
    """Implementation of webhook repository using Discord API."""

    def __init__(self, discord_client: DiscordClient):
        """Initialize repository with Discord client.

        Args:
            discord_client: HTTP client for Discord API
        """
        self.discord_client = discord_client

    def send_message(
        self,
        config: WebhookConfig,
        message: DiscordMessage
    ) -> tuple[bool, str, int]:
        """Send a message to Discord webhook.

        Args:
            config: Webhook configuration
            message: Discord message to send

        Returns:
            tuple: (success, response_text, status_code)
        """
        payload = message.to_payload()
        status_code, response_text = self.discord_client.post_webhook(
            config.webhook_url,
            payload
        )

        # Discord returns 204 No Content, or 200 with the message if ?wait=true is set
        success = 200 <= status_code < 300
        return success, response_text, status_code
