"""Unit tests for widget-level behavior."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from types import SimpleNamespace

import textual.message_pump as mp
from textual.app import App

from widgets import HeloWriteTextArea, StatusBar


class _SnippetApp(App):
    def __init__(self):
        super().__init__()
        self._snippets = {"eee": "Société Anonyme Belge pour le Commerce du Haut-Congo"}
        self.snippet_highlighting_enabled = True
        self.markdown_highlighting_enabled = True
        self.language = "text"

    def compose(self):
        return


@contextmanager
def _editor(
    text: str, app: _SnippetApp | None = None
) -> Iterator[tuple[HeloWriteTextArea, _SnippetApp]]:
    """Yield an unmounted editor with ``text`` loaded, under a fake app."""
    resolved_app = app or _SnippetApp()
    token = mp.active_app.set(resolved_app)
    try:
        widget = HeloWriteTextArea()
        widget.text = text
        yield widget, resolved_app
    finally:
        mp.active_app.reset(token)


def test_status_bar_updates_display_text():
    bar = StatusBar()
    bar.update_status(None, False, 50, "markdown")

    assert "untitled" in bar._last_rendered_text
    assert "Words: 50" in bar._last_rendered_text


def test_snippet_highlight_uses_utf8_byte_offsets_for_unicode() -> None:
    app = _SnippetApp()
    token = mp.active_app.set(app)
    try:
        widget = HeloWriteTextArea()
        widget.text = app._snippets["eee"]
        widget._highlights.clear()
        widget._build_snippet_highlights()

        expected_end = len(widget.text.encode("utf-8"))
        assert widget._highlights[0] == [(0, expected_end, "snippet")]
    finally:
        mp.active_app.reset(token)


def test_markdown_highlights_headings_links_images_and_blockquotes() -> None:
    app = _SnippetApp()
    app.language = "markdown"
    token = mp.active_app.set(app)
    try:
        widget = HeloWriteTextArea()
        widget.text = "# Heading\n> Quote\n[site](https://example.com) ![img](a.png)"
        widget._highlights.clear()
        widget._build_markdown_highlights()

        assert any(span[2] == "markdown_heading" for span in widget._highlights[0])
        assert any(span[2] == "markdown_blockquote" for span in widget._highlights[1])
        assert any(span[2] == "markdown_link" for span in widget._highlights[2])
        assert any(span[2] == "markdown_image" for span in widget._highlights[2])
    finally:
        mp.active_app.reset(token)


def test_markdown_highlights_list_and_task_markers() -> None:
    app = _SnippetApp()
    app.language = "markdown"
    token = mp.active_app.set(app)
    try:
        widget = HeloWriteTextArea()
        widget.text = "\n".join(
            [
                "- Unordered",
                "+ Plus",
                "* Star",
                "1. Ordered",
                "2) Ordered",
                "- [ ] Todo",
                "- [x] Done",
                "1. [X] Ordered task",
            ]
        )
        widget._highlights.clear()
        widget._build_markdown_highlights()

        assert any(span[2] == "markdown_list" for span in widget._highlights[0])
        assert any(span[2] == "markdown_list" for span in widget._highlights[1])
        assert any(span[2] == "markdown_list" for span in widget._highlights[2])
        assert any(span[2] == "markdown_list" for span in widget._highlights[3])
        assert any(span[2] == "markdown_list" for span in widget._highlights[4])
        assert any(span[2] == "markdown_list" for span in widget._highlights[5])
        assert any(span[2] == "markdown_task" for span in widget._highlights[5])
        assert any(span[2] == "markdown_task" for span in widget._highlights[6])
        assert any(span[2] == "markdown_task" for span in widget._highlights[7])
    finally:
        mp.active_app.reset(token)


def test_wrap_bold_word_at_cursor() -> None:
    with _editor("hello world") as (widget, _app):
        widget.move_cursor((0, 2))

        widget.action_wrap_bold()

        assert widget.text == "**hello** world"


def test_wrap_bold_unwraps_word_inside_bold_markers() -> None:
    with _editor("**hello** world") as (widget, _app):
        widget.move_cursor((0, 4))

        widget.action_wrap_bold()

        assert widget.text == "hello world"


def test_wrap_italic_selection() -> None:
    with _editor("hello world") as (widget, _app):
        widget.move_cursor((0, 0))
        widget.move_cursor((0, 5), select=True)

        widget.action_wrap_italic()

        assert widget.text == "*hello* world"


def test_wrap_bold_unwraps_fully_selected_wrapped_text() -> None:
    with _editor("**hello**") as (widget, _app):
        widget.move_cursor((0, 0))
        widget.move_cursor((0, 9), select=True)

        widget.action_wrap_bold()

        assert widget.text == "hello"


def test_wrap_bold_unwraps_selection_inside_bold_markers() -> None:
    with _editor("**hello**") as (widget, _app):
        widget.move_cursor((0, 2))
        widget.move_cursor((0, 7), select=True)

        widget.action_wrap_bold()

        assert widget.text == "hello"


def test_wrap_italic_does_not_unwrap_bold_selection() -> None:
    with _editor("**hello**") as (widget, _app):
        widget.move_cursor((0, 2))
        widget.move_cursor((0, 7), select=True)

        widget.action_wrap_italic()

        assert widget.text == "***hello***"


def test_wrap_code_word_at_cursor() -> None:
    with _editor("run code now") as (widget, _app):
        widget.move_cursor((0, 5))

        widget.action_wrap_code()

        assert widget.text == "run `code` now"


def test_wrap_inserts_empty_pair_when_no_word_at_cursor() -> None:
    with _editor("ab  cd") as (widget, _app):
        widget.move_cursor((0, 3))

        widget.action_wrap_bold()

        assert widget.text == "ab **** cd"
        assert widget.cursor_location == (0, 5)


def test_wrap_paste_url_around_word_at_cursor() -> None:
    with _editor("click here") as (widget, _app):
        widget.move_cursor((0, 1))

        assert widget._try_wrap_paste("https://example.com")

        assert widget.text == "[click](https://example.com) here"


def test_wrap_paste_url_around_selection() -> None:
    with _editor("click here") as (widget, _app):
        widget.move_cursor((0, 0))
        widget.move_cursor((0, 5), select=True)

        assert widget._try_wrap_paste("https://example.com")

        assert widget.text == "[click](https://example.com) here"


def test_wrap_paste_ignores_non_url_text() -> None:
    with _editor("click here") as (widget, _app):
        widget.move_cursor((0, 1))

        assert not widget._try_wrap_paste("just some text")

        assert widget.text == "click here"


def test_wrap_paste_disabled_in_settings() -> None:
    app = _SnippetApp()
    app.paste_wrap_link_enabled = False  # type: ignore[attr-defined]
    with _editor("click here", app) as (widget, _app):
        widget.move_cursor((0, 1))

        assert not widget._try_wrap_paste("https://example.com")

        assert widget.text == "click here"


def test_auto_pair_inserts_closing_bracket_at_line_start() -> None:
    with _editor("ab") as (widget, _app):
        widget.move_cursor((0, 0))
        event = SimpleNamespace(
            character="[", prevent_default=lambda: None, stop=lambda: None
        )

        assert widget._handle_auto_pair(event)

        assert widget.text == "[]ab"
        assert widget.cursor_location == (0, 1)
