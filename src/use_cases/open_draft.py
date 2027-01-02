"""Open draft use case."""
from typing import Optional
from domain.entities import MessageDraft
from domain.repositories.draft_repository import DraftRepository


class OpenDraftUseCase:
    """Use case for opening a saved message input."""

    def __init__(self, draft_repository: DraftRepository):
        """Initialize use case with repository.

        Args:
            draft_repository: Repository for message drafts
        """
        self.draft_repository = draft_repository

    def execute(self, path: str) -> tuple[Optional[MessageDraft], str]:
        """Execute the open draft use case.

        Args:
            path: File to open

        Returns:
            tuple: (draft, error_message), the draft is None if the file cannot be used
        """
        try:
            return self.draft_repository.load(path), ""
        except ValueError as error:
            return None, str(error)
