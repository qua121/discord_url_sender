"""Draft repository implementation using JSON files."""
import contextlib
import json
import os
import shutil
import tempfile
from domain.entities import MessageDraft
from domain.repositories.draft_repository import DraftRepository


class JsonDraftRepository(DraftRepository):
    """Implementation of draft repository using JSON files."""

    APP = "discord_url_sender"
    VERSION = 1
    TEXT_KEYS = ("channel_url", "username", "embed_title", "embed_description", "embed_color")

    def save(self, path: str, draft: MessageDraft):
        """Save a draft. An existing file is replaced only if everything is written.

        Raises:
            ValueError: If the draft cannot be saved. The message is for the user
        """
        data = {"app": self.APP, "version": self.VERSION}
        data.update((key, getattr(draft, key)) for key in self.TEXT_KEYS)
        data["links"] = [{"name": name, "url": url} for name, url in draft.links]

        path = os.path.realpath(path)  # Replace the target of a link, not the link
        temp_path = None
        try:
            content = json.dumps(data, indent=2, ensure_ascii=False).encode("utf-8")
            file_descriptor, temp_path = tempfile.mkstemp(dir=os.path.dirname(path), suffix=".tmp")
            with open(file_descriptor, "wb") as file:
                file.write(content)
                file.flush()
                os.fsync(file.fileno())
            if os.name == "posix" and os.path.exists(path):  # Temporary files are private
                shutil.copymode(path, temp_path)
            os.replace(temp_path, path)
        except (OSError, UnicodeEncodeError) as error:
            if temp_path:
                with contextlib.suppress(OSError):
                    os.remove(temp_path)
            raise ValueError(f"Could not save the file: {self._reason(error)}") from None

    def load(self, path: str) -> MessageDraft:
        """Load a saved draft.

        Raises:
            ValueError: If the file cannot be used. The message is for the user
        """
        try:
            with open(path, encoding="utf-8-sig") as file:  # Notepad may add a BOM
                data = json.load(file)
        except OSError as error:
            raise ValueError(f"Could not open the file: {self._reason(error)}") from None
        except UnicodeDecodeError:
            raise ValueError("The file is not UTF-8 text") from None
        except json.JSONDecodeError as error:
            raise ValueError(f"The file is not valid JSON (line {error.lineno})") from None
        except RecursionError:
            raise ValueError("The file is not valid JSON") from None

        if not isinstance(data, dict) or data.get("app") != self.APP:
            raise ValueError("This is not a message file saved by this app")
        version = data.get("version")
        if version != self.VERSION:
            raise ValueError("The file was saved by a different version of this app "
                             f"(file version {version})")

        for key in self.TEXT_KEYS:
            if not self._is_text(data.get(key)):
                raise ValueError(f'"{key}" must be a text')
        links = data.get("links")
        if not isinstance(links, list) or not all(
            isinstance(link, dict) and self._is_text(link.get("name")) and self._is_text(link.get("url"))
            for link in links
        ):
            raise ValueError('"links" must be a list of links, each with the texts "name" and "url"')

        return MessageDraft(
            **{key: data[key] for key in self.TEXT_KEYS},
            links=[(link["name"], link["url"]) for link in links]
        )

    @staticmethod
    def _is_text(value) -> bool:
        """Check for a text without broken characters, which the window could not show."""
        if not isinstance(value, str):
            return False
        try:
            value.encode("utf-8")
        except UnicodeEncodeError:
            return False
        return True

    @staticmethod
    def _reason(error: Exception) -> str:
        """Describe an error without the path, which may have the user's name in it."""
        if isinstance(error, UnicodeEncodeError):
            return "the text has a broken character"
        return error.strerror or type(error).__name__
