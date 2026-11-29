# ⌨️ Keymap Guide for `split65.vil`

> [!TIP]
> **Example template:** `split65.vil` is a clean baseline configuration tracked in Git. Copy it into your own subfolder under `keyboards/` (for example `keyboards/split65/split65.vil`, ignored by Git) — with the file watcher enabled, your personal `keyboards/split65/split65_guide.md` will be created and kept in sync automatically.

The file [split65.vil](split65.vil) is a **Vial** export in standard **JSON** format (`5×16` matrix, 4 layers).

> [!CAUTION]
> **Never remove or alter `-1` placeholders** in `split65.vil` — they represent absent matrix positions in the `5×16` layout and keep row/column alignment valid for Vial.

---

## 🔗 Related Guides

<!-- vial-auto:related:start -->
- 🚀 **[Flashing, Prerequisites & Cross-Platform Setup (../../../docs/FLASHING.md)](../../../docs/FLASHING.md)** — step-by-step installation of Python 3, `hidapi`, and OS permissions on **Linux, macOS, and Windows**, plus `Makefile` targets, CLI options, and automatic watcher setup.
  - **File UID:** `0` *(example template placeholder — copy into `keyboards/<your-keyboard>/` and set your keyboard's UID, or pass `--force`)*
  - **Quick flash command:** `make flash VIL=examples/split-row-staggered/split65/split65.vil FORCE=1` *(preview first with `make dry-run VIL=examples/split-row-staggered/split65/split65.vil`; without `make`: `python3 src/flash_vil.py examples/split-row-staggered/split65/split65.vil --force`)*
- 🖐️ **[Ergonomics, Body Posture & Efficient Finger Placement (../../../docs/ERGONOMICS.md)](../../../docs/ERGONOMICS.md)** — desk posture, wrist alignment, split spacing/tenting, finger-to-column map, and speed tips.
<!-- vial-auto:related:end -->

---

## 📑 Section Index in `split65.vil`

<!-- vial-auto:index:start -->
| Section | Lines | Description |
| :--- | :--- | :--- |
| Metadata (`version`, `uid`) | `2–3` | Format version and unique keyboard ID |
| **Layer 0** (Base) | `5–26` | Default QWERTY base layer |
| **Layer 1** (`MO(1)`) | `27–48` | Function keys (`F1`–`F12`) and navigation (`PGUP`, `PGDN`, `HOME`, `END`, `INS`) |
| **Layer 2–3** | `49–92` | Unused layers (all set to `KC_TRNS`) |
| `encoder_layout` | `94` | Rotary encoder actions for each of the 4 layers (empty) |
| `macro` | `96` | 8 macro slots (empty) |
| `tap_dance` | `99` | 0 Tap Dance slots (`[tap, hold, double_tap, tap_hold, timeout_ms]`) |
| `combo` | `100` | 0 Combo slots (`[key1, key2, key3, key4, output]`) |
| `key_override` | `101` | 0 slots for overriding modifier combinations |
| `alt_repeat_key` | `102` | Alt-Repeat Key rules |
| `settings` | `103–111` | QMK/Vial settings (tap-hold timings, combo term, mouse keys, etc.) |
<!-- vial-auto:index:end -->

---

## 🗺️ Active Layer Maps

<!-- vial-auto:layers:start -->
The diagrams below show the `5×16` split keyboard matrix across all active layers.

### ⌨️ Layer 0 — Base (lines `5–26`)
Active at keyboard startup. The key `MO(1)` momentarily activates its layer while held.

```text
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│ ESC │ │  1  │ │  2  │ │  3  │ │  4  │ │  5  │ │  6  │     │  7  │ │  8  │ │  9  │ │  0  │ │  -  │ │  =  │ │ BKSP│ │ HOME│
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐             ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│ TAB │ │  Q  │ │  W  │ │  E  │ │  R  │ │  T  │             │  Y  │ │  U  │ │  I  │ │  O  │ │  P  │ │  [  │ │  ]  │ │ PGUP│
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘             └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐             ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│ CAPS│ │  A  │ │  S  │ │  D  │ │  F  │ │  G  │             │  H  │ │  J  │ │  K  │ │  L  │ │  ;  │ │  '  │ │ENTER│ │ PGDN│
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘             └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐             ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│LSHFT│ │  Z  │ │  X  │ │  C  │ │  V  │ │  B  │             │  N  │ │  M  │ │  ,  │ │  .  │ │  /  │ │RSHFT│ │  UP │ │ END │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘             └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐         ┌─────┐ ┌─────┐             ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐         ┌─────┐ ┌─────┐ ┌─────┐
│LCTRL│ │ LGUI│ │ LALT│         │MO(1)│ │SPACE│             │SPACE│ │ RALT│ │MO(1)│ │RCTRL│         │ LEFT│ │ DOWN│ │RIGHT│
└─────┘ └─────┘ └─────┘         └─────┘ └─────┘             └─────┘ └─────┘ └─────┘ └─────┘         └─────┘ └─────┘ └─────┘
```

> [!NOTE]
> **Legend:** `CAPS` = `KC_CAPSLOCK`, `LSHFT` = `KC_LSHIFT`, `RSHFT` = `KC_RSHIFT`, `BKSP` = `KC_BSPACE`.  
> **US ANSI scancodes:** Layer 0 sends standard US ANSI scancodes directly — no OS-level remapping, dead keys, or key overrides required.

**📐 Matrix coordinate reference (`split65.vil`):**

*Left half (columns 0–6):*
| Row | Col 0 | Col 1 | Col 2 | Col 3 | Col 4 | Col 5 | Col 6 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **0** | `ESC` | `1` | `2` | `3` | `4` | `5` | `6` |
| **1** | `TAB` | `Q` | `W` | `E` | `R` | `T` | — |
| **2** | `CAPSLOCK` | `A` | `S` | `D` | `F` | `G` | — |
| **3** | `LSHIFT` | `Z` | `X` | `C` | `V` | `B` | — |
| **4** | `LCTRL` | `LGUI` | `LALT` | — | **`MO(1)`** | `SPACE` | — |

*Right half (columns 8–15):*
| Row | Col 8 | Col 9 | Col 10 | Col 11 | Col 12 | Col 13 | Col 14 | Col 15 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **0** | `7` | `8` | `9` | `0` | `MINUS` | `EQUAL` | `BSPACE` | `HOME` |
| **1** | `Y` | `U` | `I` | `O` | `P` | `LBRACKET` (`[`) | `RBRACKET` (`]`) | `PGUP` |
| **2** | `H` | `J` | `K` | `L` | `SCOLON` (`;`) | `QUOTE` (`'`) | `ENTER` | `PGDOWN` |
| **3** | `N` | `M` | `COMMA` (`,`) | `DOT` (`.`) | `SLASH` (`/`) | `RSHIFT` | `UP` | `END` |
| **4** | `SPACE` | `RALT` | **`MO(1)`** | `RCTRL` | — | `LEFT` | `DOWN` | `RIGHT` |

---

### ⚡ Layer 1 — Function & Navigation (lines `27–48`)
Activated via **`MO(1)`** (left, row 4, col 4 on Layer 0), **`MO(1)`** (right, row 4, col 10 on Layer 0).
All keys marked `·` are `KC_TRNS` (fall through to the underlying layer), except the following:

```text
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  `  │ │  F1 │ │  F2 │ │  F3 │ │  F4 │ │  F5 │ │  F6 │     │  F7 │ │  F8 │ │  F9 │ │ F10 │ │ F11 │ │ F12 │ │ DEL │ │ INS │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐             ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │             │  ·  │ │  ·  │ │  ·  │ │  ·  │ │PRTSC│ │  ·  │ │  \  │ │ VOL+│
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘             └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐             ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │             │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │ VOL-│
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘             └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐             ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │             │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │ PGUP│ │ MUTE│
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘             └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐         ┌─────┐ ┌─────┐             ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐         ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │         │(MO1)│ │  ·  │             │  ·  │ │  ·  │ │(MO1)│ │  ·  │         │ HOME│ │ PGDN│ │ END │
└─────┘ └─────┘ └─────┘         └─────┘ └─────┘             └─────┘ └─────┘ └─────┘ └─────┘         └─────┘ └─────┘ └─────┘
```

> [!NOTE]
> **Legend:** `·` = `KC_TRNS` (passes through the underlying layer); `(MO...)` / `(LSHF` = key held to activate this layer.

| Position | Keycode |
| :--- | :--- |
| left, row 0, col 0 (Layer 0: `ESCAPE`) | `KC_GRAVE` |
| left, row 0, col 1 (Layer 0: `1`) | `KC_F1` |
| left, row 0, col 2 (Layer 0: `2`) | `KC_F2` |
| left, row 0, col 3 (Layer 0: `3`) | `KC_F3` |
| left, row 0, col 4 (Layer 0: `4`) | `KC_F4` |
| left, row 0, col 5 (Layer 0: `5`) | `KC_F5` |
| left, row 0, col 6 (Layer 0: `6`) | `KC_F6` |
| right, row 0, col 8 (Layer 0: `7`) | `KC_F7` |
| right, row 0, col 9 (Layer 0: `8`) | `KC_F8` |
| right, row 0, col 10 (Layer 0: `9`) | `KC_F9` |
| right, row 0, col 11 (Layer 0: `0`) | `KC_F10` |
| right, row 0, col 12 (Layer 0: `MINUS`) | `KC_F11` |
| right, row 0, col 13 (Layer 0: `EQUAL`) | `KC_F12` |
| right, row 0, col 14 (Layer 0: `BSPACE`) | `KC_DELETE` |
| right, row 0, col 15 (Layer 0: `HOME`) | `KC_INSERT` |
| right, row 1, col 12 (Layer 0: `P`) | `KC_PSCREEN` |
| right, row 1, col 14 (Layer 0: `RBRACKET`) | `KC_BSLASH` |
| right, row 1, col 15 (Layer 0: `PGUP`) | `KC_VOLU` |
| right, row 2, col 15 (Layer 0: `PGDOWN`) | `KC_VOLD` |
| right, row 3, col 14 (Layer 0: `UP`) | `KC_PGUP` |
| right, row 3, col 15 (Layer 0: `END`) | `KC_MUTE` |
| right, row 4, col 13 (Layer 0: `LEFT`) | `KC_HOME` |
| right, row 4, col 14 (Layer 0: `DOWN`) | `KC_PGDOWN` |
| right, row 4, col 15 (Layer 0: `RIGHT`) | `KC_END` |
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

## ⚙️ Meaning of `settings` (lines `103–111`)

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
