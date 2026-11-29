# ⌨️ Keymap Guide for `numpad.vil`

> [!TIP]
> **Example template:** `numpad.vil` is a clean baseline configuration tracked in Git. Copy it into your own subfolder under `keyboards/` (for example `keyboards/numpad/numpad.vil`, ignored by Git) — with the file watcher enabled, your personal `keyboards/numpad/numpad_guide.md` will be created and kept in sync automatically.

The file [numpad.vil](numpad.vil) is a **Vial** export in standard **JSON** format (`5×4` matrix, 4 layers).

---

## 🔗 Related Guides

<!-- vial-auto:related:start -->
- 🚀 **[Flashing, Prerequisites & Cross-Platform Setup (../../../docs/FLASHING.md)](../../../docs/FLASHING.md)** — step-by-step installation of Python 3, `hidapi`, and OS permissions on **Linux, macOS, and Windows**, plus `Makefile` targets, CLI options, and automatic watcher setup.
  - **File UID:** `0` *(example template placeholder — copy into `keyboards/<your-keyboard>/` and set your keyboard's UID, or pass `--force`)*
  - **Quick flash command:** `make flash VIL=examples/macropads/numpad/numpad.vil FORCE=1` *(preview first with `make dry-run VIL=examples/macropads/numpad/numpad.vil`; without `make`: `python3 src/flash_vil.py examples/macropads/numpad/numpad.vil --force`)*
- 🖐️ **[Ergonomics, Body Posture & Efficient Finger Placement (../../../docs/ERGONOMICS.md)](../../../docs/ERGONOMICS.md)** — desk posture, wrist alignment, split spacing/tenting, finger-to-column map, and speed tips.
<!-- vial-auto:related:end -->

---

## 📑 Section Index in `numpad.vil`

<!-- vial-auto:index:start -->
| Section | Lines | Description |
| :--- | :--- | :--- |
| Metadata (`version`, `uid`) | `2–3` | Format version and unique keyboard ID |
| **Layer 0** (Base) | `5–11` | Default base layer |
| **Layer 1** (`MO(1)`) | `12–18` | Navigation (`PGUP`, `PGDN`, `HOME`, `END`, `INS`, `UP`) and custom shortcuts |
| **Layer 2–3** | `19–32` | Unused layers (all set to `KC_TRNS`) |
| `encoder_layout` | `34` | Rotary encoder actions for each of the 4 layers (empty) |
| `macro` | `36` | 8 macro slots (empty) |
| `tap_dance` | `39` | 0 Tap Dance slots (`[tap, hold, double_tap, tap_hold, timeout_ms]`) |
| `combo` | `40` | 0 Combo slots (`[key1, key2, key3, key4, output]`) |
| `key_override` | `41` | 0 slots for overriding modifier combinations |
| `alt_repeat_key` | `42` | Alt-Repeat Key rules |
| `settings` | `43–51` | QMK/Vial settings (tap-hold timings, combo term, mouse keys, etc.) |
<!-- vial-auto:index:end -->

---

## 🗺️ Active Layer Maps

<!-- vial-auto:layers:start -->
The diagrams below show the `5×4` keyboard matrix across all active layers.

### ⌨️ Layer 0 — Base (lines `5–11`)
Active at keyboard startup. The key `MO(1)` momentarily activates its layer while held.

```text
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│NMLCK│ │ KP/ │ │ KP* │ │ KP- │
└─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│ KP7 │ │ KP8 │ │ KP9 │ │ KP+ │
└─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│ KP4 │ │ KP5 │ │ KP6 │ │ BKSP│
└─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│ KP1 │ │ KP2 │ │ KP3 │ │KPENT│
└─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│MO(1)│ │ KP0 │ │ KP. │ │ TAB │
└─────┘ └─────┘ └─────┘ └─────┘
```

> [!NOTE]
> **Legend:** `BKSP` = `KC_BSPACE`.  
> **US ANSI scancodes:** Layer 0 sends standard US ANSI scancodes directly — no OS-level remapping, dead keys, or key overrides required.

**📐 Matrix coordinate reference (`numpad.vil`):**

| Row | Col 0 | Col 1 | Col 2 | Col 3 |
| :--- | :--- | :--- | :--- | :--- |
| **0** | `NUMLOCK` | `KP_SLASH` | `KP_ASTERISK` | `KP_MINUS` |
| **1** | `KP_7` | `KP_8` | `KP_9` | `KP_PLUS` |
| **2** | `KP_4` | `KP_5` | `KP_6` | `BSPACE` |
| **3** | `KP_1` | `KP_2` | `KP_3` | `KP_ENTER` |
| **4** | **`MO(1)`** | `KP_0` | `KP_DOT` | `TAB` |

---

### 🧭 Layer 1 — Navigation & Shortcuts (lines `12–18`)
Activated via **`MO(1)`** (row 4, col 0 on Layer 0).

```text
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│ ESC │ │ MUTE│ │ VOL-│ │ VOL+│
└─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│ HOME│ │  UP │ │ PGUP│ │ PLAY│
└─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│ LEFT│ │  ·  │ │RIGHT│ │ DEL │
└─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│ END │ │ DOWN│ │ PGDN│ │ENTER│
└─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │ INS │ │ CALC│ │  ·  │
└─────┘ └─────┘ └─────┘ └─────┘
```

> [!NOTE]
> **Legend:** `·` = `KC_TRNS` (passes through the underlying Layer 0 key).
<!-- vial-auto:layers:end -->

---

## 🔧 Useful QMK Keycodes for Editing the Keymap

<!-- vial-auto:keycodes:start -->
- **`KC_TRNS`** *(Transparent)*: falls through to the key on the underlying active layer.
- **`KC_NO`**: disables the key completely (sends nothing).
- **`MO(n)`** *(Momentary)*: activates layer `n` only while the key is held down.
- **`TG(n)`** *(Toggle)*: toggles layer `n` on/off with each press.
- **`LT(n, KC_...)`** *(Layer-Tap)*: sends `KC_...` on tap; activates layer `n` while held.
- **`LM(n, MOD_...)`** *(Layer-Mod)*: activates layer `n` while simultaneously holding the given modifier(s).

> [!NOTE]
> **OS keyboard layout:** QMK keycode names (`KC_SCOLON`, `KC_LBRACKET`, etc.) always refer to **US ANSI** physical scancodes. If your host OS uses a non-US layout, you can customize your personal `.vil` file with direct keycodes, macros, or Key Overrides — `make guides` (or the automatic watcher) will adapt your guide automatically.
<!-- vial-auto:keycodes:end -->

---

## ⚙️ Meaning of `settings` (lines `43–51`)

<!-- vial-auto:settings:start -->
| ID (`qsid`) | Vial Category | Setting | Current value | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `"2"` | Combo | `COMBO_TERM` (combo timeout) | `50` ms | Window to press combo keys together |
| `"7"` | Tap-Hold | `TAPPING_TERM` | `200` ms | Threshold between *tap* and *hold* (Tap Dance / LT / MT) |
| `"18"` | Tap-Hold | `TAP_CODE_DELAY` | `0` ms | Delay when sending keycode on tap |
| `"22"` | Tap-Hold | Permissive Hold | `0` | `0` = false, `1` = true |
| `"23"` | Tap-Hold | Hold On Other Key Press | `0` | `0` = false, `1` = true |
| `"24"` | Tap-Hold | Retro Tapping | `0` | `0` = false, `1` = true |
| `"25"` | Tap-Hold | `QUICK_TAP_TERM` | `200` ms | Window for auto-repeat on double tap |
<!-- vial-auto:settings:end -->
