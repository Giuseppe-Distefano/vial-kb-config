"""Shared test helpers and a protocol-accurate in-memory FakeVialKeyboard."""

from __future__ import annotations

import json
import lzma
import struct
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import flash_vil  # noqa: E402
import update_guide  # noqa: E402


def build_kle_keymap(rows: int, cols: int, active_positions: set[tuple[int, int]] | None = None, encoders: int = 0) -> list[list[str]]:
    """Builds a minimal valid KLE keymap definition matching the requested matrix."""
    kle: list[list[str]] = []
    for r in range(rows):
        row_items: list[str] = []
        for c in range(cols):
            if active_positions is None or (r, c) in active_positions:
                row_items.append(f"{r},{c}")
        if row_items:
            kle.append(row_items)
    if encoders > 0:
        enc_row: list[str] = []
        for e in range(encoders):
            enc_row.append(f"{e},0\n\n\n\ne")
            enc_row.append(f"{e},1\n\n\n\ne")
        kle.append(enc_row)
    return kle


class FakeVialKeyboard:
    """In-memory mock of a Vial USB HID keyboard implementing the VIA/Vial binary protocol.

    Records every write command in `self.write_ops` so tests can verify that no EEPROM
    write ever happens when a safety check fails, and verifies incremental flashing when
    writes are legitimately allowed.
    """

    def __init__(
        self,
        *,
        uid: int = 0x1122334455667788,
        name: str = "Unknown Test Board",
        rows: int = 3,
        cols: int = 5,
        layers: int = 4,
        via_protocol: int = 9,
        vial_protocol: int = 6,
        active_positions: set[tuple[int, int]] | None = None,
        encoders: int = 0,
        macro_count: int = 4,
        macro_memory: int = 64,
        custom_keycodes: list[dict[str, str]] | None = None,
        settings: dict[int, int] | None = None,
        layout_labels: list[Any] | None = None,
        unlocked: bool = True,
        raw_definition_override: bytes | None = None,
        definition_size_override: int | None = None,
    ) -> None:
        self.uid = uid
        self.name = name
        self.rows = rows
        self.cols = cols
        self.layers = layers
        self.via_protocol = via_protocol
        self.vial_protocol = vial_protocol
        self.encoders = encoders
        self.macro_count = macro_count
        self.macro_memory = macro_memory
        self.unlocked = unlocked
        self.write_ops: list[bytes] = []

        self.codec = flash_vil.KeycodeCodec(max(1, vial_protocol), custom_keycodes)
        self.active_positions = (
            set(active_positions)
            if active_positions is not None
            else {(r, c) for r in range(rows) for c in range(cols)}
        )

        # Build LZMA-compressed Vial JSON definition
        definition: dict[str, Any] = {
            "name": name,
            "matrix": {"rows": rows, "cols": cols},
            "layouts": {
                "keymap": build_kle_keymap(rows, cols, self.active_positions, encoders=encoders),
                **({"labels": layout_labels} if layout_labels else {}),
            },
        }
        if custom_keycodes:
            definition["customKeycodes"] = custom_keycodes

        if raw_definition_override is not None:
            self.definition_blob = raw_definition_override
        else:
            self.definition_blob = lzma.compress(json.dumps(definition).encode("utf-8"))
        self.definition_size = (
            definition_size_override if definition_size_override is not None else len(self.definition_blob)
        )

        # Initial keymap buffer (Layer 0 filled with KC_A, other layers KC_TRNS)
        kc_a = self.codec.deserialize("KC_A")
        kc_trns = self.codec.deserialize("KC_TRNS")
        self.km_buf = bytearray(max(0, layers) * max(0, rows) * max(0, cols) * 2)
        for l in range(max(0, layers)):
            default_kc = kc_a if l == 0 else kc_trns
            for r in range(max(0, rows)):
                for c in range(max(0, cols)):
                    off = l * rows * cols * 2 + r * cols * 2 + c * 2
                    struct.pack_into(">H", self.km_buf, off, default_kc)

        # Encoders: (l, e, dir) -> keycode
        self.encoder_map: dict[tuple[int, int, int], int] = {
            (l, e, d): kc_trns
            for l in range(max(0, layers))
            for e in range(encoders)
            for d in (0, 1)
        }

        # Macros buffer
        self.macro_buf = bytearray(b"\x00" * macro_memory)

        # Dynamic entries (0 slots by default for simplicity, expandable)
        self.tap_dances: list[bytes] = []
        self.combos: list[bytes] = []
        self.key_overrides: list[bytes] = []
        self.alt_repeats: list[bytes] = []

        # QMK settings
        self.settings: dict[int, int] = dict(settings) if settings is not None else {2: 50, 7: 200}

    def set_key(self, layer: int, row: int, col: int, keycode: str | int) -> None:
        kc = self.codec.deserialize(keycode)
        off = layer * self.rows * self.cols * 2 + row * self.cols * 2 + col * 2
        struct.pack_into(">H", self.km_buf, off, kc)

    def send(self, msg: bytes, retries: int = 20) -> bytes:
        del retries
        cmd = msg[0]
        resp = bytearray(flash_vil.MSG_LEN)

        if cmd == flash_vil.CMD_VIA_GET_PROTOCOL_VERSION:
            resp[0] = cmd
            struct.pack_into(">H", resp, 1, self.via_protocol)
            return bytes(resp)

        if cmd == flash_vil.CMD_VIA_GET_KEYBOARD_VALUE:
            resp[0:2] = msg[0:2]
            struct.pack_into(">I", resp, 2, 0)
            return bytes(resp)

        if cmd == flash_vil.CMD_VIA_GET_LAYER_COUNT:
            resp[0] = cmd
            resp[1] = self.layers
            return bytes(resp)

        if cmd == flash_vil.CMD_VIA_KEYMAP_GET_BUFFER:
            off, sz = struct.unpack(">HB", msg[1:4])
            resp[0:4] = msg[0:4]
            resp[4 : 4 + sz] = self.km_buf[off : off + sz]
            return bytes(resp)

        if cmd == flash_vil.CMD_VIA_SET_KEYCODE:
            self.write_ops.append(msg)
            l, r, c, kc = struct.unpack(">BBBH", msg[1:6])
            off = l * self.rows * self.cols * 2 + r * self.cols * 2 + c * 2
            struct.pack_into(">H", self.km_buf, off, kc)
            return bytes(resp)

        if cmd == flash_vil.CMD_VIA_MACRO_GET_COUNT:
            resp[0] = cmd
            resp[1] = self.macro_count
            return bytes(resp)

        if cmd == flash_vil.CMD_VIA_MACRO_GET_BUFFER_SIZE:
            resp[0] = cmd
            struct.pack_into(">H", resp, 1, self.macro_memory)
            return bytes(resp)

        if cmd == flash_vil.CMD_VIA_MACRO_GET_BUFFER:
            off, sz = struct.unpack(">HB", msg[1:4])
            resp[0:4] = msg[0:4]
            resp[4 : 4 + sz] = self.macro_buf[off : off + sz]
            return bytes(resp)

        if cmd == flash_vil.CMD_VIA_MACRO_SET_BUFFER:
            self.write_ops.append(msg)
            off, sz = struct.unpack(">HB", msg[1:4])
            self.macro_buf[off : off + sz] = msg[4 : 4 + sz]
            return bytes(resp)

        if cmd == flash_vil.CMD_VIA_VIAL_PREFIX:
            sub = msg[1]
            if sub == flash_vil.CMD_VIAL_GET_KEYBOARD_ID:
                struct.pack_into("<IQ", resp, 0, self.vial_protocol, self.uid)
                return bytes(resp)
            if sub == flash_vil.CMD_VIAL_GET_SIZE:
                struct.pack_into("<I", resp, 0, self.definition_size)
                return bytes(resp)
            if sub == flash_vil.CMD_VIAL_GET_DEFINITION:
                block = struct.unpack("<I", msg[2:6])[0]
                start = block * flash_vil.MSG_LEN
                chunk = self.definition_blob[start : start + flash_vil.MSG_LEN]
                resp[: len(chunk)] = chunk
                return bytes(resp)
            if sub == flash_vil.CMD_VIAL_GET_ENCODER:
                l, e = msg[2], msg[3]
                struct.pack_into(">HH", resp, 0, self.encoder_map[(l, e, 0)], self.encoder_map[(l, e, 1)])
                return bytes(resp)
            if sub == flash_vil.CMD_VIAL_SET_ENCODER:
                self.write_ops.append(msg)
                l, e, d, kc = struct.unpack(">BBBH", msg[2:7])
                self.encoder_map[(l, e, d)] = kc
                return bytes(resp)
            if sub == flash_vil.CMD_VIAL_GET_UNLOCK_STATUS:
                resp[0] = 1 if self.unlocked else 0
                return bytes(resp)
            if sub == flash_vil.CMD_VIAL_DYNAMIC_ENTRY_OP:
                op = msg[2]
                if op == flash_vil.DYNAMIC_VIAL_GET_NUMBER_OF_ENTRIES:
                    resp[0] = len(self.tap_dances)
                    resp[1] = len(self.combos)
                    resp[2] = len(self.key_overrides)
                    resp[3] = len(self.alt_repeats)
                    return bytes(resp)
            if sub == flash_vil.CMD_VIAL_QMK_SETTINGS_QUERY:
                cur = struct.unpack("<H", msg[2:4])[0]
                qsids = sorted(q for q in self.settings if q >= cur)
                if cur > 0:
                    qsids = [q for q in qsids if q > cur]
                idx = 0
                for q in qsids:
                    struct.pack_into("<H", resp, idx, q)
                    idx += 2
                while idx < flash_vil.MSG_LEN:
                    struct.pack_into("<H", resp, idx, 0xFFFF)
                    idx += 2
                return bytes(resp)
            if sub == flash_vil.CMD_VIAL_QMK_SETTINGS_GET:
                qsid = struct.unpack("<H", msg[2:4])[0]
                if qsid in self.settings:
                    w = flash_vil.QSID_WIDTH[qsid]
                    resp[0] = 0
                    resp[1 : 1 + w] = self.settings[qsid].to_bytes(w, "little")
                else:
                    resp[0] = 1
                return bytes(resp)
            if sub == flash_vil.CMD_VIAL_QMK_SETTINGS_SET:
                self.write_ops.append(msg)
                qsid = struct.unpack("<H", msg[2:4])[0]
                w = flash_vil.QSID_WIDTH[qsid]
                self.settings[qsid] = int.from_bytes(msg[4 : 4 + w], "little")
                return bytes(resp)

        raise AssertionError(f"Unhandled HID command in FakeVialKeyboard: {msg.hex()}")
