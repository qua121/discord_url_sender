"""Message presenter for handling UI interactions."""
from domain.entities import WebhookConfig, DiscordMessage, Link
from use_cases.send_message import SendMessageUseCase
from use_cases.preview_message import PreviewMessageUseCase


class MessagePresenter:
    """Presenter for message-related operations."""

    def __init__(
        self,
        send_message_use_case: SendMessageUseCase,
        preview_message_use_case: PreviewMessageUseCase
    ):
        """Initialize presenter with use cases.

        Args:
            send_message_use_case: Use case for sending messages
            preview_message_use_case: Use case for previewing messages
        """
        self.send_message_use_case = send_message_use_case
        self.preview_message_use_case = preview_message_use_case

    def send_message(
        self,
        webhook_url: str,
        channel_url: str,
        username: str,
        embed_title: str,
        embed_description: str,
        embed_color: int,
        links: list[tuple[str, str]]
    ) -> tuple[bool, str]:
        """Send a Discord message.

        Args:
            webhook_url: Discord webhook URL
            channel_url: Channel URL to mention
            username: Bot username
            embed_title: Embed title
            embed_description: Embed description
            embed_color: Embed color (decimal)
            links: List of (name, url) tuples

        Returns:
            tuple: (success, message)
        """
        # Create entities
        webhook_config = WebhookConfig(webhook_url=webhook_url)
        link_entities = [Link(name=name, url=url) for name, url in links]
        message = DiscordMessage(
            username=username,
            channel_url=channel_url,
            embed_title=embed_title,
            embed_description=embed_description,
            embed_color=embed_color,
            links=link_entities
        )

        # Execute use case
        return self.send_message_use_case.execute(webhook_config, message)

    def preview_message(
        self,
        channel_url: str,
        username: str,
        embed_title: str,
        embed_description: str,
        embed_color: int,
        links: list[tuple[str, str]]
    ) -> tuple[bool, str]:
        """Preview a Discord message.

        Args:
            channel_url: Channel URL to mention
            username: Bot username
            embed_title: Embed title
            embed_description: Embed description
            embed_color: Embed color (decimal)
            links: List of (name, url) tuples

        Returns:
            tuple: (success, preview_json)
        """
        # Create entities
        link_entities = [Link(name=name, url=url) for name, url in links]
        message = DiscordMessage(
            username=username,
            channel_url=channel_url,
            embed_title=embed_title,
            embed_description=embed_description,
            embed_color=embed_color,
            links=link_entities
        )

        # Execute use case
        return self.preview_message_use_case.execute(message)
