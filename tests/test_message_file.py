"""Tests for saving and opening a message file, without the window."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from test_behavior import WEBHOOK_URL, make_presenter  # also adds src/ to sys.path
from domain.entities import MessageDraft

DRAFT = MessageDraft(
    channel_url="https://discord.com/channels/1/2",
    username="公式リンク",
    embed_title=" まとめ ",
    embed_description="説明 😀",
    embed_color="#58B9FF",
    links=[("サイト", "https://example.com"), ("name only", ""), ("", ""), ("", "not a url ")],
)


class MessageFileTestCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.path = self.folder / "リンク.json"
        self.presenter = make_presenter()

    def files(self):
        return [path.name for path in self.folder.iterdir()]


class SaveAndOpenTest(MessageFileTestCase):
    def test_everything_comes_back_as_typed(self):
        for draft in [DRAFT, MessageDraft("", "", "", "", "red", [])]:
            with self.subTest(draft=draft):
                self.assertEqual(self.presenter.save_draft(str(self.path), draft), (True, ""))
                self.assertEqual(self.presenter.open_draft(str(self.path)), (draft, ""))

    def test_file_format(self):
        """Files already saved must stay readable, so this format cannot change freely."""
        self.presenter.save_draft(str(self.path), DRAFT)
        text = self.path.read_bytes().decode("utf-8")
        self.assertEqual(json.loads(text), {
            "app": "discord_url_sender",
            "version": 1,
            "channel_url": "https://discord.com/channels/1/2",
            "username": "公式リンク",
            "embed_title": " まとめ ",
            "embed_description": "説明 😀",
            "embed_color": "#58B9FF",
            "links": [
                {"name": "サイト", "url": "https://example.com"},
                {"name": "name only", "url": ""},
                {"name": "", "url": ""},
                {"name": "", "url": "not a url "},
            ],
        })
        self.assertIn("公式リンク", text)  # Readable in a text editor

    def test_webhook_url_in_another_field_is_not_saved(self):
        for field, label in [("channel_url", "Channel URL"), ("username", "Username"),
                             ("embed_title", "Embed Title"),
                             ("embed_description", "Embed Description"),
                             ("embed_color", "Embed Color")]:
            for url in [WEBHOOK_URL, f"see {WEBHOOK_URL}?wait=true", WEBHOOK_URL.upper()]:
                with self.subTest(field=field, url=url):
                    draft = MessageDraft(**{**vars(DRAFT), field: url})
                    success, error = self.presenter.save_draft(str(self.path), draft)
                    self.assertFalse(success)
                    self.assertTrue(error.startswith(f"{label} contains a webhook URL"), error)
                    self.assertEqual(self.files(), [])
        for link in [("a", WEBHOOK_URL), (WEBHOOK_URL, "")]:
            with self.subTest(link=link):
                draft = MessageDraft(**{**vars(DRAFT), "links": [("", ""), link]})
                success, error = self.presenter.save_draft(str(self.path), draft)
                self.assertFalse(success)
                self.assertTrue(error.startswith("Link 2 contains a webhook URL"), error)
                self.assertEqual(self.files(), [])


class FailedSaveTest(MessageFileTestCase):
    def setUp(self):
        super().setUp()
        self.path.write_text("old", encoding="utf-8")

    def assert_old_file_remains(self, draft=DRAFT):
        success, error = self.presenter.save_draft(str(self.path), draft)
        self.assertFalse(success)
        self.assertTrue(error.startswith("Could not save the file: "), error)
        self.assertEqual(self.files(), [self.path.name])
        self.assertEqual(self.path.read_text(encoding="utf-8"), "old")

    def test_old_file_remains_when_writing_fails(self):
        for target in ["os.fsync", "os.replace"]:
            with self.subTest(target=target), patch(target, side_effect=OSError(28, "No space left")):
                self.assert_old_file_remains()

    def test_text_that_cannot_be_written(self):
        self.assert_old_file_remains(MessageDraft(**{**vars(DRAFT), "username": "\ud83d"}))

    def test_missing_folder(self):
        success, error = self.presenter.save_draft(str(self.folder / "none" / "a.json"), DRAFT)
        self.assertFalse(success)
        self.assertTrue(error.startswith("Could not save the file: "), error)


class OpenErrorTest(MessageFileTestCase):
    def setUp(self):
        super().setUp()
        self.presenter.save_draft(str(self.path), DRAFT)
        self.data = json.loads(self.path.read_text(encoding="utf-8"))

    def open_bytes(self, content):
        self.path.write_bytes(content)
        return self.presenter.open_draft(str(self.path))

    def test_bom_is_accepted(self):
        """Notepad may add it."""
        self.assertEqual(self.open_bytes(json.dumps(self.data).encode("utf-8-sig")), (DRAFT, ""))

    def test_not_a_json_text(self):
        text = json.dumps(self.data, ensure_ascii=False)
        cases = [
            (b"", "The file is not valid JSON"),
            (text[:-5].encode("utf-8"), "The file is not valid JSON"),
            (b"[" * 200000, "The file is not valid JSON"),
            (text.encode("cp932", "replace"), "The file is not UTF-8 text"),
            (text.encode("utf-16"), "The file is not UTF-8 text"),
        ]
        for content, expected in cases:
            with self.subTest(content=content[:20]):
                draft, error = self.open_bytes(content)
                self.assertIsNone(draft)
                self.assertTrue(error.startswith(expected), error)

    def test_wrong_content(self):
        def without(key):
            return {k: v for k, v in self.data.items() if k != key}

        other = "This is not a message file saved by this app"
        links = '"links" must be a list of links, each with the texts "name" and "url"'
        cases = [
            ([], other),
            (None, other),
            ({}, other),
            ({**self.data, "app": "other"}, other),
            ({**self.data, "version": 2},
             "The file was saved by a different version of this app (file version 2)"),
            (without("version"),
             "The file was saved by a different version of this app (file version None)"),
            (without("username"), '"username" must be a text'),
            ({**self.data, "embed_color": 5814783}, '"embed_color" must be a text'),
            ({**self.data, "embed_title": "\ud83d"}, '"embed_title" must be a text'),
            (without("links"), links),
            ({**self.data, "links": {}}, links),
            ({**self.data, "links": ["https://example.com"]}, links),
            ({**self.data, "links": [{"name": "a"}]}, links),
            ({**self.data, "links": [{"name": "a", "url": None}]}, links),
        ]
        for data, expected in cases:
            with self.subTest(expected=expected, data=data):
                self.assertEqual(self.open_bytes(json.dumps(data).encode("utf-8")), (None, expected))

    def test_missing_file(self):
        draft, error = self.presenter.open_draft(str(self.folder / "none.json"))
        self.assertIsNone(draft)
        self.assertTrue(error.startswith("Could not open the file: "), error)


if __name__ == "__main__":
    unittest.main()
