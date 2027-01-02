"""Main application entry point."""
import tkinter as tk
from infrastructure.http.discord_client import DiscordClient
from infrastructure.repositories.discord_webhook_repository import DiscordWebhookRepository
from infrastructure.repositories.json_draft_repository import JsonDraftRepository
from use_cases.send_message import SendMessageUseCase
from use_cases.preview_message import PreviewMessageUseCase
from use_cases.save_draft import SaveDraftUseCase
from use_cases.open_draft import OpenDraftUseCase
from presentation.presenters.message_presenter import MessagePresenter
from presentation.gui.main_window import MainWindow


def main():
    """Initialize and run the application."""
    # Infrastructure layer - Create HTTP client and repositories
    discord_client = DiscordClient()
    webhook_repository = DiscordWebhookRepository(discord_client)
    draft_repository = JsonDraftRepository()

    # Use case layer - Create use cases with repositories
    send_message_use_case = SendMessageUseCase(webhook_repository)
    preview_message_use_case = PreviewMessageUseCase()
    save_draft_use_case = SaveDraftUseCase(draft_repository)
    open_draft_use_case = OpenDraftUseCase(draft_repository)

    # Presentation layer - Create presenter with use cases
    message_presenter = MessagePresenter(
        send_message_use_case,
        preview_message_use_case,
        save_draft_use_case,
        open_draft_use_case
    )

    # UI layer - Create and run GUI
    root = tk.Tk()
    app = MainWindow(root, message_presenter)
    app.run()


if __name__ == "__main__":
    main()
