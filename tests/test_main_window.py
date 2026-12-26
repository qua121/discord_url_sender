"""Tests for the main window, using real Tkinter widgets.

They are skipped where tkinter or a display is not available.
requests.post and the dialogs are always mocked.
"""
import json
import unittest
from unittest.mock import Mock, patch

try:
    import tkinter as tk
except ImportError:
    raise unittest.SkipTest("tkinter is not available")

from test_behavior import INPUT, WEBHOOK_URL, make_presenter  # also adds src/ to sys.path
from presentation.gui.main_window import MainWindow


class MainWindowTestCase(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"no display: {error}")
        self.addCleanup(self.root.destroy)

        self.post = self.start_patch("requests.post")
        self.post.return_value = Mock(status_code=204, text="")
        self.messagebox = self.start_patch("presentation.gui.main_window.messagebox")

        self.window = MainWindow(self.root, make_presenter())
        self.fill(self.window.webhook_url_entry, WEBHOOK_URL)
        self.fill(self.window.channel_url_entry, INPUT["channel_url"])
        self.fill_links(("Site", "https://example.com"))

    def start_patch(self, target):
        patcher = patch(target)
        self.addCleanup(patcher.stop)
        return patcher.start()

    def fill(self, entry, text):
        entry.delete(0, tk.END)
        entry.insert(0, text)

    def fill_links(self, *links):
        while len(self.window.link_entries) < len(links):
            self.window._add_link_entry()
        for (_, name_entry, url_entry), (name, url) in zip(self.window.link_entries, links):
            self.fill(name_entry, name)
            self.fill(url_entry, url)

    def button(self, text, parent=None):
        for widget in (parent or self.root).winfo_children():
            if widget.winfo_class() == "TButton" and widget.cget("text") == text:
                return widget
            found = self.button(text, widget)
            if found:
                return found
        return None

    def send(self):
        self.button("Send").invoke()

    def preview(self):
        self.button("Preview").invoke()
        return self.window.preview_text.get("1.0", tk.END)


class SpaceAroundUrlTest(MainWindowTestCase):
    def test_webhook_url_is_trimmed(self):
        for text in [f" {WEBHOOK_URL}", f"{WEBHOOK_URL} ", f"\t{WEBHOOK_URL}\u3000"]:
            with self.subTest(text=text):
                self.post.reset_mock()
                self.fill(self.window.webhook_url_entry, text)
                self.send()
                self.post.assert_called_once()
                self.assertEqual(self.post.call_args.args, (WEBHOOK_URL,))

    def test_channel_url_is_trimmed(self):
        for text, expected in [(f" {INPUT['channel_url']} ", INPUT["channel_url"]), ("  ", None)]:
            with self.subTest(text=text):
                self.fill(self.window.channel_url_entry, text)
                self.assertEqual(json.loads(self.preview())["content"], expected)
                self.send()
                self.assertEqual(self.post.call_args.kwargs["json"]["content"], expected)


class HalfFilledLinkTest(MainWindowTestCase):
    CASES = [
        # Rows are counted as shown on the screen, including empty ones
        ([("ok", "https://example.com"), ("", ""), ("nameonly", " ")],
         "Link 3: URL cannot be empty"),
        ([("ok", "https://example.com"), (" ", "https://example.org")],
         "Link 2: Name cannot be empty"),
        ([("nameonly", "")], "Link 1: URL cannot be empty"),
    ]

    def test_send_shows_error_and_does_not_post(self):
        for links, expected in self.CASES:
            with self.subTest(links=links):
                self.messagebox.reset_mock()
                self.fill_links(*links)
                self.send()
                self.messagebox.showerror.assert_called_once_with("Error", expected)
                self.messagebox.showinfo.assert_not_called()
                self.post.assert_not_called()

    def test_preview_shows_the_same_error(self):
        for links, expected in self.CASES:
            with self.subTest(links=links):
                self.messagebox.reset_mock()
                self.fill_links(*links)
                self.preview()
                self.messagebox.showerror.assert_called_once_with("Error", expected)

    def test_empty_rows_are_ignored(self):
        self.fill_links(("", " "), ("ok", "https://example.com"), ("", ""))
        self.send()
        fields = self.post.call_args.kwargs["json"]["embeds"][0]["fields"]
        self.assertEqual([(f["name"], f["value"]) for f in fields], [("ok", "https://example.com")])
        self.messagebox.showinfo.assert_called_once()

    def test_only_empty_rows(self):
        self.fill_links(("", ""))
        self.send()
        self.messagebox.showerror.assert_called_once_with(
            "Error", "Message validation error: At least one link is required")
        self.post.assert_not_called()


if __name__ == "__main__":
    unittest.main()
