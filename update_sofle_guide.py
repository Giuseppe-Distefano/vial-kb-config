#!/usr/bin/env python3
"""Automatically updates sofle_guide.md from sofle.vil.

Generates accurate visual ASCII maps of the Sofle keyboard for all active layers,
layer diffs relative to Layer 0, coordinate/accent tables, a section index with
real line numbers, and up-to-date `settings` values.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any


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

# Shifted US ANSI symbol mapping
SHIFTED_US_SYMBOLS: dict[str, str] = {
    "KC_1": "!",
    "KC_2": "@",
    "KC_3": "#",
    "KC_4": "$",
    "KC_5": "%",
    "KC_6": "^",
    "KC_7": "&",
    "KC_8": "*",
    "KC_9": "(",
    "KC_0": ")",
    "KC_GRAVE": "~",
    "KC_GRV": "~",
    "KC_MINUS": "_",
    "KC_MINS": "_",
    "KC_EQUAL": "+",
    "KC_EQL": "+",
    "KC_LBRACKET": "{",
    "KC_LBRC": "{",
    "KC_RBRACKET": "}",
    "KC_RBRC": "}",
    "KC_BSLASH": "|",
    "KC_BSLS": "|",
    "KC_SCOLON": ":",
    "KC_SCLN": ":",
    "KC_QUOTE": '"',
    "KC_QUOT": '"',
    "KC_COMMA": "<",
    "KC_COMM": "<",
    "KC_DOT": ">",
    "KC_SLASH": "?",
    "KC_SLSH": "?",
}

# Keycode -> resulting character on Linux with an Italian (`it`) OS layout
IT_OS_KEY_LABELS: dict[str, str] = {
    "KC_GRAVE": "\\",
    "KC_GRV": "\\",
    "KC_MINUS": "'",
    "KC_MINS": "'",
    "KC_SLASH": "-",
    "KC_SLSH": "-",
    "KC_RBRACKET": "+",
    "KC_RBRC": "+",
    "KC_LBRACKET": "è",
    "KC_LBRC": "è",
    "KC_SCOLON": "ò",
    "KC_SCLN": "ò",
    "KC_QUOTE": "à",
    "KC_QUOT": "à",
    "KC_EQUAL": "ì",
    "KC_EQL": "ì",
    "KC_BSLASH": "ù",
    "KC_BSLS": "ù",
    "KC_NONUS_BSLASH": "<",
    "KC_NUBS": "<",
    "LSFT(KC_COMMA)": ";",
    "LSFT(KC_COMM)": ";",
    "LSFT(KC_DOT)": ":",
    "LSFT(KC_7)": "/",
    "LSFT(KC_MINUS)": "?",
    "LSFT(KC_MINS)": "?",
    "LSFT(KC_GRAVE)": "|",
    "LSFT(KC_GRV)": "|",
    "LSFT(KC_SLASH)": "_",
    "LSFT(KC_SLSH)": "_",
    "LSFT(KC_8)": "(",
    "LSFT(KC_9)": ")",
    "LSFT(KC_0)": "=",
    "LSFT(KC_6)": "&",
    "LSFT(KC_EQUAL)": "^",
    "LSFT(KC_EQL)": "^",
    "LSFT(KC_RBRACKET)": "*",
    "LSFT(KC_RBRC)": "*",
    "LSFT(KC_2)": '"',
    "LSFT(KC_3)": "£",
    "LSFT(KC_NONUS_BSLASH)": ">",
    "LSFT(KC_NUBS)": ">",
    "RALT(KC_8)": "[",
    "RALT(KC_9)": "]",
    "RALT(KC_7)": "{",
    "RALT(KC_0)": "}",
    "RALT(KC_SCOLON)": "@",
    "RALT(KC_SCLN)": "@",
    "RALT(KC_QUOTE)": "#",
    "RALT(KC_QUOT)": "#",
    "RALT(KC_MINUS)": "`",
    "RALT(KC_MINS)": "`",
    "RALT(KC_EQUAL)": "~",
    "RALT(KC_EQL)": "~",
    "RALT(KC_E)": "€",
}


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


# US ANSI keycode -> (Italian OS char, Italian OS shifted char, US OS char)
US_TO_IT: dict[str, tuple[str, str, str]] = {
    "KC_LBRACKET": ("è", "é", "["),
    "KC_LBRC": ("è", "é", "["),
    "KC_RBRACKET": ("+", "*", "]"),
    "KC_RBRC": ("+", "*", "]"),
    "KC_SCOLON": ("ò", "ç", ";"),
    "KC_SCLN": ("ò", "ç", ";"),
    "KC_QUOTE": ("à", "°", "'"),
    "KC_QUOT": ("à", "°", "'"),
    "KC_BSLASH": ("ù", "§", "\\"),
    "KC_BSLS": ("ù", "§", "\\"),
    "KC_EQUAL": ("ì", "^", "="),
    "KC_EQL": ("ì", "^", "="),
    "KC_MINUS": ("'", "?", "-"),
    "KC_MINS": ("'", "?", "-"),
    "KC_SLASH": ("-", "_", "/"),
    "KC_SLSH": ("-", "_", "/"),
    "KC_GRAVE": ("\\", "|", "`"),
    "KC_GRV": ("\\", "|", "`"),
}

# Human-readable labels for markdown tables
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


GRAVE_ACCENTS: dict[str, str] = {
    "KC_A": "à",
    "KC_E": "è",
    "KC_I": "ì",
    "KC_O": "ò",
    "KC_U": "ù",
}

ACUTE_ACCENTS: dict[str, str] = {
    "KC_A": "á",
    "KC_E": "é",
    "KC_I": "í",
    "KC_O": "ó",
    "KC_U": "ú",
}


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
    seq_desc = " → ".join(
        f"`{a[0]}({' + '.join(str(x) for x in a[1:])})`"
        for a in actions
    )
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
    """Returns a compact label (at most 5 chars) for the ASCII diagram."""
    if os_it and keycode in IT_OS_KEY_LABELS:
        return IT_OS_KEY_LABELS[keycode]
    if keycode in KEY_LABELS:
        return KEY_LABELS[keycode]

    # Layer mod: LM(n, MOD_LSFT) -> LSHFT / LM3
    m_lm = re.fullmatch(r"LM\((\d+),\s*(.+)\)", keycode)
    if m_lm:
        if "LSFT" in m_lm.group(2):
            return "LSHFT"
        if "RSFT" in m_lm.group(2):
            return "RSHFT"
        return f"LM{m_lm.group(1)}"[:5]

    # Layer tap: LT(n, KC_...) -> Ln:X
    m = re.fullmatch(r"LT\((\d+),\s*(.+)\)", keycode)
    if m:
        layer_n, inner = m.group(1), fmt_key(m.group(2))
        cand = f"L{layer_n}:{inner}"
        return cand[:5]

    # Mod tap: LSFT_T(KC_A), LCTL_T(KC_ESC), etc.
    m = re.fullmatch(r"([LR]?(?:SFT|CTL|ALT|GUI))_T\((.+)\)", keycode)
    if m:
        mod_short = m.group(1).replace("SFT", "S").replace("CTL", "C").replace("ALT", "A").replace("GUI", "G")
        inner = fmt_key(m.group(2))
        cand = f"{mod_short}:{inner}"
        return cand[:5]

    # Direct shifted symbols: LSFT(KC_MINUS) -> _, LSFT(KC_3) -> #, etc.
    m_shift = re.fullmatch(r"(?:LSFT|RSFT|S)\((.+)\)", keycode)
    if m_shift and m_shift.group(1) in SHIFTED_US_SYMBOLS:
        return SHIFTED_US_SYMBOLS[m_shift.group(1)]

    # Combined modifiers: LCTL(KC_C), C(KC_C), etc.
    m = re.fullmatch(r"(LCTL|LALT|LGUI|LSFT|RCTL|RALT|RGUI|RSFT|C|S|A|G)\((.+)\)", keycode)
    if m:
        mod_map = {
            "LCTL": "C", "RCTL": "RC", "C": "C",
            "LSFT": "S", "RSFT": "RS", "S": "S",
            "LALT": "A", "RALT": "RA", "A": "A",
            "LGUI": "G", "RGUI": "RG", "G": "G",
        }
        cand = f"{mod_map[m.group(1)]}+{fmt_key(m.group(2))}"
        return cand[:5]

    if keycode.startswith("KC_KP_"):
        return ("KP" + keycode[6:])[:5]
    if keycode.startswith("KC_"):
        return keycode[3:8]
    return keycode[:5]


def short_qmk(keycode: str) -> str:
    """Short QMK name without the KC_ prefix."""
    return keycode[3:] if keycode.startswith("KC_") else keycode


def format_diff_target(keycode: str, os_it: bool = False) -> str:
    """Formats the target keycode in Markdown for layer difference lists."""
    if os_it and keycode in IT_OS_KEY_LABELS:
        sym = IT_OS_KEY_LABELS[keycode]
        sym_md = "`` ` ``" if sym == "`" else f"`{sym}`"
        return f"**{sym_md}** (`{keycode}`)"
    m_shift = re.fullmatch(r"(?:LSFT|RSFT|S)\((.+)\)", keycode)
    if m_shift and m_shift.group(1) in SHIFTED_US_SYMBOLS:
        sym = SHIFTED_US_SYMBOLS[m_shift.group(1)]
        sym_md = "`` ` ``" if sym == "`" else f"`{sym}`"
        return f"**{sym_md}** (`{keycode}`)"
    if keycode in ("KC_MINUS", "KC_EQUAL", "KC_GRAVE"):
        sym = KEY_LABELS[keycode]
        sym_md = "`` ` ``" if sym == "`" else f"`{sym}`"
        return f"**{sym_md}** (`{keycode}`)"
    return f"**`{short_qmk(keycode)}`**"


def render_sofle_diagram(layer: list[list[Any]], overrides: dict[tuple[int, int], str] | None = None, os_it: bool = False) -> str:
    """Draws an accurate ASCII diagram of the Sofle (6+1 columns x 4 rows + 5 thumb keys per side)."""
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


def is_layer_active(layer: list[list[Any]]) -> bool:
    for row in layer:
        for k in row:
            if k != -1 and k != "KC_TRNS":
                return True
    return False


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


def describe_position(r: int, c: int) -> str:
    row_names = {0: "row 0 (numbers)", 1: "row 1 (top)", 2: "row 2 (home)", 3: "row 3 (bottom)", 4: "row 4 (thumbs)"}
    side = "left" if c < 8 else "right"
    return f"{side}, {row_names[r]}, col {c}"


def find_vil_section_lines(vil_text: str) -> dict[str, str]:
    """Computes actual line ranges for top-level sections in sofle.vil."""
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
        # Locate top-level layer blocks inside "layout": [ ... ]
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
            result[f"layer_{li}"] = f"`{s}–{e}`"

    for key in ("encoder_layout", "macro", "tap_dance", "combo", "key_override", "alt_repeat_key", "settings"):
        start = find_key_line(key)
        if not start:
            continue
        line = lines[start - 1]
        if line.rstrip().endswith(("[]", "[],", "{}", "{},")):
            result[key] = f"`{start}`"
            continue
        open_ch = "{" if "{" in line.split(":", 1)[1] else "["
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


def infer_layer_title_and_summary(
    li: int,
    layer: list[list[Any]],
    base_layer: list[list[Any]],
    vil: dict[str, Any] | None = None,
) -> tuple[str, str]:
    """Generates a human-readable title (with icon) and short summary for a layer."""
    if li == 0:
        return "⌨️ Layer 0 — Base", "Default QWERTY layer + center arrow keys"

    diffs: list[str] = []
    it_accents = 0
    us_intl_accents = 0
    fn_keys = 0
    nav_keys = 0
    for r in range(5):
        for c in range(16):
            k = layer[r][c]
            if k == -1 or k == "KC_TRNS" or k == base_layer[r][c]:
                continue
            diffs.append(str(k))
            if re.fullmatch(r"KC_F\d+", str(k)):
                fn_keys += 1
            if k in ("KC_PGUP", "KC_PGDOWN", "KC_HOME", "KC_END", "KC_UP", "KC_DOWN", "KC_LEFT", "KC_RIGHT"):
                nav_keys += 1
            if base_layer[r][c] in ("KC_A", "KC_E", "KC_I", "KC_O", "KC_U"):
                if k in US_TO_IT:
                    it_accents += 1
                info = resolve_macro_info(vil, str(k))
                if info and info[0]:
                    us_intl_accents += 1

    if us_intl_accents >= 3 and len(diffs) <= 8:
        is_unicode = any(
            (info := resolve_macro_info(vil, str(layer[r][c]))) and "Ctrl+Shift+U" in info[1]
            for r in range(5) for c in range(16)
            if layer[r][c] not in (-1, "KC_TRNS")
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
    has_syms = any(
        k in ("KC_MINUS", "KC_EQUAL", "KC_GRAVE", "LSFT(KC_MINUS)", "LSFT(KC_3)", "KC_SLASH", "LSFT(KC_0)", "RALT(KC_MINUS)", "RALT(KC_E)")
        for row in layer for k in row
    )
    fn_range = "`F1`–`F12`" if has_f12 else "`F1`–`F10`"
    if fn_keys >= 4 and nav_keys >= 2 and has_syms:
        sym_list = r"(`-`, `_`, `=`, `+`, `` ` ``, `~`, `#`, `( )`, `{ }`, `\|`, `:`, `?`, `€`, `£`)" if os_it else r"(`-`, `_`, `=`, `+`, `` ` ``, `~`, `#`, `( )`, `{ }`, `\|`)"
        return f"⚡ Layer {li} — Function, Navigation & Symbols", rf"Function keys ({fn_range}), navigation (`PGUP`, `PGDN`, `HOME`, `END`, `INS`), and symbols {sym_list}"
    if fn_keys >= 4 and nav_keys >= 2:
        return f"⚡ Layer {li} — Function & Navigation", f"Function keys ({fn_range}) and navigation (`PGUP`, `PGDN`, `HOME`, `END`)"
    if fn_keys >= 4:
        return f"⚡ Layer {li} — Function Keys", "Function keys"
    if nav_keys >= 3:
        return f"🧭 Layer {li} — Navigation", "Navigation keys"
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
        title, desc = infer_layer_title_and_summary(li, layout[li], layout[0], vil)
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

    enc_count = sum(1 for e in vil.get("encoder_layout", []) if e)
    mac_count = sum(1 for m in vil.get("macro", []) if m)
    td_count = sum(1 for td in vil.get("tap_dance", []) if any(x != "KC_NO" for x in td[:4]))
    cmb_count = sum(1 for cb in vil.get("combo", []) if any(x != "KC_NO" for x in cb))
    ko_count = sum(1 for ko in vil.get("key_override", []) if ko.get("trigger") != "KC_NO")
    ar_count = len(vil.get("alt_repeat_key", []))

    rows.extend([
        f"| `encoder_layout` | {line_map.get('encoder_layout', '—')} | Rotary encoder actions for each of the {len(layout)} layers ({'empty' if enc_count == 0 else f'{enc_count} configured'}) |",
        f"| `macro` | {line_map.get('macro', '—')} | {len(vil.get('macro', []))} macro slots ({'empty' if mac_count == 0 else f'{mac_count} configured'}) |",
        f"| `tap_dance` | {line_map.get('tap_dance', '—')} | {len(vil.get('tap_dance', []))} Tap Dance slots (`[tap, hold, double_tap, tap_hold, timeout_ms]`{'' if td_count == 0 else f', {td_count} active'}) |",
        f"| `combo` | {line_map.get('combo', '—')} | {len(vil.get('combo', []))} Combo slots (`[key1, key2, key3, key4, output]`{'' if cmb_count == 0 else f', {cmb_count} active'}) |",
        f"| `key_override` | {line_map.get('key_override', '—')} | {len(vil.get('key_override', []))} slots for overriding modifier combinations{'' if ko_count == 0 else f' ({ko_count} active)'} |",
        f"| `alt_repeat_key` | {line_map.get('alt_repeat_key', '—')} | Alt-Repeat Key rules{'' if ar_count == 0 else f' ({ar_count} active)'} |",
        f"| `settings` | {line_map.get('settings', '—')} | QMK/Vial settings (tap-hold timings, combo term, mouse keys, etc.) |",
    ])

    return "\n".join(rows)


def build_layers_section(vil: dict[str, Any], line_map: dict[str, str]) -> str:
    layout = vil["layout"]
    base = layout[0]
    os_it = detect_italian_os_mode(vil)
    parts: list[str] = [
        "The diagrams below reproduce the physical geometry of the **Sofle**: two split halves with **columnar stagger** (middle-finger column highest), **3-key inner columns**, and **5-key thumb clusters** per side with `1.5u` vertical inner thumb keys (`ENTER` and `SPACE` on Layer 0)."
    ]

    active_layers = [i for i, lay in enumerate(layout) if is_layer_active(lay)]

    for idx_pos, li in enumerate(active_layers):
        layer = layout[li]
        title, _ = infer_layer_title_and_summary(li, layer, base, vil)
        rng = line_map.get(f"layer_{li}", "")
        heading = f"### {title} (lines {rng})" if rng else f"### {title}"
        parts.append("")
        parts.append(heading)

        if li == 0:
            activators_summary = []
            for other_li in active_layers[1:]:
                for _, _, _, code in find_layer_activators(layout, other_li):
                    if code not in activators_summary:
                        activators_summary.append(f"`{code}`")
            act_txt = f" The keys {', '.join(activators_summary)} momentarily activate their respective layers while held." if activators_summary else ""
            parts.append(f"Active at keyboard startup.{act_txt}")
            parts.append("")
            parts.append("```text")
            parts.append(render_sofle_diagram(layer, os_it=os_it))
            parts.append("```")
            parts.append("")
            if os_it:
                parts.append(
                    "> [!NOTE]\n"
                    "> **Legend:** `CAPS` = `KC_CAPSLOCK`, `LSHFT` = `KC_LSHIFT`, `BKSP` = `KC_BSPACE`, `DEL` = `KC_DELETE`, `MUTE` = left encoder press.  \n"
                    "> **Italian OS (`it`) mode with US keycaps:** Layer 0 keys are translated so physical US ANSI keycaps produce their printed symbols on Linux systems running the native Italian (`it`) layout (`;` → `LSFT(KC_COMMA)`, `'` → `KC_MINUS`, `\\` → `KC_GRAVE`, `/` → `LSFT(KC_7)`, `[` → `RALT(KC_8)`, `]` → `RALT(KC_9)`). Holding `LSHIFT` (`LM(3, MOD_LSFT)`) also activates **Layer 3** to produce `:`, `?`, `{`, `}` on those same keys."
                )
                active_ko = [ko for ko in vil.get("key_override", []) if ko.get("trigger") not in (None, "KC_NO")]
                if active_ko:
                    parts.append("")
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
                        repl_md = "`` ` ``" if repl_lbl == "`" else f"`{repl_lbl}`"
                        parts.append(f"| `{trig_lbl}` (`{trig}`) | {repl_md} | `{repl}` |")
            else:
                parts.append(
                    "> [!NOTE]\n"
                    "> **Legend:** `CAPS` = `KC_CAPSLOCK`, `LSHFT` = `KC_LSHIFT`, `BKSP` = `KC_BSPACE`, `DEL` = `KC_DELETE`, `MUTE` = left encoder press.  \n"
                    "> **Punctuation (US → Italian OS):** `\\` (`BSLASH` → `ù`), `;` (`SCOLON` → `ò`), `'` (`QUOTE` → `à`), `/` (`SLASH` → `-`), `[` (`LBRACKET` → `è`), `]` (`RBRACKET` → `+`)."
                )
            parts.append("")
            parts.append("**📐 Matrix coordinate reference (`sofle.vil`):**")
            parts.append("")
            parts.append("*Left half (columns 0–6):*")
            parts.append("| Row | Col 0 (pinky) | Col 1 | Col 2 | Col 3 | Col 4 | Col 5 (index) | Col 6 (inner) |")
            parts.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
            row_labels = ["**0 (numbers)**", "**1 (top)**", "**2 (home)**", "**3 (bottom)**", "**4 (thumbs)**"]
            for r in range(5):
                cells = [format_table_cell(layer[r][c]) for c in range(7)]
                if r == 3 and layer[r][6] == "KC_MUTE":
                    cells[6] = "`MUTE` (encoder)"
                parts.append(f"| {row_labels[r]} | " + " | ".join(cells) + " |")
            parts.append("")
            parts.append("*Right half (columns 8–14):*")
            parts.append("| Row | Col 8 (inner) | Col 9 (index) | Col 10 | Col 11 | Col 12 | Col 13 | Col 14 (pinky) |")
            parts.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
            for r in range(5):
                cells = [format_table_cell(layer[r][8 + c]) for c in range(7)]
                parts.append(f"| {row_labels[r]} | " + " | ".join(cells) + " |")
        else:
            # Count transparent vs explicit keys
            total_keys = sum(1 for r in range(5) for c in range(16) if layer[r][c] != -1)
            trns_keys = sum(1 for r in range(5) for c in range(16) if layer[r][c] == "KC_TRNS")
            is_sparse = trns_keys >= total_keys * 0.5

            activators = find_layer_activators(layout, li)
            if activators:
                act_desc = ", ".join(f"**`{code}`** ({describe_position(r, c)} on Layer {src_li})" for src_li, r, c, code in activators)
                parts.append(f"Activated via {act_desc}.")
            else:
                parts.append("No activation key (`MO`/`TG`/`LT`) configured on lower layers.")

            overrides: dict[tuple[int, int], str] = {}
            accent_rows: list[tuple[str, int, int, str, str, str]] = []
            macro_accent_rows: list[tuple[str, int, int, str, str, str]] = []

            if is_sparse:
                parts.append("All keys marked `·` are `KC_TRNS` (fall through to the underlying layer), except the following:")
                for _, r, c, code in activators:
                    if layer[r][c] == "KC_TRNS":
                        short_act = "LSHFT" if code.startswith("LM(") else re.sub(r"[(),]", "", code)
                        overrides[(r, c)] = f"({short_act})"[:5]
                for r in range(5):
                    for c in range(16):
                        k = layer[r][c]
                        if k == -1 or k == "KC_TRNS":
                            continue
                        bk = str(base[r][c])
                        bk_short = fmt_key(bk, os_it=os_it)
                        macro_info = resolve_macro_info(vil, str(k))
                        if macro_info and macro_info[0]:
                            acc_ch, seq_desc = macro_info
                            if len(bk_short) == 1 and bk_short.isalpha():
                                overrides[(r, c)] = f"{bk_short} → {acc_ch}"
                            else:
                                overrides[(r, c)] = acc_ch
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
            parts.append(render_sofle_diagram(layer, overrides=overrides, os_it=os_it))
            parts.append("```")

            if is_sparse:
                parts.append("")
                note_lines = [
                    "> [!NOTE]",
                    "> **Legend:** `·` = `KC_TRNS` (passes through the underlying layer); `(MO...)` / `(LSHF` = key held to activate this layer.",
                ]
                if macro_accent_rows:
                    if any("Ctrl+Shift+U" in row[4] for row in macro_accent_rows):
                        note_lines.append("> **OS layout:** standard **English (US)** on Linux/GNOME (IBus/GTK/Qt) — each macro sends `Ctrl+Shift+U` + Unicode hex code + `Enter` (no dead keys on `'` or `` ` ``).")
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
                    for r in range(5):
                        for c in range(16):
                            k = layer[r][c]
                            if k != -1 and k != "KC_TRNS":
                                ko_match = next((ko for ko in vil.get("key_override", []) if ko.get("trigger") == str(k)), None) if os_it else None
                                if ko_match:
                                    repl = str(ko_match["replacement"])
                                    out_ch = IT_OS_KEY_LABELS.get(repl, repl)
                                    parts.append(f"| {describe_position(r, c)} (Layer 0: `{fmt_key(str(base[r][c]), os_it=os_it)}`) | `{k}` → `{out_ch}` (`{repl}`) |")
                                else:
                                    parts.append(f"| {describe_position(r, c)} (Layer 0: `{short_qmk(str(base[r][c]))}`) | `{k}` |")
            else:
                # Compute differences relative to Layer 0
                diffs: list[tuple[int, int, str, str]] = []
                for r in range(5):
                    for c in range(16):
                        k = layer[r][c]
                        if k != -1 and k != "KC_TRNS" and k != base[r][c]:
                            diffs.append((r, c, str(base[r][c]), str(k)))
                if diffs:
                    parts.append("")
                    parts.append("**Main differences relative to Layer 0:**")
                    for r, c, bk, nk in diffs:
                        side = "left" if c < 8 else "right"
                        parts.append(f"- **Row {r}, col {c} ({side}):** `{short_qmk(bk)}` → {format_diff_target(nk, os_it=os_it)}")

        # Any configured encoders for this layer
        encoders = vil.get("encoder_layout", [])
        if li < len(encoders) and encoders[li]:
            parts.append("")
            parts.append(f"**🎛️ Encoders (Layer {li}):** {encoders[li]}")

        if idx_pos < len(active_layers) - 1:
            parts.append("")
            parts.append("---")

    return "\n".join(parts)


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


def replace_marked_block(doc: str, tag: str, content: str) -> tuple[str, bool]:
    start_marker = f"<!-- sofle-auto:{tag}:start -->"
    end_marker = f"<!-- sofle-auto:{tag}:end -->"
    pattern = re.compile(rf"{re.escape(start_marker)}\n(?:.*?\n)?{re.escape(end_marker)}", re.S)
    replacement = f"{start_marker}\n{content}\n{end_marker}"
    if pattern.search(doc):
        return pattern.sub(lambda _: replacement, doc, count=1), True
    return doc, False


def generate_full_document(vil: dict[str, Any], vil_path: Path, vil_text: str) -> str:
    vil_name = vil_path.name
    line_map = find_vil_section_lines(vil_text)
    index_md = build_index_section(vil, line_map)
    layers_md = build_layers_section(vil, line_map)
    settings_md = build_settings_section(vil)
    settings_rng = line_map.get("settings", "`316–343`").strip("`")

    return f"""# ⌨️ Keymap Guide for `{vil_name}`

The file [{vil_name}]({vil_name}) is a **Vial** export in standard **JSON** format (which does not support inline comments). It is formatted and column-aligned so that each pair of lines represents one physical row of the keyboard:
- **1st line** of each `[ ... ]` block = **left half** (columns `0..7`, outer to center)
- **2nd line** of each `[ ... ]` block = **right half** (columns `8..15`, center to outer)
- **`-1`** = position not physically present in the Sofle matrix (**do not modify `-1` entries**).

---

## 📑 Section Index in `{vil_name}`

<!-- sofle-auto:index:start -->
{index_md}
<!-- sofle-auto:index:end -->

---

## 🗺️ Active Layer Maps

<!-- sofle-auto:layers:start -->
{layers_md}
<!-- sofle-auto:layers:end -->

---

## 🔧 Useful QMK Keycodes for Editing the Keymap

- **`KC_TRNS`** *(Transparent)*: falls through to the key on the underlying active layer.
- **`KC_NO`**: disables the key completely (sends nothing).
- **`MO(n)`** *(Momentary)*: activates layer `n` only while the key is held down.
- **`TG(n)`** *(Toggle)*: toggles layer `n` on/off with each press.
- **`LT(n, KC_...)`** *(Layer-Tap)*: sends `KC_...` on tap; activates layer `n` while held.
- **`LM(n, MOD_...)`** *(Layer-Mod)*: activates layer `n` while simultaneously holding the given modifier(s).

> [!NOTE]
> **OS keyboard layout:** QMK keycode names (`KC_SCOLON`, `KC_LBRACKET`, etc.) always refer to **US ANSI** physical scancodes. When the host OS uses an **Italian (`it`)** layout, those scancodes produce the corresponding Italian characters/accents.

---

## ⚙️ Meaning of `settings` (lines `{settings_rng}`)

<!-- sofle-auto:settings:start -->
{settings_md}
<!-- sofle-auto:settings:end -->
"""


def update_markdown(existing: str | None, vil: dict[str, Any], vil_path: Path, vil_text: str) -> str:
    line_map = find_vil_section_lines(vil_text)
    index_md = build_index_section(vil, line_map)
    layers_md = build_layers_section(vil, line_map)
    settings_md = build_settings_section(vil)

    if existing and "<!-- sofle-auto:layers:start -->" in existing:
        updated = existing
        updated, ok1 = replace_marked_block(updated, "index", index_md)
        updated, ok2 = replace_marked_block(updated, "layers", layers_md)
        updated, ok3 = replace_marked_block(updated, "settings", settings_md)
        settings_rng = line_map.get("settings", "").strip("`")
        if settings_rng:
            updated = re.sub(
                r"## (?:⚙️ )?Meaning of `settings` \(lines `[^`]+`\)",
                lambda m: (
                    f"## ⚙️ Meaning of `settings` (lines `{settings_rng}`)"
                    if "⚙️" in m.group(0)
                    else f"## Meaning of `settings` (lines `{settings_rng}`)"
                ),
                updated,
            )
        if ok1 and ok2 and ok3:
            return updated

    # Fallback: regenerate complete document
    return generate_full_document(vil, vil_path, vil_text)


def main() -> int:
    parser = argparse.ArgumentParser(description="Update sofle_guide.md from sofle.vil.")
    script_dir = Path(__file__).resolve().parent
    default_vil = Path("sofle.vil") if Path("sofle.vil").exists() else script_dir / "sofle.vil"
    default_md = Path("sofle_guide.md") if Path("sofle_guide.md").exists() else script_dir / "sofle_guide.md"
    parser.add_argument("--vil", type=Path, default=default_vil, help="Path to the .vil file (default: sofle.vil)")
    parser.add_argument("--output", "-o", type=Path, default=default_md, help="Path to the Markdown guide to update (default: sofle_guide.md)")
    parser.add_argument("--layer", type=int, help="Print the ASCII diagram for the specified layer to stdout and exit")
    parser.add_argument("--check", action="store_true", help="Check whether the guide is up to date without modifying files (exit 1 if outdated)")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be updated without writing to disk")
    parser.add_argument("--no-color", action="store_true", help="Disable ANSI color output")
    args = parser.parse_args()

    out = make_style(sys.stdout, no_color=args.no_color)
    err = make_style(sys.stderr, no_color=args.no_color)

    if not args.vil.exists():
        print(f"❌ {err.red('ERROR:')} File '{args.vil}' not found.", file=sys.stderr)
        return 2

    vil_text = args.vil.read_text(encoding="utf-8")
    vil = json.loads(vil_text)

    if args.layer is not None:
        layout = vil["layout"]
        if not (0 <= args.layer < len(layout)):
            print(f"❌ {err.red('ERROR:')} Invalid layer {args.layer} (expected 0..{len(layout)-1}).", file=sys.stderr)
            return 2
        print(render_sofle_diagram(layout[args.layer], os_it=detect_italian_os_mode(vil)))
        return 0

    existing = args.output.read_text(encoding="utf-8") if args.output.exists() else None
    new_doc = update_markdown(existing, vil, args.vil, vil_text)

    if existing == new_doc:
        print(f"✅ {out.green('OK:')} {out.bold(str(args.output))} is already up to date with {out.bold(str(args.vil))}.")
        return 0

    if args.check:
        print(
            f"⚠️  {out.yellow('WARNING:')} {out.bold(str(args.output))} is {out.yellow('OUT OF DATE')} with {out.bold(str(args.vil))}. "
            f"Run `{out.cyan(f'python3 {Path(__file__).name}')}` to update it."
        )
        return 1

    if args.dry_run:
        active = [i for i, lay in enumerate(vil["layout"]) if is_layer_active(lay)]
        print(f"🔍 {out.cyan('DRY-RUN:')} Would update {out.bold(str(args.output))} from {out.bold(str(args.vil))} (active layers: {active}).")
        return 0

    args.output.write_text(new_doc, encoding="utf-8")
    active = [i for i, lay in enumerate(vil["layout"]) if is_layer_active(lay)]
    print(f"✅ {out.green('UPDATED:')} {out.bold(str(args.output))} regenerated from {out.bold(str(args.vil))} (active layers: {active}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
