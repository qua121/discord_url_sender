"""Main window for Discord URL Sender application."""
import queue
import re
import sys
import threading
import tkinter as tk
import traceback
from tkinter import ttk, scrolledtext, messagebox, filedialog, colorchooser
from typing import Optional
from domain.entities import Link, MessageDraft, WebhookConfig
from presentation.presenters.message_presenter import MessagePresenter

try:
    from __version__ import __version__
except ImportError:
    __version__ = "unknown"


class MainWindow:
    """Main application window."""

    SEND_POLL_INTERVAL_MS = 50
    WHEEL_STEP_PIXELS = 45
    LINKS_WHEEL_TAG = "LinksWheel"
    FILE_TYPES = [("Message file", "*.json"), ("All files", "*.*")]

    def __init__(self, root: tk.Tk, presenter: MessagePresenter):
        """Initialize main window.

        Args:
            root: Tkinter root window
            presenter: Message presenter
        """
        self.root = root
        self.presenter = presenter
        self.root.title(f"Discord URL Sender v{__version__}")
        self.root.geometry("800x700")

        # Link entries storage
        self.link_entries = []

        # Thread of the last send, None before the first one
        self._send_thread: Optional[threading.Thread] = None

        self._create_widgets()
        last_draft = self.presenter.open_last_draft()
        if last_draft:
            self._show_draft(last_draft)

        # Input at the start or at the last save or open, to notice changes since then
        self._saved_draft = self._read_draft()

        # Input of the last successful send, None before the first one
        self._sent_draft: Optional[MessageDraft] = None

        self.root.protocol("WM_DELETE_WINDOW", self._close)

    def _create_widgets(self):
        """Create all widgets."""
        # Main container with padding
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)

        # Each section starts at the given row and returns the next free row
        row = self._create_input_fields(main_frame, 0)
        row = self._create_separator(main_frame, row)
        row = self._create_links_section(main_frame, row)
        row = self._create_separator(main_frame, row)
        row = self._create_action_buttons(main_frame, row)
        self._create_preview_section(main_frame, row)

    def _create_input_fields(self, parent: ttk.Frame, row: int) -> int:
        """Create the webhook and message input fields."""
        def add_entry(label: str, default: str = "") -> ttk.Entry:
            nonlocal row
            ttk.Label(parent, text=label).grid(row=row, column=0, sticky=tk.W, pady=5)
            entry = ttk.Entry(parent, width=50)
            entry.insert(0, default)
            entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
            row += 1
            return entry

        self.webhook_url_entry = add_entry("Webhook URL:")
        self.channel_url_entry = add_entry("Channel URL:")
        self.username_entry = add_entry("Username:", "公式リンク")
        self.embed_title_entry = add_entry("Embed Title:", "公式リンクまとめ")
        self.embed_description_entry = add_entry("Embed Description:", "各種SNSやサービスのリンクです")
        return self._create_color_input(parent, row)

    def _create_color_input(self, parent: ttk.Frame, row: int) -> int:
        """Create the color input field, a swatch of the color and the button to pick one."""
        ttk.Label(parent, text="Embed Color:").grid(row=row, column=0, sticky=tk.W, pady=5)
        frame = ttk.Frame(parent)
        frame.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=2)
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, minsize=34)  # Keeps its place while the swatch is hidden

        self._color_text = tk.StringVar(value="5814783")
        self._color_text.trace_add("write", lambda *args: self._update_color_swatch())
        self.embed_color_entry = ttk.Entry(frame, textvariable=self._color_text)
        self.embed_color_entry.grid(row=0, column=0, sticky=(tk.W, tk.E))

        self.color_swatch = tk.Frame(frame, width=24, height=18, borderwidth=1, relief=tk.SOLID)
        self.color_swatch.grid(row=0, column=1)
        ttk.Button(frame, text="Pick...", command=self._pick_color).grid(row=0, column=2)
        self._update_color_swatch()
        return row + 1

    def _read_color_code(self) -> Optional[str]:
        """Read the current color as #RRGGBB, None if it is invalid."""
        try:
            color = self._parse_color(self.embed_color_entry.get())
        except ValueError:
            return None
        return f"#{color:06X}" if 0 <= color <= 0xFFFFFF else None

    def _update_color_swatch(self):
        """Show the current color, or no swatch if the text is not a color."""
        code = self._read_color_code()
        if code:
            self.color_swatch.config(background=code)
            self.color_swatch.grid()
        else:
            self.color_swatch.grid_remove()

    def _pick_color(self):
        """Let the user pick the color in a dialog."""
        _, code = colorchooser.askcolor(self._read_color_code(), parent=self.root, title="Embed Color")
        if code:
            self._color_text.set(code.upper())

    def _create_separator(self, parent: ttk.Frame, row: int) -> int:
        """Create a horizontal line between sections."""
        ttk.Separator(parent, orient='horizontal').grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        return row + 1

    def _create_section_title(self, parent: ttk.Frame, row: int, text: str) -> int:
        """Create a bold section title."""
        ttk.Label(parent, text=text, font=('TkDefaultFont', 10, 'bold')).grid(row=row, column=0, sticky=tk.W, pady=5)
        return row + 1

    def _create_links_section(self, parent: ttk.Frame, row: int) -> int:
        """Create the scrollable link list and the button to add links."""
        row = self._create_section_title(parent, row, "Links:")

        # Links frame with scrollbar
        links_container = ttk.Frame(parent)
        links_container.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        parent.rowconfigure(row, weight=1)
        row += 1

        # Create canvas and scrollbar for links
        canvas = self.links_canvas = tk.Canvas(links_container, height=150)
        scrollbar = ttk.Scrollbar(links_container, orient="vertical", command=canvas.yview)
        self.links_frame = ttk.Frame(canvas)
        self._bind_wheel(canvas, self.links_frame)

        self.links_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        window_id = canvas.create_window((0, 0), window=self.links_frame, anchor="nw")
        # Rows are as wide as the list, so their buttons are always visible
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(window_id, width=e.width))
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Add initial link entry
        self._add_link_entry()

        # Add link button
        ttk.Button(parent, text="Add Link", command=self._add_and_show_link).grid(row=row, column=0, columnspan=2, pady=5)
        return row + 1

    def _bind_wheel(self, *widgets):
        """Let the mouse wheel move the link list while the pointer is over the widgets."""
        events = ["<MouseWheel>"]
        if self.root.tk.call("tk", "windowingsystem") == "x11":
            events += ["<Button-4>", "<Button-5>"]
        for event in events:
            self.root.bind_class(self.LINKS_WHEEL_TAG, event, self._on_links_wheel)
        # The wheel event goes only to the widget under the pointer, not to its parents
        for widget in widgets:
            widget.bindtags(widget.bindtags() + (self.LINKS_WHEEL_TAG,))

    def _on_links_wheel(self, event):
        """Move the link list by the wheel."""
        system = self.root.tk.call("tk", "windowingsystem")
        self._scroll_links(self._wheel_pixels(event, system, tk.TkVersion))

    @classmethod
    def _wheel_pixels(cls, event, windowing_system: str, tk_version: float) -> float:
        """Convert a wheel event to a distance in pixels, positive for down.

        One step of the wheel is 120 in event.delta, except on X11 (buttons 4 and 5) and
        macOS (small numbers) before Tk 8.7.
        """
        if event.num in (4, 5):
            return cls.WHEEL_STEP_PIXELS if event.num == 5 else -cls.WHEEL_STEP_PIXELS
        if windowing_system == "aqua" and tk_version < 8.7:
            return -event.delta * 15
        return -event.delta / 120 * cls.WHEEL_STEP_PIXELS

    def _scroll_links(self, pixels: float):
        """Move the link list down (or up, if negative), unless all links are visible."""
        top, bottom = self.links_canvas.yview()
        if (top, bottom) != (0, 1):
            self.links_canvas.yview_moveto(top + pixels / self.links_frame.winfo_height())

    def _show_link(self, row_frame: ttk.Frame):
        """Move the link list just enough to show the whole row."""
        top = row_frame.winfo_rooty() - self.links_canvas.winfo_rooty()
        below = top + row_frame.winfo_height() - self.links_canvas.winfo_height()
        if top < 0:
            self._scroll_links(top)
        elif below > 0:
            self._scroll_links(below)

    def _add_and_show_link(self):
        """Add a new link entry row and move the list to it."""
        self._add_link_entry()
        self.root.update_idletasks()  # The list gets its new height here
        self.links_canvas.yview_moveto(1)

    def _create_action_buttons(self, parent: ttk.Frame, row: int) -> int:
        """Create the buttons for the message file, preview and send."""
        buttons_frame = ttk.Frame(parent)
        buttons_frame.grid(row=row, column=0, columnspan=2, pady=10)
        ttk.Button(buttons_frame, text="Open...", command=self._open_draft).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="Save...", command=self._save_draft).pack(side=tk.LEFT, padx=5)
        ttk.Label(buttons_frame, text="(without the webhook URL)").pack(side=tk.LEFT, padx=(0, 30))
        ttk.Button(buttons_frame, text="Preview", command=self._preview_message).pack(side=tk.LEFT, padx=5)
        self.send_button = ttk.Button(buttons_frame, text="Send", command=self._send_message)
        self.send_button.pack(side=tk.LEFT, padx=5)
        return row + 1

    def _create_preview_section(self, parent: ttk.Frame, row: int):
        """Create the preview text area."""
        row = self._create_section_title(parent, row, "Preview:")

        self.preview_text = scrolledtext.ScrolledText(parent, height=10, width=70)
        self.preview_text.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        parent.rowconfigure(row, weight=1)

    def _add_link_entry(self, name: str = "", url: str = ""):
        """Add a new link entry row."""
        row_frame = ttk.Frame(self.links_frame)
        row_frame.pack(fill=tk.X, pady=2)

        # Link name
        name_label = ttk.Label(row_frame, text="Name:", width=6)
        name_entry = ttk.Entry(row_frame, width=20)
        name_entry.insert(0, name)

        # Link URL
        url_label = ttk.Label(row_frame, text="URL:", width=5)
        url_entry = ttk.Entry(row_frame, width=40)
        url_entry.insert(0, url)

        # Move buttons
        up_btn = ttk.Button(row_frame, text="↑", width=2, command=lambda: self._move_link(row_frame, -1))
        down_btn = ttk.Button(row_frame, text="↓", width=2, command=lambda: self._move_link(row_frame, 1))

        # Remove button
        remove_btn = ttk.Button(
            row_frame,
            text="Remove",
            command=lambda: self._remove_link_entry(row_frame, name_entry, url_entry)
        )

        # The URL takes the space that is left, so it comes last
        for widget in (remove_btn, down_btn, up_btn):
            widget.pack(side=tk.RIGHT, padx=2)
        for widget in (name_label, name_entry, url_label):
            widget.pack(side=tk.LEFT, padx=2)
        url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)

        self._bind_wheel(row_frame, name_label, name_entry, url_label, url_entry,
                         up_btn, down_btn, remove_btn)
        for widget in (name_entry, url_entry, up_btn, down_btn, remove_btn):
            widget.bind("<FocusIn>", lambda e: self._show_link(row_frame))

        # Store reference
        self.link_entries.append((row_frame, name_entry, url_entry))

    def _move_link(self, row_frame: ttk.Frame, step: int):
        """Move a link entry row down by one (or up, if step is -1), unless it is at the end."""
        rows = [row[0] for row in self.link_entries]
        index = rows.index(row_frame)
        if not 0 <= index + step < len(rows):
            return
        self.link_entries.insert(index + step, self.link_entries.pop(index))

        # Change the place on the screen, and the stacking order, which the Tab key follows
        neighbor = rows[index + step]
        if step < 0:
            row_frame.pack_configure(before=neighbor)
            row_frame.lower(neighbor)
        else:
            row_frame.pack_configure(after=neighbor)
            row_frame.lift(neighbor)
        self.root.update_idletasks()  # The row gets its new place here
        self._show_link(row_frame)

    def _remove_link_entry(self, row_frame, name_entry, url_entry):
        """Remove a link entry row."""
        if len(self.link_entries) > 1:
            row_frame.destroy()
            self.link_entries.remove((row_frame, name_entry, url_entry))
        else:
            messagebox.showwarning("Warning", "At least one link is required")

    def _read_draft(self) -> MessageDraft:
        """Read the message input as typed, without the webhook URL."""
        return MessageDraft(
            channel_url=self.channel_url_entry.get(),
            username=self.username_entry.get(),
            embed_title=self.embed_title_entry.get(),
            embed_description=self.embed_description_entry.get(),
            embed_color=self.embed_color_entry.get(),
            links=[(name_entry.get(), url_entry.get()) for _, name_entry, url_entry in self.link_entries]
        )

    def _show_draft(self, draft: MessageDraft):
        """Replace the message input. The webhook URL stays as it is."""
        for entry, text in [
            (self.channel_url_entry, draft.channel_url),
            (self.username_entry, draft.username),
            (self.embed_title_entry, draft.embed_title),
            (self.embed_description_entry, draft.embed_description),
            (self.embed_color_entry, draft.embed_color),
        ]:
            entry.delete(0, tk.END)
            entry.insert(0, text)

        for row_frame, _, _ in self.link_entries:
            row_frame.destroy()
        self.link_entries.clear()
        for name, url in draft.links or [("", "")]:
            self._add_link_entry(name, url)
        self.links_canvas.yview_moveto(0)

        self.preview_text.delete(1.0, tk.END)  # It shows the message before

    def _save_draft(self):
        """Save the message input to a file that the user chooses."""
        path = filedialog.asksaveasfilename(
            parent=self.root, title="Save message (without the webhook URL)",
            filetypes=self.FILE_TYPES, defaultextension=".json"
        )
        if not path:
            return

        draft = self._read_draft()
        success, error = self.presenter.save_draft(path, draft)
        if not success:
            messagebox.showerror("Save Error", error)
            return
        self._saved_draft = draft
        self.presenter.remember_last_draft(path)
        messagebox.showinfo("Saved", "The message was saved. The webhook URL is secret, so it is "
                                     "not in the file. Enter it again after the next start")

    def _open_draft(self):
        """Replace the message input by a file that the user chooses."""
        path = filedialog.askopenfilename(parent=self.root, title="Open message",
                                          filetypes=self.FILE_TYPES)
        if not path:
            return

        draft, error = self.presenter.open_draft(path)
        if draft is None:
            messagebox.showerror("Open Error", error)
            return
        if self._read_draft() != self._saved_draft and not messagebox.askokcancel(
            "Open", "The current input has unsaved changes. Replace it?",
            icon="warning", default="cancel"
        ):
            return
        self._show_draft(draft)
        self._saved_draft = self._read_draft()
        self.presenter.remember_last_draft(path)

    def _get_links(self) -> list[tuple[str, str]]:
        """Get all links from entries, ignoring empty rows.

        Returns:
            list: List of (name, url) tuples

        Raises:
            ValueError: If a link is invalid. The number in the message is the row on the
                screen, which includes the empty rows
        """
        links = []
        for row, (_, name_entry, url_entry) in enumerate(self.link_entries, start=1):
            name = name_entry.get().strip()
            url = url_entry.get().strip()
            if not name and not url:
                continue
            is_valid, error = Link(name=name, url=url).validate()
            if not is_valid:
                raise ValueError(f"Link {row}: {error}")
            links.append((name, url))
        return links

    @staticmethod
    def _parse_color(text: str) -> int:
        """Read a color written as a decimal number or as #RRGGBB.

        Raises:
            ValueError: If the text is neither of them
        """
        text = text.strip()
        try:
            return int(text[1:], 16) if re.fullmatch(r"#[0-9A-Fa-f]{6}", text) else int(text)
        except ValueError:
            raise ValueError("Embed color must be a number like 5814783 or a code like #58B9FF") from None

    def _read_message_input(self) -> Optional[dict]:
        """Read the message input shared by preview and send.

        Shows an error dialog if the embed color or a link is invalid.

        Returns:
            Keyword arguments for the presenter, None if the input is invalid
        """
        try:
            embed_color = self._parse_color(self.embed_color_entry.get())
            links = self._get_links()
        except ValueError as error:
            messagebox.showerror("Error", str(error))
            return None

        return {
            "channel_url": self.channel_url_entry.get().strip(),
            "username": self.username_entry.get(),
            "embed_title": self.embed_title_entry.get(),
            "embed_description": self.embed_description_entry.get(),
            "embed_color": embed_color,
            "links": links
        }

    def _preview_message(self):
        """Preview the message."""
        message_input = self._read_message_input()
        if message_input is None:
            return

        success, preview = self.presenter.preview_message(**message_input)

        self.preview_text.delete(1.0, tk.END)
        self.preview_text.insert(1.0, preview)

        if not success:
            messagebox.showerror("Preview Error", preview)

    def _send_message(self):
        """Send the message in a background thread, so the window keeps responding."""
        message_input = self._read_message_input()
        if message_input is None:
            return

        draft = self._read_draft()
        message_input["webhook_url"] = self.webhook_url_entry.get().strip()

        results = queue.Queue()
        self._send_thread = threading.Thread(
            target=self._send_in_background,
            args=(self.presenter, message_input, results)
        )
        self._send_thread.start()

        self.send_button.config(state=tk.DISABLED, text="Sending...")
        self._wait_for_send_result(results, draft)

    @staticmethod
    def _send_in_background(presenter: MessagePresenter, message_input: dict, results: queue.Queue):
        """Send the message and put (success, message) in the queue.

        Runs outside the main thread, so it must not touch any Tkinter object.
        """
        try:
            result = presenter.send_message(**message_input)
        except Exception as error:
            hide_token = WebhookConfig(message_input["webhook_url"]).hide_token
            print(hide_token(traceback.format_exc()), file=sys.stderr)
            result = False, hide_token(f"Unexpected error: {error!r}")
        results.put(result)

    def _wait_for_send_result(self, results: queue.Queue, draft: MessageDraft):
        """Check for the result repeatedly on the main thread, then show it."""
        try:
            success, message = results.get_nowait()
        except queue.Empty:
            self.root.after(self.SEND_POLL_INTERVAL_MS, self._wait_for_send_result, results, draft)
            return

        self.send_button.config(state=tk.NORMAL, text="Send")

        if success:
            self._sent_draft = draft
            messagebox.showinfo("Success", message)
        else:
            messagebox.showerror("Error", message)

    def _close(self):
        """Close the window. Ask first if the result of a send or changed input would be lost.

        Input that was sent as it is needs no question, because the message is in Discord.
        """
        reasons = []
        if self.send_button.instate(["disabled"]):
            reasons.append("The message is still being sent. Closing does not cancel it, "
                           "and you will not see whether it worked.")
        if self._read_draft() not in (self._saved_draft, self._sent_draft):
            reasons.append("The input has unsaved changes.")

        if not reasons or messagebox.askokcancel(
            "Close", "\n\n".join(reasons + ["Close the window?"]), icon="warning", default="cancel"
        ):
            self.root.destroy()

    def run(self):
        """Run the application until the window is closed."""
        self.root.mainloop()

        # Closed while sending: let the request finish. Tkinter objects must also stay
        # alive until then, because freeing them in another thread can crash Python.
        if self._send_thread:
            self._send_thread.join()
