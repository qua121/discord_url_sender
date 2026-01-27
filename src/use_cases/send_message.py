"""Send message use case."""
from domain.entities import WebhookConfig, DiscordMessage
from domain.repositories.webhook_repository import WebhookRepository


class SendMessageUseCase:
    """Use case for sending Discord messages via webhook."""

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
            if status_code == 404:
                return False, "Webhook not found (may have been deleted)"
            elif status_code == 400:
                return False, f"Bad request: {response_text}"
            else:
                return False, f"Error (Status {status_code}): {response_text}"

        return True, "Message sent successfully!"
