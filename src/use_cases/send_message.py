"""Send message use case."""
import json
import math
from domain.entities import WebhookConfig, DiscordMessage
from domain.repositories.webhook_repository import WebhookRepository


class SendMessageUseCase:
    """Use case for sending Discord messages via webhook."""

    MAX_RESPONSE_LENGTH = 200

    def __init__(self, webhook_repository: WebhookRepository):
        """Initialize use case with repository.

        Args:
            webhook_repository: Repository for webhook operations
        """
        self.webhook_repository = webhook_repository

    def execute(
        self,
        webhook_config: WebhookConfig,
        message: DiscordMessage
    ) -> tuple[bool, str]:
        """Execute the send message use case.

        Args:
            webhook_config: Webhook configuration
            message: Discord message to send

        Returns:
            tuple: (success, message)
        """
        # Validate webhook config
        is_valid, error = webhook_config.validate()
        if not is_valid:
            return False, f"Webhook configuration error: {error}"

        # Validate message
        is_valid, error = message.validate()
        if not is_valid:
            return False, f"Message validation error: {error}"

        # Send message
        success, response_text, status_code = self.webhook_repository.send_message(
            webhook_config,
            message
        )

        if not success:
            # Hide the token before the text is cut, or a part of it could remain
            return False, self._describe_error(status_code, webhook_config.hide_token(response_text))

        return True, "Message sent successfully!"

    def _describe_error(self, status_code: int, response_text: str) -> str:
        """Explain what went wrong and what to do next."""
        if status_code == 0:  # No response; the text already explains the error
            return response_text
        if status_code == 401:
            return ("Discord did not accept the webhook. "
                    "Check that the whole webhook URL is entered")
        if status_code == 404:
            return ("Webhook not found (may have been deleted). "
                    "Check that the whole webhook URL is entered")
        if status_code == 429:
            return f"Too many messages. Wait {self._read_wait_time(response_text)} before sending again"
        if status_code >= 500:
            return (f"Discord server error (Status {status_code}). Wait a while, and check that "
                    "the message is not in Discord before sending again")

        text = " ".join(response_text.split())
        if len(text) > self.MAX_RESPONSE_LENGTH:
            text = text[:self.MAX_RESPONSE_LENGTH] + "..."
        if status_code == 400:
            return f"Bad request: {text}"
        return f"Error (Status {status_code}): {text}"

    @staticmethod
    def _read_wait_time(response_text: str) -> str:
        """Read the wait time from the JSON that Discord returns with status 429."""
        try:
            return f"{math.ceil(json.loads(response_text)['retry_after'])} seconds"
        except (ValueError, TypeError, KeyError, OverflowError):
            return "a while"
