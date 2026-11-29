# ⌨️ Keymap Guide for `corne.vil`

> [!TIP]
> **Example template:** `corne.vil` is a clean baseline configuration tracked in Git. Copy it into your own subfolder under `keyboards/` (for example `keyboards/corne/corne.vil`, ignored by Git) — with the file watcher enabled, your personal `keyboards/corne/corne_guide.md` will be created and kept in sync automatically.

The file [corne.vil](corne.vil) is a **Vial** export in standard **JSON** format (`4×13` matrix, 4 layers).

> [!CAUTION]
> **Never remove or alter `-1` placeholders** in `corne.vil` — they represent absent matrix positions in the `4×13` layout and keep row/column alignment valid for Vial.

---

## 🔗 Related Guides

<!-- vial-auto:related:start -->
- 🚀 **[Flashing, Prerequisites & Cross-Platform Setup (../../../docs/FLASHING.md)](../../../docs/FLASHING.md)** — step-by-step installation of Python 3, `hidapi`, and OS permissions on **Linux, macOS, and Windows**, plus `Makefile` targets, CLI options, and automatic watcher setup.
  - **File UID:** `0` *(example template placeholder — copy into `keyboards/<your-keyboard>/` and set your keyboard's UID, or pass `--force`)*
  - **Quick flash command:** `make flash VIL=examples/split-columnar/corne/corne.vil FORCE=1` *(preview first with `make dry-run VIL=examples/split-columnar/corne/corne.vil`; without `make`: `python3 src/flash_vil.py examples/split-columnar/corne/corne.vil --force`)*
- 🖐️ **[Ergonomics, Body Posture & Efficient Finger Placement (../../../docs/ERGONOMICS.md)](../../../docs/ERGONOMICS.md)** — desk posture, wrist alignment, split spacing/tenting, finger-to-column map, and speed tips.
<!-- vial-auto:related:end -->

---

## 📑 Section Index in `corne.vil`

<!-- vial-auto:index:start -->
| Section | Lines | Description |
| :--- | :--- | :--- |
| Metadata (`version`, `uid`) | `2–3` | Format version and unique keyboard ID |
| **Layer 0** (Base) | `5–10` | Default QWERTY base layer |
| **Layer 1** (`MO(1)`) | `11–16` | Function keys (`F1`–`F12`) and navigation (`PGUP`, `PGDN`, `HOME`, `UP`, `DOWN`, `LEFT`) |
| **Layer 2** (`MO(2)`) | `17–22` | Symbols (`-`, `_`, `=`, `+`, `` ` ``, `~`, `#`, `( )`, `{ }`, `[ ]`, `\|`, `$`, `%`, `^`, `&`, `*`, `!`, `@`, `\`) |
| **Layer 3** (`MO(3)`) | `23–28` | Media playback and volume controls |
| `encoder_layout` | `30` | Rotary encoder actions for each of the 4 layers (empty) |
| `macro` | `32` | 8 macro slots (empty) |
| `tap_dance` | `35` | 0 Tap Dance slots (`[tap, hold, double_tap, tap_hold, timeout_ms]`) |
| `combo` | `36` | 0 Combo slots (`[key1, key2, key3, key4, output]`) |
| `key_override` | `37` | 0 slots for overriding modifier combinations |
| `alt_repeat_key` | `38` | Alt-Repeat Key rules |
| `settings` | `39–47` | QMK/Vial settings (tap-hold timings, combo term, mouse keys, etc.) |
<!-- vial-auto:index:end -->

---

## 🗺️ Active Layer Maps

<!-- vial-auto:layers:start -->
The diagrams below show the `4×13` split keyboard matrix across all active layers.

### ⌨️ Layer 0 — Base (lines `5–10`)
Active at keyboard startup. The keys `MO(1)`, `MO(2)`, `MO(3)` momentarily activate their respective layers while held.

```text
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│ TAB │ │  Q  │ │  W  │ │  E  │ │  R  │ │  T  │     │  Y  │ │  U  │ │  I  │ │  O  │ │  P  │ │ BKSP│
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│LCTRL│ │  A  │ │  S  │ │  D  │ │  F  │ │  G  │     │  H  │ │  J  │ │  K  │ │  L  │ │  ;  │ │  '  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│LSHFT│ │  Z  │ │  X  │ │  C  │ │  V  │ │  B  │     │  N  │ │  M  │ │  ,  │ │  .  │ │  /  │ │ ESC │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
                        ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐
                        │ LGUI│ │MO(1)│ │SPACE│     │ENTER│ │MO(2)│ │ RALT│
                        └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘
```

> [!NOTE]
> **Legend:** `LSHFT` = `KC_LSHIFT`, `BKSP` = `KC_BSPACE`.  
> **US ANSI scancodes:** Layer 0 sends standard US ANSI scancodes directly — no OS-level remapping, dead keys, or key overrides required.

**📐 Matrix coordinate reference (`corne.vil`):**

*Left half (columns 0–5):*
| Row | Col 0 | Col 1 | Col 2 | Col 3 | Col 4 | Col 5 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **0** | `TAB` | `Q` | `W` | `E` | `R` | `T` |
| **1** | `LCTRL` | `A` | `S` | `D` | `F` | `G` |
| **2** | `LSHIFT` | `Z` | `X` | `C` | `V` | `B` |
| **3** | — | — | — | `LGUI` | **`MO(1)`** | `SPACE` |

*Right half (columns 7–12):*
| Row | Col 7 | Col 8 | Col 9 | Col 10 | Col 11 | Col 12 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **0** | `Y` | `U` | `I` | `O` | `P` | `BSPACE` |
| **1** | `H` | `J` | `K` | `L` | `SCOLON` (`;`) | `QUOTE` (`'`) |
| **2** | `N` | `M` | `COMMA` (`,`) | `DOT` (`.`) | `SLASH` (`/`) | `ESC` |
| **3** | `ENTER` | **`MO(2)`** | `RALT` | — | — | — |

---

### ⚡ Layer 1 — Function & Navigation (lines `11–16`)
Activated via **`MO(1)`** (left, row 3, col 4 on Layer 0).

```text
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│ ESC │ │  1  │ │  2  │ │  3  │ │  4  │ │  5  │     │  6  │ │  7  │ │  8  │ │  9  │ │  0  │ │ DEL │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  F1 │ │  F2 │ │  F3 │ │  F4 │ │  F5 │     │ LEFT│ │ DOWN│ │  UP │ │RIGHT│ │ HOME│ │ PGUP│
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  F6 │ │  F7 │ │  F8 │ │  F9 │ │ F10 │     │ F11 │ │ F12 │ │ MUTE│ │ VOL-│ │ VOL+│ │ PGDN│
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
                        ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐
                        │  ·  │ │  ·  │ │  ·  │     │  ·  │ │MO(3)│ │  ·  │
                        └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘
```

> [!NOTE]
> **Legend:** `·` = `KC_TRNS` (passes through the underlying Layer 0 key).

---

### 🔣 Layer 2 — Symbols (lines `17–22`)
Activated via **`MO(2)`** (right, row 3, col 8 on Layer 0).

```text
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  `  │ │  !  │ │  @  │ │  #  │ │  $  │ │  %  │     │  ^  │ │  &  │ │  *  │ │  (  │ │  )  │ │ BKSP│
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │     │  -  │ │  =  │ │  [  │ │  ]  │ │  \  │ │  ~  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │     │  _  │ │  +  │ │  {  │ │  }  │ │  |  │ │ END │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
                        ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐
                        │  ·  │ │MO(3)│ │  ·  │     │  ·  │ │  ·  │ │  ·  │
                        └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘
```

> [!NOTE]
> **Legend:** `·` = `KC_TRNS` (passes through the underlying Layer 0 key).

---

### 🎵 Layer 3 — Media Controls (lines `23–28`)
Activated via **`MO(3)`** (right, row 3, col 8 on Layer 1), **`MO(3)`** (left, row 3, col 4 on Layer 2).
All keys marked `·` are `KC_TRNS` (fall through to the underlying layer), except the following:

```text
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │PRTSC│ │ INS │ │  ·  │ │  ·  │ │  ·  │     │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │     │ PREV│ │ PLAY│ │ NEXT│ │  ·  │ │  ·  │ │  ·  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │     │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
                        ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐
                        │  ·  │ │(MO3)│ │  ·  │     │  ·  │ │(MO3)│ │  ·  │
                        └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘
```

> [!NOTE]
> **Legend:** `·` = `KC_TRNS` (passes through the underlying layer); `(MO...)` / `(LSHF` = key held to activate this layer.

| Position | Keycode |
| :--- | :--- |
| left, row 0, col 1 (Layer 0: `Q`) | `KC_PSCREEN` |
| left, row 0, col 2 (Layer 0: `W`) | `KC_INSERT` |
| right, row 1, col 7 (Layer 0: `H`) | `KC_MPRV` |
| right, row 1, col 8 (Layer 0: `J`) | `KC_MPLY` |
| right, row 1, col 9 (Layer 0: `K`) | `KC_MNXT` |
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

## ⚙️ Meaning of `settings` (lines `39–47`)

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
