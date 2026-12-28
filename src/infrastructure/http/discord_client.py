"""Discord HTTP client."""
import requests
from typing import Tuple
from urllib3.exceptions import MaxRetryError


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
            tuple: (status_code, response_text). Without a response, the status code
                is 0 and the text explains the error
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
        except (requests.exceptions.ConnectionError, requests.exceptions.ReadTimeout,
                requests.exceptions.ChunkedEncodingError) as error:
            if DiscordClient._failed_to_connect(error):
                return 0, "Could not connect to Discord. Check your internet connection"
            return 0, ("No answer from Discord. The message may have been posted, "
                       "so check Discord before sending again")
        except requests.exceptions.RequestException as error:
            # The text of the error may contain the webhook URL, so show only its type
            return 0, f"Request error ({type(error).__name__})"

    @staticmethod
    def _failed_to_connect(error: requests.exceptions.RequestException) -> bool:
        """Check whether the error happened before the message was sent."""
        if isinstance(error, requests.exceptions.ConnectTimeout):
            return True
        # requests does not retry, so urllib3 raises MaxRetryError only while connecting
        return bool(error.args) and isinstance(error.args[0], MaxRetryError)
