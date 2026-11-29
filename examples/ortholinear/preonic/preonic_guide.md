# ⌨️ Keymap Guide for `preonic.vil`

> [!TIP]
> **Example template:** `preonic.vil` is a clean baseline configuration tracked in Git. Copy it into your own subfolder under `keyboards/` (for example `keyboards/preonic/preonic.vil`, ignored by Git) — with the file watcher enabled, your personal `keyboards/preonic/preonic_guide.md` will be created and kept in sync automatically.

The file [preonic.vil](preonic.vil) is a **Vial** export in standard **JSON** format (`5×12` matrix, 4 layers).

---

## 🔗 Related Guides

<!-- vial-auto:related:start -->
- 🚀 **[Flashing, Prerequisites & Cross-Platform Setup (../../../docs/FLASHING.md)](../../../docs/FLASHING.md)** — step-by-step installation of Python 3, `hidapi`, and OS permissions on **Linux, macOS, and Windows**, plus `Makefile` targets, CLI options, and automatic watcher setup.
  - **File UID:** `0` *(example template placeholder — copy into `keyboards/<your-keyboard>/` and set your keyboard's UID, or pass `--force`)*
  - **Quick flash command:** `make flash VIL=examples/ortholinear/preonic/preonic.vil FORCE=1` *(preview first with `make dry-run VIL=examples/ortholinear/preonic/preonic.vil`; without `make`: `python3 src/flash_vil.py examples/ortholinear/preonic/preonic.vil --force`)*
- 🖐️ **[Ergonomics, Body Posture & Efficient Finger Placement (../../../docs/ERGONOMICS.md)](../../../docs/ERGONOMICS.md)** — desk posture, wrist alignment, split spacing/tenting, finger-to-column map, and speed tips.
<!-- vial-auto:related:end -->

---

## 📑 Section Index in `preonic.vil`

<!-- vial-auto:index:start -->
| Section | Lines | Description |
| :--- | :--- | :--- |
| Metadata (`version`, `uid`) | `2–3` | Format version and unique keyboard ID |
| **Layer 0** (Base) | `5–11` | Default QWERTY base layer |
| **Layer 1** (`MO(1)`) | `12–18` | Function keys (`F1`–`F12`), navigation (`PGUP`, `PGDN`, `HOME`, `END`), and symbols (`-`, `_`, `=`, `+`, `~`, `#`, `( )`, `{ }`, `[ ]`, `\|`, `$`, `%`, `^`, `&`, `*`, `!`, `@`, `\`) |
| **Layer 2** (`MO(2)`) | `19–25` | Media playback and volume controls |
| **Layer 3** | `26–32` | Unused layers (all set to `KC_TRNS`) |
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
The diagrams below show the `5×12` keyboard matrix across all active layers.

### ⌨️ Layer 0 — Base (lines `5–11`)
Active at keyboard startup. The keys `MO(1)`, `MO(2)` momentarily activate their respective layers while held.

```text
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  `  │ │  1  │ │  2  │ │  3  │ │  4  │ │  5  │ │  6  │ │  7  │ │  8  │ │  9  │ │  0  │ │ BKSP│
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│ TAB │ │  Q  │ │  W  │ │  E  │ │  R  │ │  T  │ │  Y  │ │  U  │ │  I  │ │  O  │ │  P  │ │ DEL │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│ ESC │ │  A  │ │  S  │ │  D  │ │  F  │ │  G  │ │  H  │ │  J  │ │  K  │ │  L  │ │  ;  │ │  '  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│LSHFT│ │  Z  │ │  X  │ │  C  │ │  V  │ │  B  │ │  N  │ │  M  │ │  ,  │ │  .  │ │  /  │ │ENTER│
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│LCTRL│ │ LGUI│ │ LALT│ │MO(1)│ │SPACE│ │SPACE│ │SPACE│ │MO(2)│ │ LEFT│ │ DOWN│ │  UP │ │RIGHT│
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
```

> [!NOTE]
> **Legend:** `LSHFT` = `KC_LSHIFT`, `BKSP` = `KC_BSPACE`, `DEL` = `KC_DELETE`.  
> **US ANSI scancodes:** Layer 0 sends standard US ANSI scancodes directly — no OS-level remapping, dead keys, or key overrides required.

**📐 Matrix coordinate reference (`preonic.vil`):**

| Row | Col 0 | Col 1 | Col 2 | Col 3 | Col 4 | Col 5 | Col 6 | Col 7 | Col 8 | Col 9 | Col 10 | Col 11 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **0** | `GRAVE` | `1` | `2` | `3` | `4` | `5` | `6` | `7` | `8` | `9` | `0` | `BSPACE` |
| **1** | `TAB` | `Q` | `W` | `E` | `R` | `T` | `Y` | `U` | `I` | `O` | `P` | `DELETE` |
| **2** | `ESC` | `A` | `S` | `D` | `F` | `G` | `H` | `J` | `K` | `L` | `SCOLON` (`;`) | `QUOTE` (`'`) |
| **3** | `LSHIFT` | `Z` | `X` | `C` | `V` | `B` | `N` | `M` | `COMMA` (`,`) | `DOT` (`.`) | `SLASH` (`/`) | `ENTER` |
| **4** | `LCTRL` | `LGUI` | `LALT` | **`MO(1)`** | `SPACE` | `SPACE` | `SPACE` | **`MO(2)`** | `LEFT` | `DOWN` | `UP` | `RIGHT` |

---

### ⚡ Layer 1 — Function, Navigation & Symbols (lines `12–18`)
Activated via **`MO(1)`** (row 4, col 3 on Layer 0).

```text
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  F1 │ │  F2 │ │  F3 │ │  F4 │ │  F5 │ │  F6 │ │  F7 │ │  F8 │ │  F9 │ │ F10 │ │ F11 │ │ F12 │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ~  │ │  !  │ │  @  │ │  #  │ │  $  │ │  %  │ │  ^  │ │  &  │ │  *  │ │  (  │ │  )  │ │ DEL │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  -  │ │  =  │ │  [  │ │  ]  │ │  \  │ │  ·  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  _  │ │  +  │ │  {  │ │  }  │ │  |  │ │  ·  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │ HOME│ │ PGDN│ │ PGUP│ │ END │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
```

> [!NOTE]
> **Legend:** `·` = `KC_TRNS` (passes through the underlying Layer 0 key).

---

### 🎵 Layer 2 — Media Controls (lines `19–25`)
Activated via **`MO(2)`** (row 4, col 7 on Layer 0).
All keys marked `·` are `KC_TRNS` (fall through to the underlying layer), except the following:

```text
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │ INS │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │ PREV│ │ PLAY│ │ NEXT│ │  ·  │ │  ·  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │ MUTE│ │ VOL-│ │ VOL+│ │  ·  │ │  ·  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │(MO2)│ │  ·  │ │  ·  │ │  ·  │ │  ·  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
```

> [!NOTE]
> **Legend:** `·` = `KC_TRNS` (passes through the underlying layer); `(MO...)` / `(LSHF` = key held to activate this layer.

| Position | Keycode |
| :--- | :--- |
| row 0, col 11 (Layer 0: `BSPACE`) | `KC_INSERT` |
| row 1, col 7 (Layer 0: `U`) | `KC_MPRV` |
| row 1, col 8 (Layer 0: `I`) | `KC_MPLY` |
| row 1, col 9 (Layer 0: `O`) | `KC_MNXT` |
| row 2, col 7 (Layer 0: `J`) | `KC_MUTE` |
| row 2, col 8 (Layer 0: `K`) | `KC_VOLD` |
| row 2, col 9 (Layer 0: `L`) | `KC_VOLU` |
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
