#!/usr/bin/env python3
"""Automatically updates Markdown keymap guides from Vial (.vil) files.

Works with any Vial-compatible keyboard matrix (split columnar, split
row-staggered, ortholinear, standard 60%/65%/75%/TKL/full-size, macropads).

Features:
- Accurate visual ASCII diagrams for all active layers (with dedicated
  columnar-staggered Sofle rendering when a Sofle 5x16 matrix is detected,
  and adaptive split/grid rendering for every other matrix size).
- Automatic mapping: `<name>.vil` -> `<name>_guide.md` and
  `<name>.example.vil` -> `<name>_guide.example.md`.
- Recursive discovery across example categories (`examples/**`) and personal keyboard subfolders (`keyboards/**`).
- Real-time recursive file watching (`--watch`) via native Linux `inotify`
  (with automatic cross-platform polling fallback for macOS/Windows).
- Built-in Linux `systemd` user service management (`--install-service`,
  `--uninstall-service`, `--service-status`).
"""

from __future__ import annotations

import argparse
import ctypes
import ctypes.util
import errno
import json
import os
import re
import select
import signal
import struct
import subprocess
import sys
import time
from pathlib import Path
from typing import Any


SERVICE_NAME = "vial-guide-watcher.service"
LEGACY_SERVICE_NAME = "sofle-guide-watcher.service"
IGNORED_DIRS = {".git", "__pycache__", ".venv", "venv", "node_modules"}

# Linux inotify constants
IN_MODIFY = 0x00000002
IN_CLOSE_WRITE = 0x00000008
IN_MOVED_TO = 0x00000080
IN_CREATE = 0x00000100
IN_ISDIR = 0x40000000
IN_NONBLOCK = 0x00000800
IN_CLOEXEC = 0x00080000
IN_WATCH_MASK = IN_MODIFY | IN_CLOSE_WRITE | IN_MOVED_TO | IN_CREATE


class TermStyle:
    """Minimal ANSI color helper for readable CLI logs (respects TTY, NO_COLOR, FORCE_COLOR)."""

    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RED = "\033[1;31m"
    GREEN = "\033[1;32m"
    YELLOW = "\033[1;33m"
    CYAN = "\033[1;36m"

    def __init__(self, enabled: bool = True):
        self.enabled = enabled

    def wrap(self, code: str, text: str) -> str:
        return f"{code}{text}{self.RESET}" if self.enabled else text

    def bold(self, text: str) -> str:
        return self.wrap(self.BOLD, text)

    def dim(self, text: str) -> str:
        return self.wrap(self.DIM, text)

    def red(self, text: str) -> str:
        return self.wrap(self.RED, text)

    def green(self, text: str) -> str:
        return self.wrap(self.GREEN, text)

    def yellow(self, text: str) -> str:
        return self.wrap(self.YELLOW, text)

    def cyan(self, text: str) -> str:
        return self.wrap(self.CYAN, text)


def make_style(stream: Any, no_color: bool = False) -> TermStyle:
    if no_color or os.environ.get("NO_COLOR") is not None:
        return TermStyle(enabled=False)
    if os.environ.get("FORCE_COLOR"):
        return TermStyle(enabled=True)
    return TermStyle(enabled=hasattr(stream, "isatty") and stream.isatty())


def is_example_vil(vil_path: Path, repo_root: Path) -> bool:
    """Returns True if `vil_path` is an example template (under `examples/` or `*.example.vil`)."""
    if vil_path.name.endswith(".example.vil"):
        return True
    try:
        rel = vil_path.resolve().relative_to(repo_root.resolve())
        return bool(rel.parts) and rel.parts[0] == "examples"
    except ValueError:
        return False


def guide_path_for_vil(vil_path: Path) -> Path:
    """Derives the corresponding Markdown guide path for a `.vil` file."""
    name = vil_path.name
    if name.endswith(".example.vil"):
        base = name[: -len(".example.vil")]
        return vil_path.with_name(f"{base}_guide.example.md")
    if name.endswith(".vil"):
        base = name[: -len(".vil")]
        return vil_path.with_name(f"{base}_guide.md")
    return vil_path.with_name(f"{vil_path.stem}_guide.md")


def iter_watch_dirs(base_dir: Path) -> list[Path]:
    """Lists `base_dir` and all non-hidden subdirectories recursively."""
    dirs: list[Path] = []
    if not base_dir.is_dir():
        return dirs
    for root, subdirs, _ in os.walk(base_dir):
        subdirs[:] = sorted(d for d in subdirs if not d.startswith(".") and d not in IGNORED_DIRS)
        dirs.append(Path(root))
    return dirs


def discover_vil_files(base_dir: Path) -> list[Path]:
    """Recursively finds all non-hidden `.vil` files under `base_dir`."""
    files: list[Path] = []
    for d in iter_watch_dirs(base_dir):
        for entry in d.iterdir():
            if entry.is_file() and entry.name.endswith(".vil") and not entry.name.startswith("."):
                files.append(entry)
    return sorted(files, key=lambda p: (str(p.parent), not p.name.endswith(".example.vil"), p.name))


def md_code(text: str, in_table: bool = False) -> str:
    """Formats `text` as inline Markdown code, safely handling backticks and table pipes."""
    rendered = text.replace("|", r"\|") if in_table else text
    if "`" in rendered:
        return f"`` {rendered} ``"
    return f"`{rendered}`"


# Compact labels (max 5 chars) for diagram key boxes
KEY_LABELS: dict[str, str] = {
    "KC_NO": "×",
    "KC_TRNS": "·",
    "KC_ESCAPE": "ESC",
    "KC_ESC": "ESC",
    "KC_BSPACE": "BKSP",
    "KC_BSPC": "BKSP",
    "KC_TAB": "TAB",
    "KC_CAPSLOCK": "CAPS",
    "KC_CAPS": "CAPS",
    "KC_LSHIFT": "LSHFT",
    "KC_LSFT": "LSHFT",
    "KC_RSHIFT": "RSHFT",
    "KC_RSFT": "RSHFT",
    "KC_LCTRL": "LCTRL",
    "KC_LCTL": "LCTRL",
    "KC_RCTRL": "RCTRL",
    "KC_RCTL": "RCTRL",
    "KC_LGUI": "LGUI",
    "KC_RGUI": "RGUI",
    "KC_LALT": "LALT",
    "KC_RALT": "RALT",
    "KC_ENTER": "ENTER",
    "KC_ENT": "ENTER",
    "KC_SPACE": "SPACE",
    "KC_SPC": "SPACE",
    "KC_DELETE": "DEL",
    "KC_DEL": "DEL",
    "KC_INSERT": "INS",
    "KC_INS": "INS",
    "KC_PSCREEN": "PRTSC",
    "KC_PSCR": "PRTSC",
    "KC_PRINT_SCREEN": "PRTSC",
    "KC_SCROLLLOCK": "SCRLK",
    "KC_SCRL": "SCRLK",
    "KC_PAUSE": "PAUSE",
    "KC_PAUS": "PAUSE",
    "KC_NUMLOCK": "NMLCK",
    "KC_NUM": "NMLCK",
    "KC_APPLICATION": "MENU",
    "KC_APP": "MENU",
    "KC_UP": "UP",
    "KC_DOWN": "DOWN",
    "KC_LEFT": "LEFT",
    "KC_RIGHT": "RIGHT",
    "KC_RGHT": "RIGHT",
    "KC_PGUP": "PGUP",
    "KC_PGDOWN": "PGDN",
    "KC_PGDN": "PGDN",
    "KC_HOME": "HOME",
    "KC_END": "END",
    "KC_MUTE": "MUTE",
    "KC_AUDIO_MUTE": "MUTE",
    "KC_VOLU": "VOL+",
    "KC_AUDIO_VOL_UP": "VOL+",
    "KC_VOLD": "VOL-",
    "KC_AUDIO_VOL_DOWN": "VOL-",
    "KC_MPLY": "PLAY",
    "KC_MEDIA_PLAY_PAUSE": "PLAY",
    "KC_MNXT": "NEXT",
    "KC_MEDIA_NEXT_TRACK": "NEXT",
    "KC_MPRV": "PREV",
    "KC_MEDIA_PREV_TRACK": "PREV",
    "KC_MSTP": "STOP",
    "KC_MEDIA_STOP": "STOP",
    "KC_BSLASH": "\\",
    "KC_BSLS": "\\",
    "KC_SCOLON": ";",
    "KC_SCLN": ";",
    "KC_QUOTE": "'",
    "KC_QUOT": "'",
    "KC_COMMA": ",",
    "KC_COMM": ",",
    "KC_DOT": ".",
    "KC_SLASH": "/",
    "KC_SLSH": "/",
    "KC_LBRACKET": "[",
    "KC_LBRC": "[",
    "KC_RBRACKET": "]",
    "KC_RBRC": "]",
    "KC_MINUS": "-",
    "KC_MINS": "-",
    "KC_EQUAL": "=",
    "KC_EQL": "=",
    "KC_GRAVE": "`",
    "KC_GRV": "`",
    "KC_NONUS_BSLASH": "<>",
    "KC_NUBS": "<>",
    "KC_NONUS_HASH": "#",
    "KC_NUHS": "#",
    "KC_KP_SLASH": "KP/",
    "KC_PSLS": "KP/",
    "KC_KP_ASTERISK": "KP*",
    "KC_PAST": "KP*",
    "KC_KP_MINUS": "KP-",
    "KC_PMNS": "KP-",
    "KC_KP_PLUS": "KP+",
    "KC_PPLS": "KP+",
    "KC_KP_ENTER": "KPENT",
    "KC_PENT": "KPENT",
    "KC_KP_DOT": "KP.",
    "KC_PDOT": "KP.",
    "KC_MS_UP": "MS↑",
    "KC_MS_U": "MS↑",
    "KC_MS_DOWN": "MS↓",
    "KC_MS_D": "MS↓",
    "KC_MS_LEFT": "MS←",
    "KC_MS_L": "MS←",
    "KC_MS_RIGHT": "MS→",
    "KC_MS_R": "MS→",
    "KC_MS_BTN1": "BTN1",
    "KC_BTN1": "BTN1",
    "KC_MS_BTN2": "BTN2",
    "KC_BTN2": "BTN2",
    "KC_MS_BTN3": "BTN3",
    "KC_BTN3": "BTN3",
    "KC_MS_BTN4": "BTN4",
    "KC_BTN4": "BTN4",
    "KC_MS_BTN5": "BTN5",
    "KC_BTN5": "BTN5",
    "KC_MS_WH_UP": "WH↑",
    "KC_WH_U": "WH↑",
    "KC_MS_WH_DOWN": "WH↓",
    "KC_WH_D": "WH↓",
    "KC_MS_WH_LEFT": "WH←",
    "KC_WH_L": "WH←",
    "KC_MS_WH_RIGHT": "WH→",
    "KC_WH_R": "WH→",
    "RGB_TOG": "RGB",
    "RGB_MOD": "RGBM+",
    "RGB_RMOD": "RGBM-",
    "RGB_VAI": "RGB+",
    "RGB_VAD": "RGB-",
    "RGB_HUI": "HUE+",
    "RGB_HUD": "HUE-",
    "RGB_SAI": "SAT+",
    "RGB_SAD": "SAT-",
    "QK_BOOT": "BOOT",
    "RESET": "BOOT",
}

SHIFTED_US_SYMBOLS: dict[str, str] = {
    "KC_1": "!", "KC_2": "@", "KC_3": "#", "KC_4": "$", "KC_5": "%",
    "KC_6": "^", "KC_7": "&", "KC_8": "*", "KC_9": "(", "KC_0": ")",
    "KC_GRAVE": "~", "KC_GRV": "~",
    "KC_MINUS": "_", "KC_MINS": "_",
    "KC_EQUAL": "+", "KC_EQL": "+",
    "KC_LBRACKET": "{", "KC_LBRC": "{",
    "KC_RBRACKET": "}", "KC_RBRC": "}",
    "KC_BSLASH": "|", "KC_BSLS": "|",
    "KC_SCOLON": ":", "KC_SCLN": ":",
    "KC_QUOTE": '"', "KC_QUOT": '"',
    "KC_COMMA": "<", "KC_COMM": "<",
    "KC_DOT": ">",
    "KC_SLASH": "?", "KC_SLSH": "?",
}

IT_OS_KEY_LABELS: dict[str, str] = {
    "KC_GRAVE": "\\", "KC_GRV": "\\",
    "KC_MINUS": "'", "KC_MINS": "'",
    "KC_SLASH": "-", "KC_SLSH": "-",
    "KC_RBRACKET": "+", "KC_RBRC": "+",
    "KC_LBRACKET": "è", "KC_LBRC": "è",
    "KC_SCOLON": "ò", "KC_SCLN": "ò",
    "KC_QUOTE": "à", "KC_QUOT": "à",
    "KC_EQUAL": "ì", "KC_EQL": "ì",
    "KC_BSLASH": "ù", "KC_BSLS": "ù",
    "KC_NONUS_BSLASH": "<", "KC_NUBS": "<",
    "LSFT(KC_COMMA)": ";", "LSFT(KC_COMM)": ";",
    "LSFT(KC_DOT)": ":",
    "LSFT(KC_7)": "/",
    "LSFT(KC_MINUS)": "?", "LSFT(KC_MINS)": "?",
    "LSFT(KC_GRAVE)": "|", "LSFT(KC_GRV)": "|",
    "LSFT(KC_SLASH)": "_", "LSFT(KC_SLSH)": "_",
    "LSFT(KC_8)": "(", "LSFT(KC_9)": ")", "LSFT(KC_0)": "=", "LSFT(KC_6)": "&",
    "LSFT(KC_EQUAL)": "^", "LSFT(KC_EQL)": "^",
    "LSFT(KC_RBRACKET)": "*", "LSFT(KC_RBRC)": "*",
    "LSFT(KC_2)": '"', "LSFT(KC_3)": "£",
    "LSFT(KC_NONUS_BSLASH)": ">", "LSFT(KC_NUBS)": ">",
    "RALT(KC_8)": "[", "RALT(KC_9)": "]", "RALT(KC_7)": "{", "RALT(KC_0)": "}",
    "RALT(KC_SCOLON)": "@", "RALT(KC_SCLN)": "@",
    "RALT(KC_QUOTE)": "#", "RALT(KC_QUOT)": "#",
    "RALT(KC_MINUS)": "`", "RALT(KC_MINS)": "`",
    "RALT(KC_EQUAL)": "~", "RALT(KC_EQL)": "~",
    "RALT(KC_E)": "€",
}

US_TO_IT: dict[str, tuple[str, str, str]] = {
    "KC_LBRACKET": ("è", "é", "["), "KC_LBRC": ("è", "é", "["),
    "KC_RBRACKET": ("+", "*", "]"), "KC_RBRC": ("+", "*", "]"),
    "KC_SCOLON": ("ò", "ç", ";"), "KC_SCLN": ("ò", "ç", ";"),
    "KC_QUOTE": ("à", "°", "'"), "KC_QUOT": ("à", "°", "'"),
    "KC_BSLASH": ("ù", "§", "\\"), "KC_BSLS": ("ù", "§", "\\"),
    "KC_EQUAL": ("ì", "^", "="), "KC_EQL": ("ì", "^", "="),
    "KC_MINUS": ("'", "?", "-"), "KC_MINS": ("'", "?", "-"),
    "KC_SLASH": ("-", "_", "/"), "KC_SLSH": ("-", "_", "/"),
    "KC_GRAVE": ("\\", "|", "`"), "KC_GRV": ("\\", "|", "`"),
}

TABLE_NAMES: dict[str, str] = {
    "KC_ESCAPE": "ESC",
    "KC_BSPACE": "BSPACE",
    "KC_CAPSLOCK": "CAPSLOCK",
    "KC_LSHIFT": "LSHIFT",
    "KC_RSHIFT": "RSHIFT",
    "KC_BSLASH": "`BSLASH` (`\\`)",
    "KC_SCOLON": "`SCOLON` (`;`)",
    "KC_QUOTE": "`QUOTE` (`'`)",
    "KC_COMMA": "`COMMA` (`,`)",
    "KC_DOT": "`DOT` (`.`)",
    "KC_SLASH": "`SLASH` (`/`)",
    "KC_LBRACKET": "`LBRACKET` (`[`)",
    "KC_RBRACKET": "`RBRACKET` (`]`)",
    "KC_MPLY": "`MPLY` (`PLAY`)",
}

SETTINGS_META: list[tuple[str, str, str, str, str]] = [
    ("1", "Grave Escape", "Alt/Ctrl/GUI/Shift → Esc bitmask", "", "`0` = disabled"),
    ("2", "Combo", "`COMBO_TERM` (combo timeout)", " ms", "Window to press combo keys together"),
    ("3", "Auto Shift", "Auto Shift enable bitmask", "", "`0` = disabled"),
    ("4", "Auto Shift", "Auto Shift timeout", " ms", "Hold duration to trigger Shift"),
    ("5", "One Shot Keys", "Taps to lock key", "", "Number of quick taps to lock OSM/OSL"),
    ("6", "One Shot Keys", "One Shot release timeout", " ms", "Time before automatic cancellation"),
    ("7", "Tap-Hold", "`TAPPING_TERM`", " ms", "Threshold between *tap* and *hold* (Tap Dance / LT / MT)"),
    ("9", "Mouse Keys", "Initial cursor movement delay", " ms", "—"),
    ("10", "Mouse Keys", "Interval between cursor movements", " ms", "—"),
    ("11", "Mouse Keys", "Step size (movement delta)", "", "—"),
    ("12", "Mouse Keys", "Maximum cursor speed", "", "—"),
    ("13", "Mouse Keys", "Time to reach max cursor speed", " ms", "—"),
    ("14", "Mouse Keys", "Initial mouse wheel delay", " ms", "—"),
    ("15", "Mouse Keys", "Interval between wheel ticks", " ms", "—"),
    ("16", "Mouse Keys", "Maximum wheel speed", "", "—"),
    ("17", "Mouse Keys", "Time to reach max wheel speed", " ms", "—"),
    ("18", "Tap-Hold", "`TAP_CODE_DELAY`", " ms", "Delay when sending keycode on tap"),
    ("19", "Tap-Hold", "`TAP_HOLD_CAPS_DELAY`", " ms", "Delay for Caps Lock in tap-hold"),
    ("20", "Tap-Hold", "`TAPPING_TOGGLE`", "", "Number of taps for `TT(n)`"),
    ("21", "Magic", "Magic options bitmask (mod swap / NKRO)", "", "`0` = no option active"),
    ("22", "Tap-Hold", "Permissive Hold", "", "`0` = false, `1` = true"),
    ("23", "Tap-Hold", "Hold On Other Key Press", "", "`0` = false, `1` = true"),
    ("24", "Tap-Hold", "Retro Tapping", "", "`0` = false, `1` = true"),
    ("25", "Tap-Hold", "`QUICK_TAP_TERM`", " ms", "Window for auto-repeat on double tap"),
    ("26", "Tap-Hold", "Chordal Hold", "", "`0` = disabled"),
    ("27", "Tap-Hold", "`FLOW_TAP_TERM`", " ms", "`0` = disabled"),
]

SYMBOL_DISPLAY_ORDER = ["-", "_", "=", "+", "`", "~", "#", "(", ")", "{", "}", "[", "]", "|", ":", "?", "€", "£", "$", "%", "^", "&", "*", "!", "@"]
GRAVE_ACCENTS = {"KC_A": "à", "KC_E": "è", "KC_I": "ì", "KC_O": "ò", "KC_U": "ù"}
ACUTE_ACCENTS = {"KC_A": "á", "KC_E": "é", "KC_I": "í", "KC_O": "ó", "KC_U": "ú"}


def detect_italian_os_mode(vil: dict[str, Any]) -> bool:
    for ko in vil.get("key_override", []):
        if ko.get("trigger") not in (None, "KC_NO") and ko.get("replacement") in IT_OS_KEY_LABELS:
            return True
    for layer in vil.get("layout", [])[:2]:
        for row in layer:
            for k in row:
                if k in ("RALT(KC_8)", "RALT(KC_9)", "RALT(KC_MINUS)", "RALT(KC_E)"):
                    return True
    return False


def is_sofle_matrix(layer: list[list[Any]]) -> bool:
    """Returns True if `layer` matches the characteristic Sofle 5×16 matrix layout."""
    if len(layer) != 5 or any(len(row) != 16 for row in layer):
        return False
    # Sofle always has absent positions (-1) at col 7 & col 15 on every row,
    # plus (0,6), (0,8), and thumb outer gaps (4,0), (4,1), (4,13), (4,14).
    required_absent = [
        (0, 6), (0, 7), (0, 8), (0, 15),
        (1, 7), (1, 15),
        (2, 7), (2, 15),
        (3, 7), (3, 15),
        (4, 0), (4, 1), (4, 7), (4, 13), (4, 14), (4, 15),
    ]
    return all(layer[r][c] == -1 for r, c in required_absent)


def find_split_separator_col(layer: list[list[Any]]) -> int | None:
    """Detects an all-`-1` vertical separator column near the center of a split matrix."""
    if not layer or not layer[0]:
        return None
    cols = len(layer[0])
    if cols < 8:
        return None
    mid = cols // 2
    candidates = [c for c in range(max(2, mid - 2), min(cols - 2, mid + 2)) if all(row[c] == -1 for row in layer)]
    if not candidates:
        return None
    return min(candidates, key=lambda c: abs(c - (cols - 1) / 2))


def resolve_macro_info(vil: dict[str, Any] | None, keycode: str) -> tuple[str | None, str] | None:
    """If `keycode` is a Vial macro (`M0`..), returns `(accented_char, sequence_description)`."""
    if not vil:
        return None
    m = re.fullmatch(r"M(\d+)", keycode)
    if not m:
        return None
    idx = int(m.group(1))
    macros = vil.get("macro", [])
    if idx >= len(macros) or not macros[idx]:
        return None
    actions = macros[idx]
    seq_desc = " → ".join(f"`{a[0]}({' + '.join(str(x) for x in a[1:])})`" for a in actions)
    if (
        len(actions) == 2
        and actions[0][0] == "tap"
        and actions[1][0] == "tap"
        and len(actions[0]) == 2
        and len(actions[1]) == 2
    ):
        dead, vowel = actions[0][1], actions[1][1]
        if dead in ("KC_GRAVE", "KC_GRV") and vowel in GRAVE_ACCENTS:
            return GRAVE_ACCENTS[vowel], f"`{dead}` + `{vowel}`"
        if dead in ("KC_QUOTE", "KC_QUOT") and vowel in ACUTE_ACCENTS:
            return ACUTE_ACCENTS[vowel], f"`{dead}` + `{vowel}`"
    if (
        len(actions) == 5
        and actions[0][0] == "down"
        and set(actions[0][1:]) in ({"KC_LCTRL", "KC_LSHIFT"}, {"KC_LCTL", "KC_LSFT"})
        and actions[1] == ["tap", "KC_U"]
        and actions[2][0] == "up"
        and set(actions[2][1:]) in ({"KC_LCTRL", "KC_LSHIFT"}, {"KC_LCTL", "KC_LSFT"})
        and actions[3][0] == "text"
        and len(actions[3]) == 2
        and re.fullmatch(r"[0-9a-fA-F]{2,6}", str(actions[3][1]))
        and actions[4] in (["tap", "KC_ENTER"], ["tap", "KC_ENT"], ["tap", "KC_SPACE"], ["tap", "KC_SPC"])
    ):
        hex_code = str(actions[3][1]).lower()
        ch = chr(int(hex_code, 16))
        commit_key = "Enter" if actions[4][1] in ("KC_ENTER", "KC_ENT") else "Space"
        return ch, f"`Ctrl+Shift+U` → `{hex_code}` → `{commit_key}`"
    return None, seq_desc


def fmt_key(keycode: str, os_it: bool = False) -> str:
    """Returns a compact label (at most 5 chars) for ASCII key boxes."""
    if os_it and keycode in IT_OS_KEY_LABELS:
        return IT_OS_KEY_LABELS[keycode]
    if keycode in KEY_LABELS:
        return KEY_LABELS[keycode]

    m_lm = re.fullmatch(r"LM\((\d+),\s*(.+)\)", keycode)
    if m_lm:
        if "LSFT" in m_lm.group(2):
            return "LSHFT"
        if "RSFT" in m_lm.group(2):
            return "RSHFT"
        return f"LM{m_lm.group(1)}"[:5]

    m = re.fullmatch(r"LT\((\d+),\s*(.+)\)", keycode)
    if m:
        layer_n, inner = m.group(1), fmt_key(m.group(2))
        return f"L{layer_n}:{inner}"[:5]

    m = re.fullmatch(r"([LR]?(?:SFT|CTL|ALT|GUI))_T\((.+)\)", keycode)
    if m:
        mod_short = m.group(1).replace("SFT", "S").replace("CTL", "C").replace("ALT", "A").replace("GUI", "G")
        return f"{mod_short}:{fmt_key(m.group(2))}"[:5]

    m_shift = re.fullmatch(r"(?:LSFT|RSFT|S)\((.+)\)", keycode)
    if m_shift and m_shift.group(1) in SHIFTED_US_SYMBOLS:
        return SHIFTED_US_SYMBOLS[m_shift.group(1)]

    m = re.fullmatch(r"(LCTL|LALT|LGUI|LSFT|RCTL|RALT|RGUI|RSFT|C|S|A|G)\((.+)\)", keycode)
    if m:
        mod_map = {
            "LCTL": "C", "RCTL": "RC", "C": "C",
            "LSFT": "S", "RSFT": "RS", "S": "S",
            "LALT": "A", "RALT": "RA", "A": "A",
            "LGUI": "G", "RGUI": "RG", "G": "G",
        }
        return f"{mod_map[m.group(1)]}+{fmt_key(m.group(2))}"[:5]

    if keycode.startswith("KC_KP_"):
        return ("KP" + keycode[6:])[:5]
    if keycode.startswith("KC_"):
        return keycode[3:8]
    return keycode[:5]


def short_qmk(keycode: str) -> str:
    return keycode[3:] if keycode.startswith("KC_") else keycode


def render_sofle_diagram(layer: list[list[Any]], overrides: dict[tuple[int, int], str] | None = None, os_it: bool = False) -> str:
    """Draws the staggered split ASCII diagram for a 5×16 Sofle keyboard."""
    overrides = overrides or {}
    W = 5
    col_gap = 1
    stagger_L = [2, 2, 1, 0, 1, 2, 3]
    stagger_R = [3, 2, 1, 0, 1, 2, 2]
    box_w = W + 2
    col_step = box_w + col_gap
    half_w = 7 * col_step - col_gap
    gap = 6
    total_w = half_w * 2 + gap
    canvas = [[" " for _ in range(total_w)] for _ in range(21)]

    def put_box(x: int, y: int, label: str, h: int = 3) -> None:
        lbl = label[:W].center(W)
        canvas[y][x : x + box_w] = list("┌" + "─" * W + "┐")
        for dy in range(1, h - 1):
            txt = lbl if dy == (h - 1) // 2 else " " * W
            canvas[y + dy][x : x + box_w] = list("│" + txt + "│")
        canvas[y + h - 1][x : x + box_w] = list("└" + "─" * W + "┘")

    for r in range(5):
        for c in range(7):
            k = layer[r][c]
            if k != -1:
                lbl = overrides.get((r, c), fmt_key(str(k), os_it=os_it))
                x = c * col_step
                y = stagger_L[c] + r * 3 if r < 4 else {2: 14, 3: 14, 4: 14, 5: 15, 6: 15}[c]
                put_box(x, y, lbl, h=(4 if r == 4 and c == 6 else 3))

        for c in range(7):
            k = layer[r][8 + c]
            if k != -1:
                lbl = overrides.get((r, 8 + c), fmt_key(str(k), os_it=os_it))
                x = half_w + gap + c * col_step
                y = stagger_R[c] + r * 3 if r < 4 else {0: 15, 1: 15, 2: 14, 3: 14, 4: 14}[c]
                put_box(x, y, lbl, h=(4 if r == 4 and c == 0 else 3))

    lines = ["".join(line).rstrip() for line in canvas]
    return "\n".join(line for line in lines if line)


def render_generic_diagram(layer: list[list[Any]], overrides: dict[tuple[int, int], str] | None = None, os_it: bool = False) -> str:
    """Draws a clean Unicode box-drawing diagram for any `R×C` Vial keyboard matrix."""
    overrides = overrides or {}
    rows = len(layer)
    cols = max((len(r) for r in layer), default=0)
    if rows == 0 or cols == 0:
        return ""

    W = 5
    box_w = W + 2
    col_gap = 1
    split_col = find_split_separator_col(layer)
    # Build x-positions per column, omitting all-`-1` separator column in favor of a neat split gap
    col_x: dict[int, int] = {}
    cur_x = 0
    for c in range(cols):
        if split_col is not None and c == split_col:
            cur_x += 4
            continue
        col_x[c] = cur_x
        cur_x += box_w + col_gap

    total_w = max(cur_x - col_gap, box_w)
    total_h = rows * 3
    canvas = [[" " for _ in range(total_w)] for _ in range(total_h)]

    for r, row in enumerate(layer):
        y = r * 3
        for c, k in enumerate(row):
            if k == -1 or c not in col_x:
                continue
            x = col_x[c]
            lbl = overrides.get((r, c), fmt_key(str(k), os_it=os_it))[:W].center(W)
            canvas[y][x : x + box_w] = list("┌" + "─" * W + "┐")
            canvas[y + 1][x : x + box_w] = list("│" + lbl + "│")
            canvas[y + 2][x : x + box_w] = list("└" + "─" * W + "┘")

    lines = ["".join(line).rstrip() for line in canvas]
    return "\n".join(line for line in lines if line)


def render_keyboard_diagram(layer: list[list[Any]], overrides: dict[tuple[int, int], str] | None = None, os_it: bool = False) -> str:
    """Selects the best ASCII diagram renderer for `layer`."""
    if is_sofle_matrix(layer):
        return render_sofle_diagram(layer, overrides=overrides, os_it=os_it)
    return render_generic_diagram(layer, overrides=overrides, os_it=os_it)


def is_layer_active(layer: list[list[Any]]) -> bool:
    return any(k != -1 and k != "KC_TRNS" for row in layer for k in row)


def find_layer_activators(layout: list[list[list[Any]]], target_layer: int) -> list[tuple[int, int, int, str]]:
    """Finds all keys in other layers that activate `target_layer`."""
    found: list[tuple[int, int, int, str]] = []
    pattern = re.compile(rf"^(?:MO|TG|TO|TT|OSL|DF)\({target_layer}\)|^(?:LT|LM)\({target_layer},")
    for li, layer in enumerate(layout):
        if li == target_layer:
            continue
        for r, row in enumerate(layer):
            for c, k in enumerate(row):
                if isinstance(k, str) and pattern.match(k):
                    found.append((li, r, c, k))
    return found


def describe_position(r: int, c: int, layer0: list[list[Any]]) -> str:
    if is_sofle_matrix(layer0):
        row_names = {0: "row 0 (numbers)", 1: "row 1 (top)", 2: "row 2 (home)", 3: "row 3 (bottom)", 4: "row 4 (thumbs)"}
        side = "left" if c < 8 else "right"
        return f"{side}, {row_names[r]}, col {c}"
    split_col = find_split_separator_col(layer0)
    if split_col is not None:
        side = "left" if c < split_col else "right"
        return f"{side}, row {r}, col {c}"
    return f"row {r}, col {c}"


def find_vil_section_lines(vil_text: str) -> dict[str, str]:
    """Computes actual line ranges for top-level sections in a `.vil` file."""
    lines = vil_text.splitlines()
    result: dict[str, str] = {}

    def find_key_line(key: str) -> int | None:
        pat = re.compile(rf'^\s*"{re.escape(key)}"\s*:')
        for idx, line in enumerate(lines, start=1):
            if pat.match(line):
                return idx
        return None

    ver_line = find_key_line("version")
    uid_line = find_key_line("uid")
    if ver_line and uid_line:
        result["meta"] = f"`{ver_line}–{uid_line}`"

    layout_start = find_key_line("layout")
    if layout_start:
        depth = 0
        layer_ranges: list[tuple[int, int]] = []
        cur_start: int | None = None
        for idx in range(layout_start, len(lines) + 1):
            line = lines[idx - 1]
            for ch in line:
                if ch == "[":
                    depth += 1
                    if depth == 2:
                        cur_start = idx
                elif ch == "]":
                    if depth == 2 and cur_start is not None:
                        layer_ranges.append((cur_start, idx))
                        cur_start = None
                    depth -= 1
            if depth == 0 and idx > layout_start:
                break
        for li, (s, e) in enumerate(layer_ranges):
            result[f"layer_{li}"] = f"`{s}`" if s == e else f"`{s}–{e}`"

    for key in ("encoder_layout", "macro", "tap_dance", "combo", "key_override", "alt_repeat_key", "settings"):
        start = find_key_line(key)
        if not start:
            continue
        line = lines[start - 1]
        after_colon = line.split(":", 1)[1].strip()
        if after_colon.startswith(("[", "{")) and (
            after_colon.endswith(("]", "],", "}", "},"))
            and after_colon.count("[") == after_colon.count("]")
            and after_colon.count("{") == after_colon.count("}")
        ):
            result[key] = f"`{start}`"
            continue
        open_ch = "{" if "{" in after_colon else "["
        close_ch = "}" if open_ch == "{" else "]"
        depth = 0
        end = start
        for idx in range(start, len(lines) + 1):
            for ch in lines[idx - 1]:
                if ch == open_ch:
                    depth += 1
                elif ch == close_ch:
                    depth -= 1
            if depth == 0:
                end = idx
                break
        result[key] = f"`{start}`" if start == end else f"`{start}–{end}`"

    return result


def collect_layer_symbols(layer: list[list[Any]], base_layer: list[list[Any]], os_it: bool) -> list[str]:
    found: set[str] = set()
    for r, row in enumerate(layer):
        for c, k in enumerate(row):
            if k in (-1, "KC_TRNS") or (r < len(base_layer) and c < len(base_layer[r]) and k == base_layer[r][c]):
                continue
            lbl = fmt_key(str(k), os_it=os_it)
            if len(lbl) == 1 and not lbl.isalnum():
                found.add(lbl)
    ordered = [s for s in SYMBOL_DISPLAY_ORDER if s in found]
    for s in sorted(found):
        if s not in ordered:
            ordered.append(s)
    return ordered


def format_symbol_summary_list(symbols: list[str], in_table: bool = False) -> str:
    items: list[str] = []
    skip: set[str] = set()
    for sym in symbols:
        if sym in skip:
            continue
        if sym == "(" and ")" in symbols:
            items.append("`( )`")
            skip.add(")")
        elif sym == "{" and "}" in symbols:
            items.append("`{ }`")
            skip.add("}")
        elif sym == "[" and "]" in symbols:
            items.append("`[ ]`")
            skip.add("]")
        else:
            items.append(md_code(sym, in_table=in_table))
    return "(" + ", ".join(items) + ")"


def infer_layer_title_and_summary(
    li: int,
    layer: list[list[Any]],
    base_layer: list[list[Any]],
    vil: dict[str, Any] | None = None,
) -> tuple[str, str]:
    """Generates a human-readable title (with icon) and short summary for any layer."""
    if li == 0:
        flat = {str(k) for row in layer for k in row if k != -1}
        has_qwerty = {"KC_Q", "KC_W", "KC_E", "KC_R", "KC_T"}.issubset(flat)
        if is_sofle_matrix(layer) and layer[1][6] == "KC_UP" and layer[2][6] == "KC_DOWN" and layer[1][8] == "KC_LEFT" and layer[2][8] == "KC_RIGHT":
            return "⌨️ Layer 0 — Base", "Default QWERTY layer + center arrow keys"
        if has_qwerty:
            return "⌨️ Layer 0 — Base", "Default QWERTY base layer"
        if flat & {"KC_MPLY", "KC_MUTE", "KC_VOLU", "KC_VOLD", "KC_MNXT", "KC_MPRV"}:
            return "🎛️ Layer 0 — Base (Media & Shortcuts)", "Default base layer with media and shortcut keys"
        return "⌨️ Layer 0 — Base", "Default base layer"

    diffs: list[str] = []
    it_accents = 0
    us_intl_accents = 0
    fn_keys = 0
    nav_keys = 0
    media_keys = 0
    num_keys = 0
    nav_present: list[str] = []
    nav_order = [
        ("KC_PGUP", "PGUP"), ("KC_PGDOWN", "PGDN"), ("KC_PGDN", "PGDN"),
        ("KC_HOME", "HOME"), ("KC_END", "END"),
        ("KC_INSERT", "INS"), ("KC_INS", "INS"),
        ("KC_UP", "UP"), ("KC_DOWN", "DOWN"), ("KC_LEFT", "LEFT"), ("KC_RIGHT", "RIGHT"),
    ]
    for r, row in enumerate(layer):
        for c, k in enumerate(row):
            bk = base_layer[r][c] if (r < len(base_layer) and c < len(base_layer[r])) else None
            if k == -1 or k == "KC_TRNS" or k == bk:
                continue
            ks = str(k)
            diffs.append(ks)
            if re.fullmatch(r"KC_F\d+", ks):
                fn_keys += 1
            if ks in ("KC_PGUP", "KC_PGDOWN", "KC_PGDN", "KC_HOME", "KC_END", "KC_UP", "KC_DOWN", "KC_LEFT", "KC_RIGHT"):
                nav_keys += 1
            if ks in ("KC_MUTE", "KC_VOLU", "KC_VOLD", "KC_MPLY", "KC_MNXT", "KC_MPRV", "KC_MSTP"):
                media_keys += 1
            if re.fullmatch(r"KC_[0-9]", ks):
                num_keys += 1
            if bk in ("KC_A", "KC_E", "KC_I", "KC_O", "KC_U"):
                if ks in US_TO_IT:
                    it_accents += 1
                info = resolve_macro_info(vil, ks)
                if info and info[0]:
                    us_intl_accents += 1

    for code, label in nav_order:
        if any(code in row for row in layer) and label not in nav_present:
            nav_present.append(label)

    if us_intl_accents >= 3 and len(diffs) <= 8:
        is_unicode = any(
            (info := resolve_macro_info(vil, str(k))) and "Ctrl+Shift+U" in info[1]
            for row in layer for k in row if k not in (-1, "KC_TRNS")
        )
        if is_unicode:
            return f"✨ Layer {li} — Accented Vowels (Unicode / US Layout)", "Unicode macros on vowels (`E`, `U`, `I`, `O`, `A`) for `è`, `ù`, `ì`, `ò`, `à` on US (`us`) layout"
        return f"✨ Layer {li} — Accented Vowels (US International)", "Macros on vowels (`E`, `U`, `I`, `O`, `A`) for `è`, `ù`, `ì`, `ò`, `à` on US-Intl layout"

    os_it = detect_italian_os_mode(vil) if vil else False
    if it_accents >= 3 and len(diffs) <= 8:
        if os_it:
            return f"✨ Layer {li} — Accented Vowels (Italian OS)", "Direct keycodes on vowels (`E`, `U`, `I`, `O`, `A`) for `è`/`é`, `ù`/`§`, `ì`/`^`, `ò`/`ç`, `à`/`°` on Italian OS layout"
        return f"✨ Layer {li} — Vowel Shortcuts / IT Accents", "Quick keys on vowels (`E`, `U`, `I`, `O`, `A`)"

    if os_it and diffs and all(d in ("KC_F13", "KC_F14", "KC_F15", "KC_F16") for d in diffs):
        return f"⇧ Layer {li} — Shift + US Punctuation (Italian OS)", "Active while holding `LSHIFT` (`LM(3, MOD_LSFT)`) for `;`→`:`, `/`→`?`, `[`→`{`, `]`→`}`"

    has_f12 = any("KC_F12" in row for row in layer)
    symbols = collect_layer_symbols(layer, base_layer, os_it=os_it)
    fn_range = "`F1`–`F12`" if has_f12 else "`F1`–`F10`"
    nav_str = ", ".join(f"`{n}`" for n in nav_present[:6]) if nav_present else "`PGUP`, `PGDN`, `HOME`, `END`"

    if fn_keys >= 4 and nav_keys >= 2 and len(symbols) >= 3:
        sym_list = format_symbol_summary_list(symbols, in_table=True)
        return f"⚡ Layer {li} — Function, Navigation & Symbols", f"Function keys ({fn_range}), navigation ({nav_str}), and symbols {sym_list}"
    if fn_keys >= 4 and len(symbols) >= 3:
        sym_list = format_symbol_summary_list(symbols, in_table=True)
        return f"⚡ Layer {li} — Numbers, Function & Symbols", f"Function keys ({fn_range}) and symbols {sym_list}"
    if fn_keys >= 4 and nav_keys >= 2:
        return f"⚡ Layer {li} — Function & Navigation", f"Function keys ({fn_range}) and navigation ({nav_str})"
    if fn_keys >= 4:
        return f"⚡ Layer {li} — Function Keys", f"Function keys ({fn_range})"
    if nav_keys >= 4 and len(symbols) >= 4:
        sym_list = format_symbol_summary_list(symbols, in_table=True)
        return f"🧭 Layer {li} — Symbols & Navigation", f"Symbols {sym_list} and navigation ({nav_str})"
    if nav_keys >= 4:
        return f"🧭 Layer {li} — Navigation & Shortcuts", f"Navigation ({nav_str}) and custom shortcuts"
    if len(symbols) >= 4:
        sym_list = format_symbol_summary_list(symbols, in_table=True)
        return f"🔣 Layer {li} — Symbols", f"Symbols {sym_list}"
    if media_keys >= 3:
        return f"🎵 Layer {li} — Media Controls", "Media playback and volume controls"
    if num_keys >= 6:
        return f"🔢 Layer {li} — Numbers", "Number row / numpad keys"
    return f"🧩 Layer {li} — Custom", f"{len(diffs)} custom keys"


def format_table_cell(keycode: Any) -> str:
    if keycode == -1:
        return "—"
    s = str(keycode)
    if s in TABLE_NAMES:
        val = TABLE_NAMES[s]
        return val if "`" in val else f"`{val}`"
    if s.startswith("MO("):
        return f"**`{s}`**"
    if s.startswith("KC_"):
        return f"`{s[3:]}`"
    return f"`{s}`"


def build_index_section(vil: dict[str, Any], line_map: dict[str, str]) -> str:
    layout = vil["layout"]
    active_layers = [i for i, lay in enumerate(layout) if is_layer_active(lay)]
    inactive_layers = [i for i, lay in enumerate(layout) if not is_layer_active(lay)]

    rows: list[str] = [
        "| Section | Lines | Description |",
        "| :--- | :--- | :--- |",
        f"| Metadata (`version`, `uid`) | {line_map.get('meta', '—')} | Format version and unique keyboard ID |",
    ]

    for li in active_layers:
        _, desc = infer_layer_title_and_summary(li, layout[li], layout[0], vil)
        act = find_layer_activators(layout, li)
        label = f"**Layer {li}** (Base)" if li == 0 else (f"**Layer {li}** (`{act[0][3]}`)" if act else f"**Layer {li}**")
        rows.append(f"| {label} | {line_map.get(f'layer_{li}', '—')} | {desc} |")

    if inactive_layers:
        first_inact, last_inact = inactive_layers[0], inactive_layers[-1]
        start_l = line_map.get(f"layer_{first_inact}", "`—`").strip("`").split("–")[0]
        end_l = line_map.get(f"layer_{last_inact}", "`—`").strip("`").split("–")[-1]
        rng = f"`{start_l}–{end_l}`" if start_l != "—" else "—"
        lbl = f"**Layer {first_inact}**" if first_inact == last_inact else f"**Layer {first_inact}–{last_inact}**"
        rows.append(f"| {lbl} | {rng} | Unused layers (all set to `KC_TRNS`) |")

    if "encoder_layout" in vil:
        enc_count = sum(1 for e in vil.get("encoder_layout", []) if e)
        rows.append(f"| `encoder_layout` | {line_map.get('encoder_layout', '—')} | Rotary encoder actions for each of the {len(layout)} layers ({'empty' if enc_count == 0 else f'{enc_count} configured'}) |")
    if "macro" in vil:
        mac_count = sum(1 for m in vil.get("macro", []) if m)
        rows.append(f"| `macro` | {line_map.get('macro', '—')} | {len(vil.get('macro', []))} macro slots ({'empty' if mac_count == 0 else f'{mac_count} configured'}) |")
    if "tap_dance" in vil:
        td_list = vil.get("tap_dance", [])
        td_count = sum(1 for td in td_list if any(x != "KC_NO" for x in td[:4]))
        rows.append(f"| `tap_dance` | {line_map.get('tap_dance', '—')} | {len(td_list)} Tap Dance slots (`[tap, hold, double_tap, tap_hold, timeout_ms]`{'' if td_count == 0 else f', {td_count} active'}) |")
    if "combo" in vil:
        cmb_list = vil.get("combo", [])
        cmb_count = sum(1 for cb in cmb_list if any(x != "KC_NO" for x in cb))
        rows.append(f"| `combo` | {line_map.get('combo', '—')} | {len(cmb_list)} Combo slots (`[key1, key2, key3, key4, output]`{'' if cmb_count == 0 else f', {cmb_count} active'}) |")
    if "key_override" in vil:
        ko_list = vil.get("key_override", [])
        ko_count = sum(1 for ko in ko_list if ko.get("trigger") != "KC_NO")
        rows.append(f"| `key_override` | {line_map.get('key_override', '—')} | {len(ko_list)} slots for overriding modifier combinations{'' if ko_count == 0 else f' ({ko_count} active)'} |")
    if "alt_repeat_key" in vil:
        ar_count = len(vil.get("alt_repeat_key", []))
        rows.append(f"| `alt_repeat_key` | {line_map.get('alt_repeat_key', '—')} | Alt-Repeat Key rules{'' if ar_count == 0 else f' ({ar_count} active)'} |")
    if "settings" in vil:
        rows.append(f"| `settings` | {line_map.get('settings', '—')} | QMK/Vial settings (tap-hold timings, combo term, mouse keys, etc.) |")

    return "\n".join(rows)


def build_layer0_legend(layer0: list[list[Any]], os_it: bool) -> str:
    keys = {str(k) for row in layer0 for k in row if k != -1}
    sofle = is_sofle_matrix(layer0)
    legend_items: list[str] = []
    if keys & {"KC_CAPSLOCK", "KC_CAPS"}:
        legend_items.append("`CAPS` = `KC_CAPSLOCK`")
    if keys & {"KC_LSHIFT", "KC_LSFT"} or any(k.startswith("LM(") and "LSFT" in k for k in keys):
        legend_items.append("`LSHFT` = `KC_LSHIFT`")
    if keys & {"KC_RSHIFT", "KC_RSFT"}:
        legend_items.append("`RSHFT` = `KC_RSHIFT`")
    if keys & {"KC_BSPACE", "KC_BSPC"}:
        legend_items.append("`BKSP` = `KC_BSPACE`")
    if keys & {"KC_DELETE", "KC_DEL"}:
        legend_items.append("`DEL` = `KC_DELETE`")
    if sofle and layer0[3][6] in ("KC_MUTE", "KC_AUDIO_MUTE"):
        legend_items.append("`MUTE` = left encoder press")
    if sofle and layer0[3][8] in ("KC_MPLY", "KC_MEDIA_PLAY_PAUSE"):
        legend_items.append("`PLAY` = right encoder press (`KC_MPLY`)")
    elif not sofle and keys & {"KC_MPLY", "KC_MEDIA_PLAY_PAUSE"}:
        legend_items.append("`PLAY` = `KC_MPLY` (Play/Pause)")

    legend_line = f"> **Legend:** {', '.join(legend_items)}." if legend_items else "> **Legend:** Standard QMK keycode abbreviations."
    if os_it:
        return (
            "> [!NOTE]\n"
            f"{legend_line}  \n"
            "> **Italian OS (`it`) mode with US keycaps:** Layer 0 keys are translated so physical US ANSI keycaps produce their printed symbols on systems running the native Italian (`it`) layout (`;` → `LSFT(KC_COMMA)`, `'` → `KC_MINUS`, `\\` → `KC_GRAVE`, `/` → `LSFT(KC_7)`, `[` → `RALT(KC_8)`, `]` → `RALT(KC_9)`). Holding `LSHIFT` (`LM(3, MOD_LSFT)`) also activates **Layer 3** to produce `:`, `?`, `{`, `}` on those same keys."
        )
    return (
        "> [!NOTE]\n"
        f"{legend_line}  \n"
        "> **US ANSI scancodes:** Layer 0 sends standard US ANSI scancodes directly — no OS-level remapping, dead keys, or key overrides required."
    )


def build_matrix_coordinate_tables(layer0: list[list[Any]], vil_name: str) -> list[str]:
    """Builds the Layer 0 matrix coordinate reference table(s) for any keyboard size."""
    parts = [f"**📐 Matrix coordinate reference (`{vil_name}`):**", ""]
    if is_sofle_matrix(layer0):
        row_labels = ["**0 (numbers)**", "**1 (top)**", "**2 (home)**", "**3 (bottom)**", "**4 (thumbs)**"]
        parts.append("*Left half (columns 0–6):*")
        parts.append("| Row | Col 0 (pinky) | Col 1 | Col 2 | Col 3 | Col 4 | Col 5 (index) | Col 6 (inner) |")
        parts.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
        for r in range(5):
            cells = [format_table_cell(layer0[r][c]) for c in range(7)]
            if r == 3 and layer0[r][6] == "KC_MUTE":
                cells[6] = "`MUTE` (encoder)"
            parts.append(f"| {row_labels[r]} | " + " | ".join(cells) + " |")
        parts.append("")
        parts.append("*Right half (columns 8–14):*")
        parts.append("| Row | Col 8 (inner) | Col 9 (index) | Col 10 | Col 11 | Col 12 | Col 13 | Col 14 (pinky) |")
        parts.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
        for r in range(5):
            cells = [format_table_cell(layer0[r][8 + c]) for c in range(7)]
            if r == 3 and layer0[r][8] in ("KC_MPLY", "KC_MEDIA_PLAY_PAUSE"):
                cells[0] = "`PLAY` (encoder)"
            parts.append(f"| {row_labels[r]} | " + " | ".join(cells) + " |")
        return parts

    cols = max((len(r) for r in layer0), default=0)
    split_col = find_split_separator_col(layer0)
    if split_col is not None:
        left_cols = list(range(0, split_col))
        right_cols = list(range(split_col + 1, cols))
        parts.append(f"*Left half (columns 0–{left_cols[-1]}):*")
        parts.append("| Row | " + " | ".join(f"Col {c}" for c in left_cols) + " |")
        parts.append("| :--- | " + " | ".join(":---" for _ in left_cols) + " |")
        for r, row in enumerate(layer0):
            cells = [format_table_cell(row[c] if c < len(row) else -1) for c in left_cols]
            parts.append(f"| **{r}** | " + " | ".join(cells) + " |")
        parts.append("")
        parts.append(f"*Right half (columns {right_cols[0]}–{right_cols[-1]}):*")
        parts.append("| Row | " + " | ".join(f"Col {c}" for c in right_cols) + " |")
        parts.append("| :--- | " + " | ".join(":---" for _ in right_cols) + " |")
        for r, row in enumerate(layer0):
            cells = [format_table_cell(row[c] if c < len(row) else -1) for c in right_cols]
            parts.append(f"| **{r}** | " + " | ".join(cells) + " |")
        return parts

    parts.append("| Row | " + " | ".join(f"Col {c}" for c in range(cols)) + " |")
    parts.append("| :--- | " + " | ".join(":---" for _ in range(cols)) + " |")
    for r, row in enumerate(layer0):
        cells = [format_table_cell(row[c] if c < len(row) else -1) for c in range(cols)]
        parts.append(f"| **{r}** | " + " | ".join(cells) + " |")
    return parts


def build_layers_section(vil: dict[str, Any], line_map: dict[str, str], vil_name: str) -> str:
    layout = vil["layout"]
    base = layout[0]
    os_it = detect_italian_os_mode(vil)
    rows_n = len(base)
    cols_n = max((len(r) for r in base), default=0)

    if is_sofle_matrix(base):
        intro = (
            "The diagrams below reproduce the physical geometry of the **Sofle**: two split halves with **columnar stagger** "
            "(middle-finger column highest), **3-key inner columns**, and **5-key thumb clusters** per side with `1.5u` vertical "
            "inner thumb keys (`ENTER` and `SPACE` on Layer 0)."
        )
    elif find_split_separator_col(base) is not None:
        intro = f"The diagrams below show the `{rows_n}×{cols_n}` split keyboard matrix across all active layers."
    else:
        intro = f"The diagrams below show the `{rows_n}×{cols_n}` keyboard matrix across all active layers."

    parts: list[str] = [intro]
    active_layers = [i for i, lay in enumerate(layout) if is_layer_active(lay)]

    for idx_pos, li in enumerate(active_layers):
        layer = layout[li]
        title, _ = infer_layer_title_and_summary(li, layer, base, vil)
        rng = line_map.get(f"layer_{li}", "")
        heading = f"### {title} (lines {rng})" if rng else f"### {title}"
        parts.append("")
        parts.append(heading)

        if li == 0:
            activators_summary: list[str] = []
            for other_li in active_layers[1:]:
                for _, _, _, code in find_layer_activators(layout, other_li):
                    formatted = f"`{code}`"
                    if formatted not in activators_summary:
                        activators_summary.append(formatted)
            if len(activators_summary) == 1:
                act_txt = f" The key {activators_summary[0]} momentarily activates its layer while held."
            elif activators_summary:
                act_txt = f" The keys {', '.join(activators_summary)} momentarily activate their respective layers while held."
            else:
                act_txt = ""
            parts.append(f"Active at keyboard startup.{act_txt}")
            parts.append("")
            parts.append("```text")
            parts.append(render_keyboard_diagram(layer, os_it=os_it))
            parts.append("```")
            parts.append("")
            parts.append(build_layer0_legend(layer, os_it=os_it))

            active_ko = [ko for ko in vil.get("key_override", []) if ko.get("trigger") not in (None, "KC_NO")]
            if active_ko:
                parts.append("")
                if os_it:
                    parts.append("**🔀 Active Key Overrides on `Shift + key` (Layer 0 → US keycap labels on Italian OS):**")
                    parts.append("")
                    parts.append("| Layer 0 key | With `Shift` | Sent keycode (`replacement`) |")
                    parts.append("| :--- | :--- | :--- |")
                    for ko in active_ko:
                        trig = str(ko["trigger"])
                        repl = str(ko["replacement"])
                        f_map = {"KC_F13": "; (Layer 3)", "KC_F14": "/ (Layer 3)", "KC_F15": "[ (Layer 3)", "KC_F16": "] (Layer 3)"}
                        trig_lbl = f_map.get(trig, fmt_key(trig, os_it=os_it))
                        repl_lbl = IT_OS_KEY_LABELS.get(repl, repl)
                        parts.append(f"| `{trig_lbl}` (`{trig}`) | {md_code(repl_lbl, in_table=True)} | `{repl}` |")
                else:
                    parts.append("**🔀 Active Key Overrides:**")
                    parts.append("")
                    parts.append("| Trigger | Replacement | Trigger mods | Layers |")
                    parts.append("| :--- | :--- | :--- | :--- |")
                    for ko in active_ko:
                        trig = str(ko["trigger"])
                        repl = str(ko["replacement"])
                        parts.append(f"| `{trig}` | `{repl}` | `{ko.get('trigger_mods', 0)}` | `{ko.get('layers', 65535)}` |")

            parts.append("")
            parts.extend(build_matrix_coordinate_tables(layer, vil_name))
        else:
            total_keys = sum(1 for row in layer for k in row if k != -1)
            trns_keys = sum(1 for row in layer for k in row if k == "KC_TRNS")
            is_sparse = total_keys > 0 and trns_keys >= total_keys * 0.5

            activators = find_layer_activators(layout, li)
            if activators:
                act_desc = ", ".join(f"**`{code}`** ({describe_position(r, c, base)} on Layer {src_li})" for src_li, r, c, code in activators)
                parts.append(f"Activated via {act_desc}.")
            else:
                parts.append("No activation key (`MO`/`TG`/`LT`) configured on lower layers.")

            overrides: dict[tuple[int, int], str] = {}
            accent_rows: list[tuple[str, int, int, str, str, str]] = []
            macro_accent_rows: list[tuple[str, int, int, str, str, str]] = []

            if is_sparse:
                parts.append("All keys marked `·` are `KC_TRNS` (fall through to the underlying layer), except the following:")
                for _, r, c, code in activators:
                    if r < len(layer) and c < len(layer[r]) and layer[r][c] == "KC_TRNS":
                        short_act = "LSHFT" if code.startswith("LM(") else re.sub(r"[(),]", "", code)
                        overrides[(r, c)] = f"({short_act})"[:5]
                for r, row in enumerate(layer):
                    for c, k in enumerate(row):
                        if k == -1 or k == "KC_TRNS":
                            continue
                        bk = str(base[r][c]) if (r < len(base) and c < len(base[r])) else ""
                        bk_short = fmt_key(bk, os_it=os_it) if bk else ""
                        macro_info = resolve_macro_info(vil, str(k))
                        if macro_info and macro_info[0]:
                            acc_ch, seq_desc = macro_info
                            overrides[(r, c)] = f"{bk_short} → {acc_ch}" if (len(bk_short) == 1 and bk_short.isalpha()) else acc_ch
                            macro_accent_rows.append((bk_short, r, c, str(k), seq_desc, f"`{acc_ch}`"))
                        elif len(bk_short) == 1 and bk_short.isalpha() and str(k) in US_TO_IT:
                            it_ch, it_shift, us_ch = US_TO_IT[str(k)]
                            overrides[(r, c)] = f"{bk_short} → {it_ch}"
                            accent_rows.append((bk_short, r, c, str(k), f"`{it_ch}` (or `{it_shift}` with Shift)", f"`{us_ch}`"))
                        elif os_it and str(k) in ("KC_F13", "KC_F14", "KC_F15", "KC_F16"):
                            ko_match = next((ko for ko in vil.get("key_override", []) if ko.get("trigger") == str(k)), None)
                            if ko_match:
                                repl = str(ko_match["replacement"])
                                out_ch = IT_OS_KEY_LABELS.get(repl, repl)
                                overrides[(r, c)] = f"{bk_short} → {out_ch}"

            parts.append("")
            parts.append("```text")
            parts.append(render_keyboard_diagram(layer, overrides=overrides, os_it=os_it))
            parts.append("```")

            if is_sparse:
                parts.append("")
                note_lines = [
                    "> [!NOTE]",
                    "> **Legend:** `·` = `KC_TRNS` (passes through the underlying layer); `(MO...)` / `(LSHF` = key held to activate this layer.",
                ]
                if macro_accent_rows:
                    if any("Ctrl+Shift+U" in row[4] for row in macro_accent_rows):
                        note_lines.append("> **OS layout:** standard **English (US)** on Linux/GNOME (IBus/GTK/Qt) — each macro sends `Ctrl+Shift+U` + Unicode hex code + `Enter`.")
                        col_hdr = "Output character (US)"
                    else:
                        note_lines.append("> **Required OS layout:** **English (US, international with dead keys)** — each macro sends the dead key `` ` `` (`KC_GRAVE`) followed by the vowel.")
                        col_hdr = "Output character (US-Intl)"
                    parts.extend(note_lines)
                    parts.append("")
                    parts.append(f"| Position (on Layer 0) | Vial Macro | Sent sequence | {col_hdr} |")
                    parts.append("| :--- | :--- | :--- | :--- |")
                    for bk_short, r, c, k, seq_desc, acc_txt in macro_accent_rows:
                        parts.append(f"| `{bk_short}` (row {r}, col {c}) | `{k}` | {seq_desc} | {acc_txt} |")
                elif accent_rows:
                    if os_it:
                        note_lines.append("> **OS layout:** native **Italian (`it`)** — no macros: each vowel sends the corresponding native Italian keycode (holding `Shift` produces `°`, `é`, `^`, `ç`, `§`).")
                    parts.extend(note_lines)
                    parts.append("")
                    parts.append("| Position (on Layer 0) | Sent keycode | Output on **Italian** OS layout | Output on **US** OS layout |")
                    parts.append("| :--- | :--- | :--- | :--- |")
                    for bk_short, r, c, k, it_txt, us_txt in accent_rows:
                        parts.append(f"| `{bk_short}` (row {r}, col {c}) | `{k}` | {it_txt} | {us_txt} |")
                else:
                    parts.extend(note_lines)
                    parts.append("")
                    parts.append("| Position | Keycode |")
                    parts.append("| :--- | :--- |")
                    for r, row in enumerate(layer):
                        for c, k in enumerate(row):
                            if k != -1 and k != "KC_TRNS":
                                bk = str(base[r][c]) if (r < len(base) and c < len(base[r])) else ""
                                ko_match = next((ko for ko in vil.get("key_override", []) if ko.get("trigger") == str(k)), None) if os_it else None
                                if ko_match:
                                    repl = str(ko_match["replacement"])
                                    out_ch = IT_OS_KEY_LABELS.get(repl, repl)
                                    parts.append(f"| {describe_position(r, c, base)} (Layer 0: `{fmt_key(bk, os_it=os_it)}`) | `{k}` → {md_code(out_ch, in_table=True)} (`{repl}`) |")
                                else:
                                    parts.append(f"| {describe_position(r, c, base)} (Layer 0: `{short_qmk(bk)}`) | `{k}` |")
            elif trns_keys > 0:
                parts.append("")
                parts.append("> [!NOTE]\n> **Legend:** `·` = `KC_TRNS` (passes through the underlying Layer 0 key).")

        encoders = vil.get("encoder_layout", [])
        if li < len(encoders) and encoders[li]:
            parts.append("")
            parts.append(f"**🎛️ Encoders (Layer {li}):** {encoders[li]}")

        if idx_pos < len(active_layers) - 1:
            parts.append("")
            parts.append("---")

    return "\n".join(parts)


def build_keycodes_section(vil: dict[str, Any]) -> str:
    os_it = detect_italian_os_mode(vil)
    if os_it:
        os_note = (
            "> [!NOTE]\n"
            "> **OS keyboard layout:** QMK keycode names (`KC_SCOLON`, `KC_LBRACKET`, etc.) always refer to **US ANSI** physical scancodes. "
            "When the host OS uses an **Italian (`it`)** layout, those scancodes produce the corresponding Italian characters/accents — which this configuration accounts for via direct keycodes and Key Overrides."
        )
    else:
        os_note = (
            "> [!NOTE]\n"
            "> **OS keyboard layout:** QMK keycode names (`KC_SCOLON`, `KC_LBRACKET`, etc.) always refer to **US ANSI** physical scancodes. "
            "If your host OS uses a non-US layout, you can customize your personal `.vil` file with direct keycodes, macros, or Key Overrides — `make guides` (or the automatic watcher) will adapt your guide automatically."
        )
    return f"""- **`KC_TRNS`** *(Transparent)*: falls through to the key on the underlying active layer.
- **`KC_NO`**: disables the key completely (sends nothing).
- **`MO(n)`** *(Momentary)*: activates layer `n` only while the key is held down.
- **`TG(n)`** *(Toggle)*: toggles layer `n` on/off with each press.
- **`LT(n, KC_...)`** *(Layer-Tap)*: sends `KC_...` on tap; activates layer `n` while held.
- **`LM(n, MOD_...)`** *(Layer-Mod)*: activates layer `n` while simultaneously holding the given modifier(s).

{os_note}"""


def build_settings_section(vil: dict[str, Any]) -> str:
    settings = vil.get("settings", {})
    rows = [
        "| ID (`qsid`) | Vial Category | Setting | Current value | Notes |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    known_ids = {item[0] for item in SETTINGS_META}
    for qsid, cat, name, unit, note in SETTINGS_META:
        if qsid in settings:
            val = f"`{settings[qsid]}`{unit}"
            rows.append(f"| `\"{qsid}\"` | {cat} | {name} | {val} | {note} |")
    for qsid, raw_val in settings.items():
        if qsid not in known_ids:
            rows.append(f"| `\"{qsid}\"` | Other | Setting `{qsid}` | `{raw_val}` | — |")
    return "\n".join(rows)


def build_related_guides_section(vil: dict[str, Any], vil_path: Path, repo_root: Path) -> str:
    """Links cleanly to the dedicated flashing/prerequisites and ergonomics guides."""
    guide_dir = vil_path.resolve().parent
    docs_dir = (repo_root / "docs").resolve()
    rel_flashing = Path(os.path.relpath(docs_dir / "FLASHING.md", guide_dir)).as_posix()
    rel_ergonomics = Path(os.path.relpath(docs_dir / "ERGONOMICS.md", guide_dir)).as_posix()

    try:
        rel_vil = vil_path.resolve().relative_to(repo_root.resolve()).as_posix()
    except ValueError:
        rel_vil = vil_path.name

    uid = vil.get("uid")
    is_example = is_example_vil(vil_path, repo_root)
    force_flag = " --force" if (is_example or uid == 0) else ""
    uid_text = f"`{uid}` *(example template placeholder — copy into `keyboards/<your-keyboard>/` and set your keyboard's UID, or pass `--force`)*" if uid == 0 else f"`{uid}`"

    make_force = " FORCE=1" if (is_example or uid == 0) else ""
    return f"""- 🚀 **[Flashing, Prerequisites & Cross-Platform Setup ({rel_flashing})]({rel_flashing})** — step-by-step installation of Python 3, `hidapi`, and OS permissions on **Linux, macOS, and Windows**, plus `Makefile` targets, CLI options, and automatic watcher setup.
  - **File UID:** {uid_text}
  - **Quick flash command:** `make flash VIL={rel_vil}{make_force}` *(preview first with `make dry-run VIL={rel_vil}`; without `make`: `python3 src/flash_vil.py {rel_vil}{force_flag}`)*
- 🖐️ **[Ergonomics, Body Posture & Efficient Finger Placement ({rel_ergonomics})]({rel_ergonomics})** — desk posture, wrist alignment, split spacing/tenting, finger-to-column map, and speed tips."""


def replace_marked_block(doc: str, tag: str, content: str) -> tuple[str, bool]:
    start_marker = f"<!-- vial-auto:{tag}:start -->"
    end_marker = f"<!-- vial-auto:{tag}:end -->"
    pattern = re.compile(rf"{re.escape(start_marker)}\n(?:.*?\n)?{re.escape(end_marker)}", re.S)
    replacement = f"{start_marker}\n{content}\n{end_marker}"
    if pattern.search(doc):
        return pattern.sub(lambda _: replacement, doc, count=1), True
    return doc, False


def generate_full_document(vil: dict[str, Any], vil_path: Path, vil_text: str, repo_root: Path) -> str:
    vil_name = vil_path.name
    layout = vil["layout"]
    rows_n = len(layout[0])
    cols_n = max((len(r) for r in layout[0]), default=0)
    has_absent = any(k == -1 for row in layout[0] for k in row)

    line_map = find_vil_section_lines(vil_text)
    index_md = build_index_section(vil, line_map)
    layers_md = build_layers_section(vil, line_map, vil_name=vil_name)
    keycodes_md = build_keycodes_section(vil)
    related_md = build_related_guides_section(vil, vil_path, repo_root)

    template_tip = ""
    if is_example_vil(vil_path, repo_root):
        base_stem = vil_name[: -len(".example.vil")] if vil_name.endswith(".example.vil") else vil_path.stem
        personal_name = f"{base_stem}.vil"
        personal_guide = f"{base_stem}_guide.md"
        template_tip = (
            "\n> [!TIP]\n"
            f"> **Example template:** `{vil_name}` is a clean baseline configuration tracked in Git. "
            f"Copy it into your own subfolder under `keyboards/` (for example `keyboards/{base_stem}/{personal_name}`, ignored by Git) — "
            f"with the file watcher enabled, your personal `keyboards/{base_stem}/{personal_guide}` will be created and kept in sync automatically.\n"
        )

    caution_block = ""
    if has_absent:
        caution_block = (
            f"\n> [!CAUTION]\n"
            f"> **Never remove or alter `-1` placeholders** in `{vil_name}` — they represent absent matrix positions in the `{rows_n}×{cols_n}` layout and keep row/column alignment valid for Vial.\n"
        )

    settings_section = ""
    if vil.get("settings"):
        settings_md = build_settings_section(vil)
        settings_rng = line_map.get("settings", "").strip("`")
        settings_hdr = f"## ⚙️ Meaning of `settings` (lines `{settings_rng}`)" if settings_rng else "## ⚙️ Meaning of `settings`"
        settings_section = f"""
---

{settings_hdr}

<!-- vial-auto:settings:start -->
{settings_md}
<!-- vial-auto:settings:end -->
"""

    return f"""# ⌨️ Keymap Guide for `{vil_name}`
{template_tip}
The file [{vil_name}]({vil_name}) is a **Vial** export in standard **JSON** format (`{rows_n}×{cols_n}` matrix, {len(layout)} layers).
{caution_block}
---

## 🔗 Related Guides

<!-- vial-auto:related:start -->
{related_md}
<!-- vial-auto:related:end -->

---

## 📑 Section Index in `{vil_name}`

<!-- vial-auto:index:start -->
{index_md}
<!-- vial-auto:index:end -->

---

## 🗺️ Active Layer Maps

<!-- vial-auto:layers:start -->
{layers_md}
<!-- vial-auto:layers:end -->

---

## 🔧 Useful QMK Keycodes for Editing the Keymap

<!-- vial-auto:keycodes:start -->
{keycodes_md}
<!-- vial-auto:keycodes:end -->
{settings_section}"""


def update_markdown(existing: str | None, vil: dict[str, Any], vil_path: Path, vil_text: str, repo_root: Path) -> str:
    vil_name = vil_path.name
    line_map = find_vil_section_lines(vil_text)
    required_tags = ["related", "index", "layers", "keycodes"]
    if vil.get("settings"):
        required_tags.append("settings")

    if existing and all(f"<!-- vial-auto:{tag}:start -->" in existing for tag in required_tags):
        updated = existing
        blocks = {
            "related": build_related_guides_section(vil, vil_path, repo_root),
            "index": build_index_section(vil, line_map),
            "layers": build_layers_section(vil, line_map, vil_name=vil_name),
            "keycodes": build_keycodes_section(vil),
        }
        if vil.get("settings"):
            blocks["settings"] = build_settings_section(vil)

        all_ok = True
        for tag, content in blocks.items():
            updated, ok = replace_marked_block(updated, tag, content)
            all_ok = all_ok and ok

        settings_rng = line_map.get("settings", "").strip("`")
        if settings_rng:
            updated = re.sub(
                r"## (?:⚙️ )?Meaning of `settings`(?: \(lines `[^`]+`\))?",
                f"## ⚙️ Meaning of `settings` (lines `{settings_rng}`)",
                updated,
            )
        if all_ok:
            return updated

    return generate_full_document(vil, vil_path, vil_text, repo_root)


def sync_single_vil(
    vil_path: Path,
    output_path: Path | None,
    *,
    repo_root: Path,
    check: bool = False,
    dry_run: bool = False,
    out: TermStyle,
    err: TermStyle,
) -> int:
    """Synchronizes a single `.vil` file with its corresponding Markdown guide."""
    if not vil_path.exists():
        print(f"❌ {err.red('ERROR:')} File '{vil_path}' not found.", file=sys.stderr, flush=True)
        return 2

    target_md = output_path or guide_path_for_vil(vil_path)

    try:
        vil_text = vil_path.read_text(encoding="utf-8")
        vil = json.loads(vil_text)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"❌ {err.red('ERROR:')} Failed to parse '{vil_path}': {exc}", file=sys.stderr, flush=True)
        return 2

    if "layout" not in vil or not isinstance(vil["layout"], list) or not vil["layout"]:
        print(f"❌ {err.red('ERROR:')} '{vil_path}' does not contain a valid Vial `layout`.", file=sys.stderr, flush=True)
        return 2

    existing = target_md.read_text(encoding="utf-8") if target_md.exists() else None
    new_doc = update_markdown(existing, vil, vil_path, vil_text, repo_root)

    try:
        disp_md = str(target_md.resolve().relative_to(repo_root.resolve()))
        disp_vil = str(vil_path.resolve().relative_to(repo_root.resolve()))
    except ValueError:
        disp_md, disp_vil = str(target_md), str(vil_path)

    if existing == new_doc:
        print(f"✅ {out.green('OK:')} {out.bold(disp_md)} is already up to date with {out.bold(disp_vil)}.", flush=True)
        return 0

    if check:
        state_lbl = "MISSING" if existing is None else "OUT OF DATE"
        print(
            f"⚠️  {out.yellow('WARNING:')} {out.bold(disp_md)} is {out.yellow(state_lbl)} with {out.bold(disp_vil)}. "
            f"Run `{out.cyan('make guides')}` to update it.",
            flush=True,
        )
        return 1

    active = [i for i, lay in enumerate(vil["layout"]) if is_layer_active(lay)]
    if dry_run:
        verb = "create" if existing is None else "update"
        print(f"🔍 {out.cyan('DRY-RUN:')} Would {verb} {out.bold(disp_md)} from {out.bold(disp_vil)} (active layers: {active}).", flush=True)
        return 0

    target_md.write_text(new_doc, encoding="utf-8")
    action_lbl = "CREATED" if existing is None else "UPDATED"
    print(f"✅ {out.green(action_lbl + ':')} {out.bold(disp_md)} regenerated from {out.bold(disp_vil)} (active layers: {active}).", flush=True)
    return 0


class LinuxInotifyWatcher:
    """Zero-dependency recursive Linux inotify directory watcher using libc via ctypes."""

    _HEADER_FMT = "iIII"
    _HEADER_SIZE = struct.calcsize(_HEADER_FMT)

    def __init__(self, root_dir: Path):
        if not sys.platform.startswith("linux"):
            raise OSError("inotify is Linux-only")
        libc_name = ctypes.util.find_library("c") or "libc.so.6"
        self._libc = ctypes.CDLL(libc_name, use_errno=True)
        self._libc.inotify_init1.argtypes = [ctypes.c_int]
        self._libc.inotify_init1.restype = ctypes.c_int
        self._libc.inotify_add_watch.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_uint32]
        self._libc.inotify_add_watch.restype = ctypes.c_int

        self.fd = self._libc.inotify_init1(IN_NONBLOCK | IN_CLOEXEC)
        if self.fd < 0:
            code = ctypes.get_errno()
            raise OSError(code, os.strerror(code))

        self.wd_to_dir: dict[int, Path] = {}
        self.dir_to_wd: dict[Path, int] = {}
        for d in iter_watch_dirs(root_dir):
            self.add_dir(d)
        if not self.wd_to_dir:
            self.close()
            raise OSError("Failed to add any inotify watches")

    def add_dir(self, directory: Path) -> None:
        resolved = directory.resolve()
        if resolved in self.dir_to_wd or not resolved.is_dir():
            return
        wd = self._libc.inotify_add_watch(self.fd, os.fsencode(str(resolved)), IN_WATCH_MASK)
        if wd >= 0:
            self.wd_to_dir[wd] = resolved
            self.dir_to_wd[resolved] = wd

    def read_events(self, timeout: float) -> list[Path]:
        """Waits up to `timeout` seconds and returns touched file paths (auto-watching new dirs)."""
        ready, _, _ = select.select([self.fd], [], [], max(0.0, timeout))
        if not ready:
            return []
        try:
            buf = os.read(self.fd, 65536)
        except BlockingIOError:
            return []
        except OSError as exc:
            if exc.errno in (errno.EAGAIN, errno.EINTR):
                return []
            raise

        touched: list[Path] = []
        offset = 0
        while offset + self._HEADER_SIZE <= len(buf):
            wd, mask, _cookie, length = struct.unpack_from(self._HEADER_FMT, buf, offset)
            offset += self._HEADER_SIZE
            raw_name = b""
            if length > 0 and offset + length <= len(buf):
                raw_name = buf[offset : offset + length].split(b"\x00", 1)[0]
            offset += length

            parent = self.wd_to_dir.get(wd)
            if parent is None or not raw_name:
                continue
            name = os.fsdecode(raw_name)
            if name.startswith(".") or name in IGNORED_DIRS:
                continue
            full_path = parent / name
            if mask & IN_ISDIR:
                for sub in iter_watch_dirs(full_path):
                    self.add_dir(sub)
                    for vp in sub.glob("*.vil"):
                        if vp.is_file() and not vp.name.startswith("."):
                            touched.append(vp)
            else:
                touched.append(full_path)
        return touched

    def close(self) -> None:
        if self.fd >= 0:
            try:
                os.close(self.fd)
            finally:
                self.fd = -1


def watch_vil_directory(
    watch_dir: Path,
    *,
    repo_root: Path,
    single_vil: Path | None = None,
    single_output: Path | None = None,
    debounce: float = 0.25,
    poll_interval: float = 1.0,
    initial_sync: bool = True,
    out: TermStyle,
    err: TermStyle,
) -> int:
    """Recursively watches `watch_dir` for `.vil` creation/modification and updates guides."""
    watch_dir = watch_dir.resolve()
    target_path = single_vil.resolve() if single_vil else None

    stop_requested = False

    def _handle_stop(_signum: int, _frame: Any) -> None:
        nonlocal stop_requested
        stop_requested = True

    signal.signal(signal.SIGINT, _handle_stop)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, _handle_stop)

    def _matches(p: Path) -> bool:
        if p.name.startswith(".") or not p.name.endswith(".vil"):
            return False
        if target_path is not None:
            return p.resolve() == target_path
        return True

    def _process(vil_path: Path, retries: dict[Path, int], pending: dict[Path, float]) -> None:
        if not vil_path.exists():
            return
        try:
            json.loads(vil_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            count = retries.get(vil_path, 0)
            if count < 2:
                retries[vil_path] = count + 1
                pending[vil_path] = time.monotonic() + max(0.35, debounce)
                return
            retries.pop(vil_path, None)
            print(f"⚠️  {err.yellow('SKIP:')} Waiting for valid JSON in '{vil_path.name}': {exc}", file=sys.stderr, flush=True)
            return

        retries.pop(vil_path, None)
        out_path = single_output if (target_path and vil_path.resolve() == target_path) else None
        sync_single_vil(vil_path, out_path, repo_root=repo_root, out=out, err=err)

    if initial_sync:
        targets = [target_path] if (target_path and target_path.exists()) else discover_vil_files(watch_dir)
        for vp in targets:
            out_path = single_output if (target_path and vp.resolve() == target_path) else None
            sync_single_vil(vp, out_path, repo_root=repo_root, out=out, err=err)

    watcher: LinuxInotifyWatcher | None = None
    try:
        watcher = LinuxInotifyWatcher(watch_dir)
        backend = f"inotify, {len(watcher.wd_to_dir)} dirs"
    except OSError:
        backend = f"polling every {poll_interval:.1f}s"

    scope_desc = target_path.name if target_path else "**/*.vil"
    print(
        f"👀 {out.cyan('WATCHING:')} {out.bold(str(watch_dir))} for {out.bold(scope_desc)} "
        f"({backend}; press Ctrl+C to stop).",
        flush=True,
    )

    pending: dict[Path, float] = {}
    retries: dict[Path, int] = {}

    try:
        if watcher is not None:
            while not stop_requested:
                now = time.monotonic()
                timeout = max(0.05, min(0.5, min(pending.values()) - now)) if pending else 0.5
                try:
                    touched = watcher.read_events(timeout)
                except OSError as exc:
                    if exc.errno == errno.EINTR:
                        continue
                    raise
                event_now = time.monotonic()
                for p in touched:
                    if _matches(p):
                        pending[p] = event_now + debounce
                        retries.pop(p, None)

                check_now = time.monotonic()
                for p in sorted(p for p, ts in list(pending.items()) if check_now >= ts):
                    pending.pop(p, None)
                    _process(p, retries, pending)
        else:
            def _snapshot() -> dict[Path, tuple[int, int]]:
                snap: dict[Path, tuple[int, int]] = {}
                for p in discover_vil_files(watch_dir):
                    if _matches(p):
                        try:
                            st = p.stat()
                            snap[p] = (st.st_mtime_ns, st.st_size)
                        except OSError:
                            pass
                return snap

            last_snap = _snapshot()
            while not stop_requested:
                time.sleep(min(0.25, poll_interval) if pending else poll_interval)
                if stop_requested:
                    break
                cur_snap = _snapshot()
                now = time.monotonic()
                for p, sig in cur_snap.items():
                    if last_snap.get(p) != sig:
                        pending[p] = now + debounce
                        retries.pop(p, None)
                last_snap = cur_snap

                for p in sorted(p for p, ts in list(pending.items()) if now >= ts):
                    pending.pop(p, None)
                    _process(p, retries, pending)
    finally:
        if watcher is not None:
            watcher.close()

    print(f"🛑 {out.cyan('STOPPED:')} Guide watcher exited cleanly.", flush=True)
    return 0


def _systemd_unit_path(name: str = SERVICE_NAME) -> Path:
    xdg_config = os.environ.get("XDG_CONFIG_HOME")
    base = Path(xdg_config) if xdg_config else Path.home() / ".config"
    return base / "systemd" / "user" / name


def _run_systemctl(*args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["systemctl", "--user", *args],
        text=True,
        capture_output=True,
        check=check,
    )


def install_systemd_service(watch_dir: Path, out: TermStyle, err: TermStyle) -> int:
    if not sys.platform.startswith("linux"):
        print(
            f"ℹ️  {err.yellow('INFO:')} `--install-service` is for Linux systemd. "
            "On macOS/Windows, run `make watch` (or `python3 src/update_guide.py --watch`; see `docs/FLASHING.md` for background launch tips).",
            file=sys.stderr,
        )
        return 1

    # Clean up legacy service name if previously installed
    legacy_unit = _systemd_unit_path(LEGACY_SERVICE_NAME)
    if legacy_unit.exists():
        _run_systemctl("disable", "--now", LEGACY_SERVICE_NAME, check=False)
        legacy_unit.unlink(missing_ok=True)
        print(f"🧹 {out.cyan('MIGRATED:')} Removed legacy {LEGACY_SERVICE_NAME}.")

    unit_path = _systemd_unit_path()
    script_path = Path(__file__).resolve()
    python_exe = Path(sys.executable).resolve()
    watch_dir = watch_dir.resolve()

    unit_content = f"""[Unit]
Description=Vial Keymap Guide Auto-Updater
After=default.target

[Service]
Type=simple
WorkingDirectory={watch_dir}
Environment=PYTHONUNBUFFERED=1
ExecStart={python_exe} {script_path} --watch --watch-dir {watch_dir} --no-color
Restart=on-failure
RestartSec=3

[Install]
WantedBy=default.target
"""
    unit_path.parent.mkdir(parents=True, exist_ok=True)
    unit_path.write_text(unit_content, encoding="utf-8")
    print(f"📝 {out.cyan('WROTE:')} {out.bold(str(unit_path))}")

    try:
        _run_systemctl("daemon-reload")
        _run_systemctl("enable", "--now", SERVICE_NAME)
        _run_systemctl("restart", SERVICE_NAME)
    except FileNotFoundError:
        print(f"❌ {err.red('ERROR:')} `systemctl` not found on this system.", file=sys.stderr)
        return 1
    except subprocess.CalledProcessError as exc:
        msg = (exc.stderr or exc.stdout or str(exc)).strip()
        print(f"❌ {err.red('ERROR:')} Failed to enable/start {SERVICE_NAME}: {msg}", file=sys.stderr)
        return 1

    print(f"✅ {out.green('ACTIVE:')} {out.bold(SERVICE_NAME)} is enabled and watching {out.bold(str(watch_dir))}.")
    print(f"ℹ️  {out.dim('Logs:')} journalctl --user -u {SERVICE_NAME} -f")
    return 0


def uninstall_systemd_service(out: TermStyle, err: TermStyle) -> int:
    for svc in (SERVICE_NAME, LEGACY_SERVICE_NAME):
        unit_path = _systemd_unit_path(svc)
        try:
            _run_systemctl("disable", "--now", svc, check=False)
        except FileNotFoundError:
            print(f"❌ {err.red('ERROR:')} `systemctl` not found on this system.", file=sys.stderr)
            return 1
        if unit_path.exists():
            unit_path.unlink()
            print(f"🗑️  {out.cyan('REMOVED:')} {out.bold(str(unit_path))}")

    _run_systemctl("daemon-reload", check=False)
    print(f"✅ {out.green('UNINSTALLED:')} {out.bold(SERVICE_NAME)} disabled and removed.")
    return 0


def status_systemd_service(out: TermStyle, err: TermStyle) -> int:
    unit_path = _systemd_unit_path()
    if not unit_path.exists():
        print(f"ℹ️  {out.yellow('NOT INSTALLED:')} {unit_path} does not exist. Run `{out.cyan('make install-watcher')}` to install it.")
        return 1
    try:
        res = _run_systemctl("status", SERVICE_NAME, "--no-pager", check=False)
    except FileNotFoundError:
        print(f"❌ {err.red('ERROR:')} `systemctl` not found on this system.", file=sys.stderr)
        return 1
    if res.stdout:
        print(res.stdout.rstrip())
    if res.stderr:
        print(res.stderr.rstrip(), file=sys.stderr)
    return res.returncode


def main(argv: list[str] | None = None) -> int:
    script_dir = Path(__file__).resolve().parent
    repo_root = script_dir.parent if script_dir.name == "src" else script_dir
    parser = argparse.ArgumentParser(
        description="Generate/update Markdown keymap guides for any Vial (.vil) keyboard configuration."
    )
    parser.add_argument("vil_pos", nargs="?", type=Path, help="Optional path to a specific .vil file (default: all *.vil files recursively)")
    parser.add_argument("--vil", type=Path, help="Explicit path to a specific .vil file")
    parser.add_argument("--output", "-o", type=Path, help="Explicit path to the Markdown guide (only with a single .vil file)")
    parser.add_argument("--layer", type=int, help="Print the ASCII diagram for the specified layer to stdout and exit")
    parser.add_argument("--check", action="store_true", help="Check whether guides are up to date without modifying files (exit 1 if outdated)")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be created/updated without writing to disk")
    parser.add_argument("-w", "--watch", action="store_true", help="Recursively watch for creation/modification of .vil files and update guides automatically")
    parser.add_argument("--watch-dir", type=Path, help="Root directory to scan/watch (default: repository root)")
    parser.add_argument("--debounce", type=float, default=0.25, help="Debounce delay in seconds for --watch mode (default: 0.25)")
    parser.add_argument("--poll-interval", type=float, default=1.0, help="Fallback polling interval in seconds on macOS/Windows (default: 1.0)")
    parser.add_argument("--no-initial-sync", action="store_true", help="Skip syncing existing .vil files when starting --watch")
    parser.add_argument("--install-service", action="store_true", help="Install and start the Linux systemd user service for automatic guide updates")
    parser.add_argument("--uninstall-service", action="store_true", help="Stop, disable, and remove the Linux systemd user service")
    parser.add_argument("--service-status", action="store_true", help="Show status of the Linux systemd user service")
    parser.add_argument("--no-color", action="store_true", help="Disable ANSI color output")
    args = parser.parse_args(argv)

    out = make_style(sys.stdout, no_color=args.no_color)
    err = make_style(sys.stderr, no_color=args.no_color)

    vil_arg = args.vil or args.vil_pos
    watch_dir = args.watch_dir or (vil_arg.resolve().parent if vil_arg else repo_root)

    if args.install_service:
        return install_systemd_service(watch_dir, out=out, err=err)
    if args.uninstall_service:
        return uninstall_systemd_service(out=out, err=err)
    if args.service_status:
        return status_systemd_service(out=out, err=err)

    if args.watch:
        return watch_vil_directory(
            watch_dir,
            repo_root=repo_root,
            single_vil=vil_arg.resolve() if vil_arg else None,
            single_output=args.output.resolve() if args.output else None,
            debounce=args.debounce,
            poll_interval=args.poll_interval,
            initial_sync=not args.no_initial_sync,
            out=out,
            err=err,
        )

    if args.layer is not None:
        if vil_arg is None:
            all_vils = discover_vil_files(repo_root)
            personal = [p for p in all_vils if not is_example_vil(p, repo_root)]
            vil_arg = personal[0] if personal else (all_vils[0] if all_vils else None)
        if vil_arg is None or not vil_arg.exists():
            print(f"❌ {err.red('ERROR:')} No .vil file found. Pass a path explicitly.", file=sys.stderr)
            return 2
        vil = json.loads(vil_arg.read_text(encoding="utf-8"))
        layout = vil["layout"]
        if not (0 <= args.layer < len(layout)):
            print(f"❌ {err.red('ERROR:')} Invalid layer {args.layer} (expected 0..{len(layout)-1}).", file=sys.stderr)
            return 2
        print(render_keyboard_diagram(layout[args.layer], os_it=detect_italian_os_mode(vil)))
        return 0

    if vil_arg is not None:
        return sync_single_vil(vil_arg, args.output, repo_root=repo_root, check=args.check, dry_run=args.dry_run, out=out, err=err)

    targets = discover_vil_files(watch_dir)
    if not targets:
        print(f"⚠️  {err.yellow('WARNING:')} No .vil files found under '{watch_dir}'.", file=sys.stderr)
        return 2
    if args.output is not None and len(targets) > 1:
        print(f"❌ {err.red('ERROR:')} --output can only be used when updating a single .vil file.", file=sys.stderr)
        return 2

    worst_rc = 0
    for vp in targets:
        rc = sync_single_vil(
            vp,
            args.output if len(targets) == 1 else None,
            repo_root=repo_root,
            check=args.check,
            dry_run=args.dry_run,
            out=out,
            err=err,
        )
        worst_rc = max(worst_rc, rc)
    return worst_rc


if __name__ == "__main__":
    raise SystemExit(main())
