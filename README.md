# ⌨️ sofle-config

Configuration files, CLI flashing utility, and auto-generated documentation for the **Sofle** split ergonomic mechanical keyboard running **Vial** firmware.

> [!TIP]
> Looking for visual layer maps, the ergonomic finger-placement guide, or full CLI options? Jump straight to [`sofle_guide.md`](sofle_guide.md).

---

## 🧩 About the Sofle Keyboard

The **Sofle** is an open-source **split, columnar-staggered ergonomic mechanical keyboard** inspired by the Lily58, Corne, and Helix:

- 👐 **Split two-half design:** position each half at shoulder width with slight outward angling (or tenting) to keep wrists straight and eliminate ulnar deviation.
- 📐 **Columnar stagger:** key columns are staggered vertically to match natural finger lengths, so each finger moves straight up and down along its own column.
- 🎛️ **Layout geometry:** `6×4` main matrix per half plus **3-key inner columns** and **5-key thumb clusters** (with `1.5u` vertical inner thumb keys), supporting rotary encoders and QMK/Vial programmable layers.
- 🔌 **Target hardware for this repo:** Vial-compatible **MTKB W-SOFLE** (`5×16` matrix, 8 layers, `VID=0x55D4`, `PID=0x0664`, VIA protocol `9`, Vial protocol `6`).

---

## ✨ Keymap Highlights (`sofle.vil`)

This configuration is designed for **plug-and-play portability** across Linux machines using the native **Italian (`it`)** OS layout while keeping physical **US ANSI keycaps** accurate on Layer 0 — without OS-level remapping, dead keys, or macros:

- ⌨️ **Layer 0 — Base:** QWERTY matching US keycap legends (via direct Italian scancodes + 14 QMK Key Overrides), center arrow keys (`UP`/`DOWN` on the left index, `LEFT`/`RIGHT` on the right index), left encoder `MUTE`, and thumb-cluster `MO(1)`, `ENTER`, `SPACE`, `RALT`, `[`, `]`.
- ⚡ **Layer 1 (`MO(1)` — Left Thumb):** `F1`–`F12`, navigation (`PGUP`, `PGDN`, `HOME`, `END`, `INS`, `DEL`), and programming/currency symbols placed under the right hand (`-`, `_`, `=`, `+`, `~`, `` ` ``, `( )`, `{ }`, `|`, `#`, `:`, `?`, `€`, `£`).
- ✨ **Layer 2 (`MO(2)` — Right Inner / Thumb):** Direct accented vowels on `A` (`à`), `E` (`è`/`é`), `I` (`ì`), `O` (`ò`), `U` (`ù`) using native Italian keycodes (no macros).
- ⇧ **Layer 3 (`LM(3, MOD_LSFT)` — Left Shift):** Helper layer enabling shifted `;` → `:`, `/` → `?`, `[` → `{`, and `]` → `}`.
- 🧩 **Layers 4–7:** Free (`KC_TRNS`), ready for custom extensions.

> [!NOTE]
> **Using a different OS layout (such as standard US)?** You can customize [`sofle.vil`](sofle.vil) directly or in Vial, then run `python3 update_sofle_guide.py` to regenerate the diagrams and tables automatically.

---

## 📂 Repository Structure

| File | Description |
| :--- | :--- |
| 📄 [`sofle.vil`](sofle.vil) | Column-aligned Vial JSON keymap export (layers, key overrides, QMK settings) |
| 📚 [`sofle_guide.md`](sofle_guide.md) | Complete keymap reference: ASCII diagrams for all active layers, matrix coordinates, ergonomic finger-placement map, CLI flashing guide, and QMK settings table |
| 🚀 [`flash_vil.py`](flash_vil.py) | Standalone Linux CLI tool to flash/verify `.vil` files over USB HID without opening the Vial GUI |
| 🛠️ [`update_sofle_guide.py`](update_sofle_guide.py) | Script that keeps [`sofle_guide.md`](sofle_guide.md) automatically synchronized with [`sofle.vil`](sofle.vil) |
| 📜 [`LICENSE`](LICENSE) | MIT License |

---

## 🚀 Quick Start

### ✅ Requirements (Linux)
- **Python 3** (standard library only — no `pip` dependencies).
- **`libhidapi-hidraw.so.0`** (e.g. `sudo apt install libhidapi-hidraw0` on Debian/Ubuntu, or `hidapi` on Arch/Fedora).
- **Vial `udev` rules** (`/lib/udev/rules.d/59-vial.rules`) for non-root access to `/dev/hidraw*`.

> [!WARNING]
> **Close the Vial GUI (and any WebHID tabs on `vial.rocks`)** before running `flash_vil.py` to prevent concurrent access errors on `/dev/hidraw*`. If Vial `udev` rules are not installed on the host, prefix commands with `sudo`.

### ⚡ Flash the Keymap from the Terminal

```bash
# List detected Vial keyboards
./flash_vil.py --list

# Preview pending changes without writing (read-only)
./flash_vil.py --dry-run

# Write only changed entries to the keyboard and verify by reading back
./flash_vil.py

# Verify whether the keyboard matches sofle.vil (exit 0 if equal, 1 if different)
./flash_vil.py --verify
```

- 🔒 **UID protection:** refuses to flash if the `.vil` UID does not match the connected keyboard (override with `--force`).
- ⚡ **Incremental flashing:** writes only changed entries to minimize EEPROM wear.
- 🔓 **On-demand unlock:** prompts for interactive Vial unlock only when macros or `QK_BOOT` are modified.
- ✅ **Automatic verification:** reads back the keyboard state after writing to confirm zero remaining differences.

### 🛠️ Edit the Keymap & Update the Guide

```bash
# Regenerate diagrams, line index, and settings table in sofle_guide.md
python3 update_sofle_guide.py

# Check whether sofle_guide.md is up to date (useful in CI / pre-commit)
python3 update_sofle_guide.py --check

# Print a single layer's ASCII diagram to the terminal
python3 update_sofle_guide.py --layer 0
```

---

## 📚 Full Documentation

See [`sofle_guide.md`](sofle_guide.md) for:
- 🗺️ Accurate ASCII diagrams of every active layer and matrix coordinate tables
- 🖐️ **Efficient Finger Placement** guide (home row, split posture, finger-to-column map, and fastest symbol paths)
- 🚀 Complete **`flash_vil.py`** CLI reference and troubleshooting tips
- ⚙️ QMK keycode quick reference and `settings` documentation

---

## 📜 License

This project is licensed under the [MIT License](LICENSE).
