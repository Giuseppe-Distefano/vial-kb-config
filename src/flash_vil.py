#!/usr/bin/env python3
"""Flash/load a .vil keymap file onto a Vial-compatible keyboard over USB HID without the Vial GUI.

Works on Linux, macOS, and Windows using only the Python standard library + native hidapi (via ctypes).
Reads the current state from the keyboard, updates only entries that actually differ
(keymap, encoders, layout_options, macros, tap_dance, combo, key_override,
alt_repeat_key, settings), and verifies the result by reading back from the device.
"""

from __future__ import annotations

import argparse
import ast
import ctypes
import ctypes.util
import json
import lzma
import operator
import os
import re
import struct
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

# VIA / Vial protocol constants
CMD_VIA_GET_PROTOCOL_VERSION = 0x01
CMD_VIA_GET_KEYBOARD_VALUE = 0x02
CMD_VIA_SET_KEYBOARD_VALUE = 0x03
CMD_VIA_SET_KEYCODE = 0x05
CMD_VIA_MACRO_GET_COUNT = 0x0C
CMD_VIA_MACRO_GET_BUFFER_SIZE = 0x0D
CMD_VIA_MACRO_GET_BUFFER = 0x0E
CMD_VIA_MACRO_SET_BUFFER = 0x0F
CMD_VIA_GET_LAYER_COUNT = 0x11
CMD_VIA_KEYMAP_GET_BUFFER = 0x12
CMD_VIA_VIAL_PREFIX = 0xFE

VIA_LAYOUT_OPTIONS = 0x02

CMD_VIAL_GET_KEYBOARD_ID = 0x00
CMD_VIAL_GET_SIZE = 0x01
CMD_VIAL_GET_DEFINITION = 0x02
CMD_VIAL_GET_ENCODER = 0x03
CMD_VIAL_SET_ENCODER = 0x04
CMD_VIAL_GET_UNLOCK_STATUS = 0x05
CMD_VIAL_UNLOCK_START = 0x06
CMD_VIAL_UNLOCK_POLL = 0x07
CMD_VIAL_LOCK = 0x08
CMD_VIAL_QMK_SETTINGS_QUERY = 0x09
CMD_VIAL_QMK_SETTINGS_GET = 0x0A
CMD_VIAL_QMK_SETTINGS_SET = 0x0B
CMD_VIAL_DYNAMIC_ENTRY_OP = 0x0D

DYNAMIC_VIAL_GET_NUMBER_OF_ENTRIES = 0x00
DYNAMIC_VIAL_TAP_DANCE_GET = 0x01
DYNAMIC_VIAL_TAP_DANCE_SET = 0x02
DYNAMIC_VIAL_COMBO_GET = 0x03
DYNAMIC_VIAL_COMBO_SET = 0x04
DYNAMIC_VIAL_KEY_OVERRIDE_GET = 0x05
DYNAMIC_VIAL_KEY_OVERRIDE_SET = 0x06
DYNAMIC_VIAL_ALT_REPEAT_KEY_GET = 0x07
DYNAMIC_VIAL_ALT_REPEAT_KEY_SET = 0x08

BUFFER_FETCH_CHUNK = 28
MSG_LEN = 32

VIAL_SERIAL_NUMBER_MAGIC = "vial:f64c2b3c"
VIAL_PROTOCOL_ADVANCED_MACROS = 2
VIAL_PROTOCOL_DYNAMIC = 4
VIAL_PROTOCOL_QMK_SETTINGS = 4
VIAL_PROTOCOL_KEY_OVERRIDE = 5

SS_QMK_PREFIX = 1
SS_TAP_CODE = 1
SS_DOWN_CODE = 2
SS_UP_CODE = 3
SS_DELAY_CODE = 4
VIAL_MACRO_EXT_TAP = 5
VIAL_MACRO_EXT_DOWN = 6
VIAL_MACRO_EXT_UP = 7


class TermStyle:
    """Minimal ANSI color helper for readable CLI logs (respects TTY, NO_COLOR, FORCE_COLOR)."""

    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RED = "\033[1;31m"
    GREEN = "\033[1;32m"
    YELLOW = "\033[1;33m"
    BLUE = "\033[1;34m"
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

    def blue(self, text: str) -> str:
        return self.wrap(self.BLUE, text)

    def cyan(self, text: str) -> str:
        return self.wrap(self.CYAN, text)


def make_style(stream: Any, no_color: bool = False) -> TermStyle:
    if no_color or os.environ.get("NO_COLOR") is not None:
        return TermStyle(enabled=False)
    if os.environ.get("FORCE_COLOR"):
        return TermStyle(enabled=True)
    return TermStyle(enabled=hasattr(stream, "isatty") and stream.isatty())


# Byte width of each qsid from Vial's qmk_settings.json
QSID_WIDTH: dict[int, int] = {
    1: 1,
    2: 2,
    3: 1,
    4: 2,
    5: 1,
    6: 2,
    7: 2,
    8: 1,
    9: 2,
    10: 2,
    11: 2,
    12: 2,
    13: 2,
    14: 2,
    15: 2,
    16: 2,
    17: 2,
    18: 2,
    19: 2,
    20: 1,
    21: 4,
    22: 1,
    23: 1,
    24: 1,
    25: 2,
    26: 1,
    27: 2,
}

# Common base keycodes (HID + QMK aliases)
BASE_KEYCODES: dict[str, int] = {
    "KC_NO": 0x00,
    "KC_TRNS": 0x01,
    "KC_TRANSPARENT": 0x01,
    "KC_A": 0x04, "KC_B": 0x05, "KC_C": 0x06, "KC_D": 0x07, "KC_E": 0x08,
    "KC_F": 0x09, "KC_G": 0x0A, "KC_H": 0x0B, "KC_I": 0x0C, "KC_J": 0x0D,
    "KC_K": 0x0E, "KC_L": 0x0F, "KC_M": 0x10, "KC_N": 0x11, "KC_O": 0x12,
    "KC_P": 0x13, "KC_Q": 0x14, "KC_R": 0x15, "KC_S": 0x16, "KC_T": 0x17,
    "KC_U": 0x18, "KC_V": 0x19, "KC_W": 0x1A, "KC_X": 0x1B, "KC_Y": 0x1C,
    "KC_Z": 0x1D,
    "KC_1": 0x1E, "KC_2": 0x1F, "KC_3": 0x20, "KC_4": 0x21, "KC_5": 0x22,
    "KC_6": 0x23, "KC_7": 0x24, "KC_8": 0x25, "KC_9": 0x26, "KC_0": 0x27,
    "KC_ENTER": 0x28, "KC_ENT": 0x28,
    "KC_ESCAPE": 0x29, "KC_ESC": 0x29,
    "KC_BSPACE": 0x2A, "KC_BSPC": 0x2A,
    "KC_TAB": 0x2B,
    "KC_SPACE": 0x2C, "KC_SPC": 0x2C,
    "KC_MINUS": 0x2D, "KC_MINS": 0x2D,
    "KC_EQUAL": 0x2E, "KC_EQL": 0x2E,
    "KC_LBRACKET": 0x2F, "KC_LBRC": 0x2F,
    "KC_RBRACKET": 0x30, "KC_RBRC": 0x30,
    "KC_BSLASH": 0x31, "KC_BSLS": 0x31,
    "KC_NONUS_HASH": 0x32, "KC_NUHS": 0x32,
    "KC_SCOLON": 0x33, "KC_SCLN": 0x33,
    "KC_QUOTE": 0x34, "KC_QUOT": 0x34,
    "KC_GRAVE": 0x35, "KC_GRV": 0x35, "KC_ZKHK": 0x35,
    "KC_COMMA": 0x36, "KC_COMM": 0x36,
    "KC_DOT": 0x37,
    "KC_SLASH": 0x38, "KC_SLSH": 0x38,
    "KC_CAPSLOCK": 0x39, "KC_CLCK": 0x39, "KC_CAPS": 0x39,
    "KC_F1": 0x3A, "KC_F2": 0x3B, "KC_F3": 0x3C, "KC_F4": 0x3D,
    "KC_F5": 0x3E, "KC_F6": 0x3F, "KC_F7": 0x40, "KC_F8": 0x41,
    "KC_F9": 0x42, "KC_F10": 0x43, "KC_F11": 0x44, "KC_F12": 0x45,
    "KC_PSCREEN": 0x46, "KC_PSCR": 0x46,
    "KC_SCROLLLOCK": 0x47, "KC_SLCK": 0x47, "KC_BRMD": 0x47,
    "KC_PAUSE": 0x48, "KC_PAUS": 0x48, "KC_BRK": 0x48, "KC_BRMU": 0x48,
    "KC_INSERT": 0x49, "KC_INS": 0x49,
    "KC_HOME": 0x4A,
    "KC_PGUP": 0x4B,
    "KC_DELETE": 0x4C, "KC_DEL": 0x4C,
    "KC_END": 0x4D,
    "KC_PGDOWN": 0x4E, "KC_PGDN": 0x4E,
    "KC_RIGHT": 0x4F, "KC_RGHT": 0x4F,
    "KC_LEFT": 0x50,
    "KC_DOWN": 0x51,
    "KC_UP": 0x52,
    "KC_NUMLOCK": 0x53, "KC_NLCK": 0x53,
    "KC_KP_SLASH": 0x54, "KC_PSLS": 0x54,
    "KC_KP_ASTERISK": 0x55, "KC_PAST": 0x55,
    "KC_KP_MINUS": 0x56, "KC_PMNS": 0x56,
    "KC_KP_PLUS": 0x57, "KC_PPLS": 0x57,
    "KC_KP_ENTER": 0x58, "KC_PENT": 0x58,
    "KC_KP_1": 0x59, "KC_P1": 0x59,
    "KC_KP_2": 0x5A, "KC_P2": 0x5A,
    "KC_KP_3": 0x5B, "KC_P3": 0x5B,
    "KC_KP_4": 0x5C, "KC_P4": 0x5C,
    "KC_KP_5": 0x5D, "KC_P5": 0x5D,
    "KC_KP_6": 0x5E, "KC_P6": 0x5E,
    "KC_KP_7": 0x5F, "KC_P7": 0x5F,
    "KC_KP_8": 0x60, "KC_P8": 0x60,
    "KC_KP_9": 0x61, "KC_P9": 0x61,
    "KC_KP_0": 0x62, "KC_P0": 0x62,
    "KC_KP_DOT": 0x63, "KC_PDOT": 0x63,
    "KC_NONUS_BSLASH": 0x64, "KC_NUBS": 0x64,
    "KC_APPLICATION": 0x65, "KC_APP": 0x65,
    "KC_KP_EQUAL": 0x67, "KC_PEQL": 0x67,
    "KC_F13": 0x68, "KC_F14": 0x69, "KC_F15": 0x6A, "KC_F16": 0x6B,
    "KC_F17": 0x6C, "KC_F18": 0x6D, "KC_F19": 0x6E, "KC_F20": 0x6F,
    "KC_F21": 0x70, "KC_F22": 0x71, "KC_F23": 0x72, "KC_F24": 0x73,
    "KC_EXEC": 116, "KC_HELP": 117, "KC_SLCT": 119, "KC_STOP": 120,
    "KC_AGIN": 121, "KC_UNDO": 122, "KC_CUT": 123, "KC_COPY": 124,
    "KC_PSTE": 125, "KC_PASTE": 125, "KC_FIND": 126,
    "KC__VOLUP": 128, "KC__VOLDOWN": 129,
    "KC_LCAP": 130, "KC_LNUM": 131, "KC_LSCR": 132,
    "KC_KP_COMMA": 0x85, "KC_PCMM": 0x85,
    "KC_RO": 0x87, "KC_INT1": 0x87,
    "KC_KANA": 0x88, "KC_INT2": 0x88,
    "KC_JYEN": 0x89, "KC_INT3": 0x89,
    "KC_HENK": 0x8A, "KC_INT4": 0x8A,
    "KC_MHEN": 0x8B, "KC_INT5": 0x8B,
    "KC_LANG1": 0x90, "KC_HAEN": 0x90,
    "KC_LANG2": 0x91, "KC_HANJ": 0x91,
    "KC_PWR": 165, "KC_SLEP": 166, "KC_WAKE": 167,
    "KC_MUTE": 168, "KC_AUDIO_MUTE": 168,
    "KC_VOLU": 169, "KC_AUDIO_VOL_UP": 169,
    "KC_VOLD": 170, "KC_AUDIO_VOL_DOWN": 170,
    "KC_MNXT": 171, "KC_MEDIA_NEXT_TRACK": 171,
    "KC_MPRV": 172, "KC_MEDIA_PREV_TRACK": 172,
    "KC_MSTP": 173, "KC_MEDIA_STOP": 173,
    "KC_MPLY": 174, "KC_MEDIA_PLAY_PAUSE": 174,
    "KC_MSEL": 175, "KC_EJCT": 176, "KC_MAIL": 177, "KC_CALC": 178,
    "KC_MYCM": 179, "KC_WSCH": 180, "KC_WHOM": 181, "KC_WBAK": 182,
    "KC_WFWD": 183, "KC_WSTP": 184, "KC_WREF": 185, "KC_WFAV": 186,
    "KC_MFFD": 187, "KC_MRWD": 188, "KC_BRIU": 189, "KC_BRID": 190,
    "KC_MS_U": 0xCD, "KC_MS_UP": 0xCD,
    "KC_MS_D": 0xCE, "KC_MS_DOWN": 0xCE,
    "KC_MS_L": 0xCF, "KC_MS_LEFT": 0xCF,
    "KC_MS_R": 0xD0, "KC_MS_RIGHT": 0xD0,
    "KC_BTN1": 0xD1, "KC_MS_BTN1": 0xD1,
    "KC_BTN2": 0xD2, "KC_MS_BTN2": 0xD2,
    "KC_BTN3": 0xD3, "KC_MS_BTN3": 0xD3,
    "KC_BTN4": 0xD4, "KC_MS_BTN4": 0xD4,
    "KC_BTN5": 0xD5, "KC_MS_BTN5": 0xD5,
    "KC_WH_U": 0xD9, "KC_MS_WH_UP": 0xD9,
    "KC_WH_D": 0xDA, "KC_MS_WH_DOWN": 0xDA,
    "KC_WH_L": 0xDB, "KC_MS_WH_LEFT": 0xDB,
    "KC_WH_R": 0xDC, "KC_MS_WH_RIGHT": 0xDC,
    "KC_ACL0": 0xDD, "KC_ACL1": 0xDE, "KC_ACL2": 0xDF,
    "KC_LCTRL": 0xE0, "KC_LCTL": 0xE0,
    "KC_LSHIFT": 0xE1, "KC_LSFT": 0xE1,
    "KC_LALT": 0xE2, "KC_LOPT": 0xE2,
    "KC_LGUI": 0xE3, "KC_LCMD": 0xE3, "KC_LWIN": 0xE3,
    "KC_RCTRL": 0xE4, "KC_RCTL": 0xE4,
    "KC_RSHIFT": 0xE5, "KC_RSFT": 0xE5,
    "KC_RALT": 0xE6, "KC_ALGR": 0xE6, "KC_ROPT": 0xE6,
    "KC_RGUI": 0xE7, "KC_RCMD": 0xE7, "KC_RWIN": 0xE7,
    # Shifted US aliases
    "KC_TILD": 0x235, "KC_EXLM": 0x21E, "KC_AT": 0x21F, "KC_HASH": 0x220,
    "KC_DLR": 0x221, "KC_PERC": 0x222, "KC_CIRC": 0x223, "KC_AMPR": 0x224,
    "KC_ASTR": 0x225, "KC_LPRN": 0x226, "KC_RPRN": 0x227, "KC_UNDS": 0x22D,
    "KC_PLUS": 0x22E, "KC_LCBR": 0x22F, "KC_RCBR": 0x230, "KC_PIPE": 0x231,
    "KC_COLN": 0x233, "KC_DQUO": 0x234, "KC_LT": 0x236, "KC_GT": 0x237,
    "KC_QUES": 0x238,
    # Mod masks
    "MOD_LCTL": 0x01, "MOD_LSFT": 0x02, "MOD_LALT": 0x04, "MOD_LGUI": 0x08,
    "MOD_RCTL": 0x11, "MOD_RSFT": 0x12, "MOD_RALT": 0x14, "MOD_RGUI": 0x18,
    "MOD_MEH": 0x07, "MOD_HYPR": 0x0F,
    # Mod high-byte prefixes
    "QK_LCTL": 0x0100, "QK_LSFT": 0x0200, "QK_LALT": 0x0400, "QK_LGUI": 0x0800,
    "QK_RCTL": 0x1100, "QK_RSFT": 0x1200, "QK_RALT": 0x1400, "QK_RGUI": 0x1800,
    "ON_PRESS": 1,
}

V6_QUANTUM: dict[str, int] = {
    "QK_LAYER_TAP": 0x4000,
    "QK_TO": 0x5200,
    "QK_MOMENTARY": 0x5220,
    "QK_DEF_LAYER": 0x5240,
    "QK_TOGGLE_LAYER": 0x5260,
    "QK_ONE_SHOT_LAYER": 0x5280,
    "QK_ONE_SHOT_MOD": 0x52A0,
    "QK_LAYER_TAP_TOGGLE": 0x52C0,
    "QK_PERSISTENT_DEF_LAYER": 0x52E0,
    "QK_LAYER_MOD": 0x5000,
    "QK_MOD_TAP": 0x2000,
    "QK_TAP_DANCE": 0x5700,
    "QK_MACRO": 0x7700,
    "QK_KB": 0x7E00,
    "QMK_LM_SHIFT": 5,
    "QMK_LM_MASK": 0x1F,
    "QK_BOOT": 0x7C00, "RESET": 0x7C00,
    "QK_REBOOT": 0x7C01,
    "QK_CLEAR_EEPROM": 0x7C03, "EE_CLR": 0x7C03,
    "QK_CAPS_WORD_TOGGLE": 0x7C73, "CW_TOGG": 0x7C73,
    "FN_MO13": 0x7C77, "FN_MO23": 0x7C78,
    "QK_REPEAT_KEY": 0x7C79, "QK_REP": 0x7C79,
    "QK_ALT_REPEAT_KEY": 0x7C7A, "QK_AREP": 0x7C7A,
    "QK_LAYER_LOCK": 0x7C7B, "QK_LLCK": 0x7C7B,
    "QK_GESC": 0x7C16,
    "QK_LSPO": 0x7C1A, "KC_LSPO": 0x7C1A,
    "QK_RSPC": 0x7C1B, "KC_RSPC": 0x7C1B,
    "QK_LCPO": 0x7C18, "KC_LCPO": 0x7C18,
    "QK_RCPC": 0x7C19, "KC_RCPC": 0x7C19,
    "QK_LAPO": 0x7C1C, "KC_LAPO": 0x7C1C,
    "QK_RAPC": 0x7C1D, "KC_RAPC": 0x7C1D,
    "QK_SFTENT": 0x7C1E, "KC_SFTENT": 0x7C1E,
    "KC_GESC": 0x7C16,
    "BL_ON": 0x7800, "BL_OFF": 0x7801, "BL_TOGG": 0x7802, "BL_DEC": 0x7803,
    "BL_INC": 0x7804, "BL_STEP": 0x7805, "BL_BRTG": 0x7806,
    "RGB_TOG": 0x7820, "RGB_MOD": 0x7821, "RGB_RMOD": 0x7822,
    "RGB_HUI": 0x7823, "RGB_HUD": 0x7824, "RGB_SAI": 0x7825, "RGB_SAD": 0x7826,
    "RGB_VAI": 0x7827, "RGB_VAD": 0x7828, "RGB_SPI": 0x7829, "RGB_SPD": 0x782A,
    "RGB_M_P": 0x782B, "RGB_M_B": 0x782C, "RGB_M_R": 0x782D, "RGB_M_SW": 0x782E,
    "RGB_M_SN": 0x782F, "RGB_M_K": 0x7830, "RGB_M_X": 0x7831, "RGB_M_G": 0x7832,
    "RGB_M_T": 0x7833,
    "RM_ON": 0x7840, "RM_OFF": 0x7841, "RM_TOGG": 0x7842, "RM_NEXT": 0x7843,
    "RM_PREV": 0x7844, "RM_HUEU": 0x7845, "RM_HUED": 0x7846, "RM_SATU": 0x7847,
    "RM_SATD": 0x7848, "RM_VALU": 0x7849, "RM_VALD": 0x784A, "RM_SPDU": 0x784B,
    "RM_SPDD": 0x784C,
    "MAGIC_SWAP_CONTROL_CAPSLOCK": 0x7000, "CL_SWAP": 0x7000,
    "MAGIC_UNSWAP_CONTROL_CAPSLOCK": 0x7001, "CL_NORM": 0x7001,
    "MAGIC_UNCAPSLOCK_TO_CONTROL": 0x7003, "CL_CAPS": 0x7003,
    "MAGIC_CAPSLOCK_TO_CONTROL": 0x7004, "CL_CTRL": 0x7004,
    "MAGIC_SWAP_LALT_LGUI": 0x7005, "LAG_SWP": 0x7005,
    "MAGIC_UNSWAP_LALT_LGUI": 0x7006, "LAG_NRM": 0x7006,
    "MAGIC_SWAP_RALT_RGUI": 0x7007, "RAG_SWP": 0x7007,
    "MAGIC_UNSWAP_RALT_RGUI": 0x7008, "RAG_NRM": 0x7008,
    "MAGIC_UNNO_GUI": 0x7009, "GUI_ON": 0x7009,
    "MAGIC_NO_GUI": 0x700A, "GUI_OFF": 0x700A,
    "MAGIC_TOGGLE_GUI": 0x700B, "GUI_TOGG": 0x700B,
    "MAGIC_SWAP_GRAVE_ESC": 0x700C, "GE_SWAP": 0x700C,
    "MAGIC_UNSWAP_GRAVE_ESC": 0x700D, "GE_NORM": 0x700D,
    "MAGIC_SWAP_BACKSLASH_BACKSPACE": 0x700E, "BS_SWAP": 0x700E,
    "MAGIC_UNSWAP_BACKSLASH_BACKSPACE": 0x700F, "BS_NORM": 0x700F,
    "MAGIC_HOST_NKRO": 0x7011, "NK_ON": 0x7011,
    "MAGIC_UNHOST_NKRO": 0x7012, "NK_OFF": 0x7012,
    "MAGIC_TOGGLE_NKRO": 0x7013, "NK_TOGG": 0x7013,
    "MAGIC_SWAP_ALT_GUI": 0x7014, "AG_SWAP": 0x7014,
    "MAGIC_UNSWAP_ALT_GUI": 0x7015, "AG_NORM": 0x7015,
    "MAGIC_TOGGLE_ALT_GUI": 0x7016, "AG_TOGG": 0x7016,
    "MAGIC_SWAP_LCTL_LGUI": 0x7017, "LCG_SWP": 0x7017,
    "MAGIC_UNSWAP_LCTL_LGUI": 0x7018, "LCG_NRM": 0x7018,
    "MAGIC_SWAP_RCTL_RGUI": 0x7019, "RCG_SWP": 0x7019,
    "MAGIC_UNSWAP_RCTL_RGUI": 0x701A, "RCG_NRM": 0x701A,
    "MAGIC_SWAP_CTL_GUI": 0x701B, "CG_SWAP": 0x701B,
    "MAGIC_UNSWAP_CTL_GUI": 0x701C, "CG_NORM": 0x701C,
    "MAGIC_TOGGLE_CTL_GUI": 0x701D, "CG_TOGG": 0x701D,
    "MAGIC_EE_HANDS_LEFT": 0x701E, "EH_LEFT": 0x701E,
    "MAGIC_EE_HANDS_RIGHT": 0x701F, "EH_RGHT": 0x701F,
    "KC_ASDN": 0x7C10, "KC_ASUP": 0x7C11, "KC_ASRP": 0x7C12,
    "KC_ASON": 0x7C13, "KC_ASOFF": 0x7C14, "KC_ASTG": 0x7C15,
    "CMB_ON": 0x7C50, "CMB_OFF": 0x7C51, "CMB_TOG": 0x7C52,
    "DYN_REC_START1": 0x7C53, "DM_REC1": 0x7C53,
    "DYN_REC_START2": 0x7C54, "DM_REC2": 0x7C54,
    "DYN_REC_STOP": 0x7C55, "DM_RSTP": 0x7C55,
    "DYN_MACRO_PLAY1": 0x7C56, "DM_PLY1": 0x7C56,
    "DYN_MACRO_PLAY2": 0x7C57, "DM_PLY2": 0x7C57,
}

V5_QUANTUM: dict[str, int] = {
    "QK_LAYER_TAP": 0x4000,
    "QK_TO": 0x5000,
    "QK_MOMENTARY": 0x5100,
    "QK_DEF_LAYER": 0x5200,
    "QK_TOGGLE_LAYER": 0x5300,
    "QK_ONE_SHOT_LAYER": 0x5400,
    "QK_ONE_SHOT_MOD": 0x5500,
    "QK_TAP_DANCE": 0x5700,
    "QK_LAYER_TAP_TOGGLE": 0x5800,
    "QK_LAYER_MOD": 0x5900,
    "QK_MOD_TAP": 0x6000,
    "QK_MACRO": 0x5F12,
    "QK_KB": 0x5F80,
    "QMK_LM_SHIFT": 4,
    "QMK_LM_MASK": 0xF,
    "QK_BOOT": 0x5C00, "RESET": 0x5C00,
    "QK_CLEAR_EEPROM": 0x5CDF, "EE_CLR": 0x5CDF,
    "FN_MO13": 0x5F10, "FN_MO23": 0x5F11,
    "KC_GESC": 0x5C16,
    "KC_LSPO": 0x5CD7, "KC_RSPC": 0x5CD8,
    "KC_LCPO": 0x5CF3, "KC_RCPC": 0x5CF4,
    "KC_LAPO": 0x5CF5, "KC_RAPC": 0x5CF6,
    "KC_SFTENT": 0x5CD9,
    "BL_TOGG": 0x5C17, "BL_STEP": 0x5C18, "BL_BRTG": 0x5C19,
    "BL_ON": 0x5C1A, "BL_OFF": 0x5C1B, "BL_INC": 0x5C1C, "BL_DEC": 0x5C1D,
    "RGB_TOG": 0x5CC0, "RGB_MOD": 0x5CC1, "RGB_RMOD": 0x5CC2,
    "RGB_HUI": 0x5CC3, "RGB_HUD": 0x5CC4, "RGB_SAI": 0x5CC5, "RGB_SAD": 0x5CC6,
    "RGB_VAI": 0x5CC7, "RGB_VAD": 0x5CC8, "RGB_SPI": 0x5CC9, "RGB_SPD": 0x5CCA,
    "RGB_M_P": 0x5CCB, "RGB_M_B": 0x5CCC, "RGB_M_R": 0x5CCD, "RGB_M_SW": 0x5CCE,
    "RGB_M_SN": 0x5CCF, "RGB_M_K": 0x5CD0, "RGB_M_X": 0x5CD1, "RGB_M_G": 0x5CD2,
    "RGB_M_T": 0x5CD3,
    "DYN_REC_START1": 0x5C1E, "DM_REC1": 0x5C1E,
    "DYN_REC_START2": 0x5C1F, "DM_REC2": 0x5C1F,
    "DYN_REC_STOP": 0x5C20, "DM_RSTP": 0x5C20,
    "DYN_MACRO_PLAY1": 0x5C21, "DM_PLY1": 0x5C21,
    "DYN_MACRO_PLAY2": 0x5C22, "DM_PLY2": 0x5C22,
}


class KeycodeCodec:
    """Converts QMK/Vial keycode strings <-> 16-bit integers for protocol v5 or v6."""

    def __init__(self, vial_protocol: int, custom_keycodes: list[dict[str, Any]] | None = None):
        self.vial_protocol = vial_protocol
        self.names: dict[str, int] = dict(BASE_KEYCODES)
        q = V6_QUANTUM if vial_protocol >= 6 else V5_QUANTUM
        self.names.update(q)

        for x in range(256):
            self.names[f"M{x}"] = self.names["QK_MACRO"] + x

        if custom_keycodes:
            for x, ck in enumerate(custom_keycodes):
                val = self.names["QK_KB"] + x
                self.names[f"USER{x:02d}"] = val
                if "name" in ck:
                    self.names[ck["name"]] = val
        else:
            for x in range(64):
                self.names[f"USER{x:02d}"] = self.names["QK_KB"] + x

        # Reverse maps for human-readable diff output (prefers canonical long names)
        self.rev_basic: dict[int, str] = {}
        for k, v in self.names.items():
            if v < 0x100 and v not in self.rev_basic:
                self.rev_basic[v] = k
        self.rev_full: dict[int, str] = {}
        for k, v in self.names.items():
            if not k.startswith(("MOD_", "QK_L", "QK_R", "ON_PRESS", "QMK_")) and v not in self.rev_full:
                self.rev_full[v] = k

        self.functions = self._build_functions()

    def _r(self, name: str) -> int:
        return self.names[name]

    def _build_functions(self) -> dict[str, Any]:
        r = self._r
        mt = lambda mod, kc: r("QK_MOD_TAP") | ((mod & 0x1F) << 8) | (kc & 0xFF)
        fns: dict[str, Any] = {
            "LCTL": lambda kc: r("QK_LCTL") | kc,
            "LSFT": lambda kc: r("QK_LSFT") | kc,
            "LALT": lambda kc: r("QK_LALT") | kc,
            "LGUI": lambda kc: r("QK_LGUI") | kc,
            "LOPT": lambda kc: r("QK_LALT") | kc,
            "LCMD": lambda kc: r("QK_LGUI") | kc,
            "LWIN": lambda kc: r("QK_LGUI") | kc,
            "RCTL": lambda kc: r("QK_RCTL") | kc,
            "RSFT": lambda kc: r("QK_RSFT") | kc,
            "RALT": lambda kc: r("QK_RALT") | kc,
            "RGUI": lambda kc: r("QK_RGUI") | kc,
            "ALGR": lambda kc: r("QK_RALT") | kc,
            "ROPT": lambda kc: r("QK_RALT") | kc,
            "RCMD": lambda kc: r("QK_RGUI") | kc,
            "RWIN": lambda kc: r("QK_RGUI") | kc,
            "C_S": lambda kc: r("QK_LCTL") | r("QK_LSFT") | kc,
            "LCS": lambda kc: r("QK_LCTL") | r("QK_LSFT") | kc,
            "HYPR": lambda kc: r("QK_LCTL") | r("QK_LSFT") | r("QK_LALT") | r("QK_LGUI") | kc,
            "MEH": lambda kc: r("QK_LCTL") | r("QK_LSFT") | r("QK_LALT") | kc,
            "LCAG": lambda kc: r("QK_LCTL") | r("QK_LALT") | r("QK_LGUI") | kc,
            "SGUI": lambda kc: r("QK_LGUI") | r("QK_LSFT") | kc,
            "SCMD": lambda kc: r("QK_LGUI") | r("QK_LSFT") | kc,
            "SWIN": lambda kc: r("QK_LGUI") | r("QK_LSFT") | kc,
            "LSG": lambda kc: r("QK_LGUI") | r("QK_LSFT") | kc,
            "LCA": lambda kc: r("QK_LCTL") | r("QK_LALT") | kc,
            "LSA": lambda kc: r("QK_LSFT") | r("QK_LALT") | kc,
            "LAG": lambda kc: r("QK_LALT") | r("QK_LGUI") | kc,
            "RSA": lambda kc: r("QK_RSFT") | r("QK_RALT") | kc,
            "SAGR": lambda kc: r("QK_RSFT") | r("QK_RALT") | kc,
            "RCS": lambda kc: r("QK_RCTL") | r("QK_RSFT") | kc,
            "LCG": lambda kc: r("QK_LCTL") | r("QK_LGUI") | kc,
            "RCG": lambda kc: r("QK_RCTL") | r("QK_RGUI") | kc,
            "C": lambda kc: r("QK_LCTL") | kc,
            "S": lambda kc: r("QK_LSFT") | kc,
            "A": lambda kc: r("QK_LALT") | kc,
            "G": lambda kc: r("QK_LGUI") | kc,
            "LT": lambda layer, kc: r("QK_LAYER_TAP") | ((layer & 0xF) << 8) | (kc & 0xFF),
            "TO": lambda layer: r("QK_TO") | (r("ON_PRESS") << 4) | (layer & 0xFF),
            "MO": lambda layer: r("QK_MOMENTARY") | (layer & 0xFF),
            "DF": lambda layer: r("QK_DEF_LAYER") | (layer & 0xFF),
            "PDF": lambda layer: r("QK_PERSISTENT_DEF_LAYER") | (layer & 0xFF),
            "TG": lambda layer: r("QK_TOGGLE_LAYER") | (layer & 0xFF),
            "OSL": lambda layer: r("QK_ONE_SHOT_LAYER") | (layer & 0xFF),
            "TT": lambda layer: r("QK_LAYER_TAP_TOGGLE") | (layer & 0xFF),
            "OSM": lambda mod: r("QK_ONE_SHOT_MOD") | (mod & 0xFF),
            "LM": lambda layer, mod: r("QK_LAYER_MOD") | ((layer & 0xF) << r("QMK_LM_SHIFT")) | (mod & r("QMK_LM_MASK")),
            "MT": mt,
            "TD": lambda n: r("QK_TAP_DANCE") | (n & 0xFF),
            "LCTL_T": lambda kc: mt(r("MOD_LCTL"), kc),
            "CTL_T": lambda kc: mt(r("MOD_LCTL"), kc),
            "RCTL_T": lambda kc: mt(r("MOD_RCTL"), kc),
            "LSFT_T": lambda kc: mt(r("MOD_LSFT"), kc),
            "SFT_T": lambda kc: mt(r("MOD_LSFT"), kc),
            "RSFT_T": lambda kc: mt(r("MOD_RSFT"), kc),
            "LALT_T": lambda kc: mt(r("MOD_LALT"), kc),
            "LOPT_T": lambda kc: mt(r("MOD_LALT"), kc),
            "ALT_T": lambda kc: mt(r("MOD_LALT"), kc),
            "OPT_T": lambda kc: mt(r("MOD_LALT"), kc),
            "RALT_T": lambda kc: mt(r("MOD_RALT"), kc),
            "ROPT_T": lambda kc: mt(r("MOD_RALT"), kc),
            "ALGR_T": lambda kc: mt(r("MOD_RALT"), kc),
            "LGUI_T": lambda kc: mt(r("MOD_LGUI"), kc),
            "LCMD_T": lambda kc: mt(r("MOD_LGUI"), kc),
            "LWIN_T": lambda kc: mt(r("MOD_LGUI"), kc),
            "GUI_T": lambda kc: mt(r("MOD_LGUI"), kc),
            "CMD_T": lambda kc: mt(r("MOD_LGUI"), kc),
            "WIN_T": lambda kc: mt(r("MOD_LGUI"), kc),
            "RGUI_T": lambda kc: mt(r("MOD_RGUI"), kc),
            "RCMD_T": lambda kc: mt(r("MOD_RGUI"), kc),
            "RWIN_T": lambda kc: mt(r("MOD_RGUI"), kc),
            "C_S_T": lambda kc: mt(r("MOD_LCTL") | r("MOD_LSFT"), kc),
            "LCS_T": lambda kc: mt(r("MOD_LCTL") | r("MOD_LSFT"), kc),
            "MEH_T": lambda kc: mt(r("MOD_LCTL") | r("MOD_LSFT") | r("MOD_LALT"), kc),
            "LCAG_T": lambda kc: mt(r("MOD_LCTL") | r("MOD_LALT") | r("MOD_LGUI"), kc),
            "RCAG_T": lambda kc: mt(r("MOD_RCTL") | r("MOD_RALT") | r("MOD_RGUI"), kc),
            "HYPR_T": lambda kc: mt(r("MOD_LCTL") | r("MOD_LSFT") | r("MOD_LALT") | r("MOD_LGUI"), kc),
            "ALL_T": lambda kc: mt(r("MOD_LCTL") | r("MOD_LSFT") | r("MOD_LALT") | r("MOD_LGUI"), kc),
            "SGUI_T": lambda kc: mt(r("MOD_LGUI") | r("MOD_LSFT"), kc),
            "SCMD_T": lambda kc: mt(r("MOD_LGUI") | r("MOD_LSFT"), kc),
            "SWIN_T": lambda kc: mt(r("MOD_LGUI") | r("MOD_LSFT"), kc),
            "LSG_T": lambda kc: mt(r("MOD_LGUI") | r("MOD_LSFT"), kc),
            "LCA_T": lambda kc: mt(r("MOD_LCTL") | r("MOD_LALT"), kc),
            "LSA_T": lambda kc: mt(r("MOD_LSFT") | r("MOD_LALT"), kc),
            "LAG_T": lambda kc: mt(r("MOD_LALT") | r("MOD_LGUI"), kc),
            "RSA_T": lambda kc: mt(r("MOD_RSFT") | r("MOD_RALT"), kc),
            "SAGR_T": lambda kc: mt(r("MOD_RSFT") | r("MOD_RALT"), kc),
            "RCS_T": lambda kc: mt(r("MOD_RCTL") | r("MOD_RSFT"), kc),
            "LCG_T": lambda kc: mt(r("MOD_LCTL") | r("MOD_LGUI"), kc),
            "RCG_T": lambda kc: mt(r("MOD_RCTL") | r("MOD_RGUI"), kc),
        }
        for x in range(16):
            fns[f"LT{x}"] = lambda kc, layer=x: r("QK_LAYER_TAP") | ((layer & 0xF) << 8) | (kc & 0xFF)
        return fns

    def _eval_ast(self, node: ast.AST) -> int:
        if isinstance(node, ast.Expression):
            return self._eval_ast(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, int):
            return int(node.value)
        if isinstance(node, ast.Name):
            if node.id in self.names:
                return self.names[node.id]
            raise ValueError(f"Unknown keycode: {node.id}")
        if isinstance(node, ast.BinOp):
            ops = {ast.BitOr: operator.or_, ast.BitAnd: operator.and_, ast.BitXor: operator.xor}
            if type(node.op) in ops:
                return ops[type(node.op)](self._eval_ast(node.left), self._eval_ast(node.right))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            fn = self.functions.get(node.func.id)
            if fn is not None and not node.keywords:
                args = [self._eval_ast(a) for a in node.args]
                return int(fn(*args))
        raise ValueError(f"Invalid keycode expression: {ast.dump(node)}")

    def deserialize(self, val: int | str) -> int:
        if isinstance(val, int):
            return val
        s = val.strip()
        if s in self.names:
            return self.names[s]
        tree = ast.parse(s, mode="eval")
        return self._eval_ast(tree)

    @staticmethod
    def _format_mod_mask(mod: int) -> str:
        exact = {
            0x01: "MOD_LCTL", 0x02: "MOD_LSFT", 0x04: "MOD_LALT", 0x08: "MOD_LGUI",
            0x07: "MOD_MEH", 0x0F: "MOD_HYPR",
            0x11: "MOD_RCTL", 0x12: "MOD_RSFT", 0x14: "MOD_RALT", 0x18: "MOD_RGUI",
        }
        if mod in exact:
            return exact[mod]
        side = "R" if (mod & 0x10) else "L"
        bits = [(0x01, f"MOD_{side}CTL"), (0x02, f"MOD_{side}SFT"), (0x04, f"MOD_{side}ALT"), (0x08, f"MOD_{side}GUI")]
        parts = [name for bit, name in bits if mod & bit]
        return " | ".join(parts) if parts else f"0x{mod:X}"

    def serialize(self, code: int) -> str:
        if code in self.rev_full:
            return self.rev_full[code]
        outer = code & 0xFF00
        inner = code & 0x00FF
        inner_name = self.rev_basic.get(inner, f"0x{inner:02X}")
        mod_prefixes = {
            0x0100: "LCTL", 0x0200: "LSFT", 0x0400: "LALT", 0x0800: "LGUI",
            0x1100: "RCTL", 0x1200: "RSFT", 0x1400: "RALT", 0x1800: "RGUI",
            0x0300: "C_S", 0x0500: "LCA", 0x0600: "LSA", 0x0700: "MEH",
            0x0900: "LCG", 0x0A00: "SGUI", 0x0C00: "LAG", 0x0D00: "LCAG",
            0x0F00: "HYPR", 0x1300: "RCS", 0x1600: "RSA", 0x1900: "RCG",
        }
        if outer in mod_prefixes:
            return f"{mod_prefixes[outer]}({inner_name})"
        if (code & 0xE000) == self._r("QK_MOD_TAP"):
            mod = (code >> 8) & 0x1F
            mt_names = {
                0x01: "LCTL_T", 0x02: "LSFT_T", 0x04: "LALT_T", 0x08: "LGUI_T",
                0x11: "RCTL_T", 0x12: "RSFT_T", 0x14: "RALT_T", 0x18: "RGUI_T",
                0x03: "C_S_T", 0x05: "LCA_T", 0x06: "LSA_T", 0x07: "MEH_T",
                0x09: "LCG_T", 0x0A: "SGUI_T", 0x0C: "LAG_T", 0x0D: "LCAG_T",
                0x0F: "HYPR_T", 0x13: "RCS_T", 0x16: "RSA_T", 0x19: "RCG_T",
            }
            if mod in mt_names:
                return f"{mt_names[mod]}({inner_name})"
            return f"MT({self._format_mod_mask(mod)}, {inner_name})"
        if (code & 0xF000) == self._r("QK_LAYER_TAP"):
            layer = (code >> 8) & 0xF
            return f"LT({layer}, {inner_name})"
        lm_base = self._r("QK_LAYER_MOD")
        lm_shift = self._r("QMK_LM_SHIFT")
        lm_mask = self._r("QMK_LM_MASK")
        if (code & 0xFF00) == lm_base or (self.vial_protocol >= 6 and (code & 0xFE00) == lm_base):
            layer = (code >> lm_shift) & 0xF
            mod = code & lm_mask
            return f"LM({layer}, {self._format_mod_mask(mod)})"
        td_base = self._r("QK_TAP_DANCE")
        if (code & 0xFF00) == td_base:
            return f"TD({inner})"
        layer_mask = 0x1F if self.vial_protocol >= 6 else 0xFF
        prefix_mask = 0xFFE0 if self.vial_protocol >= 6 else 0xFF00
        for op_name, fn_name in (
            ("QK_MOMENTARY", "MO"),
            ("QK_DEF_LAYER", "DF"),
            ("QK_TOGGLE_LAYER", "TG"),
            ("QK_ONE_SHOT_LAYER", "OSL"),
            ("QK_LAYER_TAP_TOGGLE", "TT"),
        ):
            if (code & prefix_mask) == self._r(op_name):
                return f"{fn_name}({code & layer_mask})"
        if (code & prefix_mask) == self._r("QK_TO"):
            return f"TO({code & layer_mask})"
        return f"0x{code:04X}"


class HidDeviceInfo(ctypes.Structure):
    pass


HidDeviceInfo._fields_ = [
    ("path", ctypes.c_char_p),
    ("vendor_id", ctypes.c_ushort),
    ("product_id", ctypes.c_ushort),
    ("serial_number", ctypes.c_wchar_p),
    ("release_number", ctypes.c_ushort),
    ("manufacturer_string", ctypes.c_wchar_p),
    ("product_string", ctypes.c_wchar_p),
    ("usage_page", ctypes.c_ushort),
    ("usage", ctypes.c_ushort),
    ("interface_number", ctypes.c_int),
    ("next", ctypes.POINTER(HidDeviceInfo)),
    ("bus_type", ctypes.c_int),
]


def _hidapi_candidates() -> list[str]:
    script_dir = Path(__file__).resolve().parent
    repo_root = script_dir.parent if script_dir.name == "src" else script_dir
    raw: list[str | None]
    if sys.platform.startswith("linux"):
        raw = [
            "libhidapi-hidraw.so.0",
            "libhidapi-hidraw.so",
            ctypes.util.find_library("hidapi-hidraw"),
            "libhidapi-libusb.so.0",
            "libhidapi-libusb.so",
            ctypes.util.find_library("hidapi-libusb"),
        ]
    elif sys.platform == "darwin":
        raw = [
            "/opt/homebrew/lib/libhidapi.dylib",
            "/usr/local/lib/libhidapi.dylib",
            "libhidapi.dylib",
            "libhidapi.0.dylib",
            ctypes.util.find_library("hidapi"),
        ]
    elif sys.platform == "win32":
        raw = [
            str(repo_root / "hidapi.dll"),
            str(repo_root / "libhidapi-0.dll"),
            str(script_dir / "hidapi.dll"),
            str(script_dir / "libhidapi-0.dll"),
            "hidapi.dll",
            "libhidapi-0.dll",
            ctypes.util.find_library("hidapi"),
        ]
    else:
        raw = [
            "libhidapi-hidraw.so.0",
            "libhidapi.so.0",
            "libhidapi.so",
            ctypes.util.find_library("hidapi"),
        ]
    seen: set[str] = set()
    candidates: list[str] = []
    for item in raw:
        if item and item not in seen:
            seen.add(item)
            candidates.append(item)
    return candidates


def load_hidapi() -> ctypes.CDLL:
    for name in _hidapi_candidates():
        try:
            lib = ctypes.CDLL(name)
            lib.hid_init.argtypes = []
            lib.hid_init.restype = ctypes.c_int
            lib.hid_exit.argtypes = []
            lib.hid_exit.restype = ctypes.c_int
            lib.hid_enumerate.argtypes = [ctypes.c_ushort, ctypes.c_ushort]
            lib.hid_enumerate.restype = ctypes.POINTER(HidDeviceInfo)
            lib.hid_free_enumeration.argtypes = [ctypes.POINTER(HidDeviceInfo)]
            lib.hid_free_enumeration.restype = None
            lib.hid_open_path.argtypes = [ctypes.c_char_p]
            lib.hid_open_path.restype = ctypes.c_void_p
            lib.hid_close.argtypes = [ctypes.c_void_p]
            lib.hid_close.restype = None
            lib.hid_write.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t]
            lib.hid_write.restype = ctypes.c_int
            lib.hid_read_timeout.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_int]
            lib.hid_read_timeout.restype = ctypes.c_int
            lib.hid_error.argtypes = [ctypes.c_void_p]
            lib.hid_error.restype = ctypes.c_wchar_p
            lib.hid_init()
            return lib
        except OSError:
            continue

    if sys.platform.startswith("linux"):
        hint = (
            "Install it with: sudo apt install libhidapi-hidraw0 (Debian/Ubuntu), "
            "sudo pacman -S hidapi (Arch), or sudo dnf install hidapi (Fedora)."
        )
    elif sys.platform == "darwin":
        hint = "Install it with Homebrew: brew install hidapi"
    elif sys.platform == "win32":
        hint = (
            "Download the Windows release from https://github.com/libusb/hidapi/releases "
            "and place x64/hidapi.dll in the repository root or src/ (or in a folder on PATH)."
        )
    else:
        hint = "Install the native hidapi shared library for your OS."
    raise RuntimeError(f"Failed to load native hidapi library. {hint} See docs/FLASHING.md.")


def find_vial_devices(
    lib: ctypes.CDLL,
    vid: int | None = None,
    pid: int | None = None,
    path: str | None = None,
) -> list[dict[str, Any]]:
    devs = lib.hid_enumerate(vid or 0, pid or 0)
    out: list[dict[str, Any]] = []
    seen_paths: set[str] = set()
    cur = devs
    while cur:
        info = cur.contents
        dev_path = info.path.decode("utf-8", errors="replace") if info.path else ""
        serial = info.serial_number or ""
        if dev_path and dev_path not in seen_paths:
            is_raw = info.usage_page == 0xFF60 and info.usage == 0x61
            matches_vial = VIAL_SERIAL_NUMBER_MAGIC in serial
            matches_filter = (path is None or dev_path == path) and (vid is None or info.vendor_id == vid) and (pid is None or info.product_id == pid)
            if is_raw and matches_filter and (matches_vial or (vid is not None and pid is not None) or path is not None):
                seen_paths.add(dev_path)
                out.append({
                    "path": dev_path,
                    "vendor_id": info.vendor_id,
                    "product_id": info.product_id,
                    "serial_number": serial,
                    "manufacturer": info.manufacturer_string or "",
                    "product": info.product_string or "",
                })
        cur = info.next
    if devs:
        lib.hid_free_enumeration(devs)
    return out


class VialHidClient:
    """Raw HID client for communicating with Vial keyboards."""

    def __init__(self, lib: ctypes.CDLL, dev_path: str):
        self.lib = lib
        self.dev_path = dev_path
        self.handle = None

    def __enter__(self) -> "VialHidClient":
        self.handle = self.lib.hid_open_path(self.dev_path.encode("utf-8"))
        if not self.handle:
            err = self.lib.hid_error(None)
            perm_hint = ""
            if sys.platform.startswith("linux"):
                if not os.access(self.dev_path, os.R_OK | os.W_OK):
                    perm_hint = (
                        " (insufficient hidraw permissions: install udev rules 59-vial.rules "
                        "or run with sudo; see docs/FLASHING.md)"
                    )
            elif sys.platform == "darwin":
                perm_hint = (
                    " (grant Input Monitoring permission to your terminal in "
                    "System Settings -> Privacy & Security -> Input Monitoring, and close Vial)"
                )
            elif sys.platform == "win32":
                perm_hint = (
                    " (close the Vial app / vial.rocks tabs, or try running your terminal as Administrator)"
                )
            raise RuntimeError(f"Failed to open {self.dev_path}: {err}{perm_hint}")
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        if self.handle:
            self.lib.hid_close(self.handle)
            self.handle = None

    def send(self, msg: bytes, retries: int = 20) -> bytes:
        if len(msg) > MSG_LEN:
            raise ValueError(f"HID message too long ({len(msg)} > {MSG_LEN})")
        padded = msg + b"\x00" * (MSG_LEN - len(msg))
        out_buf = b"\x00" + padded
        in_buf = ctypes.create_string_buffer(MSG_LEN)

        for attempt in range(retries):
            if attempt > 0:
                time.sleep(0.05)
            written = self.lib.hid_write(self.handle, out_buf, len(out_buf))
            if written != len(out_buf):
                continue
            read_len = self.lib.hid_read_timeout(self.handle, in_buf, MSG_LEN, 500)
            if read_len > 0:
                return in_buf.raw[:read_len]
        err = self.lib.hid_error(self.handle)
        raise RuntimeError(f"HID communication error with {self.dev_path}: {err}")


def serialize_macros(macros: list[Any], macro_count: int, macro_memory: int, vial_protocol: int, codec: KeycodeCodec) -> bytes:
    """Serializes macros into Vial's binary buffer format."""
    out_parts: list[bytes] = []
    for idx in range(macro_count):
        macro = macros[idx] if idx < len(macros) else []
        buf = bytearray()
        for act in macro:
            tag = act[0]
            if tag == "text":
                buf.extend(str(act[1]).encode("utf-8"))
            elif tag in ("tap", "down", "up"):
                base_op = {"tap": SS_TAP_CODE, "down": SS_DOWN_CODE, "up": SS_UP_CODE}[tag]
                ext_op = {"tap": VIAL_MACRO_EXT_TAP, "down": VIAL_MACRO_EXT_DOWN, "up": VIAL_MACRO_EXT_UP}[tag]
                for kc_str in act[1:]:
                    kc = codec.deserialize(kc_str)
                    if vial_protocol >= VIAL_PROTOCOL_ADVANCED_MACROS:
                        buf.append(SS_QMK_PREFIX)
                    if kc < 256:
                        buf.append(base_op)
                        buf.append(kc)
                    else:
                        buf.append(ext_op)
                        if kc % 256 == 0:
                            kc = 0xFF00 | (kc >> 8)
                        buf.extend(struct.pack("<H", kc))
            elif tag == "delay":
                if vial_protocol < VIAL_PROTOCOL_ADVANCED_MACROS:
                    raise RuntimeError("ActionDelay requires vial_protocol >= 2")
                delay = int(act[1])
                buf.extend(struct.pack("BBBB", SS_QMK_PREFIX, SS_DELAY_CODE, (delay % 255) + 1, (delay // 255) + 1))
            else:
                raise ValueError(f"Unknown macro action: {tag}")
        out_parts.append(bytes(buf))
    raw = b"\x00".join(out_parts) + b"\x00"
    if len(raw) > macro_memory:
        raise ValueError(f"Macros ({len(raw)} bytes) exceed available memory ({macro_memory} bytes)")
    return raw


def parse_kle_rowcols(keymap_kle: list[Any]) -> tuple[set[tuple[int, int]], int]:
    """Extracts valid (row, col) matrix positions and encoder count from a Vial KLE layout."""
    rowcols: set[tuple[int, int]] = set()
    encoder_count = 0
    for item in keymap_kle:
        if not isinstance(item, list):
            continue
        for elem in item:
            if not isinstance(elem, str):
                continue
            labels = elem.split("\n")
            lbl0 = labels[0] if len(labels) > 0 else ""
            lbl4 = labels[4] if len(labels) > 4 else ""
            if lbl4 == "e" and "," in lbl0:
                idx_s, _ = lbl0.split(",", 1)
                encoder_count = max(encoder_count, int(idx_s) + 1)
            elif "," in lbl0:
                r_s, c_s = lbl0.split(",", 1)
                rowcols.add((int(r_s), int(c_s)))
    return rowcols, encoder_count


def ensure_unlocked(client: VialHidClient, st: TermStyle | None = None) -> None:
    st = st or TermStyle(enabled=False)
    keys_info = client.send(struct.pack("BB", CMD_VIA_VIAL_PREFIX, CMD_VIAL_GET_UNLOCK_STATUS))
    if keys_info[0] == 1:
        return
    hold_rc = []
    for x in range(15):
        r, c = keys_info[2 + x * 2], keys_info[3 + x * 2]
        if r != 255 and c != 255:
            hold_rc.append((r, c))
    print(f"\n⚠️  {st.yellow('WARNING:')} Keyboard is locked (unlock required to modify macros or assign QK_BOOT).")
    print(f"    🔒 Hold the unlock keys at matrix coordinates: {st.bold(str(hold_rc))}")
    client.send(struct.pack("BB", CMD_VIA_VIAL_PREFIX, CMD_VIAL_UNLOCK_START))
    while True:
        poll = client.send(struct.pack("BB", CMD_VIA_VIAL_PREFIX, CMD_VIAL_UNLOCK_POLL))
        if poll[0] == 1:
            print(f"\n✅ {st.green('UNLOCKED:')} Keyboard unlocked.")
            return
        print(f"\r    ⏳ Waiting for unlock (counter: {st.yellow(str(poll[2]))})...", end="", flush=True)
        time.sleep(0.2)


class VilSafetyError(ValueError):
    """Raised when flashing a .vil file would be unsafe or incompatible with the keyboard."""


_LAYER_CALL_RE = re.compile(r"^(?:MO|TG|TO|DF|TT|OSL|LT|LM)\(\s*(-?\d+)")


def read_keyboard_state(client: VialHidClient) -> dict[str, Any]:
    data = client.send(struct.pack("B", CMD_VIA_GET_PROTOCOL_VERSION))
    if len(data) < 3:
        raise RuntimeError("Invalid VIA protocol version response from device.")
    via_protocol = struct.unpack(">H", data[1:3])[0]
    if via_protocol < 9:
        raise RuntimeError(f"Unsupported or unknown VIA protocol version: {via_protocol} (expected >= 9 for Vial).")

    data = client.send(struct.pack("BB", CMD_VIA_VIAL_PREFIX, CMD_VIAL_GET_KEYBOARD_ID))
    if len(data) < 12:
        raise RuntimeError("Invalid Vial keyboard ID response from device.")
    vial_protocol, uid = struct.unpack("<IQ", data[0:12])
    if vial_protocol < 1 or vial_protocol > 20:
        raise RuntimeError(f"Unsupported or unknown Vial protocol version: {vial_protocol}.")

    sz_data = client.send(struct.pack("BB", CMD_VIA_VIAL_PREFIX, CMD_VIAL_GET_SIZE))
    if len(sz_data) < 4:
        raise RuntimeError("Invalid Vial definition size response from device.")
    sz = struct.unpack("<I", sz_data[0:4])[0]
    if sz == 0 or sz > 1_048_576:
        raise RuntimeError(f"Invalid Vial definition payload size: {sz} bytes (refusing to read unknown device).")

    payload = bytearray()
    block = 0
    while len(payload) < sz:
        chunk = client.send(struct.pack("<BBI", CMD_VIA_VIAL_PREFIX, CMD_VIAL_GET_DEFINITION, block))
        payload.extend(chunk[: min(MSG_LEN, sz - len(payload))])
        block += 1
    try:
        definition = json.loads(lzma.decompress(bytes(payload)))
    except Exception as exc:
        raise RuntimeError(f"Corrupted or unreadable Vial keyboard definition payload: {exc}") from exc

    if not isinstance(definition, dict) or "matrix" not in definition or "layouts" not in definition:
        raise RuntimeError("Incomplete Vial keyboard definition (missing 'matrix' or 'layouts').")

    rows = int(definition["matrix"].get("rows", 0))
    cols = int(definition["matrix"].get("cols", 0))
    if rows <= 0 or cols <= 0:
        raise RuntimeError(f"Invalid keyboard matrix dimensions reported by device: {rows}x{cols}.")

    custom_keycodes = definition.get("customKeycodes")
    layout_labels = definition.get("layouts", {}).get("labels")
    kle_keymap = definition.get("layouts", {}).get("keymap")
    if not isinstance(kle_keymap, list) or not kle_keymap:
        raise RuntimeError("Invalid or empty KLE keymap definition reported by device.")
    rowcols, encoder_count = parse_kle_rowcols(kle_keymap)
    if not rowcols:
        raise RuntimeError("Keyboard definition contains no valid matrix key coordinates.")

    layers_resp = client.send(struct.pack("B", CMD_VIA_GET_LAYER_COUNT))
    layers = layers_resp[1] if len(layers_resp) >= 2 else 0
    if layers <= 0 or layers > 32:
        raise RuntimeError(f"Invalid layer count reported by device: {layers}.")
    codec = KeycodeCodec(vial_protocol, custom_keycodes)

    # Current keymap buffer
    km_size = layers * rows * cols * 2
    km_buf = bytearray()
    for off in range(0, km_size, BUFFER_FETCH_CHUNK):
        chunk_sz = min(BUFFER_FETCH_CHUNK, km_size - off)
        resp = client.send(struct.pack(">BHB", CMD_VIA_KEYMAP_GET_BUFFER, off, chunk_sz))
        km_buf.extend(resp[4 : 4 + chunk_sz])

    keymap: dict[tuple[int, int, int], int] = {}
    for l in range(layers):
        for r, c in rowcols:
            off = l * rows * cols * 2 + r * cols * 2 + c * 2
            keymap[(l, r, c)] = struct.unpack(">H", km_buf[off : off + 2])[0]

    # Encoders
    encoders: dict[tuple[int, int, int], int] = {}
    for l in range(layers):
        for e in range(encoder_count):
            resp = client.send(struct.pack("BBBB", CMD_VIA_VIAL_PREFIX, CMD_VIAL_GET_ENCODER, l, e))
            encoders[(l, e, 0)] = struct.unpack(">H", resp[0:2])[0]
            encoders[(l, e, 1)] = struct.unpack(">H", resp[2:4])[0]

    # Layout options
    layout_options = -1
    if layout_labels:
        resp = client.send(struct.pack("BB", CMD_VIA_GET_KEYBOARD_VALUE, VIA_LAYOUT_OPTIONS))
        layout_options = struct.unpack(">I", resp[2:6])[0]

    # Macros
    macro_count = client.send(struct.pack("B", CMD_VIA_MACRO_GET_COUNT))[1]
    macro_mem_resp = client.send(struct.pack("B", CMD_VIA_MACRO_GET_BUFFER_SIZE))
    macro_memory = struct.unpack(">H", macro_mem_resp[1:3])[0]
    macro_buf = bytearray()
    if macro_memory:
        for off in range(0, macro_memory, BUFFER_FETCH_CHUNK):
            chunk_sz = min(BUFFER_FETCH_CHUNK, macro_memory - off)
            resp = client.send(struct.pack(">BHB", CMD_VIA_MACRO_GET_BUFFER, off, chunk_sz))
            macro_buf.extend(resp[4 : 4 + chunk_sz])
            if macro_buf.count(b"\x00") > macro_count:
                break
        parts = bytes(macro_buf).split(b"\x00") + [b""] * macro_count
        macro_bytes = b"\x00".join(parts[:macro_count]) + b"\x00"
    else:
        macro_bytes = b""

    # Dynamic entries
    td_count = combo_count = ko_count = ar_count = 0
    tap_dances: list[bytes] = []
    combos: list[bytes] = []
    key_overrides: list[bytes] = []
    alt_repeats: list[bytes] = []
    if vial_protocol >= VIAL_PROTOCOL_DYNAMIC:
        dyn = client.send(struct.pack("BBB", CMD_VIA_VIAL_PREFIX, CMD_VIAL_DYNAMIC_ENTRY_OP, DYNAMIC_VIAL_GET_NUMBER_OF_ENTRIES))
        td_count, combo_count, ko_count, ar_count = dyn[0], dyn[1], dyn[2], dyn[3]

        def fetch_dyn(cmd: int, count: int, size: int) -> list[bytes]:
            items = []
            for idx in range(count):
                r_dyn = client.send(struct.pack("BBBB", CMD_VIA_VIAL_PREFIX, CMD_VIAL_DYNAMIC_ENTRY_OP, cmd, idx))
                if r_dyn[0] != 0:
                    raise RuntimeError(f"Failed to read dynamic entry cmd={cmd} idx={idx}")
                items.append(r_dyn[1 : 1 + size])
            return items

        tap_dances = fetch_dyn(DYNAMIC_VIAL_TAP_DANCE_GET, td_count, 10)
        combos = fetch_dyn(DYNAMIC_VIAL_COMBO_GET, combo_count, 10)
        key_overrides = fetch_dyn(DYNAMIC_VIAL_KEY_OVERRIDE_GET, ko_count, 10)
        alt_repeats = fetch_dyn(DYNAMIC_VIAL_ALT_REPEAT_KEY_GET, ar_count, 6)

    # QMK Settings
    supported_qsids: list[int] = []
    settings: dict[int, int] = {}
    if vial_protocol >= VIAL_PROTOCOL_QMK_SETTINGS:
        cur = 0
        while cur != 0xFFFF:
            resp = client.send(struct.pack("<BBH", CMD_VIA_VIAL_PREFIX, CMD_VIAL_QMK_SETTINGS_QUERY, cur))
            for x in range(0, len(resp), 2):
                qsid = int.from_bytes(resp[x : x + 2], "little")
                cur = max(cur, qsid)
                if qsid != 0xFFFF:
                    supported_qsids.append(qsid)
        for qsid in supported_qsids:
            if qsid not in QSID_WIDTH:
                continue
            resp = client.send(struct.pack("<BBH", CMD_VIA_VIAL_PREFIX, CMD_VIAL_QMK_SETTINGS_GET, qsid))
            if resp[0] == 0:
                w = QSID_WIDTH[qsid]
                settings[qsid] = int.from_bytes(resp[1 : 1 + w], "little")

    return {
        "via_protocol": via_protocol,
        "vial_protocol": vial_protocol,
        "uid": uid,
        "name": definition.get("name", "Vial Keyboard"),
        "rows": rows,
        "cols": cols,
        "layers": layers,
        "encoder_count": encoder_count,
        "layout_labels": layout_labels,
        "layout_options": layout_options,
        "keymap": keymap,
        "encoders": encoders,
        "macro_count": macro_count,
        "macro_memory": macro_memory,
        "macro_bytes": macro_bytes,
        "td_count": td_count,
        "tap_dances": tap_dances,
        "combo_count": combo_count,
        "combos": combos,
        "ko_count": ko_count,
        "key_overrides": key_overrides,
        "ar_count": ar_count,
        "alt_repeats": alt_repeats,
        "settings": settings,
        "codec": codec,
    }


@dataclass
class CompatibilityCheck:
    name: str
    status: str  # "PASS", "WARN", "FAIL"
    detail: str


@dataclass
class CompatibilityReport:
    checks: list[CompatibilityCheck]

    @property
    def compatible(self) -> bool:
        return all(c.status != "FAIL" for c in self.checks)

    @property
    def errors(self) -> list[str]:
        return [f"{c.name}: {c.detail}" for c in self.checks if c.status == "FAIL"]

    @property
    def warnings(self) -> list[str]:
        return [f"{c.name}: {c.detail}" for c in self.checks if c.status == "WARN"]


def check_keyboard_compatibility(
    vil: Any,
    state: dict[str, Any] | None = None,
    *,
    force: bool = False,
    codec: KeycodeCodec | None = None,
) -> CompatibilityReport:
    """Tests full compatibility between a .vil configuration and a Vial keyboard before flashing.

    Checks structure, VIA/Vial protocol, UID, matrix dimensions, physical switch coordinate mask,
    layer limits & activators, keycode validity & Layer 0 usability, and hardware capabilities
    (encoders, macros, tap-dance, combos, key overrides, alt-repeat keys, QMK settings).
    """
    checks: list[CompatibilityCheck] = []

    def add(name: str, status: str, detail: str) -> None:
        checks.append(CompatibilityCheck(name=name, status=status, detail=detail))

    # 1. Structure check
    if not isinstance(vil, dict):
        add("Structure", "FAIL", "Invalid .vil file: top-level JSON value must be an object.")
        return CompatibilityReport(checks)

    layout = vil.get("layout")
    if not isinstance(layout, list) or not layout:
        add("Structure", "FAIL", "Invalid .vil file: 'layout' must be a non-empty list of layers.")
        return CompatibilityReport(checks)

    if not isinstance(layout[0], list) or not layout[0] or not isinstance(layout[0][0], list):
        add("Structure", "FAIL", "Invalid .vil file: Layer 0 must be a non-empty 2D matrix.")
        return CompatibilityReport(checks)

    vil_rows = len(layout[0])
    vil_cols = len(layout[0][0])
    if vil_rows <= 0 or vil_cols <= 0:
        add("Structure", "FAIL", f"Invalid .vil matrix dimensions: {vil_rows}x{vil_cols}.")
        return CompatibilityReport(checks)

    for li, layer in enumerate(layout):
        if not isinstance(layer, list) or len(layer) != vil_rows:
            add(
                "Structure",
                "FAIL",
                f"Malformed .vil layout: Layer {li} has {len(layer) if isinstance(layer, list) else 'invalid'} rows (expected {vil_rows}).",
            )
            return CompatibilityReport(checks)
        for ri, row in enumerate(layer):
            if not isinstance(row, list) or len(row) != vil_cols:
                add(
                    "Structure",
                    "FAIL",
                    f"Malformed .vil layout: Layer {li} row {ri} has {len(row) if isinstance(row, list) else 'invalid'} columns (expected {vil_cols}).",
                )
                return CompatibilityReport(checks)
    add("Structure", "PASS", f"Valid rectangular {vil_rows}x{vil_cols} layout ({len(layout)} layers)")

    # 2. Protocol compatibility
    if state is not None:
        vil_proto = vil.get("vial_protocol")
        hw_proto = state["vial_protocol"]
        if vil_proto is not None:
            try:
                vil_proto_int = int(vil_proto)
            except (TypeError, ValueError):
                add("Protocol", "FAIL", f"Invalid non-integer vial_protocol in .vil: {vil_proto!r}")
            else:
                if vil_proto_int > hw_proto:
                    add(
                        "Protocol",
                        "FAIL",
                        f".vil requires Vial protocol v{vil_proto_int}, but keyboard runs older Vial v{hw_proto}.",
                    )
                else:
                    add("Protocol", "PASS", f"VIA={state['via_protocol']}, Vial=v{hw_proto} (file v{vil_proto_int})")
        else:
            add("Protocol", "PASS", f"VIA={state['via_protocol']}, Vial=v{hw_proto}")

    # 3. UID check (overridable only with --force)
    if state is not None:
        vil_uid = vil.get("uid")
        if vil_uid is None:
            if force:
                add("UID", "WARN", "File has no UID; proceeding due to --force.")
            else:
                add("UID", "FAIL", "File is missing a keyboard UID. Refusing to flash an unidentified configuration without --force.")
        else:
            try:
                vil_uid_int = int(vil_uid)
            except (TypeError, ValueError):
                add("UID", "FAIL", f"Invalid non-integer UID in .vil file: {vil_uid!r}")
            else:
                if vil_uid_int != state["uid"]:
                    if force:
                        add("UID", "WARN", f"Ignoring UID mismatch ({vil_uid_int} != {state['uid']}) due to --force.")
                    else:
                        add(
                            "UID",
                            "FAIL",
                            f"File UID ({vil_uid_int}) does not match keyboard UID ({state['uid']}). Use --force to proceed anyway.",
                        )
                else:
                    add("UID", "PASS", f"Matches keyboard UID ({state['uid']})")

    # 4. Matrix dimension match (HARD safety check — never bypassed by --force)
    matrix_ok = True
    if state is not None:
        if vil_rows != state["rows"] or vil_cols != state["cols"]:
            matrix_ok = False
            add(
                "Matrix",
                "FAIL",
                f"Matrix dimension mismatch: .vil is {vil_rows}x{vil_cols}, but connected keyboard is "
                f"{state['rows']}x{state['cols']}. Refusing to flash an incompatible layout.",
            )
        else:
            add("Matrix", "PASS", f"{vil_rows}x{vil_cols} matches connected keyboard")

    # 5. Physical switch coordinate mask compatibility (catches different boards with identical RxC, e.g., Sofle vs Split65!)
    if state is not None and matrix_ok:
        hw_positions = {(r, c) for (l, r, c) in state["keymap"] if l == 0}
        vil_positions = {
            (r, c)
            for r, row in enumerate(layout[0])
            for c, code in enumerate(row)
            if code != -1
        }
        missing_in_vil = sorted(hw_positions - vil_positions)
        extra_in_vil = sorted(vil_positions - hw_positions)
        has_layout_options = bool(state.get("layout_labels"))

        if not missing_in_vil and not extra_in_vil:
            add("Physical Layout", "PASS", f"All {len(hw_positions)} physical key positions match keyboard definition")
        elif extra_in_vil:
            sample = extra_in_vil[:5]
            add(
                "Physical Layout",
                "FAIL",
                f"Physical layout mismatch: .vil maps {len(extra_in_vil)} key(s) absent from keyboard hardware "
                f"(e.g. {sample}) and misses {len(missing_in_vil)} hardware key(s). This .vil is for a different keyboard model.",
            )
        elif not has_layout_options:
            sample = missing_in_vil[:5]
            add(
                "Physical Layout",
                "FAIL",
                f"Physical layout mismatch: {len(missing_in_vil)} physical key(s) on the keyboard are unmapped (-1) in .vil "
                f"(e.g. {sample}).",
            )
        else:
            # Multi-layout PCB (e.g., ANSI/ISO): tolerate small unused alternate-layout slots, block large mismatches
            if len(missing_in_vil) > max(1, len(hw_positions) // 4):
                add(
                    "Physical Layout",
                    "FAIL",
                    f"Physical layout mismatch: {len(missing_in_vil)} of {len(hw_positions)} hardware key positions are unmapped (-1) in .vil.",
                )
            else:
                add(
                    "Physical Layout",
                    "WARN",
                    f"{len(missing_in_vil)} alternate-layout position(s) unmapped (-1) on multi-layout PCB.",
                )

    # 6. Layer count & activator bounds
    available_layers = state["layers"] if state is not None else len(layout)
    layer_errors: list[str] = []
    layer_warnings: list[str] = []
    if state is not None and len(layout) > state["layers"]:
        extra_active = [
            li
            for li in range(state["layers"], len(layout))
            if any(code not in (-1, "KC_TRNS", "KC_NO") for row in layout[li] for code in row)
        ]
        if extra_active:
            layer_errors.append(
                f".vil has active keys in layer(s) {extra_active}, exceeding keyboard limit of {state['layers']} layers (0..{state['layers'] - 1})."
            )
        else:
            layer_warnings.append(
                f".vil contains {len(layout)} layers while keyboard has {state['layers']}; extra layers are empty and will be ignored."
            )

    active_codec = codec or (state["codec"] if state is not None else KeycodeCodec(int(vil.get("vial_protocol", 6))))
    kc_no = active_codec.deserialize("KC_NO")
    kc_trns = active_codec.deserialize("KC_TRNS")
    kc_boot = active_codec.deserialize("QK_BOOT")

    keycode_errors: list[str] = []
    layer0_usable_keys = 0
    layer0_mapped_to_device = 0

    for li, layer in enumerate(layout[:available_layers]):
        for ri, row in enumerate(layer):
            for ci, code in enumerate(row):
                if code == -1:
                    continue
                if isinstance(code, str):
                    m = _LAYER_CALL_RE.match(code.strip())
                    if m:
                        target_layer = int(m.group(1))
                        if target_layer < 0 or target_layer >= available_layers:
                            layer_errors.append(
                                f"Layer activator '{code}' at L{li} ({ri},{ci}) targets non-existent layer {target_layer} "
                                f"(available layers: 0..{available_layers - 1})."
                            )
                try:
                    kc = active_codec.deserialize(code)
                except Exception as exc:
                    keycode_errors.append(f"Invalid or unknown keycode {code!r} at L{li} ({ri},{ci}): {exc}")
                    continue

                if li == 0:
                    if state is None or (0, ri, ci) in state["keymap"]:
                        layer0_mapped_to_device += 1
                        if kc not in (kc_no, kc_trns, kc_boot):
                            layer0_usable_keys += 1

    if layer_errors:
        add("Layers", "FAIL", "; ".join(layer_errors[:3]))
    elif layer_warnings:
        add("Layers", "WARN", "; ".join(layer_warnings))
    else:
        add("Layers", "PASS", f"{min(len(layout), available_layers)} layers compatible (all activators valid)")

    # 7. Keycodes & Base Layer usability (anti-brick)
    enc_layout = vil.get("encoder_layout")
    if isinstance(enc_layout, list):
        for li, layer in enumerate(enc_layout[:available_layers]):
            if not isinstance(layer, list):
                continue
            for ei, enc in enumerate(layer):
                if not isinstance(enc, (list, tuple)):
                    continue
                for di, code in enumerate(enc[:2]):
                    try:
                        active_codec.deserialize(code)
                    except Exception as exc:
                        keycode_errors.append(f"Invalid encoder keycode {code!r} at L{li} encoder {ei} dir {di}: {exc}")

    if keycode_errors:
        add("Keycodes & Base Layer", "FAIL", "; ".join(keycode_errors[:3]))
    elif state is not None and matrix_ok and layer0_mapped_to_device == 0:
        add(
            "Keycodes & Base Layer",
            "FAIL",
            "None of the physical keys on the connected keyboard are mapped on Layer 0 in this .vil file.",
        )
    elif layer0_usable_keys == 0:
        add(
            "Keycodes & Base Layer",
            "FAIL",
            "Layer 0 has no usable keys (all keys are KC_NO, KC_TRNS, QK_BOOT, or absent). "
            "Refusing to flash an unusable base layer.",
        )
    else:
        add("Keycodes & Base Layer", "PASS", f"All keycodes valid ({layer0_usable_keys} usable keys on Layer 0)")

    # 8. Hardware capabilities (encoders, macros, dynamic slots, QMK settings)
    if state is not None:
        cap_errors: list[str] = []
        cap_warnings: list[str] = []

        # Encoders
        if isinstance(enc_layout, list):
            for li, layer in enumerate(enc_layout[:available_layers]):
                if not isinstance(layer, list):
                    continue
                for ei, enc in enumerate(layer):
                    if ei >= state["encoder_count"] and isinstance(enc, (list, tuple)):
                        if any(k not in ("KC_TRNS", "KC_NO", -1) for k in enc[:2]):
                            cap_errors.append(
                                f"Active encoder binding at L{li} encoder {ei}, but keyboard has {state['encoder_count']} encoder(s)."
                            )

        # Macros (count + EEPROM buffer size)
        macros = vil.get("macro")
        if isinstance(macros, list):
            active_macro_indices = [i for i, m in enumerate(macros) if m]
            if active_macro_indices and (
                state["macro_count"] == 0
                or state["macro_memory"] == 0
                or max(active_macro_indices) >= state["macro_count"]
            ):
                cap_errors.append(
                    f"Active macro slot(s) {active_macro_indices} exceed keyboard capacity ({state['macro_count']} slots, {state['macro_memory']} bytes)."
                )
            elif state["macro_memory"] > 0 and not keycode_errors:
                try:
                    serialize_macros(macros, state["macro_count"], state["macro_memory"], state["vial_protocol"], active_codec)
                except ValueError as exc:
                    cap_errors.append(str(exc))

        # Tap Dance / Combo / Key Override / Alt-Repeat slot limits
        td_list = vil.get("tap_dance", [])
        if isinstance(td_list, list):
            active_td = [i for i, td in enumerate(td_list) if isinstance(td, list) and any(x != "KC_NO" for x in td[:4])]
            if active_td and max(active_td) >= state["td_count"]:
                cap_errors.append(f"Active Tap Dance slot {max(active_td)} exceeds keyboard limit ({state['td_count']} slots).")

        cb_list = vil.get("combo", [])
        if isinstance(cb_list, list):
            active_cb = [i for i, cb in enumerate(cb_list) if isinstance(cb, list) and any(x != "KC_NO" for x in cb)]
            if active_cb and max(active_cb) >= state["combo_count"]:
                cap_errors.append(f"Active Combo slot {max(active_cb)} exceeds keyboard limit ({state['combo_count']} slots).")

        ko_list = vil.get("key_override", [])
        if isinstance(ko_list, list):
            active_ko = [i for i, ko in enumerate(ko_list) if isinstance(ko, dict) and ko.get("trigger") != "KC_NO"]
            if active_ko and max(active_ko) >= state["ko_count"]:
                cap_errors.append(f"Active Key Override slot {max(active_ko)} exceeds keyboard limit ({state['ko_count']} slots).")

        ar_list = vil.get("alt_repeat_key", [])
        if isinstance(ar_list, list):
            active_ar = [i for i, ar in enumerate(ar_list) if isinstance(ar, dict) and ar.get("keycode", "KC_NO") != "KC_NO"]
            if active_ar and max(active_ar) >= state["ar_count"]:
                cap_errors.append(f"Active Alt-Repeat Key slot {max(active_ar)} exceeds keyboard limit ({state['ar_count']} slots).")

        # QMK Settings
        vil_settings = vil.get("settings")
        if isinstance(vil_settings, dict):
            unsupported_qsids = [q for q in vil_settings if int(q) not in state["settings"]]
            if unsupported_qsids:
                cap_warnings.append(f"Keyboard firmware does not expose QMK setting(s) {unsupported_qsids} (will be skipped).")

        if cap_errors:
            add("Hardware Capabilities", "FAIL", "; ".join(cap_errors[:3]))
        elif cap_warnings:
            add("Hardware Capabilities", "WARN", "; ".join(cap_warnings))
        else:
            add("Hardware Capabilities", "PASS", "Encoders, macros, dynamic slots, and settings compatible")

    return CompatibilityReport(checks)


def print_compatibility_report(report: CompatibilityReport, st: TermStyle | None = None, file: Any = None) -> None:
    st = st or TermStyle(enabled=False)
    stream = file if file is not None else sys.stdout
    print(f"🛡️  {st.cyan('Pre-flash compatibility check:')}", file=stream)
    for chk in report.checks:
        if chk.status == "PASS":
            icon = f"✅ {st.green(chk.name + ':')}"
        elif chk.status == "WARN":
            icon = f"⚠️  {st.yellow(chk.name + ':')}"
        else:
            icon = f"❌ {st.red(chk.name + ':')}"
        print(f"  {icon} {chk.detail}", file=stream)


def validate_vil_for_keyboard(
    vil: Any,
    state: dict[str, Any] | None = None,
    *,
    force: bool = False,
    codec: KeycodeCodec | None = None,
) -> list[str]:
    """Validates a .vil configuration before flashing; raises VilSafetyError on any incompatibility."""
    report = check_keyboard_compatibility(vil, state, force=force, codec=codec)
    if not report.compatible:
        raise VilSafetyError("; ".join(report.errors))
    return report.warnings

def compute_diff(state: dict[str, Any], vil: dict[str, Any]) -> dict[str, Any]:
    codec: KeycodeCodec = state["codec"]
    reset_kc = codec.deserialize("QK_BOOT")
    needs_unlock = False

    key_changes: list[tuple[int, int, int, int, int]] = []
    for l, layer in enumerate(vil.get("layout", [])):
        for r, row in enumerate(layer):
            for c, code in enumerate(row):
                if code == -1 or (l, r, c) not in state["keymap"]:
                    continue
                target_kc = codec.deserialize(code)
                cur_kc = state["keymap"][(l, r, c)]
                if target_kc != cur_kc:
                    key_changes.append((l, r, c, cur_kc, target_kc))
                    if target_kc == reset_kc:
                        needs_unlock = True

    enc_changes: list[tuple[int, int, int, int, int]] = []
    for l, layer in enumerate(vil.get("encoder_layout", [])):
        for e, enc in enumerate(layer):
            if not isinstance(enc, (list, tuple)) or len(enc) < 2:
                continue
            for d in (0, 1):
                if (l, e, d) not in state["encoders"]:
                    continue
                target_kc = codec.deserialize(enc[d])
                cur_kc = state["encoders"][(l, e, d)]
                if target_kc != cur_kc:
                    enc_changes.append((l, e, d, cur_kc, target_kc))
                    if target_kc == reset_kc:
                        needs_unlock = True

    layout_opt_change: tuple[int, int] | None = None
    target_lo = vil.get("layout_options", -1)
    if target_lo is None:
        target_lo = -1
    if state["layout_options"] != -1 and target_lo != -1 and int(target_lo) != state["layout_options"]:
        layout_opt_change = (state["layout_options"], int(target_lo))

    target_macro_bytes = b""
    macro_changed = False
    if isinstance(vil.get("macro"), list) and state["macro_memory"] > 0:
        target_macro_bytes = serialize_macros(
            vil["macro"], state["macro_count"], state["macro_memory"], state["vial_protocol"], codec
        )
        if target_macro_bytes != state["macro_bytes"]:
            macro_changed = True
            needs_unlock = True

    td_changes: list[tuple[int, bytes]] = []
    for idx, td in enumerate(vil.get("tap_dance", [])):
        if idx >= state["td_count"]:
            break
        raw = struct.pack(
            "<HHHHH",
            codec.deserialize(td[0]),
            codec.deserialize(td[1]),
            codec.deserialize(td[2]),
            codec.deserialize(td[3]),
            int(td[4]),
        )
        if raw != state["tap_dances"][idx]:
            td_changes.append((idx, raw))
            if reset_kc in struct.unpack("<HHHH", raw[:8]):
                needs_unlock = True

    combo_changes: list[tuple[int, bytes]] = []
    for idx, cb in enumerate(vil.get("combo", [])):
        if idx >= state["combo_count"]:
            break
        raw = struct.pack("<HHHHH", *(codec.deserialize(cb[i]) for i in range(5)))
        if raw != state["combos"][idx]:
            combo_changes.append((idx, raw))
            if codec.deserialize(cb[4]) == reset_kc:
                needs_unlock = True

    ko_changes: list[tuple[int, bytes]] = []
    for idx, ko in enumerate(vil.get("key_override", [])):
        if idx >= state["ko_count"]:
            break
        repl_kc = codec.deserialize(ko["replacement"])
        raw = struct.pack(
            "<HHHBBBB",
            codec.deserialize(ko["trigger"]),
            repl_kc,
            int(ko["layers"]),
            int(ko["trigger_mods"]),
            int(ko["negative_mod_mask"]),
            int(ko["suppressed_mods"]),
            int(ko["options"]),
        )
        if raw != state["key_overrides"][idx]:
            ko_changes.append((idx, raw))
            if repl_kc == reset_kc:
                needs_unlock = True

    ar_changes: list[tuple[int, bytes]] = []
    for idx, ar in enumerate(vil.get("alt_repeat_key", [])):
        if idx >= state["ar_count"]:
            break
        kc1 = codec.deserialize(ar["keycode"])
        kc2 = codec.deserialize(ar["alt_keycode"])
        raw = struct.pack("<HHBB", kc1, kc2, int(ar["allowed_mods"]), int(ar["options"]))
        if raw != state["alt_repeats"][idx]:
            ar_changes.append((idx, raw))
            if reset_kc in (kc1, kc2):
                needs_unlock = True

    setting_changes: list[tuple[int, int, int]] = []
    for qsid_s, val in vil.get("settings", {}).items():
        qsid = int(qsid_s)
        if qsid in state["settings"] and int(val) != state["settings"][qsid]:
            setting_changes.append((qsid, state["settings"][qsid], int(val)))

    total = (
        len(key_changes)
        + len(enc_changes)
        + (1 if layout_opt_change else 0)
        + (1 if macro_changed else 0)
        + len(td_changes)
        + len(combo_changes)
        + len(ko_changes)
        + len(ar_changes)
        + len(setting_changes)
    )

    return {
        "total": total,
        "needs_unlock": needs_unlock,
        "key_changes": key_changes,
        "enc_changes": enc_changes,
        "layout_opt_change": layout_opt_change,
        "macro_changed": macro_changed,
        "target_macro_bytes": target_macro_bytes,
        "td_changes": td_changes,
        "combo_changes": combo_changes,
        "ko_changes": ko_changes,
        "ar_changes": ar_changes,
        "setting_changes": setting_changes,
    }


def print_diff_summary(diff: dict[str, Any], codec: KeycodeCodec, st: TermStyle | None = None) -> None:
    st = st or TermStyle(enabled=False)
    if diff["total"] == 0:
        print(f"✅ {st.green('UP TO DATE:')} The keyboard already matches the .vil file.")
        return

    print(f"📝 {st.yellow('CHANGES DETECTED')} ({st.bold(str(diff['total']))} operations):")
    if diff["key_changes"]:
        print(f"  • {st.cyan('Keymap:')} {st.bold(str(len(diff['key_changes'])))} keys")
        for l, r, c, old_kc, new_kc in diff["key_changes"][:20]:
            print(f"      L{l} ({r},{c}): {st.yellow(codec.serialize(old_kc))} → {st.green(codec.serialize(new_kc))}")
        if len(diff["key_changes"]) > 20:
            more_count = len(diff["key_changes"]) - 20
            print(f"      {st.dim(f'... and {more_count} more keys')}")
    if diff["enc_changes"]:
        print(f"  • {st.cyan('Encoders:')} {st.bold(str(len(diff['enc_changes'])))} actions")
    if diff["layout_opt_change"]:
        old_lo, new_lo = diff["layout_opt_change"]
        print(f"  • {st.cyan('Layout options:')} {st.yellow(str(old_lo))} → {st.green(str(new_lo))}")
    if diff["macro_changed"]:
        print(f"  • {st.cyan('Macros:')} buffer updated")
    if diff["td_changes"]:
        print(f"  • {st.cyan('Tap Dance:')} {st.bold(str(len(diff['td_changes'])))} slots")
    if diff["combo_changes"]:
        print(f"  • {st.cyan('Combos:')} {st.bold(str(len(diff['combo_changes'])))} slots")
    if diff["ko_changes"]:
        print(f"  • {st.cyan('Key Overrides:')} {st.bold(str(len(diff['ko_changes'])))} slots")
    if diff["ar_changes"]:
        print(f"  • {st.cyan('Alt-Repeat Key:')} {st.bold(str(len(diff['ar_changes'])))} slots")
    if diff["setting_changes"]:
        print(f"  • {st.cyan('QMK Settings:')} {st.bold(str(len(diff['setting_changes'])))} parameters")
        for qsid, old_v, new_v in diff["setting_changes"]:
            print(f"      qsid {qsid}: {st.yellow(str(old_v))} → {st.green(str(new_v))}")


def apply_diff(client: VialHidClient, diff: dict[str, Any], st: TermStyle | None = None) -> None:
    if diff["needs_unlock"]:
        ensure_unlocked(client, st=st)

    for l, r, c, _, new_kc in diff["key_changes"]:
        client.send(struct.pack(">BBBBH", CMD_VIA_SET_KEYCODE, l, r, c, new_kc))

    for l, e, d, _, new_kc in diff["enc_changes"]:
        client.send(struct.pack(">BBBBBH", CMD_VIA_VIAL_PREFIX, CMD_VIAL_SET_ENCODER, l, e, d, new_kc))

    if diff["layout_opt_change"]:
        _, new_lo = diff["layout_opt_change"]
        client.send(struct.pack(">BBI", CMD_VIA_SET_KEYBOARD_VALUE, VIA_LAYOUT_OPTIONS, new_lo))

    if diff["macro_changed"]:
        data = diff["target_macro_bytes"]
        for off in range(0, len(data), BUFFER_FETCH_CHUNK):
            chunk = data[off : off + BUFFER_FETCH_CHUNK]
            client.send(struct.pack(">BHB", CMD_VIA_MACRO_SET_BUFFER, off, len(chunk)) + chunk)

    for idx, raw in diff["td_changes"]:
        client.send(struct.pack("BBBB", CMD_VIA_VIAL_PREFIX, CMD_VIAL_DYNAMIC_ENTRY_OP, DYNAMIC_VIAL_TAP_DANCE_SET, idx) + raw)

    for idx, raw in diff["combo_changes"]:
        client.send(struct.pack("BBBB", CMD_VIA_VIAL_PREFIX, CMD_VIAL_DYNAMIC_ENTRY_OP, DYNAMIC_VIAL_COMBO_SET, idx) + raw)

    for idx, raw in diff["ko_changes"]:
        client.send(struct.pack("BBBB", CMD_VIA_VIAL_PREFIX, CMD_VIAL_DYNAMIC_ENTRY_OP, DYNAMIC_VIAL_KEY_OVERRIDE_SET, idx) + raw)

    for idx, raw in diff["ar_changes"]:
        client.send(struct.pack("BBBB", CMD_VIA_VIAL_PREFIX, CMD_VIAL_DYNAMIC_ENTRY_OP, DYNAMIC_VIAL_ALT_REPEAT_KEY_SET, idx) + raw)

    for qsid, _, new_v in diff["setting_changes"]:
        w = QSID_WIDTH[qsid]
        client.send(
            struct.pack("<BBH", CMD_VIA_VIAL_PREFIX, CMD_VIAL_QMK_SETTINGS_SET, qsid)
            + new_v.to_bytes(w, "little")
        )


def parse_hex_or_int(val: str) -> int:
    return int(val, 0)


def discover_personal_vil_files(script_dir: Path) -> list[Path]:
    """Find personal (non-*.example.vil) .vil files in keyboards/ and repo root."""
    candidates: list[Path] = []
    seen: set[Path] = set()
    search_roots = [script_dir / "keyboards", script_dir]
    for root in search_roots:
        if not root.exists():
            continue
        iterator = root.rglob("*.vil") if root.name == "keyboards" else root.glob("*.vil")
        for path in sorted(iterator):
            if not path.is_file() or path.name.endswith(".example.vil"):
                continue
            if any(part.startswith(".") for part in path.relative_to(script_dir).parts):
                continue
            resolved = path.resolve()
            if resolved not in seen:
                seen.add(resolved)
                candidates.append(path)
    return candidates


def format_rel_path(path: Path, base: Path) -> str:
    try:
        return path.resolve().relative_to(base.resolve()).as_posix()
    except ValueError:
        return str(path)


def main() -> int:
    script_dir = Path(__file__).resolve().parent
    repo_root = script_dir.parent if script_dir.name == "src" else script_dir

    parser = argparse.ArgumentParser(description="Flash a .vil configuration file onto a Vial keyboard over USB HID.")
    parser.add_argument(
        "vil_pos",
        nargs="?",
        type=Path,
        help="Path to .vil file (auto-detected if a single personal .vil exists under keyboards/)",
    )
    parser.add_argument("--vil", type=Path, help="Explicit path to .vil file")
    parser.add_argument("-l", "--list", action="store_true", help="List detected Vial devices and exit")
    parser.add_argument("-n", "--dry-run", action="store_true", help="Show pending changes without writing to the keyboard")
    parser.add_argument("--check-compat", action="store_true", help="Test compatibility between the .vil file and the connected keyboard and exit (0 if compatible, 2 if incompatible)")
    parser.add_argument("--verify", action="store_true", help="Check whether the keyboard matches the .vil file (exit 0 if equal, 1 if different)")
    parser.add_argument("--no-verify", action="store_true", help="Skip final read-back verification after writing")
    parser.add_argument("-f", "--force", action="store_true", help="Ignore UID mismatch between the .vil file and the keyboard")
    parser.add_argument("--vid", type=parse_hex_or_int, help="Filter by Vendor ID (e.g., 0x55d4)")
    parser.add_argument("--pid", type=parse_hex_or_int, help="Filter by Product ID (e.g., 0x0664)")
    parser.add_argument("--path", help="Explicit HID device path (e.g., /dev/hidraw1 on Linux)")
    parser.add_argument("--no-color", action="store_true", help="Disable ANSI color output")
    args = parser.parse_args()

    out = make_style(sys.stdout, no_color=args.no_color)
    err = make_style(sys.stderr, no_color=args.no_color)

    vil_path: Path | None = args.vil or args.vil_pos
    if not args.list:
        if vil_path is None:
            personal_vils = discover_personal_vil_files(repo_root)
            if len(personal_vils) == 1:
                vil_path = personal_vils[0]
            elif len(personal_vils) > 1:
                print(
                    f"⚠️  {err.yellow('WARNING:')} Multiple personal .vil files found. Pass one explicitly (e.g. `make flash VIL=...`):",
                    file=sys.stderr,
                )
                for candidate in personal_vils:
                    print(f"  📄 {format_rel_path(candidate, repo_root)}", file=sys.stderr)
                return 2
            else:
                print(
                    f"❌ {err.red('ERROR:')} No personal .vil file found under `keyboards/`.",
                    file=sys.stderr,
                )
                print(
                    f"ℹ️  {err.cyan('TIP:')} Run `make new-keyboard NAME=sofle FROM=examples/split-columnar/sofle/sofle.vil` "
                    "to create your personal keymap, or pass a .vil path explicitly "
                    "(e.g. `make flash VIL=examples/split-columnar/sofle/sofle.vil FORCE=1`). "
                    "See docs/FLASHING.md.",
                    file=sys.stderr,
                )
                return 2
        elif not vil_path.exists():
            print(f"❌ {err.red('ERROR:')} File '{vil_path}' not found.", file=sys.stderr)
            return 2

    try:
        lib = load_hidapi()
    except RuntimeError as exc:
        print(f"❌ {err.red('ERROR:')} {exc}", file=sys.stderr)
        return 1

    try:
        devices = find_vial_devices(lib, vid=args.vid, pid=args.pid, path=args.path)
        if args.list:
            if not devices:
                print(f"⚠️  {out.yellow('WARNING:')} No Vial keyboard detected.")
                return 1
            for d in devices:
                dev_name = f"{d['manufacturer']} {d['product']}".strip()
                dev_meta = f"(VID=0x{d['vendor_id']:04X}, PID=0x{d['product_id']:04X}, serial={d['serial_number']})"
                print(f"⌨️  {out.cyan(d['path'])}: {out.bold(dev_name)} {out.dim(dev_meta)}")
            return 0

        assert vil_path is not None

        if not devices:
            print(f"❌ {err.red('ERROR:')} No Vial keyboard found. Check your USB cable/dongle or run with --list.", file=sys.stderr)
            return 1
        if len(devices) > 1:
            print(f"⚠️  {err.yellow('WARNING:')} Multiple Vial devices detected. Specify --path, --vid, or --pid:", file=sys.stderr)
            for d in devices:
                print(f"  ⌨️  {d['path']}: {d['manufacturer']} {d['product']} (0x{d['vendor_id']:04X}:0x{d['product_id']:04X})", file=sys.stderr)
            return 2

        vil = json.loads(vil_path.read_text(encoding="utf-8"))
        dev = devices[0]
        dev_name = f"{dev['manufacturer']} {dev['product']}".strip()
        dev_ids = f"(0x{dev['vendor_id']:04X}:0x{dev['product_id']:04X})"
        print(f"⌨️  {out.cyan('Keyboard:')} {out.bold(dev_name)} on {out.cyan(dev['path'])} {out.dim(dev_ids)}")

        with VialHidClient(lib, dev["path"]) as client:
            state = read_keyboard_state(client)
            print(
                f"ℹ️  {out.cyan('Protocol:')} VIA={out.bold(str(state['via_protocol']))} Vial={out.bold(str(state['vial_protocol']))} | "
                f"{out.cyan('UID:')} {out.bold(str(state['uid']))} | "
                f"{out.cyan('Matrix:')} {out.bold(str(state['rows']) + 'x' + str(state['cols']))} × {out.bold(str(state['layers']))} layers"
            )

            compat = check_keyboard_compatibility(vil, state, force=args.force)
            print_compatibility_report(compat, st=out if compat.compatible else err, file=sys.stdout if compat.compatible else sys.stderr)
            if not compat.compatible:
                print(
                    f"❌ {err.red('INCOMPATIBLE:')} Pre-flash compatibility test failed — aborting with 0 writes to protect the keyboard.",
                    file=sys.stderr,
                )
                return 2
            if args.check_compat:
                print(f"✅ {out.green('COMPATIBLE:')} {out.bold(str(vil_path))} is safe to flash onto {out.bold(dev_name)}.")
                return 0

            diff = compute_diff(state, vil)
            print_diff_summary(diff, state["codec"], st=out)

            if args.verify:
                return 0 if diff["total"] == 0 else 1
            if args.dry_run:
                if diff["total"] > 0:
                    print(f"🔍 {out.cyan('DRY-RUN:')} No changes were written to the keyboard.")
                return 0
            if diff["total"] == 0:
                return 0

            print(f"🚀 {out.cyan('Flashing')} {out.bold(str(diff['total']))} changes from {out.bold(str(vil_path))}...")
            apply_diff(client, diff, st=out)
            print(f"✅ {out.green('DONE:')} Write complete.")

            if not args.no_verify:
                state_after = read_keyboard_state(client)
                diff_after = compute_diff(state_after, vil)
                if diff_after["total"] == 0:
                    print(f"✅ {out.green('VERIFIED:')} The keyboard perfectly matches {out.bold(str(vil_path))}.")
                else:
                    print(f"⚠️  {err.yellow('WARNING:')} Differences still remain after writing:", file=sys.stderr)
                    print_diff_summary(diff_after, state_after["codec"], st=err)
                    return 1
        return 0
    except Exception as exc:
        print(f"❌ {err.red('ERROR:')} {exc}", file=sys.stderr)
        return 1
    finally:
        lib.hid_exit()


if __name__ == "__main__":
    raise SystemExit(main())
