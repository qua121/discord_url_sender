# Discord URL Sender

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/downloads/)

A GUI application for sending URL collections to Discord via webhooks, built with Clean Architecture principles.

[日本語ドキュメント (Japanese Documentation)](README_ja.md)

> **Note**: This project is primarily maintained in Japanese. English documentation is provided for convenience, but Japanese documentation (README_ja.md) is the primary reference.

## Features

- **GUI Interface**: Easy-to-use graphical interface for webhook operations
- **Webhook URL Input**: Configure Discord webhook URLs
- **Channel URL Support**: Optional channel URL shown in the message text
- **Dynamic Link Management**: Add, remove and reorder links dynamically
- **Message Preview**: Preview JSON payload before sending
- **Save and Open**: Keep the message in a file for the next time (without the webhook URL)
- **Discord Integration**: Send formatted embed messages to Discord
- **YouTube Thumbnail Support**: Automatically detects YouTube URLs and displays video thumbnails in embeds

## Architecture

This application follows Clean Architecture principles, ensuring maintainability, testability, and extensibility.

```
src/
├── domain/              # Business rules (no external dependencies)
│   ├── entities/        # Link, DiscordMessage, WebhookConfig, MessageDraft
│   └── repositories/    # Repository interfaces
├── use_cases/           # Application business logic
│   ├── send_message.py
│   ├── preview_message.py
│   ├── save_draft.py
│   ├── open_draft.py
│   └── last_draft.py
├── infrastructure/      # External integrations
│   ├── http/           # DiscordClient
│   └── repositories/   # Repository implementations
├── presentation/        # UI layer
│   ├── gui/            # Tkinter GUI
│   └── presenters/     # Presenters
└── main.py             # Entry point with dependency injection
```

For detailed architecture documentation, see [ARCHITECTURE.md](ARCHITECTURE.md) (Japanese).

## Requirements

- Python 3.10 or higher
- Anaconda or Miniconda (recommended)

## Setup

### Method 1: Using Conda (Recommended)

1. **Create conda environment**
   ```bash
   conda create -n discord_url_sender python=3.10 -y
   ```

2. **Activate environment**
   ```bash
   conda activate discord_url_sender
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run application**
   ```bash
   cd src
   python main.py
   ```

   Or on Windows, simply run:
   ```bash
   run.bat
   ```
   It uses the environment `discord_url_sender` of `anaconda3` or `miniconda3` in your user folder.

### Method 2: Using Regular Python

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run application**
   ```bash
   cd src
   python main.py
   ```

## Usage

1. **Webhook URL**: Enter your Discord webhook URL from Server Settings → Integrations → Webhooks
2. **Channel URL**: (Optional) Enter a channel URL to show in the message text. The webhook decides where the message is posted; this does not change it
3. **Username**: Bot display name
4. **Embed Title**: Title for the embed message
5. **Embed Description**: Description text
6. **Embed Color**: Color as a hex code (e.g., `#58B9FF`) or a decimal number (e.g., 5814783), or click "Pick..." to choose it. The square shows the current color
7. **Links**: Add link entries with name and URL (use "Add Link" button), and move them with "↑" and "↓"
8. **Preview**: Click to preview the JSON payload
9. **Send**: Click to send the message to Discord (the button is disabled until the result arrives)
10. **Save... / Open...**: Save everything except the webhook URL to a JSON file, and open it later. The file saved or opened last is opened at the next start. The webhook URL is never saved, because anyone who knows it can post to the channel; enter it after each start

For detailed usage examples, see [USAGE_EXAMPLE.md](USAGE_EXAMPLE.md) (Japanese).

## Getting Discord Webhook URL

1. Open Discord server settings
2. Go to "Integrations" → "Webhooks"
3. Click "New Webhook"
4. Configure webhook name and channel
5. Click "Copy Webhook URL"

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Security

If you discover a security vulnerability, please refer to [SECURITY.md](SECURITY.md).

## Versioning

This project uses [Semantic Versioning](https://semver.org/).

Current version: **v0.2.0** (YouTube thumbnail support added)

## Author

Created with Clean Architecture principles for maintainability and extensibility.

## Acknowledgments

Based on the [test_discors_webhook](https://github.com/qua121/test_discors_webhook) project.
