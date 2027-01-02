"""Draft repository interface."""
from abc import ABC, abstractmethod
from ..entities.message_draft import MessageDraft


class DraftRepository(ABC):
    """Abstract repository for message drafts kept in files."""

    @abstractmethod
    def save(self, path: str, draft: MessageDraft):
        """Save a draft. An existing file is replaced only if everything is written.

        Raises:
            ValueError: If the draft cannot be saved. The message is for the user
        """
        pass

    @abstractmethod
    def load(self, path: str) -> MessageDraft:
        """Load a saved draft.

        Raises:
            ValueError: If the file cannot be used. The message is for the user
        """
        pass
