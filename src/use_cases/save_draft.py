"""Save draft use case."""
from domain.entities import MessageDraft
from domain.repositories.draft_repository import DraftRepository


class SaveDraftUseCase:
    """Use case for saving the message input to a file."""

    def __init__(self, draft_repository: DraftRepository):
        """Initialize use case with repository.

        Args:
            draft_repository: Repository for message drafts
        """
        self.draft_repository = draft_repository

    def execute(self, path: str, draft: MessageDraft) -> tuple[bool, str]:
        """Execute the save draft use case.

        Args:
            path: File to save to
            draft: Message input, which may be incomplete

        Returns:
            tuple: (success, error_message)
        """
        label = draft.find_webhook_url()
        if label:
            return False, (f"{label} contains a webhook URL, which must stay secret. "
                           "Remove it before saving")

        try:
            self.draft_repository.save(path, draft)
        except ValueError as error:
            return False, str(error)
        return True, ""
