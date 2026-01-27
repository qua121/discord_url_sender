"""Main application entry point."""
import tkinter as tk
from infrastructure.http.discord_client import DiscordClient
from infrastructure.repositories.discord_webhook_repository import DiscordWebhookRepository
from use_cases.send_message import SendMessageUseCase
from use_cases.preview_message import PreviewMessageUseCase
from presentation.presenters.message_presenter import MessagePresenter
from presentation.gui.main_window import MainWindow


def main():
    """Initialize and run the application."""
    # Infrastructure layer - Create HTTP client and repository
    discord_client = DiscordClient()
    webhook_repository = DiscordWebhookRepository(discord_client)

    # Use case layer - Create use cases with repository
    send_message_use_case = SendMessageUseCase(webhook_repository)
    preview_message_use_case = PreviewMessageUseCase()

    # Presentation layer - Create presenter with use cases
    message_presenter = MessagePresenter(
        send_message_use_case,
        preview_message_use_case
    )

    # UI layer - Create and run GUI
    root = tk.Tk()
    app = MainWindow(root, message_presenter)
    app.run()


if __name__ == "__main__":
    main()
