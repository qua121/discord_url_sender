"""Tests that pin down the current behavior, from the presenter to the HTTP call.

Nothing is sent to Discord: requests.post is mocked, or the request goes to a local server.
"""
import json
import os
import socket
import sys
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest.mock import Mock, patch

# The application imports its modules relative to src/ (see run.bat)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import requests

from domain.entities import DiscordMessage, Link, WebhookConfig
from domain.value_objects import YouTubeURL
from infrastructure.http.discord_client import DiscordClient
from infrastructure.repositories.discord_webhook_repository import DiscordWebhookRepository
from infrastructure.repositories.json_draft_repository import JsonDraftRepository
from presentation.presenters.message_presenter import MessagePresenter
from use_cases.last_draft import LastDraftUseCase
from use_cases.open_draft import OpenDraftUseCase
from use_cases.preview_message import PreviewMessageUseCase
from use_cases.save_draft import SaveDraftUseCase
from use_cases.send_message import SendMessageUseCase

WEBHOOK_URL = "https://discord.com/api/webhooks/1/dummy"
VIDEO_ID = "abcDEF123_-"
THUMBNAIL_URL = f"https://img.youtube.com/vi/{VIDEO_ID}/maxresdefault.jpg"

INPUT = {
    "channel_url": "https://discord.com/channels/1/2",
    "username": "公式リンク",
    "embed_title": "まとめ",
    "embed_description": "説明",
    "embed_color": 5814783,
    "links": [("サイト", "https://example.com"), ("Blog", "http://example.com/blog")],
}
PAYLOAD = {
    "content": "https://discord.com/channels/1/2",
    "username": "公式リンク",
    "allowed_mentions": {"parse": []},
    "embeds": [{
        "title": "まとめ",
        "description": "説明",
        "color": 5814783,
        "fields": [
            {"name": "サイト", "value": "https://example.com", "inline": False},
            {"name": "Blog", "value": "http://example.com/blog", "inline": False},
        ],
    }],
}


def make_message(**changes) -> DiscordMessage:
    values = {**INPUT, "links": [Link(name, url) for name, url in INPUT["links"]]}
    return DiscordMessage(**{**values, **changes})


def make_presenter(last_path_file: str = os.devnull) -> MessagePresenter:
    """Wire the layers the same way as main.py. By default, no last file is remembered."""
    repository = DiscordWebhookRepository(DiscordClient())
    drafts = JsonDraftRepository(last_path_file)
    return MessagePresenter(SendMessageUseCase(repository), PreviewMessageUseCase(),
                            SaveDraftUseCase(drafts), OpenDraftUseCase(drafts),
                            LastDraftUseCase(drafts))


class PayloadTest(unittest.TestCase):
    def test_payload(self):
        self.assertEqual(make_message().to_payload(), PAYLOAD)

    def test_empty_channel_url_becomes_null(self):
        self.assertIsNone(make_message(channel_url="").to_payload()["content"])

    def test_first_youtube_link_sets_thumbnail(self):
        links = [
            Link("Site", "https://example.com"),
            Link("Video", f"https://youtu.be/{VIDEO_ID}"),
            Link("Other", "https://youtu.be/zzzzzzzzzzz"),
        ]
        embed = make_message(links=links).to_payload()["embeds"][0]
        self.assertEqual(embed["thumbnail"], {"url": THUMBNAIL_URL})

    def test_thumbnail_can_be_disabled(self):
        message = make_message(
            links=[Link("Video", f"https://youtu.be/{VIDEO_ID}")],
            enable_youtube_thumbnails=False,
        )
        self.assertNotIn("thumbnail", message.to_payload()["embeds"][0])


class ValidationTest(unittest.TestCase):
    def test_message(self):
        cases = [
            ({}, (True, "")),
            ({"embed_color": 0}, (True, "")),
            ({"embed_color": 16777215}, (True, "")),
            ({"embed_description": ""}, (True, "")),
            ({"username": " "}, (False, "Username cannot be empty")),
            ({"embed_title": ""}, (False, "Embed title cannot be empty")),
            ({"embed_title": " "}, (False, "Embed title cannot be empty")),
            ({"embed_color": -1}, (False, "Embed color must be between 0 and 16777215")),
            ({"embed_color": 16777216}, (False, "Embed color must be between 0 and 16777215")),
            ({"links": []}, (False, "At least one link is required")),
            ({"links": [Link("a", "https://a"), Link("", "https://b")]},
             (False, "Link 2: Name cannot be empty")),
        ]
        for changes, expected in cases:
            with self.subTest(changes=changes):
                self.assertEqual(make_message(**changes).validate(), expected)

    def test_channel_url_must_be_a_url(self):
        for text in ["@everyone hi", "https://discord.com/channels/1/2 @everyone", "https://"]:
            with self.subTest(text=text):
                is_valid, error = make_message(channel_url=text).validate()
                self.assertFalse(is_valid)
                self.assertTrue(error.startswith("Channel URL "), error)
        for text in ["", " ", " https://discord.com/channels/1/2 "]:
            with self.subTest(text=text):
                self.assertEqual(make_message(channel_url=text).validate(), (True, ""))

    def test_discord_limits(self):
        """Each limit is accepted at the exact value and rejected one above it."""
        url = "https://a.example/"
        cases = [
            ("title", lambda n: {"embed_title": "t" * n}, 256,
             "Embed title must be 256 characters or fewer (now 257)"),
            ("description", lambda n: {"embed_description": "d" * n}, 4096,
             "Embed description must be 4096 characters or fewer (now 4097)"),
            ("channel url", lambda n: {"channel_url": "https://".ljust(n, "x")}, 2000,
             "Channel URL must be 2000 characters or fewer (now 2001)"),
            ("links", lambda n: {"links": [Link("a", url)] * n}, 25,
             "A message can have up to 25 links (now 26)"),
            ("total", lambda n: {"embed_title": "t", "embed_description": "",
                                 "links": [Link("n" * 176, url.ljust(1024, "x"))] * 4
                                 + [Link("n" * (n - 5801), url.ljust(1000, "x"))]}, 6000,
             "Title, description and links must be 6000 characters or fewer in total (now 6001)"),
        ]
        for name, changes, limit, error in cases:
            with self.subTest(name=name):
                self.assertEqual(make_message(**changes(limit)).validate(), (True, ""))
                self.assertEqual(make_message(**changes(limit + 1)).validate(), (False, error))

    def test_spaces_around_text_are_not_counted(self):
        """Discord removes them before it checks the limits."""
        message = make_message(
            channel_url=f" {'https://'.ljust(2000, 'c')} ",
            embed_title=f" {'t' * 256}\n",
            embed_description=f" {'d' * 4096} ",
            links=[Link(f" {'n' * 256} ", f"{'https://'.ljust(1024, 'x')} ")],
        )
        self.assertEqual(message.validate(), (True, ""))

        total = make_message(embed_title="t", embed_description=" " * 3000,
                             links=[Link("a", "https://".ljust(1000, "x"))] * 5)
        self.assertEqual(total.validate(), (True, ""))

    def test_discord_limits_of_a_link(self):
        cases = [
            (lambda n: Link("n" * n, "https://a"), 256,
             "Name must be 256 characters or fewer (now 257)"),
            (lambda n: Link("a", "https://".ljust(n, "x")), 1024,
             "URL must be 1024 characters or fewer (now 1025)"),
        ]
        for make_link, limit, error in cases:
            with self.subTest(error=error):
                self.assertEqual(make_link(limit).validate(), (True, ""))
                self.assertEqual(make_link(limit + 1).validate(), (False, error))

    def test_link(self):
        cases = [
            (Link("a", "http://a"), (True, "")),
            (Link(" ", "https://a"), (False, "Name cannot be empty")),
            (Link("a", " "), (False, "URL cannot be empty")),
            (Link("a", "HTTPS://Example.com/a?b=c#d"), (True, "")),
            (Link("a", "https://日本語.example/パス"), (True, "")),
            (Link("a", "ftp://a"), (False, "URL must start with http:// or https://")),
        ]
        for url in ["https://", "https:///path", "https://?q", "https://:80", "https://[broken"]:
            cases.append((Link("a", url), (False, "URL has no valid host name")))
        for url in ["https://exa mple.com", "https://a.example\nhttps://b.example",
                    "https://a.example/\u3000b"]:
            cases.append((Link("a", url), (False, "URL cannot contain spaces or line breaks")))
        for link, expected in cases:
            with self.subTest(link=link):
                self.assertEqual(link.validate(), expected)

    def test_webhook(self):
        cases = [
            (WEBHOOK_URL, (True, "")),
            (" ", (False, "Webhook URL cannot be empty")),
            ("https://example.com/", (False, "Invalid Discord webhook URL format")),
            (WEBHOOK_URL.replace("https:", "http:"), (False, "Invalid Discord webhook URL format")),
        ]
        for url in [
            "https://ptb.discord.com/api/webhooks/1/dummy",
            "https://canary.discord.com/api/webhooks/1/dummy",
            "https://discordapp.com/api/webhooks/1/dummy",
            "https://discord.com/api/v10/webhooks/1/dum-my_2",
            f"{WEBHOOK_URL}/",
            f"{WEBHOOK_URL}?wait=true&thread_id=2",
        ]:
            cases.append((url, (True, "")))
        for url in [
            "https://discord.com/api/webhooks/",
            "https://discord.com/api/webhooks/1",
            "https://discord.com/api/webhooks/1/",
            "https://discord.com/api/webhooks/1/?wait=true",
            "https://discord.com/api/webhooks/name/dummy",
            "https://discord.com.example.com/api/webhooks/1/dummy",
            "https://example.com/https://discord.com/api/webhooks/1/dummy",
            "https://discord.com@example.com/api/webhooks/1/dummy",
            "https://notdiscord.com/api/webhooks/1/dummy",
            "https://discordxcom/api/webhooks/1/dummy",
            f"{WEBHOOK_URL}\n{WEBHOOK_URL}",
            f"{WEBHOOK_URL}\n",
        ]:
            cases.append((url, (False, "Invalid Discord webhook URL format")))
        for url, expected in cases:
            with self.subTest(url=url):
                self.assertEqual(WebhookConfig(url).validate(), expected)


class YouTubeURLTest(unittest.TestCase):
    def test_youtube_urls(self):
        for url in [
            f"https://www.youtube.com/watch?v={VIDEO_ID}",
            f"https://youtube.com/watch?v={VIDEO_ID}&t=10s",
            f"https://www.youtube.com/live/{VIDEO_ID}",
            f"https://www.youtube.com/embed/{VIDEO_ID}",
            f"https://youtu.be/{VIDEO_ID}?t=10",
            f"https://www.youtube.com/shorts/{VIDEO_ID}?feature=share",
            f"https://www.youtube.com/watch?list=PLx&v={VIDEO_ID}",
            f"HTTPS://WWW.YouTube.com/watch?v={VIDEO_ID}",
            f"http://m.youtube.com/watch?v={VIDEO_ID}#comments",
            f"https://music.youtube.com/watch?v={VIDEO_ID}&list=x",
            f"https://gaming.youtube.com/watch?v={VIDEO_ID}",
            f"https://www.youtu.be/{VIDEO_ID}/",
            # Pasted by hand: no scheme, or a second "?" instead of "&"
            f"youtu.be/{VIDEO_ID}",
            f"www.youtube.com/watch?v={VIDEO_ID}?t=10",
        ]:
            with self.subTest(url=url):
                youtube_url = YouTubeURL(url)
                self.assertTrue(youtube_url.is_youtube_url)
                self.assertEqual(youtube_url.video_id, VIDEO_ID)
                self.assertEqual(youtube_url.thumbnail_url, THUMBNAIL_URL)

    def test_other_urls(self):
        for url in ["", "https://example.com", "https://www.youtube.com/@channel",
                    "https://youtu.be/short", "https://youtu.be", "https://www.youtube.com/watch",
                    "https://www.youtube.com/shorts/", "https://www.youtube.com/watch?v=short",
                    f"https://notyoutu.be/{VIDEO_ID}",
                    f"https://notyoutube.com/watch?v={VIDEO_ID}",
                    f"https://youtube.com.example.com/watch?v={VIDEO_ID}",
                    f"https://youtu.be@example.com/{VIDEO_ID}",
                    f"https://example.com/?url=https://youtu.be/{VIDEO_ID}",
                    f"https://[broken/{VIDEO_ID}"]:
            with self.subTest(url=url):
                youtube_url = YouTubeURL(url)
                self.assertFalse(youtube_url.is_youtube_url)
                self.assertIsNone(youtube_url.video_id)
                self.assertIsNone(youtube_url.thumbnail_url)


@patch("requests.post")
class SendTest(unittest.TestCase):
    def send(self, **changes):
        return make_presenter().send_message(**{"webhook_url": WEBHOOK_URL, **INPUT, **changes})

    def test_success(self, post):
        post.return_value = Mock(status_code=204, text="")
        self.assertEqual(self.send(), (True, "Message sent successfully!"))
        post.assert_called_once_with(WEBHOOK_URL, json=PAYLOAD, timeout=10,
                                     allow_redirects=False)

    def test_any_2xx_is_success(self, post):
        # Discord returns 200 with the created message when the URL has ?wait=true
        for status, body in [(200, '{"id":"1"}'), (201, ""), (299, "")]:
            with self.subTest(status=status):
                post.return_value = Mock(status_code=status, text=body)
                self.assertEqual(self.send(webhook_url=f"{WEBHOOK_URL}?wait=true"),
                                 (True, "Message sent successfully!"))

    def test_error_status(self, post):
        url_error = "Check that the whole webhook URL is entered"
        server_error = ("Wait a while, and check that the message is not in Discord "
                        "before sending again")
        cases = [
            (302, "body", "Error (Status 302): body"),
            (400, "body", "Bad request: body"),
            (401, "body", f"Discord did not accept the webhook. {url_error}"),
            (404, "body", f"Webhook not found (may have been deleted). {url_error}"),
            (429, '{"message": "x", "retry_after": 2.1, "global": false}',
             "Too many messages. Wait 3 seconds before sending again"),
            (429, "<html>", "Too many messages. Wait a while before sending again"),
            (429, '{"retry_after": "soon"}',
             "Too many messages. Wait a while before sending again"),
            (429, "[]", "Too many messages. Wait a while before sending again"),
            (500, "body", f"Discord server error (Status 500). {server_error}"),
            (503, "<html>" * 1000, f"Discord server error (Status 503). {server_error}"),
        ]
        for status, body, expected in cases:
            with self.subTest(status=status, body=body[:50]):
                post.return_value = Mock(status_code=status, text=body)
                self.assertEqual(self.send(), (False, expected))

    def test_long_response_is_cut(self, post):
        for status in [302, 400, 418]:
            with self.subTest(status=status):
                post.return_value = Mock(status_code=status, text="<p>\n  long  </p>\n" * 500)
                _, message = self.send()
                self.assertLess(len(message), 250)
                self.assertNotIn("\n", message)
                self.assertTrue(message.endswith("..."))

    def test_webhook_token_is_not_shown(self, post):
        token = "SecretToken_-" * 4
        url = f"https://discord.com/api/webhooks/1/{token}"
        for position in [0, 180, 195]:  # Also where the text is cut
            with self.subTest(position=position):
                post.return_value = Mock(status_code=400, text=f"{'x' * position}{url} {token}")
                _, message = self.send(webhook_url=url)
                self.assertNotIn("Secret", message)

        for error in [requests.exceptions.InvalidURL(url), requests.exceptions.SSLError(url)]:
            with self.subTest(error=type(error)):
                post.side_effect = error
                _, message = self.send(webhook_url=url)
                self.assertNotIn("Secret", message)

    def test_request_exception(self, post):
        maybe_posted = ("No answer from Discord. The message may have been posted, "
                        "so check Discord before sending again")
        not_posted = "Could not connect to Discord. Check your internet connection"
        cases = [
            (requests.exceptions.ReadTimeout(), maybe_posted),
            (requests.exceptions.ConnectTimeout(), not_posted),
            (requests.exceptions.ConnectionError(), maybe_posted),
            (requests.exceptions.ChunkedEncodingError(), maybe_posted),
            (requests.exceptions.InvalidURL("x"), "Request error (InvalidURL)"),
        ]
        for error, expected in cases:
            with self.subTest(error=error):
                post.side_effect = error
                self.assertEqual(self.send(), (False, expected))

    def test_invalid_input_is_not_sent(self, post):
        cases = [
            # The webhook is checked before the message
            ({"webhook_url": "", "username": ""},
             "Webhook configuration error: Webhook URL cannot be empty"),
            ({"username": ""}, "Message validation error: Username cannot be empty"),
        ]
        for changes, expected in cases:
            with self.subTest(changes=changes):
                self.assertEqual(self.send(**changes), (False, expected))
        post.assert_not_called()


class LocalServerTest(unittest.TestCase):
    """Real HTTP requests to a server on this computer."""

    def setUp(self):
        self.received = []
        proxies = patch.dict(os.environ, {"NO_PROXY": "127.0.0.1", "no_proxy": "127.0.0.1"})
        proxies.start()
        self.addCleanup(proxies.stop)

    def serve(self, respond) -> str:
        """Start a server that calls respond(handler) for each POST, and return its URL."""
        received = self.received

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                received.append(("POST", self.path))
                self.rfile.read(int(self.headers["Content-Length"]))
                respond(self)

            def do_GET(self):
                received.append(("GET", self.path))
                self.send_response(200)
                self.send_header("Content-Length", "0")
                self.end_headers()

            def log_message(self, *args):
                pass

        server = HTTPServer(("127.0.0.1", 0), Handler)
        self.addCleanup(server.server_close)
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.shutdown)
        return f"http://127.0.0.1:{server.server_port}/webhook"

    def test_redirect_is_an_error_and_not_followed(self):
        def redirect(handler):
            handler.send_response(302)
            handler.send_header("Location", "/elsewhere")
            handler.send_header("Content-Length", "0")
            handler.end_headers()

        config = WebhookConfig(self.serve(redirect))
        result = DiscordWebhookRepository(DiscordClient()).send_message(config, make_message())

        self.assertEqual(result, (False, "", 302))
        self.assertEqual(self.received, [("POST", "/webhook")])

    def test_no_answer_after_receiving_may_have_been_posted(self):
        cases = [
            ("late", lambda handler: time.sleep(0.6)),
            ("disconnected", lambda handler: None),
        ]
        for name, respond in cases:
            with self.subTest(name=name):
                self.received.clear()
                status, text = DiscordClient.post_webhook(self.serve(respond), {}, timeout=0.3)
                self.assertEqual(status, 0)
                self.assertIn("may have been posted", text)
                self.assertEqual(len(self.received), 1)

    def test_failure_to_connect_was_not_posted(self):
        with socket.socket() as unused:
            unused.bind(("127.0.0.1", 0))  # Not listening, so the connection is refused
            url = f"http://127.0.0.1:{unused.getsockname()[1]}/webhook"
            status, text = DiscordClient.post_webhook(url, {})
        self.assertEqual((status, text),
                         (0, "Could not connect to Discord. Check your internet connection"))


class PresenterTest(unittest.TestCase):
    def test_converts_input_to_entities(self):
        send, preview = Mock(), Mock()
        presenter = MessagePresenter(send, preview, Mock(), Mock(), Mock())

        self.assertIs(presenter.send_message(webhook_url=WEBHOOK_URL, **INPUT),
                      send.execute.return_value)
        send.execute.assert_called_once_with(WebhookConfig(WEBHOOK_URL), make_message())

        self.assertIs(presenter.preview_message(**INPUT), preview.execute.return_value)
        preview.execute.assert_called_once_with(make_message())


class PreviewTest(unittest.TestCase):
    def test_json(self):
        success, preview = make_presenter().preview_message(**INPUT)
        self.assertTrue(success)
        self.assertEqual(preview, json.dumps(PAYLOAD, indent=2, ensure_ascii=False))
        self.assertIn('\n  "username": "公式リンク"', preview)

    def test_invalid_input(self):
        self.assertEqual(make_presenter().preview_message(**{**INPUT, "links": []}),
                         (False, "Validation error: At least one link is required"))


if __name__ == "__main__":
    unittest.main()
