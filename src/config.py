"""Configuration management for HeloWrite."""

import os
from pathlib import Path
from typing import Optional, Union

from utils import read_text_with_fallback


class Config:
    """Configuration management for HeloWrite.

    The config directory defaults to ``~/.config/helowrite`` but can be
    overridden via the ``HELOWRITE_CONFIG_DIR`` environment variable or by
    passing a custom path. This makes the class simpler to test.
    """

    def __init__(self, config_dir: Optional[Union[Path, str]] = None):
        custom_dir = config_dir or os.environ.get("HELOWRITE_CONFIG_DIR")
        if custom_dir:
            self.config_dir = Path(custom_dir)
        else:
            self.config_dir = Path.home() / ".config" / "helowrite"
        self.config_file = self.config_dir / "config.conf"
        self.keybindings_file = self.config_dir / "keybindings.conf"
        self.snippets_file = self.config_dir / "snippets.conf"
        self.config_dir.mkdir(parents=True, exist_ok=True)

    # -- Typed accessors shared by the public getters/setters below. --

    def _get_str(self, key: str, default: str) -> str:
        return self._load_config().get(key, default)

    def _set_str(self, key: str, value: str) -> None:
        config = self._load_config()
        config[key] = value
        self._save_config(config)

    def _get_bool(self, key: str, default: bool) -> bool:
        return self._load_config().get(key, "1" if default else "0") == "1"

    def _set_bool(self, key: str, enabled: bool) -> None:
        self._set_str(key, "1" if enabled else "0")

    def _get_int(self, key: str, default: int) -> int:
        return int(self._load_config().get(key, default))

    def _set_int(self, key: str, value: int) -> None:
        self._set_str(key, str(value))

    def _set_existing_directory(self, key: str, path: str, error_message: str) -> None:
        """Persist a directory path, rejecting non-empty paths that don't exist."""
        if path and not (os.path.exists(path) and os.path.isdir(path)):
            raise ValueError(error_message)
        self._set_str(key, path)

    def get_theme(self) -> str:
        """Get the saved theme, defaulting to 'helowrite-dark'."""
        return self._get_str("theme", "helowrite-dark")

    def has_theme_preference(self) -> bool:
        """Return whether a theme has been explicitly saved."""
        return "theme" in self._load_config()

    def set_theme(self, theme: str) -> None:
        """Save the theme to config file."""
        self._set_str("theme", theme)

    def get_editor_width(self) -> int:
        """Get editor width percentage, defaulting to 70."""
        return self._get_int("editor_width", 70)

    def set_editor_width(self, width: int) -> None:
        """Save editor width."""
        self._set_int("editor_width", width)

    def get_indent_width(self) -> int:
        """Get indent width in spaces, defaulting to 4."""
        return self._get_int("indent_width", 4)

    def set_indent_width(self, width: int) -> None:
        """Save indent width."""
        self._set_int("indent_width", width)

    def get_distraction_free(self) -> bool:
        """Return whether distraction-free mode should be enabled on startup."""
        return self._get_bool("distraction_free", False)

    def set_distraction_free(self, enabled: bool) -> None:
        """Persist distraction-free preference."""
        self._set_bool("distraction_free", enabled)

    def get_show_welcome(self) -> bool:
        """Return whether to show the welcome screen."""
        return self._get_bool("show_welcome", True)

    def set_show_welcome(self, show: bool) -> None:
        """Persist welcome screen preference."""
        self._set_bool("show_welcome", show)

    def get_show_word_count_distraction_free(self) -> bool:
        """Return whether to show word count in distraction-free mode."""
        return self._get_bool("show_word_count_distraction_free", True)

    def set_show_word_count_distraction_free(self, enabled: bool) -> None:
        """Persist word count in distraction-free mode preference."""
        self._set_bool("show_word_count_distraction_free", enabled)

    def get_cursor_color(self) -> str:
        """Get cursor color, defaulting to 'theme' to use theme color."""
        return self._get_str("cursor_color", "theme")

    def set_cursor_color(self, color: str) -> None:
        """Save cursor color. Use 'theme' to use the theme's primary color."""
        self._set_str("cursor_color", color)

    def get_space_between_paragraphs(self) -> bool:
        """Return whether to insert space between paragraphs on Enter."""
        return self._get_bool("space_between_paragraphs", True)

    def set_space_between_paragraphs(self, enabled: bool) -> None:
        """Persist space between paragraphs preference."""
        self._set_bool("space_between_paragraphs", enabled)

    def get_smart_quotes(self) -> bool:
        """Return whether to use smart/curly quotes."""
        return self._get_bool("smart_quotes", False)

    def set_smart_quotes(self, enabled: bool) -> None:
        """Persist smart quotes preference."""
        self._set_bool("smart_quotes", enabled)

    def get_auto_pair_enabled(self) -> bool:
        """Return whether markdown auto-pair is enabled."""
        return self._get_bool("auto_pair_enabled", True)

    def set_auto_pair_enabled(self, enabled: bool) -> None:
        """Persist auto-pair preference."""
        self._set_bool("auto_pair_enabled", enabled)

    def get_smart_quote_open_single(self) -> str:
        """Return opening replacement character for single quote."""
        return self._get_str("smart_quote_open_single", "\u2018")

    def set_smart_quote_open_single(self, value: str) -> None:
        """Persist opening replacement character for single quote."""
        self._set_str("smart_quote_open_single", value)

    def get_smart_quote_close_single(self) -> str:
        """Return closing replacement character for single quote."""
        return self._get_str("smart_quote_close_single", "\u2019")

    def set_smart_quote_close_single(self, value: str) -> None:
        """Persist closing replacement character for single quote."""
        self._set_str("smart_quote_close_single", value)

    def get_smart_quote_open_double(self) -> str:
        """Return opening replacement character for double quote."""
        return self._get_str("smart_quote_open_double", "\u201c")

    def set_smart_quote_open_double(self, value: str) -> None:
        """Persist opening replacement character for double quote."""
        self._set_str("smart_quote_open_double", value)

    def get_smart_quote_close_double(self) -> str:
        """Return closing replacement character for double quote."""
        return self._get_str("smart_quote_close_double", "\u201d")

    def set_smart_quote_close_double(self, value: str) -> None:
        """Persist closing replacement character for double quote."""
        self._set_str("smart_quote_close_double", value)

    def get_open_last_file(self) -> bool:
        """Return whether to open the last file on startup."""
        return self._get_bool("open_last_file", False)

    def set_open_last_file(self, enabled: bool) -> None:
        """Persist open last file preference."""
        self._set_bool("open_last_file", enabled)

    def get_last_file_path(self) -> str:
        """Get the last opened file path."""
        return self._get_str("last_file_path", "")

    def set_last_file_path(self, path: str) -> None:
        """Save the last opened file path."""
        self._set_str("last_file_path", path)

    def get_last_cursor_position(self) -> tuple[int, int]:
        """Get the last cursor position as (line, column)."""
        pos_str = self._get_str("last_cursor_position", "0,0")
        try:
            line, col = map(int, pos_str.split(","))
            return (line, col)
        except ValueError:
            return (0, 0)

    def set_last_cursor_position(self, position: tuple[int, int]) -> None:
        """Save the last cursor position."""
        self._set_str("last_cursor_position", f"{position[0]},{position[1]}")

    def get_recent_files(self) -> list[str]:
        """Get list of recent files (up to 5)."""
        recent = self._get_str("recent_files", "")
        if recent:
            return [f for f in recent.split("|") if f]
        return []

    def add_recent_file(self, path: str) -> None:
        """Add a file to recent files list (max 5, no duplicates)."""
        config = self._load_config()
        recent = [f for f in config.get("recent_files", "").split("|") if f]

        # Remove if already exists (to move to front)
        if path in recent:
            recent.remove(path)

        # Add to front, keeping only the 5 most recent
        recent.insert(0, path)
        config["recent_files"] = "|".join(recent[:5])
        self._save_config(config)

    def remove_recent_file(self, path: str) -> None:
        """Remove a file from the recent files list, if present."""
        config = self._load_config()
        recent = [f for f in config.get("recent_files", "").split("|") if f]
        if path in recent:
            recent.remove(path)
            config["recent_files"] = "|".join(recent)
            self._save_config(config)

    def get_obsidian_vault_path(self) -> str:
        """Get the Obsidian vault path."""
        return self._get_str("obsidian_vault_path", "")

    def set_obsidian_vault_path(self, path: str) -> None:
        """Save the Obsidian vault path. Path must exist and be a directory."""
        self._set_existing_directory(
            "obsidian_vault_path", path, "Vault path must be an existing directory"
        )

    def get_obsidian_git_pull_on_load(self) -> bool:
        """Return whether to git pull on load when vault is configured."""
        return self._get_bool("obsidian_git_pull_on_load", False)

    def set_obsidian_git_pull_on_load(self, enabled: bool) -> None:
        """Persist git pull on load preference."""
        self._set_bool("obsidian_git_pull_on_load", enabled)

    def get_auto_save_enabled(self) -> bool:
        """Return whether auto-save is enabled."""
        return self._get_bool("auto_save_enabled", False)

    def set_auto_save_enabled(self, enabled: bool) -> None:
        """Persist auto-save enabled preference."""
        self._set_bool("auto_save_enabled", enabled)

    def get_auto_save_interval(self) -> int:
        """Get auto-save interval in minutes, defaulting to 5."""
        return self._get_int("auto_save_interval", 5)

    def set_auto_save_interval(self, interval: int) -> None:
        """Save auto-save interval in minutes."""
        self._set_int("auto_save_interval", interval)

    def get_hot_reload_enabled(self) -> bool:
        """Return whether external file changes should reload automatically."""
        return self._get_bool("hot_reload_enabled", False)

    def set_hot_reload_enabled(self, enabled: bool) -> None:
        """Persist the hot reload preference."""
        self._set_bool("hot_reload_enabled", enabled)

    def get_scrollbar_enabled(self) -> bool:
        """Return whether scrollbar is enabled."""
        return self._get_bool("scrollbar_enabled", False)

    def set_scrollbar_enabled(self, enabled: bool) -> None:
        """Persist scrollbar enabled preference."""
        self._set_bool("scrollbar_enabled", enabled)

    def get_snippet_highlighting_enabled(self) -> bool:
        """Return whether snippet coloring/highlighting is enabled."""
        return self._get_bool("snippet_highlighting_enabled", True)

    def set_snippet_highlighting_enabled(self, enabled: bool) -> None:
        """Persist snippet coloring/highlighting preference."""
        self._set_bool("snippet_highlighting_enabled", enabled)

    def get_markdown_highlighting_enabled(self) -> bool:
        """Return whether lightweight markdown accent highlighting is enabled."""
        return self._get_bool("markdown_highlighting_enabled", True)

    def set_markdown_highlighting_enabled(self, enabled: bool) -> None:
        """Persist markdown accent highlighting preference."""
        self._set_bool("markdown_highlighting_enabled", enabled)

    def get_paste_wrap_link_enabled(self) -> bool:
        """Return whether pasting a link wraps the word under cursor."""
        return self._get_bool("paste_wrap_link_enabled", True)

    def set_paste_wrap_link_enabled(self, enabled: bool) -> None:
        """Persist paste link wrap preference."""
        self._set_bool("paste_wrap_link_enabled", enabled)

    def get_default_working_directory(self) -> str:
        """Get the default working directory, defaulting to empty (current dir)."""
        return self._get_str("default_working_directory", "")

    def set_default_working_directory(self, path: str) -> None:
        """Save the default working directory. Path must exist and be a directory."""
        self._set_existing_directory(
            "default_working_directory",
            path,
            "Working directory must be an existing directory",
        )

    def get_typewriter_mode(self) -> bool:
        """Return whether typewriter mode is enabled."""
        return self._get_bool("typewriter_mode", False)

    def set_typewriter_mode(self, enabled: bool) -> None:
        """Persist typewriter mode preference."""
        self._set_bool("typewriter_mode", enabled)

    def get_typewriter_sounds(self) -> bool:
        """Return whether typewriter sounds are enabled."""
        return self._get_bool("typewriter_sounds", False)

    def set_typewriter_sounds(self, enabled: bool) -> None:
        """Persist typewriter sounds preference."""
        self._set_bool("typewriter_sounds", enabled)

    def get_keybindings(self) -> dict[str, str]:
        """Load keybindings from the user keybindings file."""
        if not self.keybindings_file.exists():
            return {}

        try:
            content, _ = read_text_with_fallback(self.keybindings_file)
            keybindings: dict[str, str] = {}
            for line in content.strip().split("\n"):
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" not in line:
                    continue
                action, key = line.split("=", 1)
                action = action.strip()
                key = key.strip()
                if action and key:
                    keybindings[action] = key
            return keybindings
        except Exception:
            return {}

    def save_default_keybindings(self, keybindings: dict[str, str]) -> None:
        """Write the default keybindings file if it does not already exist."""
        if self.keybindings_file.exists():
            return

        try:
            lines = [
                "# HeloWrite keybindings",
                "# Edit this file to customize hotkeys.",
                "# Format: action=key",
                "# Example: save=ctrl+s",
                "",
            ]
            lines.extend(f"{action}={key}" for action, key in keybindings.items())
            self.keybindings_file.write_text("\n".join(lines), encoding="utf-8")
        except Exception:
            pass

    def get_snippets(self) -> dict[str, str]:
        """Load snippets from file."""
        if not self.snippets_file.exists():
            return {}

        try:
            content = self.snippets_file.read_text(encoding="utf-8")
            snippets: dict[str, str] = {}
            for line in content.splitlines():
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" not in line:
                    continue
                key, _, value = line.partition("=")
                key = key.strip()
                value = value.strip()
                if key:
                    snippets[key] = value
            return snippets
        except Exception:
            return {}

    def save_snippets(self, snippets: dict[str, str]) -> None:
        """Persist snippets to file."""
        try:
            lines = [
                "# HeloWrite snippets",
                "# Format: trigger=replacement",
                "# Placeholders: %CURRENTTIME, %DATE, %DATETIME, %CLIPBOARD, %CLIPBOARD_TRIMMED",
                "# Use %% for a literal percent sign",
                "# Escape sequences: \\n (newline), \\t (tab), \\\\n (literal backslash+n)",
                "",
            ]
            for trigger, replacement in sorted(snippets.items()):
                lines.append(f"{trigger}={replacement}")
            self.snippets_file.write_text("\n".join(lines), encoding="utf-8")
        except Exception:
            pass

    def _load_config(self) -> dict[str, str]:
        """Load config from file."""
        if self.config_file.exists():
            try:
                content, _ = read_text_with_fallback(self.config_file)
                config = {}
                for line in content.strip().split("\n"):
                    if "=" in line:
                        key, value = line.split("=", 1)
                        config[key.strip()] = value.strip()
                return config
            except Exception:
                return {}
        return {}

    def _save_config(self, config: dict):
        """Save config to file."""
        try:
            content = "\n".join(f"{key}={value}" for key, value in config.items())
            self.config_file.write_text(content, encoding="utf-8")
        except Exception:
            pass
