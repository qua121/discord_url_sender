"""Preview message use case."""
import json
from domain.entities import DiscordMessage


class PreviewMessageUseCase:
    """Use case for previewing Discord messages."""

    def execute(self, message: DiscordMessage) -> tuple[bool, str]:
        """Execute the preview message use case.

        Args:
            message: Discord message to preview

        Returns:
            tuple: (success, preview_json)
        """
        # Validate message
        is_valid, error = message.validate()
        if not is_valid:
            return False, f"Validation error: {error}"

        # Generate preview JSON
        payload = message.to_payload()
        preview_json = json.dumps(payload, indent=2, ensure_ascii=False)

        return True, preview_json
