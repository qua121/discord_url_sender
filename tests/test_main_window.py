"""Tests for the main window, using real Tkinter widgets.

They are skipped where tkinter or a display is not available, unless the
environment variable REQUIRE_GUI_TESTS is set (CI sets it).
requests.post and the dialogs are always mocked.
"""
import contextlib
import gc
import io
import json
import os
import runpy
import tempfile
import threading
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

try:
    import tkinter as tk
    from tkinter import font as tkfont
except ImportError:
    if os.environ.get("REQUIRE_GUI_TESTS"):
        raise
    raise unittest.SkipTest("tkinter is not available")

from test_behavior import INPUT, PAYLOAD, WEBHOOK_URL, make_presenter  # also adds src/ to sys.path
from domain.entities import MessageDraft
from presentation.gui.main_window import MainWindow

MAIN_PATH = Path(__file__).resolve().parent.parent / "src" / "main.py"


def open_root():
    """Open a root window, or skip the test if there is no display.

    Call gc.collect() after the test. Otherwise the garbage collector may free the
    window in a later test's send thread, and Tcl aborts the whole process.
    """
    try:
        return tk.Tk()
    except tk.TclError as error:
        if os.environ.get("REQUIRE_GUI_TESTS"):
            raise
        raise unittest.SkipTest(f"no display: {error}")


class MainWindowTestCase(unittest.TestCase):
    def setUp(self):
        self.root = open_root()
        self.addCleanup(self.destroy_root)

        self.post = self.start_patch("requests.post")
        self.post.return_value = Mock(status_code=204, text="")
        self.messagebox = self.start_patch("presentation.gui.main_window.messagebox")

        self.filedialog = self.start_patch("presentation.gui.main_window.filedialog")
        self.colorchooser = self.start_patch("presentation.gui.main_window.colorchooser")

        # Runs before the patches stop, so a send in progress never uses the real requests.post
        self.addCleanup(self.join_threads)

        self.window = MainWindow(self.root, make_presenter())
        self.fill(self.window.webhook_url_entry, WEBHOOK_URL)
        self.fill(self.window.channel_url_entry, INPUT["channel_url"])
        self.fill_links(("Site", "https://example.com"))

    def destroy_root(self):
        with contextlib.suppress(tk.TclError):  # Already closed by the test
            self.root.destroy()
        self.root = self.window = None
        gc.collect()  # See open_root

    def join_threads(self):
        for thread in threading.enumerate():
            if thread is not threading.current_thread():
                thread.join(5)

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
        for _, name_entry, url_entry in self.window.link_entries[len(links):]:
            self.fill(name_entry, "")
            self.fill(url_entry, "")

    def button(self, text, parent=None):
        for widget in (parent or self.root).winfo_children():
            if widget.winfo_class() == "TButton" and widget.cget("text") == text:
                return widget
            found = self.button(text, widget)
            if found:
                return found
        return None

    def send(self):
        """Press Send and wait for the result."""
        button = self.button("Send")
        button.invoke()
        self.wait_until(lambda: not button.instate(["disabled"]))

    def wait_until(self, condition):
        deadline = time.monotonic() + 5
        while not condition():
            self.assertLess(time.monotonic(), deadline, "timed out")
            self.root.update()
            time.sleep(0.005)

    def preview(self):
        self.button("Preview").invoke()
        return self.window.preview_text.get("1.0", tk.END)


class InputTest(MainWindowTestCase):
    def test_each_input_goes_to_its_place(self):
        self.fill(self.window.username_entry, INPUT["username"])
        self.fill(self.window.embed_title_entry, INPUT["embed_title"])
        self.fill(self.window.embed_description_entry, INPUT["embed_description"])
        self.fill(self.window.embed_color_entry, "123")
        self.fill_links(*INPUT["links"])
        expected = {**PAYLOAD, "embeds": [{**PAYLOAD["embeds"][0], "color": 123}]}

        self.assertEqual(json.loads(self.preview()), expected)
        self.send()
        self.assertEqual(self.post.call_args.args, (WEBHOOK_URL,))
        self.assertEqual(self.post.call_args.kwargs["json"], expected)

    def test_color_accepts_hex_code(self):
        for text in ("#58B9FF", "#58b9ff", " #58B9FF "):
            with self.subTest(text=text):
                self.fill(self.window.embed_color_entry, text)
                self.window._preview_message()
                self.messagebox.showerror.assert_not_called()
                shown = json.loads(self.window.preview_text.get("1.0", tk.END))
                self.assertEqual(shown["embeds"][0]["color"], 0x58B9FF)

    def test_invalid_color_is_not_sent(self):
        for text in ["", "red", "#", "#FFF", "#58B9FG", "#58B9FF0", "#-12345", "58B9FF"]:
            with self.subTest(text=text):
                self.messagebox.reset_mock()
                self.fill(self.window.embed_color_entry, text)
                self.send()
                self.messagebox.showerror.assert_called_once_with(
                    "Error", "Embed color must be a number like 5814783 or a code like #58B9FF")
                self.post.assert_not_called()


class PickColorTest(MainWindowTestCase):
    def swatch(self):
        """The color of the swatch, None if it is hidden."""
        self.root.update()
        swatch = self.window.color_swatch
        return str(swatch.cget("background")) if swatch.winfo_ismapped() else None

    def test_swatch_follows_the_text(self):
        self.assertEqual(self.swatch(), "#58B9FF")  # The default 5814783
        width = self.window.embed_color_entry.winfo_width()
        for text, expected in [
            ("red", None), ("#ff0000", "#FF0000"), ("", None), ("0", "#000000"),
            ("-1", None), ("16777215", "#FFFFFF"), ("16777216", None), (" 255 ", "#0000FF"),
            ("#FFF", None), ("9" * 5000, None),
        ]:
            with self.subTest(text=text[:20]):
                self.fill(self.window.embed_color_entry, text)
                self.assertEqual(self.swatch(), expected)
                self.assertEqual(self.window.embed_color_entry.winfo_width(), width)
        self.messagebox.showerror.assert_not_called()

    def test_picked_color_is_entered(self):
        self.colorchooser.askcolor.return_value = ((255, 128, 0), "#ff8000")
        self.button("Pick...").invoke()
        self.assertEqual(self.colorchooser.askcolor.call_args.args, ("#58B9FF",))
        self.assertEqual(self.window.embed_color_entry.get(), "#FF8000")
        self.assertEqual(self.swatch(), "#FF8000")
        self.assertEqual(json.loads(self.preview())["embeds"][0]["color"], 0xFF8000)

    def test_cancelled_dialog_keeps_the_text(self):
        self.colorchooser.askcolor.return_value = (None, None)
        self.fill(self.window.embed_color_entry, "red")
        self.button("Pick...").invoke()
        self.assertEqual(self.colorchooser.askcolor.call_args.args, (None,))
        self.assertEqual(self.window.embed_color_entry.get(), "red")


class MessageFileTest(MainWindowTestCase):
    LINKS = [("サイト", "https://example.com"), ("name only", ""), ("", ""), ("", "typing ")]

    def setUp(self):
        super().setUp()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "links.json"
        self.filedialog.asksaveasfilename.return_value = str(self.path)
        self.filedialog.askopenfilename.return_value = str(self.path)

    def entries(self):
        window = self.window
        return [window.channel_url_entry, window.username_entry, window.embed_title_entry,
                window.embed_description_entry, window.embed_color_entry]

    def input(self):
        return ([entry.get() for entry in self.entries()],
                [(name.get(), url.get()) for _, name, url in self.window.link_entries])

    def fill_all(self):
        for number, entry in enumerate(self.entries()):
            self.fill(entry, f" text {number}")
        self.fill_links(*self.LINKS)
        return self.input()

    def change_all(self):
        for entry in self.entries():
            self.fill(entry, "other")
        self.fill_links(*[("other", "other")] * 6)

    def save(self):
        self.button("Save...").invoke()

    def open(self):
        self.button("Open...").invoke()

    def test_opened_input_is_as_typed(self):
        saved = self.fill_all()
        self.save()
        self.messagebox.showinfo.assert_called_once()
        self.change_all()
        self.preview()
        self.fill(self.window.webhook_url_entry, "typed")
        self.open()

        self.messagebox.showerror.assert_called_once()  # By the preview
        self.assertEqual(self.input(), saved)
        self.assertEqual(len(self.window.links_frame.winfo_children()), len(self.LINKS))
        self.assertEqual(self.window.webhook_url_entry.get(), "typed")
        # The preview of the old message would be misleading
        self.assertEqual(self.window.preview_text.get("1.0", tk.END).strip(), "")

    def test_webhook_url_is_not_saved(self):
        self.save()
        content = self.path.read_text(encoding="utf-8")
        self.assertNotIn("webhook", content)
        self.assertNotIn("dummy", content)
        self.assertIn("webhook URL", self.messagebox.showinfo.call_args.args[1])

    def test_no_links_leaves_an_empty_row(self):
        self.save()
        data = json.loads(self.path.read_text(encoding="utf-8"))
        self.path.write_text(json.dumps({**data, "links": []}), encoding="utf-8")
        self.open()
        self.assertEqual(self.input()[1], [("", "")])

    def test_failed_open_changes_nothing(self):
        self.path.write_text("{", encoding="utf-8")
        before = self.fill_all()
        self.open()
        self.messagebox.showerror.assert_called_once()
        self.messagebox.askokcancel.assert_not_called()
        self.assertEqual(self.input(), before)

    def test_failed_save_is_shown_and_not_taken_as_saved(self):
        self.save()
        self.fill(self.window.channel_url_entry, WEBHOOK_URL)
        self.messagebox.reset_mock()
        self.save()
        self.messagebox.showerror.assert_called_once()
        self.messagebox.showinfo.assert_not_called()
        self.open()
        self.messagebox.askokcancel.assert_called_once()

    def test_cancelled_dialogs_do_nothing(self):
        before = self.fill_all()
        for cancelled in ["", ()]:  # Tk returns either of them
            self.filedialog.asksaveasfilename.return_value = cancelled
            self.filedialog.askopenfilename.return_value = cancelled
            self.save()
            self.open()
        self.assertEqual(self.messagebox.mock_calls, [])
        self.assertEqual(self.input(), before)
        self.assertFalse(self.path.exists())

    def test_asks_before_replacing_changed_input(self):
        self.save()
        saved = self.input()
        self.open()
        self.messagebox.askokcancel.assert_not_called()  # Saved

        for change in [lambda: self.fill(self.window.embed_title_entry, "changed"),
                       lambda: self.fill_links(("changed", "https://example.com"))]:
            change()
            changed = self.input()
            self.messagebox.askokcancel.return_value = False
            self.open()
            self.assertEqual(self.input(), changed)
            self.messagebox.askokcancel.return_value = True
            self.open()
            self.assertEqual(self.input(), saved)

        self.messagebox.reset_mock()
        self.open()
        self.messagebox.askokcancel.assert_not_called()  # Just opened

    def test_does_not_ask_right_after_start(self):
        self.save()
        for child in self.root.winfo_children():
            child.destroy()
        self.window = MainWindow(self.root, make_presenter())
        self.fill(self.window.webhook_url_entry, WEBHOOK_URL)  # Open does not replace it
        self.open()
        self.messagebox.askokcancel.assert_not_called()
        self.assertEqual(self.input()[1], [("Site", "https://example.com")])


class ReopenLastTest(MainWindowTestCase):
    def setUp(self):
        super().setUp()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.restart()
        for dialog in [self.filedialog.asksaveasfilename, self.filedialog.askopenfilename]:
            dialog.return_value = str(self.folder / "a.json")
        self.fill_links(("a", "https://a.example"), ("", "typing"))
        self.button("Save...").invoke()

    def restart(self):
        for child in self.root.winfo_children():
            child.destroy()
        self.messagebox.reset_mock()
        self.window = MainWindow(self.root, make_presenter(str(self.folder / "last_file.txt")))

    def names(self):
        return [name_entry.get() for _, name_entry, _ in self.window.link_entries]

    def test_last_saved_file_is_shown_after_restart(self):
        self.restart()
        self.assertEqual(self.names(), ["a", ""])
        self.assertEqual(self.window.webhook_url_entry.get(), "")
        self.button("Open...").invoke()
        self.messagebox.askokcancel.assert_not_called()  # Nothing has changed since the start

    def test_last_opened_file_is_shown_after_restart(self):
        self.filedialog.asksaveasfilename.return_value = str(self.folder / "b.json")
        self.fill_links(("b", "https://b.example"))
        self.button("Save...").invoke()
        self.button("Open...").invoke()
        self.restart()
        self.assertEqual(self.names(), ["a", ""])

    def test_declined_or_failed_file_is_not_remembered(self):
        other = self.folder / "b.json"
        other.write_bytes((self.folder / "a.json").read_bytes().replace(b'"a"', b'"b"'))
        self.filedialog.askopenfilename.return_value = str(other)
        self.fill_links(("changed", ""))
        self.messagebox.askokcancel.return_value = False
        self.button("Open...").invoke()
        self.messagebox.askokcancel.assert_called_once()
        other.write_text("{", encoding="utf-8")
        self.button("Open...").invoke()
        self.messagebox.showerror.assert_called_once()
        self.restart()
        self.assertEqual(self.names(), ["a", ""])

    def test_starts_as_usual_when_the_file_is_gone(self):
        (self.folder / "a.json").unlink()
        self.restart()
        self.assertEqual(self.names(), [""])
        self.assertEqual(self.window.embed_color_entry.get(), "5814783")
        self.assertEqual(self.messagebox.mock_calls, [])


class CloseTest(MainWindowTestCase):
    UNSAVED = "The input has unsaved changes."

    def setUp(self):
        super().setUp()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.filedialog.asksaveasfilename.return_value = str(Path(folder.name) / "links.json")

    def close(self, answer):
        """Close the window as the user does, and say whether it closed."""
        self.messagebox.askokcancel.reset_mock()
        self.messagebox.askokcancel.return_value = answer
        self.root.tk.eval(self.root.protocol("WM_DELETE_WINDOW") or "destroy .")
        try:
            return not self.root.winfo_exists()
        except tk.TclError:  # The whole application is gone
            return True

    def question(self):
        self.messagebox.askokcancel.assert_called_once()
        return self.messagebox.askokcancel.call_args.args[1]

    def assert_closes_without_question(self):
        self.assertTrue(self.close(False))
        self.messagebox.askokcancel.assert_not_called()

    def test_asks_when_input_was_changed(self):
        self.assertFalse(self.close(False))
        self.assertIn(self.UNSAVED, self.question())
        self.assertEqual(self.window.link_entries[0][1].get(), "Site")
        self.assertTrue(self.close(True))

    def test_does_not_ask_when_nothing_was_changed(self):
        self.fill(self.window.channel_url_entry, "")
        self.fill_links(("", ""))
        self.assertNotEqual(self.window.webhook_url_entry.get(), "")  # It cannot be saved
        self.assert_closes_without_question()

    def test_does_not_ask_after_save(self):
        self.button("Save...").invoke()
        self.assert_closes_without_question()

    def test_does_not_ask_after_successful_send(self):
        self.send()
        self.assert_closes_without_question()

    def test_asks_when_input_was_changed_after_send(self):
        self.send()
        self.fill(self.window.username_entry, "changed")
        self.assertFalse(self.close(False))
        self.assertIn(self.UNSAVED, self.question())

    def test_asks_after_failed_send(self):
        self.post.return_value = Mock(status_code=404, text="")
        self.send()
        self.assertFalse(self.close(False))
        self.assertIn(self.UNSAVED, self.question())

    def test_input_changed_while_sending_is_not_taken_as_sent(self):
        respond = threading.Event()
        self.addCleanup(respond.set)
        self.post.side_effect = lambda *args, **kwargs: (
            respond.wait(5), Mock(status_code=204, text=""))[1]
        self.button("Send").invoke()
        self.fill(self.window.username_entry, "changed")
        respond.set()
        self.wait_until(lambda: self.messagebox.showinfo.called)
        self.assertFalse(self.close(False))
        self.assertIn(self.UNSAVED, self.question())

    def test_asks_while_sending(self):
        respond = threading.Event()
        self.addCleanup(respond.set)
        self.post.side_effect = lambda *args, **kwargs: (
            respond.wait(5), Mock(status_code=204, text=""))[1]
        self.button("Save...").invoke()
        self.button("Send").invoke()

        self.assertFalse(self.close(False))
        self.assertIn("still being sent", self.question())
        self.assertNotIn(self.UNSAVED, self.question())

        self.fill(self.window.username_entry, "changed")
        self.assertFalse(self.close(False))
        self.assertIn("still being sent", self.question())
        self.assertIn(self.UNSAVED, self.question())

        respond.set()  # Leave no timer for the next test
        self.wait_until(lambda: not self.window.send_button.instate(["disabled"]))


class RemoveLinkTest(MainWindowTestCase):
    def test_removed_link_is_not_sent(self):
        self.fill_links(("a", "https://a.example"), ("b", "https://b.example"),
                        ("c", "https://c.example"))
        row_frame = self.window.link_entries[1][0]
        self.button("Remove", row_frame).invoke()

        self.assertFalse(row_frame.winfo_exists())
        self.send()
        fields = self.post.call_args.kwargs["json"]["embeds"][0]["fields"]
        self.assertEqual([field["name"] for field in fields], ["a", "c"])

    def test_last_link_cannot_be_removed(self):
        self.button("Remove").invoke()
        self.messagebox.showwarning.assert_called_once_with(
            "Warning", "At least one link is required")
        self.assertEqual(len(self.window.link_entries), 1)
        self.assertTrue(self.window.link_entries[0][0].winfo_exists())


class MoveLinkTest(MainWindowTestCase):
    def setUp(self):
        super().setUp()
        self.fill_links(("a", "https://a.example"), ("b", "https://b.example"),
                        ("c", "https://c.example"))

    def move(self, name, arrow):
        row_frame = next(row for row, entry, _ in self.window.link_entries if entry.get() == name)
        self.button(arrow, row_frame).invoke()
        self.root.update()

    def assert_order(self, expected):
        rows = self.window.link_entries
        self.assertEqual("".join(name.get() for _, name, _ in rows), expected)
        self.assertEqual(sorted(rows, key=lambda row: row[0].winfo_rooty()), rows)  # On the screen
        # The Tab key follows this order
        self.assertEqual(self.window.links_frame.winfo_children(), [row[0] for row in rows])

    def test_moves_one_step(self):
        for name, arrow, expected in [
            ("c", "↑", "acb"), ("c", "↑", "cab"), ("c", "↑", "cab"),
            ("c", "↓", "acb"), ("c", "↓", "abc"), ("c", "↓", "abc"), ("a", "↓", "bac"),
        ]:
            with self.subTest(name=name, arrow=arrow, expected=expected):
                self.move(name, arrow)
                self.assert_order(expected)

        self.send()
        fields = self.post.call_args.kwargs["json"]["embeds"][0]["fields"]
        self.assertEqual([(f["name"], f["value"]) for f in fields],
                         [(name, f"https://{name}.example") for name in "bac"])

    def test_moved_link_can_be_removed_and_others_added(self):
        self.move("c", "↑")
        self.button("Remove", self.window.link_entries[1][0]).invoke()
        self.button("Add Link").invoke()
        self.fill(self.window.link_entries[-1][1], "d")
        self.root.update()
        self.assert_order("abd")

    def test_moved_link_stays_visible(self):
        for _ in range(12):
            self.button("Add Link").invoke()
        self.window.links_canvas.yview_moveto(0)
        canvas = self.window.links_canvas
        for _ in range(12):
            self.move("a", "↓")
            row_frame = next(row for row, entry, _ in self.window.link_entries if entry.get() == "a")
            top = row_frame.winfo_rooty() - canvas.winfo_rooty()
            self.assertGreaterEqual(top, -1)
            self.assertLessEqual(top + row_frame.winfo_height(), canvas.winfo_height() + 1)

    def test_buttons_are_visible_with_any_font_size(self):
        canvas = self.window.links_canvas
        for name in ["TkDefaultFont", "TkTextFont"]:
            tkfont.nametofont(name, root=self.root).configure(size=14)
        for width in [800, 1200]:
            with self.subTest(width=width):
                self.root.geometry(f"{width}x700")
                self.root.update()
                row_frame, _, url_entry = self.window.link_entries[0]
                remove = self.button("Remove", row_frame)
                right = remove.winfo_rootx() + remove.winfo_width()
                self.assertLessEqual(right, canvas.winfo_rootx() + canvas.winfo_width())
                self.assertGreaterEqual(right, canvas.winfo_rootx() + canvas.winfo_width() - 10)
                self.assertEqual(remove.winfo_width(), remove.winfo_reqwidth())
                self.assertGreater(url_entry.winfo_width(), 100)


class ScrollLinksTest(MainWindowTestCase):
    def setUp(self):
        super().setUp()
        self.canvas = self.window.links_canvas
        self.root.update()

    def add_links(self, count):
        for _ in range(count):
            self.button("Add Link").invoke()
        self.root.update()

    def is_visible(self, widget):
        top = widget.winfo_rooty() - self.canvas.winfo_rooty()
        bottom = top + widget.winfo_height()
        return -1 <= top and bottom <= self.canvas.winfo_height() + 1  # 1 pixel for rounding

    def wheel(self, widget, direction):
        """Turn the wheel over a widget: 1 is down, -1 is up."""
        if self.root.tk.call("tk", "windowingsystem") == "x11" and tk.TkVersion < 8.7:
            widget.event_generate("<Button-5>" if direction > 0 else "<Button-4>")
        else:
            widget.event_generate("<MouseWheel>", delta=-120 * direction)
        self.root.update()

    def test_added_link_is_shown(self):
        for _ in range(12):
            self.add_links(1)
            self.assertEqual(self.canvas.yview()[1], 1.0)
            self.assertTrue(self.is_visible(self.window.link_entries[-1][1]))

    def test_wheel_moves_the_list(self):
        self.add_links(15)
        row_frame, name_entry, _ = self.window.link_entries[0]
        for widget in [self.canvas, self.window.links_frame, row_frame, name_entry,
                       self.button("Remove", row_frame)]:
            with self.subTest(widget=widget.winfo_class()):
                self.canvas.yview_moveto(0)
                self.wheel(widget, 1)
                moved = self.canvas.yview()[0]
                self.assertGreater(moved, 0)
                self.assertLess(moved, 0.5)
                self.wheel(widget, -1)
                self.assertEqual(self.canvas.yview()[0], 0)

    def test_wheel_does_nothing_when_all_links_are_visible(self):
        top = self.window.links_frame.winfo_rooty()
        for direction in [1, -1]:
            self.wheel(self.canvas, direction)
            self.assertEqual(self.window.links_frame.winfo_rooty(), top)

    def test_focused_link_is_shown(self):
        self.add_links(15)
        for index in [0, 15, 7]:
            with self.subTest(index=index):
                name_entry = self.window.link_entries[index][1]
                # Generated instead of focus_force(), which needs a window manager
                name_entry.event_generate("<FocusIn>")
                self.root.update()
                self.assertTrue(self.is_visible(name_entry))

    def test_wheel_distance_on_each_system(self):
        def event(num="??", delta=0):
            return SimpleNamespace(num=num, delta=delta)

        cases = [
            ("win32", 8.6, event(delta=-120), 45),
            ("win32", 8.6, event(delta=240), -90),
            ("win32", 8.6, event(delta=-40), 15),  # Precise touchpad
            ("x11", 8.6, event(num=4), -45),
            ("x11", 8.6, event(num=5), 45),
            ("x11", 9.0, event(delta=-120), 45),
            ("aqua", 8.6, event(delta=-1), 15),
            ("aqua", 8.6, event(delta=3), -45),
            ("aqua", 9.0, event(delta=-120), 45),
        ]
        for system, version, wheel, expected in cases:
            with self.subTest(system=system, version=version, wheel=wheel):
                self.assertEqual(MainWindow._wheel_pixels(wheel, system, version), expected)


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


class LinkErrorTest(MainWindowTestCase):
    CASES = [
        # Rows are counted as shown on the screen, including empty ones
        ([("ok", "https://example.com"), ("", ""), ("nameonly", " ")],
         "Link 3: URL cannot be empty"),
        ([("ok", "https://example.com"), (" ", "https://example.org")],
         "Link 2: Name cannot be empty"),
        ([("nameonly", "")], "Link 1: URL cannot be empty"),
        ([("ok", "https://example.com"), ("", ""), ("broken", "https://"),
          ("ok", "https://example.org")],
         "Link 3: URL has no valid host name"),
        ([("", ""), ("n" * 257, "https://example.com")],
         "Link 2: Name must be 256 characters or fewer (now 257)"),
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


class SendInBackgroundTest(MainWindowTestCase):
    def setUp(self):
        super().setUp()
        self.post_started = threading.Event()
        self.respond = threading.Event()
        self.addCleanup(self.respond.set)
        self.post_threads = []
        self.post.side_effect = self.slow_post

    def slow_post(self, *args, **kwargs):
        self.post_threads.append(threading.current_thread())
        self.post_started.set()
        self.respond.wait(1)
        return Mock(status_code=204, text="")

    def test_window_keeps_working_while_sending(self):
        ticks = []

        def tick():
            ticks.append(self.respond.is_set())
            self.root.after(10, tick)

        self.root.after(10, tick)
        button = self.button("Send")
        button.invoke()
        self.wait_until(lambda: self.post_started.is_set() and len(ticks) >= 3)

        self.messagebox.showinfo.assert_not_called()
        self.assertTrue(button.instate(["disabled"]))
        button.invoke()
        self.assertIn("https://example.com", self.preview())

        dialog_threads = []
        self.messagebox.showinfo.side_effect = (
            lambda *args: dialog_threads.append(threading.current_thread()))
        self.respond.set()
        self.wait_until(lambda: dialog_threads)

        self.messagebox.showinfo.assert_called_once_with("Success", "Message sent successfully!")
        self.assertFalse(button.instate(["disabled"]))
        self.assertEqual(button.cget("text"), "Send")
        self.post.assert_called_once()
        self.assertEqual(dialog_threads, [threading.main_thread()])
        self.assertNotIn(threading.main_thread(), self.post_threads)

    def test_can_send_again(self):
        self.respond.set()
        self.send()
        self.send()
        self.assertEqual(self.post.call_count, 2)
        self.assertEqual(self.messagebox.showinfo.call_count, 2)

    def test_unexpected_exception_is_shown(self):
        self.post.side_effect = RuntimeError("boom")
        with contextlib.redirect_stderr(io.StringIO()) as stderr:
            self.send()
        self.messagebox.showerror.assert_called_once_with(
            "Error", "Unexpected error: RuntimeError('boom')")
        self.assertIn("Traceback", stderr.getvalue())
        self.assertFalse(self.button("Send").instate(["disabled"]))

    def test_unexpected_exception_does_not_show_the_token(self):
        self.fill(self.window.webhook_url_entry, f"{WEBHOOK_URL}SecretToken")
        self.post.side_effect = RuntimeError(f"{WEBHOOK_URL}SecretToken")
        with contextlib.redirect_stderr(io.StringIO()) as stderr:
            self.send()
        self.assertNotIn("SecretToken", self.messagebox.showerror.call_args.args[1])
        self.assertIn("Traceback", stderr.getvalue())
        self.assertNotIn("SecretToken", stderr.getvalue())

    def test_closing_the_window_while_sending(self):
        closed = []
        deadline = time.monotonic() + 5

        def close():
            # Close the window even if nothing is sent, or run() never returns
            if not self.post_started.is_set() and time.monotonic() < deadline:
                self.root.after(10, close)
                return
            closed.append(self.respond.is_set())
            self.root.tk.eval(self.root.protocol("WM_DELETE_WINDOW") or "destroy .")
            threading.Timer(0.1, self.respond.set).start()

        self.root.after(0, self.button("Send").invoke)
        self.root.after(10, close)
        with contextlib.redirect_stderr(io.StringIO()) as stderr:
            self.window.run()

        # The next test's window would run timers left in this one, because they share a thread
        for timer in self.root.tk.splitlist(self.root.tk.call("after", "info")):
            self.root.tk.call("after", "cancel", timer)

        self.assertTrue(self.post_started.is_set(), "nothing was sent")
        # The window closed at once, and run() returned after the request finished
        self.assertEqual(closed, [False])
        self.assertTrue(self.respond.is_set())
        self.assertFalse(self.post_threads[0].is_alive())
        self.assertEqual(stderr.getvalue(), "")
        self.messagebox.showinfo.assert_not_called()
        self.messagebox.showerror.assert_not_called()


class MainScriptTest(unittest.TestCase):
    def test_starts_and_closes(self):
        self.addCleanup(gc.collect)  # See open_root
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        profile = Path(folder.name) / "profile"
        draft_path = Path(folder.name) / "links.json"
        presenter = make_presenter(str(profile / "discord_url_sender" / "last_file.txt"))
        presenter.save_draft(str(draft_path), MessageDraft("", "", "", "", "", [("Last", "")]))
        presenter.remember_last_draft(str(draft_path))

        root = open_root()
        titles = []
        texts = []

        def read_texts(widget):
            for child in widget.winfo_children():
                if child.winfo_class() == "TEntry":
                    texts.append(child.get())
                read_texts(child)

        def close():
            titles.append(root.title())
            read_texts(root)
            root.destroy()

        root.after(100, close)
        profile_variables = {"APPDATA": str(profile), "XDG_CONFIG_HOME": str(profile)}
        with patch("tkinter.Tk", return_value=root), patch.dict(os.environ, profile_variables):
            runpy.run_path(str(MAIN_PATH), run_name="__main__")

        self.assertEqual(len(titles), 1)
        self.assertRegex(titles[0], r"^Discord URL Sender v\d")
        self.assertIn("Last", texts)


if __name__ == "__main__":
    unittest.main()
