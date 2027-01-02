"""Message presenter for handling UI interactions."""
from typing import Optional
from domain.entities import WebhookConfig, DiscordMessage, Link, MessageDraft
from use_cases.send_message import SendMessageUseCase
from use_cases.preview_message import PreviewMessageUseCase
from use_cases.save_draft import SaveDraftUseCase
from use_cases.open_draft import OpenDraftUseCase
from use_cases.last_draft import LastDraftUseCase


class MessagePresenter:
    """Presenter for message-related operations."""

    def __init__(
        self,
        send_message_use_case: SendMessageUseCase,
        preview_message_use_case: PreviewMessageUseCase,
        save_draft_use_case: SaveDraftUseCase,
        open_draft_use_case: OpenDraftUseCase,
        last_draft_use_case: LastDraftUseCase
    ):
        """Initialize presenter with use cases.

        Args:
            send_message_use_case: Use case for sending messages
            preview_message_use_case: Use case for previewing messages
            save_draft_use_case: Use case for saving the message input
            open_draft_use_case: Use case for opening a saved message input
            last_draft_use_case: Use case for starting with the last file
        """
        self.send_message_use_case = send_message_use_case
        self.preview_message_use_case = preview_message_use_case
        self.save_draft_use_case = save_draft_use_case
        self.open_draft_use_case = open_draft_use_case
        self.last_draft_use_case = last_draft_use_case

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

    def save_draft(self, path: str, draft: MessageDraft) -> tuple[bool, str]:
        """Save the message input to a file.

        Returns:
            tuple: (success, error_message)
        """
        return self.save_draft_use_case.execute(path, draft)

    def open_draft(self, path: str) -> tuple[Optional[MessageDraft], str]:
        """Open a saved message input.

        Returns:
            tuple: (draft, error_message), the draft is None if the file cannot be used
        """
        return self.open_draft_use_case.execute(path)

    def remember_last_draft(self, path: str):
        """Remember the file to open at the next start."""
        self.last_draft_use_case.remember(path)

    def open_last_draft(self) -> Optional[MessageDraft]:
        """Open the file that was saved or opened last, None if it cannot be used."""
        return self.last_draft_use_case.open()
