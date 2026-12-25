"""Main window for Discord URL Sender application."""
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from typing import Optional
from presentation.presenters.message_presenter import MessagePresenter

try:
    from __version__ import __version__
except ImportError:
    __version__ = "unknown"


class MainWindow:
    """Main application window."""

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

        self._create_widgets()

    def _create_widgets(self):
        """Create all widgets."""
        # Main container with padding
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)

        row = 0

        # Webhook URL
        ttk.Label(main_frame, text="Webhook URL:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.webhook_url_entry = ttk.Entry(main_frame, width=50)
        self.webhook_url_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        row += 1

        # Channel URL
        ttk.Label(main_frame, text="Channel URL:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.channel_url_entry = ttk.Entry(main_frame, width=50)
        self.channel_url_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        row += 1

        # Username
        ttk.Label(main_frame, text="Username:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.username_entry = ttk.Entry(main_frame, width=50)
        self.username_entry.insert(0, "公式リンク")
        self.username_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        row += 1

        # Embed title
        ttk.Label(main_frame, text="Embed Title:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.embed_title_entry = ttk.Entry(main_frame, width=50)
        self.embed_title_entry.insert(0, "公式リンクまとめ")
        self.embed_title_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        row += 1

        # Embed description
        ttk.Label(main_frame, text="Embed Description:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.embed_description_entry = ttk.Entry(main_frame, width=50)
        self.embed_description_entry.insert(0, "各種SNSやサービスのリンクです")
        self.embed_description_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        row += 1

        # Embed color
        ttk.Label(main_frame, text="Embed Color (Decimal):").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.embed_color_entry = ttk.Entry(main_frame, width=50)
        self.embed_color_entry.insert(0, "5814783")
        self.embed_color_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        row += 1

        # Separator
        ttk.Separator(main_frame, orient='horizontal').grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        row += 1

        # Links section
        ttk.Label(main_frame, text="Links:", font=('TkDefaultFont', 10, 'bold')).grid(row=row, column=0, sticky=tk.W, pady=5)
        row += 1

        # Links frame with scrollbar
        links_container = ttk.Frame(main_frame)
        links_container.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        main_frame.rowconfigure(row, weight=1)

        # Create canvas and scrollbar for links
        canvas = tk.Canvas(links_container, height=150)
        scrollbar = ttk.Scrollbar(links_container, orient="vertical", command=canvas.yview)
        self.links_frame = ttk.Frame(canvas)

        self.links_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.links_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Add initial link entry
        self._add_link_entry()

        row += 1

        # Add link button
        ttk.Button(main_frame, text="Add Link", command=self._add_link_entry).grid(row=row, column=0, columnspan=2, pady=5)
        row += 1

        # Separator
        ttk.Separator(main_frame, orient='horizontal').grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        row += 1

        # Buttons frame
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.grid(row=row, column=0, columnspan=2, pady=10)
        ttk.Button(buttons_frame, text="Preview", command=self._preview_message).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="Send", command=self._send_message).pack(side=tk.LEFT, padx=5)
        row += 1

        # Preview section
        ttk.Label(main_frame, text="Preview:", font=('TkDefaultFont', 10, 'bold')).grid(row=row, column=0, sticky=tk.W, pady=5)
        row += 1

        self.preview_text = scrolledtext.ScrolledText(main_frame, height=10, width=70)
        self.preview_text.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        main_frame.rowconfigure(row, weight=1)

    def _add_link_entry(self):
        """Add a new link entry row."""
        row_frame = ttk.Frame(self.links_frame)
        row_frame.pack(fill=tk.X, pady=2)

        # Link name
        ttk.Label(row_frame, text="Name:", width=10).pack(side=tk.LEFT, padx=2)
        name_entry = ttk.Entry(row_frame, width=20)
        name_entry.pack(side=tk.LEFT, padx=2)

        # Link URL
        ttk.Label(row_frame, text="URL:", width=5).pack(side=tk.LEFT, padx=2)
        url_entry = ttk.Entry(row_frame, width=40)
        url_entry.pack(side=tk.LEFT, padx=2)

        # Remove button
        remove_btn = ttk.Button(
            row_frame,
            text="Remove",
            command=lambda: self._remove_link_entry(row_frame, name_entry, url_entry)
        )
        remove_btn.pack(side=tk.LEFT, padx=2)

        # Store reference
        self.link_entries.append((row_frame, name_entry, url_entry))

    def _remove_link_entry(self, row_frame, name_entry, url_entry):
        """Remove a link entry row."""
        if len(self.link_entries) > 1:
            row_frame.destroy()
            self.link_entries.remove((row_frame, name_entry, url_entry))
        else:
            messagebox.showwarning("Warning", "At least one link is required")

    def _get_links(self) -> list[tuple[str, str]]:
        """Get all links from entries.

        Returns:
            list: List of (name, url) tuples
        """
        links = []
        for _, name_entry, url_entry in self.link_entries:
            name = name_entry.get().strip()
            url = url_entry.get().strip()
            if name and url:
                links.append((name, url))
        return links

    def _read_message_input(self) -> Optional[dict]:
        """Read the message input shared by preview and send.

        Shows an error dialog if the embed color is not a number.

        Returns:
            Keyword arguments for the presenter, None if the input is invalid
        """
        try:
            embed_color = int(self.embed_color_entry.get())
        except ValueError:
            messagebox.showerror("Error", "Embed color must be a valid number")
            return None

        return {
            "channel_url": self.channel_url_entry.get(),
            "username": self.username_entry.get(),
            "embed_title": self.embed_title_entry.get(),
            "embed_description": self.embed_description_entry.get(),
            "embed_color": embed_color,
            "links": self._get_links()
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
        """Send the message."""
        message_input = self._read_message_input()
        if message_input is None:
            return

        success, message = self.presenter.send_message(
            webhook_url=self.webhook_url_entry.get(),
            **message_input
        )

        if success:
            messagebox.showinfo("Success", message)
        else:
            messagebox.showerror("Error", message)

    def run(self):
        """Run the application."""
        self.root.mainloop()
