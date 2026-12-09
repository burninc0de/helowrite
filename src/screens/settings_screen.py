"""Settings screen for adjusting editor settings."""

import os
from typing import Any, cast

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import (
    Checkbox,
    Input,
    Static,
    TabbedContent,
    TabPane,
)


class SettingsScreen(ModalScreen):
    """Screen for adjusting editor settings - TUI native design."""

    DEFAULT_CSS = """
    SettingsScreen {
        align: center middle;
    }

    #settings-frame {
        width: 80;
        height: 85%;
        background: $surface;
        border: thick $primary;
        padding: 1 2;
    }

    #settings-title {
        text-align: center;
        text-style: bold;
        margin-bottom: 1;
    }

    .setting-row {
        height: 1;
        margin-bottom: 1;
    }

    .setting-label {
        width: 28;
        color: $text;
    }

    .setting-value {
        color: $primary;
    }

    .setting-input {
        width: 14;
        height: 1;
    }

    .setting-input-wide {
        width: 50;
        height: 1;
    }

    .smart-quote-label {
        width: 13;
        color: $text;
    }

    .smart-quote-close-label {
        margin-left: 2;
        margin-right:1;

    }

    .smart-quote-input {
        width: 7;
        height: 1;
    }

    #settings-footer {
        text-align: center;
        color: $text-muted;
        text-style: dim;
        margin-top: 1;
    }

    SettingsScreen TabbedContent {
        height: 1fr;
    }

    SettingsScreen TabbedContent ContentSwitcher {
        height: 1fr;
    }

    SettingsScreen TabPane {
        height: 1fr;
        overflow-y: auto;
    }

    SettingsScreen Input {
        border: none;
        background: $surface-darken-1;
        padding: 0 1;
        height: 1;
        color: $text;
    }

    SettingsScreen Input:focus {
        border: none;
        padding: 0 1;
        height: 1;
    }

    SettingsScreen Checkbox {
        height: 1;
        margin: 0;
        border: none;
        padding: 0;
    }

    SettingsScreen Checkbox:focus {
        border: none;
        padding: 0;
        height: 1;
    }

    SettingsScreen Checkbox:disabled {
        color: #555555;
    }

    SettingsScreen Checkbox:disabled .checkbox--label {
        color: #555555;
    }
    """

    @staticmethod
    def _labeled_input_row(
        label: str, input_id: str, suffix: str | None = None, wide: bool = False
    ) -> Horizontal:
        """Build a 'label [input] suffix' settings row."""
        children: list[Static | Input] = [
            Static(label, classes="setting-label"),
            Input(
                id=input_id,
                classes="setting-input-wide" if wide else "setting-input",
            ),
        ]
        if suffix is not None:
            children.append(Static(suffix, classes="setting-value"))
        return Horizontal(*children, classes="setting-row")

    @staticmethod
    def _checkbox_row(label: str, checkbox_id: str) -> Horizontal:
        """Build a single-checkbox settings row."""
        return Horizontal(Checkbox(label, id=checkbox_id), classes="setting-row")

    @staticmethod
    def _smart_quote_row(
        row_id: str,
        open_label: str,
        open_id: str,
        close_label: str,
        close_id: str,
    ) -> Horizontal:
        """Build a row with paired open/close smart-quote inputs."""
        return Horizontal(
            Static(open_label, classes="smart-quote-label"),
            Input(id=open_id, classes="smart-quote-input"),
            Static(
                close_label,
                classes="smart-quote-label smart-quote-close-label",
            ),
            Input(id=close_id, classes="smart-quote-input"),
            classes="setting-row",
            id=row_id,
        )

    def _checkbox(self, selector: str) -> Checkbox:
        return self.query_one(selector, Checkbox)

    def _input(self, selector: str) -> Input:
        return self.query_one(selector, Input)

    def compose(self) -> ComposeResult:
        with Vertical(id="settings-frame"):
            yield Static(" Settings ", id="settings-title")
            with TabbedContent():
                with TabPane("Editor"):
                    with Vertical():
                        yield self._labeled_input_row(
                            "Editor width:", "width-input", " %"
                        )
                        yield self._labeled_input_row(
                            "Cursor color:", "cursor-color-input"
                        )
                        yield self._checkbox_row(
                            " Show scrollbar", "show-scrollbar-checkbox"
                        )
                        yield self._labeled_input_row(
                            "Indent width:", "indent-width-input", " spaces"
                        )
                        yield self._checkbox_row(
                            "Space between paragraphs",
                            "space-between-paragraphs-checkbox",
                        )
                        yield self._checkbox_row(
                            "Typewriter Mode sounds", "typewriter-sounds-checkbox"
                        )
                with TabPane("Content"):
                    with Vertical():
                        yield self._checkbox_row(
                            " Show word count in distraction-free mode",
                            "show-word-count-checkbox",
                        )
                        yield self._checkbox_row(
                            " Enable snippet coloring", "snippet-coloring-checkbox"
                        )
                        yield self._checkbox_row(
                            " Enable markdown coloring",
                            "markdown-coloring-checkbox",
                        )
                        yield self._checkbox_row(
                            " Markdown auto-pair", "auto-pair-checkbox"
                        )
                        yield self._checkbox_row(
                            " Wrap link on paste", "paste-wrap-link-checkbox"
                        )
                        yield self._checkbox_row(
                            " Typographic quotes", "smart-quotes-checkbox"
                        )
                        yield self._smart_quote_row(
                            "smart-quote-row-single",
                            "Open single:",
                            "smart-quote-open-single-input",
                            "Close single:",
                            "smart-quote-close-single-input",
                        )
                        yield self._smart_quote_row(
                            "smart-quote-row-double",
                            "Open double:",
                            "smart-quote-open-double-input",
                            "Close double:",
                            "smart-quote-close-double-input",
                        )
                with TabPane("Behavior"):
                    with Vertical():
                        yield self._checkbox_row(
                            " Open last file on startup", "open-last-file-checkbox"
                        )
                        yield self._checkbox_row(
                            " Enable auto-save", "auto-save-checkbox"
                        )
                        yield self._checkbox_row(
                            " Enable hot reload", "hot-reload-checkbox"
                        )
                        yield self._labeled_input_row(
                            "Auto-save interval:",
                            "auto-save-interval-input",
                            " min (1, 5, 10)",
                        )
                with TabPane("Files"):
                    with Vertical():
                        yield self._labeled_input_row(
                            "Working directory:", "working-dir-input", wide=True
                        )
                        yield self._labeled_input_row(
                            "Obsidian vault:", "vault-path-input", wide=True
                        )
                        yield self._checkbox_row(
                            " Git pull vault on load", "git-pull-on-load-checkbox"
                        )
            yield Static(
                "Enter: save | Space: toggle | Tab: navigate | ESC: cancel",
                id="settings-footer",
            )

    def on_mount(self):
        """Pre-fill inputs with current settings."""
        app = cast(Any, self.app)
        config = app.config
        for selector, getter in (
            ("#open-last-file-checkbox", config.get_open_last_file),
            (
                "#show-word-count-checkbox",
                config.get_show_word_count_distraction_free,
            ),
            (
                "#snippet-coloring-checkbox",
                config.get_snippet_highlighting_enabled,
            ),
            (
                "#markdown-coloring-checkbox",
                config.get_markdown_highlighting_enabled,
            ),
            ("#auto-pair-checkbox", config.get_auto_pair_enabled),
            ("#smart-quotes-checkbox", config.get_smart_quotes),
            ("#paste-wrap-link-checkbox", config.get_paste_wrap_link_enabled),
            ("#auto-save-checkbox", config.get_auto_save_enabled),
            ("#hot-reload-checkbox", config.get_hot_reload_enabled),
            ("#show-scrollbar-checkbox", config.get_scrollbar_enabled),
            (
                "#space-between-paragraphs-checkbox",
                config.get_space_between_paragraphs,
            ),
            ("#typewriter-sounds-checkbox", config.get_typewriter_sounds),
            ("#git-pull-on-load-checkbox", config.get_obsidian_git_pull_on_load),
        ):
            self._checkbox(selector).value = getter()
        for selector, getter in (
            ("#width-input", lambda: app.editor_width),
            ("#indent-width-input", config.get_indent_width),
            ("#cursor-color-input", lambda: app.cursor_color),
            (
                "#smart-quote-open-single-input",
                config.get_smart_quote_open_single,
            ),
            (
                "#smart-quote-close-single-input",
                config.get_smart_quote_close_single,
            ),
            (
                "#smart-quote-open-double-input",
                config.get_smart_quote_open_double,
            ),
            (
                "#smart-quote-close-double-input",
                config.get_smart_quote_close_double,
            ),
            ("#auto-save-interval-input", config.get_auto_save_interval),
            ("#working-dir-input", config.get_default_working_directory),
            ("#vault-path-input", config.get_obsidian_vault_path),
        ):
            self._input(selector).value = str(getter())

        self._checkbox("#typewriter-sounds-checkbox").disabled = not app.typewriter_mode
        self._set_smart_quote_rows_visible(
            self._checkbox("#smart-quotes-checkbox").value
        )

    def on_key(self, event):
        """Handle key presses."""
        if event.key == "escape":
            self.app.pop_screen()
        elif event.key == "enter":
            self.save_settings()

    def _set_smart_quote_rows_visible(self, visible: bool) -> None:
        self.query_one("#smart-quote-row-single", Horizontal).display = visible
        self.query_one("#smart-quote-row-double", Horizontal).display = visible

    def on_checkbox_changed(self, event: Checkbox.Changed) -> None:
        if event.checkbox.id == "smart-quotes-checkbox":
            self._set_smart_quote_rows_visible(event.value)

    def save_settings(self):
        """Save settings and apply them."""
        try:
            app = cast(Any, self.app)
            open_last_file = self._checkbox("#open-last-file-checkbox").value
            show_word_count = self._checkbox("#show-word-count-checkbox").value
            snippet_highlighting = self._checkbox("#snippet-coloring-checkbox").value
            markdown_highlighting = self._checkbox("#markdown-coloring-checkbox").value
            auto_pair_enabled = self._checkbox("#auto-pair-checkbox").value
            smart_quotes_enabled = self._checkbox("#smart-quotes-checkbox").value
            paste_wrap_link_enabled = self._checkbox("#paste-wrap-link-checkbox").value
            auto_save_enabled = self._checkbox("#auto-save-checkbox").value
            hot_reload_enabled = self._checkbox("#hot-reload-checkbox").value
            width_str = self._input("#width-input").value.strip()
            indent_width_str = self._input("#indent-width-input").value.strip()
            space_between_paragraphs = self._checkbox(
                "#space-between-paragraphs-checkbox"
            ).value
            cursor_color = self._input("#cursor-color-input").value.strip()
            vault_path = self._input("#vault-path-input").value.strip()
            git_pull_on_load = self._checkbox("#git-pull-on-load-checkbox").value
            auto_save_interval_str = self._input(
                "#auto-save-interval-input"
            ).value.strip()
            scrollbar_enabled = self._checkbox("#show-scrollbar-checkbox").value
            working_dir = self._input("#working-dir-input").value.strip()
            typewriter_sounds = self._checkbox("#typewriter-sounds-checkbox").value
            smart_quote_open_single = self._input(
                "#smart-quote-open-single-input"
            ).value
            smart_quote_close_single = self._input(
                "#smart-quote-close-single-input"
            ).value
            smart_quote_open_double = self._input(
                "#smart-quote-open-double-input"
            ).value
            smart_quote_close_double = self._input(
                "#smart-quote-close-double-input"
            ).value

            # Parse values
            width = int(width_str) if width_str else app.editor_width
            indent_width = int(indent_width_str) if indent_width_str else 4
            auto_save_interval = (
                int(auto_save_interval_str) if auto_save_interval_str else 5
            )

            # Validate ranges
            if not (10 <= width <= 90):
                app.show_message("Width must be between 10-90%")
                return
            if not (1 <= indent_width <= 16):
                app.show_message("Indent width must be between 1-16")
                return
            if auto_save_interval not in [1, 5, 10]:
                app.show_message("Auto-save interval must be 1, 5, or 10 minutes")
                return

            # Validate cursor color format (hex or 'theme')
            if cursor_color.lower() != "theme" and (
                not cursor_color.startswith("#") or len(cursor_color) not in [4, 7]
            ):
                app.show_message("Cursor color must be hex like #4a9eff or 'theme'")
                return

            # Validate vault path if provided
            if vault_path and not (
                os.path.exists(vault_path) and os.path.isdir(vault_path)
            ):
                app.show_message("Vault path must be an existing directory")
                return

            # Validate working directory if provided
            if working_dir and not (
                os.path.exists(working_dir) and os.path.isdir(working_dir)
            ):
                app.show_message("Working directory must be an existing directory")
                return

            smart_quote_open_single = smart_quote_open_single.strip() or "\u2018"
            smart_quote_close_single = smart_quote_close_single.strip() or "\u2019"
            smart_quote_open_double = smart_quote_open_double.strip() or "\u201c"
            smart_quote_close_double = smart_quote_close_double.strip() or "\u201d"

            if any(
                len(value) != 1
                for value in (
                    smart_quote_open_single,
                    smart_quote_close_single,
                    smart_quote_open_double,
                    smart_quote_close_double,
                )
            ):
                app.show_message("Each smart quote replacement must be exactly 1 char")
                return

            # Save to config
            for setter, value in (
                (app.config.set_open_last_file, open_last_file),
                (app.config.set_show_word_count_distraction_free, show_word_count),
                (app.config.set_snippet_highlighting_enabled, snippet_highlighting),
                (
                    app.config.set_markdown_highlighting_enabled,
                    markdown_highlighting,
                ),
                (app.config.set_auto_pair_enabled, auto_pair_enabled),
                (app.config.set_smart_quotes, smart_quotes_enabled),
                (app.config.set_paste_wrap_link_enabled, paste_wrap_link_enabled),
                (app.config.set_auto_save_enabled, auto_save_enabled),
                (app.config.set_hot_reload_enabled, hot_reload_enabled),
                (app.config.set_editor_width, width),
                (app.config.set_indent_width, indent_width),
                (app.config.set_space_between_paragraphs, space_between_paragraphs),
                (app.config.set_cursor_color, cursor_color),
                (app.config.set_obsidian_vault_path, vault_path),
                (app.config.set_obsidian_git_pull_on_load, git_pull_on_load),
                (app.config.set_auto_save_interval, auto_save_interval),
                (app.config.set_scrollbar_enabled, scrollbar_enabled),
                (app.config.set_default_working_directory, working_dir),
                (app.config.set_typewriter_sounds, typewriter_sounds),
                (app.config.set_smart_quote_open_single, smart_quote_open_single),
                (app.config.set_smart_quote_close_single, smart_quote_close_single),
                (app.config.set_smart_quote_open_double, smart_quote_open_double),
                (app.config.set_smart_quote_close_double, smart_quote_close_double),
            ):
                setter(value)

            # Update app settings
            app.editor_width = width
            app.indent_width = indent_width
            app.space_between_paragraphs = space_between_paragraphs
            app.cursor_color = cursor_color
            for attr, value in (
                ("snippet_highlighting_enabled", snippet_highlighting),
                ("markdown_highlighting_enabled", markdown_highlighting),
                ("auto_pair_enabled", auto_pair_enabled),
                ("smart_quotes", smart_quotes_enabled),
                ("paste_wrap_link_enabled", paste_wrap_link_enabled),
                ("smart_quote_open_single", smart_quote_open_single),
                ("smart_quote_close_single", smart_quote_close_single),
                ("smart_quote_open_double", smart_quote_open_double),
                ("smart_quote_close_double", smart_quote_close_double),
            ):
                setattr(app, attr, value)

            # Apply auto-save
            app.auto_save_enabled = auto_save_enabled
            app.auto_save_interval = auto_save_interval
            if auto_save_enabled:
                app.start_auto_save()
            else:
                app.stop_auto_save()

            app.hot_reload_enabled = hot_reload_enabled
            app._update_file_watcher()

            # Update scrollbar setting
            app.scrollbar_enabled = scrollbar_enabled

            # Update typewriter sounds setting
            app.typewriter_sounds = typewriter_sounds

            # Apply settings
            app.apply_editor_settings()
            app.apply_cursor_color()

            app.show_message("Settings saved!")
            self.app.pop_screen()

        except ValueError:
            app.show_message("Please enter valid numbers")
