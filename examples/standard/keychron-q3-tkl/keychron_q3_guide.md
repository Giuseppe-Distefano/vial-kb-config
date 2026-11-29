# ⌨️ Keymap Guide for `keychron_q3.vil`

> [!TIP]
> **Example template:** `keychron_q3.vil` is a clean baseline configuration tracked in Git. Copy it into your own subfolder under `keyboards/` (for example `keyboards/keychron_q3/keychron_q3.vil`, ignored by Git) — with the file watcher enabled, your personal `keyboards/keychron_q3/keychron_q3_guide.md` will be created and kept in sync automatically.

The file [keychron_q3.vil](keychron_q3.vil) is a **Vial** export in standard **JSON** format (`6×17` matrix, 4 layers).

> [!CAUTION]
> **Never remove or alter `-1` placeholders** in `keychron_q3.vil` — they represent absent matrix positions in the `6×17` layout and keep row/column alignment valid for Vial.

---

## 🔗 Related Guides

<!-- vial-auto:related:start -->
- 🚀 **[Flashing, Prerequisites & Cross-Platform Setup (../../../docs/FLASHING.md)](../../../docs/FLASHING.md)** — step-by-step installation of Python 3, `hidapi`, and OS permissions on **Linux, macOS, and Windows**, plus `Makefile` targets, CLI options, and automatic watcher setup.
  - **File UID:** `0` *(example template placeholder — copy into `keyboards/<your-keyboard>/` and set your keyboard's UID, or pass `--force`)*
  - **Quick flash command:** `make flash VIL=examples/standard/keychron-q3-tkl/keychron_q3.vil FORCE=1` *(preview first with `make dry-run VIL=examples/standard/keychron-q3-tkl/keychron_q3.vil`; without `make`: `python3 src/flash_vil.py examples/standard/keychron-q3-tkl/keychron_q3.vil --force`)*
- 🖐️ **[Ergonomics, Body Posture & Efficient Finger Placement (../../../docs/ERGONOMICS.md)](../../../docs/ERGONOMICS.md)** — desk posture, wrist alignment, split spacing/tenting, finger-to-column map, and speed tips.
<!-- vial-auto:related:end -->

---

## 📑 Section Index in `keychron_q3.vil`

<!-- vial-auto:index:start -->
| Section | Lines | Description |
| :--- | :--- | :--- |
| Metadata (`version`, `uid`) | `2–3` | Format version and unique keyboard ID |
| **Layer 0** (Base) | `5–12` | Default QWERTY base layer |
| **Layer 1** (`MO(1)`) | `13–20` | Media playback and volume controls |
| **Layer 2–3** | `21–36` | Unused layers (all set to `KC_TRNS`) |
| `encoder_layout` | `38` | Rotary encoder actions for each of the 4 layers (empty) |
| `macro` | `40` | 8 macro slots (empty) |
| `tap_dance` | `43` | 0 Tap Dance slots (`[tap, hold, double_tap, tap_hold, timeout_ms]`) |
| `combo` | `44` | 0 Combo slots (`[key1, key2, key3, key4, output]`) |
| `key_override` | `45` | 0 slots for overriding modifier combinations |
| `alt_repeat_key` | `46` | Alt-Repeat Key rules |
| `settings` | `47–55` | QMK/Vial settings (tap-hold timings, combo term, mouse keys, etc.) |
<!-- vial-auto:index:end -->

---

## 🗺️ Active Layer Maps

<!-- vial-auto:layers:start -->
The diagrams below show the `6×17` keyboard matrix across all active layers.

### ⌨️ Layer 0 — Base (lines `5–12`)
Active at keyboard startup. The key `MO(1)` momentarily activates its layer while held.

```text
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐         ┌─────┐ ┌─────┐ ┌─────┐
│ ESC │ │  F1 │ │  F2 │ │  F3 │ │  F4 │ │  F5 │ │  F6 │ │  F7 │ │  F8 │ │  F9 │ │ F10 │ │ F11 │ │ F12 │         │PRTSC│ │SCRLK│ │PAUSE│
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘         └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  `  │ │  1  │ │  2  │ │  3  │ │  4  │ │  5  │ │  6  │ │  7  │ │  8  │ │  9  │ │  0  │ │  -  │ │  =  │ │ BKSP│ │ INS │ │ HOME│ │ PGUP│
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│ TAB │ │  Q  │ │  W  │ │  E  │ │  R  │ │  T  │ │  Y  │ │  U  │ │  I  │ │  O  │ │  P  │ │  [  │ │  ]  │ │  \  │ │ DEL │ │ END │ │ PGDN│
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐         ┌─────┐
│ CAPS│ │  A  │ │  S  │ │  D  │ │  F  │ │  G  │ │  H  │ │  J  │ │  K  │ │  L  │ │  ;  │ │  '  │         │ENTER│
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘         └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐                 ┌─────┐         ┌─────┐
│LSHFT│ │  Z  │ │  X  │ │  C  │ │  V  │ │  B  │ │  N  │ │  M  │ │  ,  │ │  .  │ │  /  │                 │RSHFT│         │  UP │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘                 └─────┘         └─────┘
┌─────┐ ┌─────┐ ┌─────┐                 ┌─────┐                         ┌─────┐ ┌─────┐ ┌─────┐         ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│LCTRL│ │ LGUI│ │ LALT│                 │SPACE│                         │ RALT│ │ RGUI│ │MO(1)│         │RCTRL│ │ LEFT│ │ DOWN│ │RIGHT│
└─────┘ └─────┘ └─────┘                 └─────┘                         └─────┘ └─────┘ └─────┘         └─────┘ └─────┘ └─────┘ └─────┘
```

> [!NOTE]
> **Legend:** `CAPS` = `KC_CAPSLOCK`, `LSHFT` = `KC_LSHIFT`, `RSHFT` = `KC_RSHIFT`, `BKSP` = `KC_BSPACE`, `DEL` = `KC_DELETE`.  
> **US ANSI scancodes:** Layer 0 sends standard US ANSI scancodes directly — no OS-level remapping, dead keys, or key overrides required.

**📐 Matrix coordinate reference (`keychron_q3.vil`):**

| Row | Col 0 | Col 1 | Col 2 | Col 3 | Col 4 | Col 5 | Col 6 | Col 7 | Col 8 | Col 9 | Col 10 | Col 11 | Col 12 | Col 13 | Col 14 | Col 15 | Col 16 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **0** | `ESC` | `F1` | `F2` | `F3` | `F4` | `F5` | `F6` | `F7` | `F8` | `F9` | `F10` | `F11` | `F12` | — | `PSCREEN` | `SCROLLLOCK` | `PAUSE` |
| **1** | `GRAVE` | `1` | `2` | `3` | `4` | `5` | `6` | `7` | `8` | `9` | `0` | `MINUS` | `EQUAL` | `BSPACE` | `INSERT` | `HOME` | `PGUP` |
| **2** | `TAB` | `Q` | `W` | `E` | `R` | `T` | `Y` | `U` | `I` | `O` | `P` | `LBRACKET` (`[`) | `RBRACKET` (`]`) | `BSLASH` (`\`) | `DELETE` | `END` | `PGDOWN` |
| **3** | `CAPSLOCK` | `A` | `S` | `D` | `F` | `G` | `H` | `J` | `K` | `L` | `SCOLON` (`;`) | `QUOTE` (`'`) | — | `ENTER` | — | — | — |
| **4** | `LSHIFT` | `Z` | `X` | `C` | `V` | `B` | `N` | `M` | `COMMA` (`,`) | `DOT` (`.`) | `SLASH` (`/`) | — | — | `RSHIFT` | — | `UP` | — |
| **5** | `LCTRL` | `LGUI` | `LALT` | — | — | `SPACE` | — | — | — | `RALT` | `RGUI` | **`MO(1)`** | — | `RCTRL` | `LEFT` | `DOWN` | `RIGHT` |

---

### 🎵 Layer 1 — Media Controls (lines `13–20`)
Activated via **`MO(1)`** (row 5, col 11 on Layer 0).
All keys marked `·` are `KC_TRNS` (fall through to the underlying layer), except the following:

```text
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐         ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │ BRID│ │ BRIU│ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │ PREV│ │ PLAY│ │ NEXT│ │ MUTE│ │ VOL-│ │ VOL+│         │  ·  │ │  ·  │ │  ·  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘         └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │ RGB │ │RGBM+│ │ RGB+│ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐         ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │ RGB-│ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │         │  ·  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘         └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐                 ┌─────┐         ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │                 │  ·  │         │  ·  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘                 └─────┘         └─────┘
┌─────┐ ┌─────┐ ┌─────┐                 ┌─────┐                         ┌─────┐ ┌─────┐ ┌─────┐         ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │                 │  ·  │                         │  ·  │ │  ·  │ │(MO1)│         │  ·  │ │  ·  │ │  ·  │ │  ·  │
└─────┘ └─────┘ └─────┘                 └─────┘                         └─────┘ └─────┘ └─────┘         └─────┘ └─────┘ └─────┘ └─────┘
```

> [!NOTE]
> **Legend:** `·` = `KC_TRNS` (passes through the underlying layer); `(MO...)` / `(LSHF` = key held to activate this layer.

| Position | Keycode |
| :--- | :--- |
| row 0, col 1 (Layer 0: `F1`) | `KC_BRID` |
| row 0, col 2 (Layer 0: `F2`) | `KC_BRIU` |
| row 0, col 7 (Layer 0: `F7`) | `KC_MPRV` |
| row 0, col 8 (Layer 0: `F8`) | `KC_MPLY` |
| row 0, col 9 (Layer 0: `F9`) | `KC_MNXT` |
| row 0, col 10 (Layer 0: `F10`) | `KC_MUTE` |
| row 0, col 11 (Layer 0: `F11`) | `KC_VOLD` |
| row 0, col 12 (Layer 0: `F12`) | `KC_VOLU` |
| row 2, col 1 (Layer 0: `Q`) | `RGB_TOG` |
| row 2, col 2 (Layer 0: `W`) | `RGB_MOD` |
| row 2, col 3 (Layer 0: `E`) | `RGB_VAI` |
| row 3, col 3 (Layer 0: `D`) | `RGB_VAD` |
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

## ⚙️ Meaning of `settings` (lines `47–55`)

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
