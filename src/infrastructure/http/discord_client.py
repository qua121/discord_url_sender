"""Discord HTTP client."""
import requests
from typing import Tuple


class DiscordClient:
    """HTTP client for Discord API."""

    @staticmethod
    def post_webhook(webhook_url: str, payload: dict, timeout: int = 10) -> Tuple[int, str]:
        """Post a message to Discord webhook.

        Args:
            webhook_url: Discord webhook URL
            payload: Message payload
            timeout: Request timeout in seconds

        Returns:
            tuple: (status_code, response_text)
        """
        try:
            response = requests.post(
                webhook_url,
                json=payload,
                timeout=timeout,
                # A redirected POST is resent as GET, so a 200 would not mean it was posted
                allow_redirects=False
            )
            return response.status_code, response.text
        except requests.exceptions.Timeout:
            return 0, "Request timeout"
        except requests.exceptions.ConnectionError:
            return 0, "Connection error"
        except requests.exceptions.RequestException as e:
            return 0, f"Request error: {str(e)}"
