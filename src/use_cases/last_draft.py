"""Last draft use case."""
from typing import Optional
from domain.entities import MessageDraft
from domain.repositories.draft_repository import DraftRepository


class LastDraftUseCase:
    """Use case for starting with the file that was saved or opened last."""

    def __init__(self, draft_repository: DraftRepository):
        """Initialize use case with repository.

        Args:
            draft_repository: Repository for message drafts
        """
        self.draft_repository = draft_repository

    def remember(self, path: str):
        """Remember the file for the next start."""
        self.draft_repository.remember_path(path)

    def open(self) -> Optional[MessageDraft]:
        """Open the remembered file.

        Returns:
            The draft, None if there is no such file or it cannot be used
        """
        path = self.draft_repository.find_remembered_path()
        if not path:
            return None
        try:
            return self.draft_repository.load(path)
        except ValueError:
            return None
