# ⌨️ Keymap Guide for `lily58.vil`

> [!TIP]
> **Example template:** `lily58.vil` is a clean baseline configuration tracked in Git. Copy it into your own subfolder under `keyboards/` (for example `keyboards/lily58/lily58.vil`, ignored by Git) — with the file watcher enabled, your personal `keyboards/lily58/lily58_guide.md` will be created and kept in sync automatically.

The file [lily58.vil](lily58.vil) is a **Vial** export in standard **JSON** format (`5×15` matrix, 4 layers).

> [!CAUTION]
> **Never remove or alter `-1` placeholders** in `lily58.vil` — they represent absent matrix positions in the `5×15` layout and keep row/column alignment valid for Vial.

---

## 🔗 Related Guides

<!-- vial-auto:related:start -->
- 🚀 **[Flashing, Prerequisites & Cross-Platform Setup (../../../docs/FLASHING.md)](../../../docs/FLASHING.md)** — step-by-step installation of Python 3, `hidapi`, and OS permissions on **Linux, macOS, and Windows**, plus `Makefile` targets, CLI options, and automatic watcher setup.
  - **File UID:** `0` *(example template placeholder — copy into `keyboards/<your-keyboard>/` and set your keyboard's UID, or pass `--force`)*
  - **Quick flash command:** `make flash VIL=examples/split-columnar/lily58/lily58.vil FORCE=1` *(preview first with `make dry-run VIL=examples/split-columnar/lily58/lily58.vil`; without `make`: `python3 src/flash_vil.py examples/split-columnar/lily58/lily58.vil --force`)*
- 🖐️ **[Ergonomics, Body Posture & Efficient Finger Placement (../../../docs/ERGONOMICS.md)](../../../docs/ERGONOMICS.md)** — desk posture, wrist alignment, split spacing/tenting, finger-to-column map, and speed tips.
<!-- vial-auto:related:end -->

---

## 📑 Section Index in `lily58.vil`

<!-- vial-auto:index:start -->
| Section | Lines | Description |
| :--- | :--- | :--- |
| Metadata (`version`, `uid`) | `2–3` | Format version and unique keyboard ID |
| **Layer 0** (Base) | `5–11` | Default QWERTY base layer |
| **Layer 1** (`MO(1)`) | `12–18` | Function keys (`F1`–`F12`) and navigation (`PGUP`, `PGDN`, `HOME`, `END`, `UP`, `DOWN`) |
| **Layer 2** (`MO(2)`) | `19–25` | Symbols (`-`, `_`, `=`, `+`, `` ` ``, `~`, `#`, `( )`, `{ }`, `[ ]`, `\|`, `$`, `%`, `^`, `&`, `*`, `!`, `@`, `\`) |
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
The diagrams below show the `5×15` split keyboard matrix across all active layers.

### ⌨️ Layer 0 — Base (lines `5–11`)
Active at keyboard startup. The keys `MO(1)`, `MO(2)` momentarily activate their respective layers while held.

```text
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐                     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│ ESC │ │  1  │ │  2  │ │  3  │ │  4  │ │  5  │                     │  6  │ │  7  │ │  8  │ │  9  │ │  0  │ │  `  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘                     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐                     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│ TAB │ │  Q  │ │  W  │ │  E  │ │  R  │ │  T  │                     │  Y  │ │  U  │ │  I  │ │  O  │ │  P  │ │  -  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘                     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐                     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│LCTRL│ │  A  │ │  S  │ │  D  │ │  F  │ │  G  │                     │  H  │ │  J  │ │  K  │ │  L  │ │  ;  │ │  '  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘                     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│LSHFT│ │  Z  │ │  X  │ │  C  │ │  V  │ │  B  │ │  [  │     │  ]  │ │  N  │ │  M  │ │  ,  │ │  .  │ │  /  │ │RSHFT│
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
                        ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
                        │ LALT│ │ LGUI│ │MO(1)│ │SPACE│     │ENTER│ │MO(2)│ │ BKSP│ │ RGUI│
                        └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘
```

> [!NOTE]
> **Legend:** `LSHFT` = `KC_LSHIFT`, `RSHFT` = `KC_RSHIFT`, `BKSP` = `KC_BSPACE`.  
> **US ANSI scancodes:** Layer 0 sends standard US ANSI scancodes directly — no OS-level remapping, dead keys, or key overrides required.

**📐 Matrix coordinate reference (`lily58.vil`):**

*Left half (columns 0–6):*
| Row | Col 0 | Col 1 | Col 2 | Col 3 | Col 4 | Col 5 | Col 6 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **0** | `ESC` | `1` | `2` | `3` | `4` | `5` | — |
| **1** | `TAB` | `Q` | `W` | `E` | `R` | `T` | — |
| **2** | `LCTRL` | `A` | `S` | `D` | `F` | `G` | — |
| **3** | `LSHIFT` | `Z` | `X` | `C` | `V` | `B` | `LBRACKET` (`[`) |
| **4** | — | — | — | `LALT` | `LGUI` | **`MO(1)`** | `SPACE` |

*Right half (columns 8–14):*
| Row | Col 8 | Col 9 | Col 10 | Col 11 | Col 12 | Col 13 | Col 14 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **0** | — | `6` | `7` | `8` | `9` | `0` | `GRAVE` |
| **1** | — | `Y` | `U` | `I` | `O` | `P` | `MINUS` |
| **2** | — | `H` | `J` | `K` | `L` | `SCOLON` (`;`) | `QUOTE` (`'`) |
| **3** | `RBRACKET` (`]`) | `N` | `M` | `COMMA` (`,`) | `DOT` (`.`) | `SLASH` (`/`) | `RSHIFT` |
| **4** | `ENTER` | **`MO(2)`** | `BSPACE` | `RGUI` | — | — | — |

---

### ⚡ Layer 1 — Function & Navigation (lines `12–18`)
Activated via **`MO(1)`** (left, row 4, col 5 on Layer 0).
All keys marked `·` are `KC_TRNS` (fall through to the underlying layer), except the following:

```text
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐                     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  F1 │ │  F2 │ │  F3 │ │  F4 │ │  F5 │                     │  F6 │ │  F7 │ │  F8 │ │  F9 │ │ F10 │ │ F11 │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘                     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐                     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │                     │ PGUP│ │ HOME│ │  UP │ │ END │ │  ·  │ │ F12 │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘                     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐                     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │                     │ PGDN│ │ LEFT│ │ DOWN│ │RIGHT│ │  ·  │ │ DEL │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘                     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │ MUTE│     │ PLAY│ │ VOL-│ │ VOL+│ │ PREV│ │ NEXT│ │  ·  │ │  ·  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
                        ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
                        │  ·  │ │  ·  │ │(MO1)│ │  ·  │     │  ·  │ │  ·  │ │ DEL │ │  ·  │
                        └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘
```

> [!NOTE]
> **Legend:** `·` = `KC_TRNS` (passes through the underlying layer); `(MO...)` / `(LSHF` = key held to activate this layer.

| Position | Keycode |
| :--- | :--- |
| left, row 0, col 1 (Layer 0: `1`) | `KC_F1` |
| left, row 0, col 2 (Layer 0: `2`) | `KC_F2` |
| left, row 0, col 3 (Layer 0: `3`) | `KC_F3` |
| left, row 0, col 4 (Layer 0: `4`) | `KC_F4` |
| left, row 0, col 5 (Layer 0: `5`) | `KC_F5` |
| right, row 0, col 9 (Layer 0: `6`) | `KC_F6` |
| right, row 0, col 10 (Layer 0: `7`) | `KC_F7` |
| right, row 0, col 11 (Layer 0: `8`) | `KC_F8` |
| right, row 0, col 12 (Layer 0: `9`) | `KC_F9` |
| right, row 0, col 13 (Layer 0: `0`) | `KC_F10` |
| right, row 0, col 14 (Layer 0: `GRAVE`) | `KC_F11` |
| right, row 1, col 9 (Layer 0: `Y`) | `KC_PGUP` |
| right, row 1, col 10 (Layer 0: `U`) | `KC_HOME` |
| right, row 1, col 11 (Layer 0: `I`) | `KC_UP` |
| right, row 1, col 12 (Layer 0: `O`) | `KC_END` |
| right, row 1, col 14 (Layer 0: `MINUS`) | `KC_F12` |
| right, row 2, col 9 (Layer 0: `H`) | `KC_PGDOWN` |
| right, row 2, col 10 (Layer 0: `J`) | `KC_LEFT` |
| right, row 2, col 11 (Layer 0: `K`) | `KC_DOWN` |
| right, row 2, col 12 (Layer 0: `L`) | `KC_RIGHT` |
| right, row 2, col 14 (Layer 0: `QUOTE`) | `KC_DELETE` |
| left, row 3, col 6 (Layer 0: `LBRACKET`) | `KC_MUTE` |
| right, row 3, col 8 (Layer 0: `RBRACKET`) | `KC_MPLY` |
| right, row 3, col 9 (Layer 0: `N`) | `KC_VOLD` |
| right, row 3, col 10 (Layer 0: `M`) | `KC_VOLU` |
| right, row 3, col 11 (Layer 0: `COMMA`) | `KC_MPRV` |
| right, row 3, col 12 (Layer 0: `DOT`) | `KC_MNXT` |
| right, row 4, col 10 (Layer 0: `BSPACE`) | `KC_DELETE` |

---

### 🔣 Layer 2 — Symbols (lines `19–25`)
Activated via **`MO(2)`** (right, row 4, col 9 on Layer 0).
All keys marked `·` are `KC_TRNS` (fall through to the underlying layer), except the following:

```text
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐                     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  `  │ │  !  │ │  @  │ │  #  │ │  $  │ │  %  │                     │  ^  │ │  &  │ │  *  │ │  (  │ │  )  │ │  =  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘                     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐                     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │                     │Y → '│ │U → ì│ │I → è│ │O → +│ │P → ù│ │  ~  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘                     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐                     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │                     │  _  │ │  +  │ │  {  │ │  }  │ │  |  │ │  ·  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘                     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │     │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
                        ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
                        │  ·  │ │  ·  │ │  ·  │ │  ·  │     │  ·  │ │(MO2)│ │  ·  │ │  ·  │
                        └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘
```

> [!NOTE]
> **Legend:** `·` = `KC_TRNS` (passes through the underlying layer); `(MO...)` / `(LSHF` = key held to activate this layer.

| Position (on Layer 0) | Sent keycode | Output on **Italian** OS layout | Output on **US** OS layout |
| :--- | :--- | :--- | :--- |
| `Y` (row 1, col 9) | `KC_MINUS` | `'` (or `?` with Shift) | `-` |
| `U` (row 1, col 10) | `KC_EQUAL` | `ì` (or `^` with Shift) | `=` |
| `I` (row 1, col 11) | `KC_LBRACKET` | `è` (or `é` with Shift) | `[` |
| `O` (row 1, col 12) | `KC_RBRACKET` | `+` (or `*` with Shift) | `]` |
| `P` (row 1, col 13) | `KC_BSLASH` | `ù` (or `§` with Shift) | `\` |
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
