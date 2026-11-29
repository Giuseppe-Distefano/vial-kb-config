# ⌨️ Keymap Guide for `ferris_sweep.vil`

> [!TIP]
> **Example template:** `ferris_sweep.vil` is a clean baseline configuration tracked in Git. Copy it into your own subfolder under `keyboards/` (for example `keyboards/ferris_sweep/ferris_sweep.vil`, ignored by Git) — with the file watcher enabled, your personal `keyboards/ferris_sweep/ferris_sweep_guide.md` will be created and kept in sync automatically.

The file [ferris_sweep.vil](ferris_sweep.vil) is a **Vial** export in standard **JSON** format (`4×11` matrix, 4 layers).

> [!CAUTION]
> **Never remove or alter `-1` placeholders** in `ferris_sweep.vil` — they represent absent matrix positions in the `4×11` layout and keep row/column alignment valid for Vial.

---

## 🔗 Related Guides

<!-- vial-auto:related:start -->
- 🚀 **[Flashing, Prerequisites & Cross-Platform Setup (../../../docs/FLASHING.md)](../../../docs/FLASHING.md)** — step-by-step installation of Python 3, `hidapi`, and OS permissions on **Linux, macOS, and Windows**, plus `Makefile` targets, CLI options, and automatic watcher setup.
  - **File UID:** `0` *(example template placeholder — copy into `keyboards/<your-keyboard>/` and set your keyboard's UID, or pass `--force`)*
  - **Quick flash command:** `make flash VIL=examples/split-columnar/ferris-sweep/ferris_sweep.vil FORCE=1` *(preview first with `make dry-run VIL=examples/split-columnar/ferris-sweep/ferris_sweep.vil`; without `make`: `python3 src/flash_vil.py examples/split-columnar/ferris-sweep/ferris_sweep.vil --force`)*
- 🖐️ **[Ergonomics, Body Posture & Efficient Finger Placement (../../../docs/ERGONOMICS.md)](../../../docs/ERGONOMICS.md)** — desk posture, wrist alignment, split spacing/tenting, finger-to-column map, and speed tips.
<!-- vial-auto:related:end -->

---

## 📑 Section Index in `ferris_sweep.vil`

<!-- vial-auto:index:start -->
| Section | Lines | Description |
| :--- | :--- | :--- |
| Metadata (`version`, `uid`) | `2–3` | Format version and unique keyboard ID |
| **Layer 0** (Base) | `5–10` | Default QWERTY base layer |
| **Layer 1** (`LT(1, KC_TAB)`) | `11–16` | Navigation (`PGUP`, `PGDN`, `HOME`, `END`, `UP`, `DOWN`) and custom shortcuts |
| **Layer 2** (`LT(2, KC_BSPACE)`) | `17–22` | Symbols (`-`, `_`, `=`, `+`, `` ` ``, `~`, `#`, `( )`, `{ }`, `[ ]`, `\|`, `$`, `%`, `^`, `&`, `*`, `!`, `@`, `\`) |
| **Layer 3** (`MO(3)`) | `23–28` | Function keys (`F1`–`F12`) |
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
The diagrams below show the `4×11` split keyboard matrix across all active layers.

### ⌨️ Layer 0 — Base (lines `5–10`)
Active at keyboard startup. The keys `LT(1, KC_TAB)`, `LT(2, KC_BSPACE)`, `MO(3)` momentarily activate their respective layers while held.

```text
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  Q  │ │  W  │ │  E  │ │  R  │ │  T  │     │  Y  │ │  U  │ │  I  │ │  O  │ │  P  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│ LG:A│ │ LA:S│ │ LC:D│ │ LS:F│ │  G  │     │  H  │ │ RS:J│ │ RC:K│ │ RA:L│ │ RG:;│
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  Z  │ │  X  │ │  C  │ │  V  │ │  B  │     │  N  │ │  M  │ │  ,  │ │  .  │ │  /  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
                        ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐
                        │L1:TA│ │SPACE│     │ENTER│ │L2:BK│
                        └─────┘ └─────┘     └─────┘ └─────┘
```

> [!NOTE]
> **Legend:** Standard QMK keycode abbreviations.  
> **US ANSI scancodes:** Layer 0 sends standard US ANSI scancodes directly — no OS-level remapping, dead keys, or key overrides required.

**📐 Matrix coordinate reference (`ferris_sweep.vil`):**

*Left half (columns 0–4):*
| Row | Col 0 | Col 1 | Col 2 | Col 3 | Col 4 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **0** | `Q` | `W` | `E` | `R` | `T` |
| **1** | `LGUI_T(KC_A)` | `LALT_T(KC_S)` | `LCTL_T(KC_D)` | `LSFT_T(KC_F)` | `G` |
| **2** | `Z` | `X` | `C` | `V` | `B` |
| **3** | — | — | — | `LT(1, KC_TAB)` | `SPACE` |

*Right half (columns 6–10):*
| Row | Col 6 | Col 7 | Col 8 | Col 9 | Col 10 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **0** | `Y` | `U` | `I` | `O` | `P` |
| **1** | `H` | `RSFT_T(KC_J)` | `RCTL_T(KC_K)` | `RALT_T(KC_L)` | `RGUI_T(KC_SCOLON)` |
| **2** | `N` | `M` | `COMMA` (`,`) | `DOT` (`.`) | `SLASH` (`/`) |
| **3** | `ENTER` | `LT(2, KC_BSPACE)` | — | — | — |

---

### 🧭 Layer 1 — Navigation & Shortcuts (lines `11–16`)
Activated via **`LT(1, KC_TAB)`** (left, row 3, col 3 on Layer 0).

```text
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│ ESC │ │  1  │ │  2  │ │  3  │ │  4  │     │  5  │ │  6  │ │  7  │ │  8  │ │  9  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│ LGUI│ │ LALT│ │LCTRL│ │LSHFT│ │  0  │     │ LEFT│ │ DOWN│ │  UP │ │RIGHT│ │  '  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│ PREV│ │ PLAY│ │ NEXT│ │ VOL-│ │ VOL+│     │ HOME│ │ PGDN│ │ PGUP│ │ END │ │ DEL │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
                        ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐
                        │  ·  │ │  ·  │     │  ·  │ │MO(3)│
                        └─────┘ └─────┘     └─────┘ └─────┘
```

> [!NOTE]
> **Legend:** `·` = `KC_TRNS` (passes through the underlying Layer 0 key).

---

### 🔣 Layer 2 — Symbols (lines `17–22`)
Activated via **`LT(2, KC_BSPACE)`** (right, row 3, col 7 on Layer 0).

```text
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  !  │ │  @  │ │  #  │ │  $  │ │  %  │     │  ^  │ │  &  │ │  *  │ │  (  │ │  )  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  `  │ │  ~  │ │  -  │ │  =  │ │  \  │     │  [  │ │  ]  │ │  {  │ │  }  │ │  _  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  +  │ │  |  │     │  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
                        ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐
                        │MO(3)│ │  ·  │     │  ·  │ │  ·  │
                        └─────┘ └─────┘     └─────┘ └─────┘
```

> [!NOTE]
> **Legend:** `·` = `KC_TRNS` (passes through the underlying Layer 0 key).

---

### ⚡ Layer 3 — Function Keys (lines `23–28`)
Activated via **`MO(3)`** (right, row 3, col 7 on Layer 1), **`MO(3)`** (left, row 3, col 3 on Layer 2).

```text
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  F1 │ │  F2 │ │  F3 │ │  F4 │ │  F5 │     │  F6 │ │  F7 │ │  F8 │ │  F9 │ │ F10 │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│ F11 │ │ F12 │ │  ·  │ │  ·  │ │  ·  │     │ MUTE│ │ VOL-│ │ VOL+│ │ PLAY│ │  ·  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ │  ·  │ │  ·  │ │  ·  │     │PRTSC│ │ INS │ │  ·  │ │  ·  │ │  ·  │
└─────┘ └─────┘ └─────┘ └─────┘ └─────┘     └─────┘ └─────┘ └─────┘ └─────┘ └─────┘
                        ┌─────┐ ┌─────┐     ┌─────┐ ┌─────┐
                        │  ·  │ │  ·  │     │  ·  │ │  ·  │
                        └─────┘ └─────┘     └─────┘ └─────┘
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
