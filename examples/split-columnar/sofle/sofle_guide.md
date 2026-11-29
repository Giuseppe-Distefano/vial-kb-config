# ⌨️ Keymap Guide for `sofle.vil`

> [!TIP]
> **Example template:** `sofle.vil` is a clean baseline configuration tracked in Git. Copy it into your own subfolder under `keyboards/` (for example `keyboards/sofle/sofle.vil`, ignored by Git) — with the file watcher enabled, your personal `keyboards/sofle/sofle_guide.md` will be created and kept in sync automatically.

The file [sofle.vil](sofle.vil) is a **Vial** export in standard **JSON** format (`5×16` matrix, 8 layers).

> [!CAUTION]
> **Never remove or alter `-1` placeholders** in `sofle.vil` — they represent absent matrix positions in the `5×16` layout and keep row/column alignment valid for Vial.

---

## 🔗 Related Guides

<!-- vial-auto:related:start -->
- 🚀 **[Flashing, Prerequisites & Cross-Platform Setup (../../../docs/FLASHING.md)](../../../docs/FLASHING.md)** — step-by-step installation of Python 3, `hidapi`, and OS permissions on **Linux, macOS, and Windows**, plus `Makefile` targets, CLI options, and automatic watcher setup.
  - **File UID:** `0` *(example template placeholder — copy into `keyboards/<your-keyboard>/` and set your keyboard's UID, or pass `--force`)*
  - **Quick flash command:** `make flash VIL=examples/split-columnar/sofle/sofle.vil FORCE=1` *(preview first with `make dry-run VIL=examples/split-columnar/sofle/sofle.vil`; without `make`: `python3 src/flash_vil.py examples/split-columnar/sofle/sofle.vil --force`)*
- 🖐️ **[Ergonomics, Body Posture & Efficient Finger Placement (../../../docs/ERGONOMICS.md)](../../../docs/ERGONOMICS.md)** — desk posture, wrist alignment, split spacing/tenting, finger-to-column map, and speed tips.
<!-- vial-auto:related:end -->

---

## 📑 Section Index in `sofle.vil`

<!-- vial-auto:index:start -->
| Section | Lines | Description |
| :--- | :--- | :--- |
| Metadata (`version`, `uid`) | `2–3` | Format version and unique keyboard ID |
| **Layer 0** (Base) | `5–26` | Default QWERTY layer + center arrow keys |
| **Layer 1** (`MO(1)`) | `27–48` | Function keys (`F1`–`F12`), navigation (`PGUP`, `PGDN`, `HOME`, `END`, `INS`), and symbols (`-`, `_`, `=`, `+`, `` ` ``, `~`, `#`, `( )`, `{ }`, `\|`, `:`, `?`) |
| **Layer 2–7** | `49–180` | Unused layers (all set to `KC_TRNS`) |
| `encoder_layout` | `182–191` | Rotary encoder actions for each of the 8 layers (empty) |
| `macro` | `193–210` | 16 macro slots (empty) |
| `tap_dance` | `213–246` | 32 Tap Dance slots (`[tap, hold, double_tap, tap_hold, timeout_ms]`) |
| `combo` | `247–280` | 32 Combo slots (`[key1, key2, key3, key4, output]`) |
| `key_override` | `281–314` | 32 slots for overriding modifier combinations |
| `alt_repeat_key` | `315` | Alt-Repeat Key rules |
| `settings` | `316–343` | QMK/Vial settings (tap-hold timings, combo term, mouse keys, etc.) |
<!-- vial-auto:index:end -->

---

## 🗺️ Active Layer Maps

<!-- vial-auto:layers:start -->
The diagrams below reproduce the physical geometry of the **Sofle**: two split halves with **columnar stagger** (middle-finger column highest), **3-key inner columns**, and **5-key thumb clusters** per side with `1.5u` vertical inner thumb keys (`ENTER` and `SPACE` on Layer 0).

### ⌨️ Layer 0 — Base (lines `5–26`)
Active at keyboard startup. The key `MO(1)` momentarily activates its layer while held.

```text
                        ┌─────┐                                                      ┌─────┐
                ┌─────┐ │  3  │ ┌─────┐                                      ┌─────┐ │  8  │ ┌─────┐
┌─────┐ ┌─────┐ │  2  │ └─────┘ │  4  │ ┌─────┐                      ┌─────┐ │  7  │ └─────┘ │  9  │ ┌─────┐ ┌─────┐
│ ESC │ │  1  │ └─────┘ ┌─────┐ └─────┘ │  5  │                      │  6  │ └─────┘ ┌─────┐ └─────┘ │  0  │ │ BKSP│
└─────┘ └─────┘ ┌─────┐ │  E  │ ┌─────┐ └─────┘                      └─────┘ ┌─────┐ │  I  │ ┌─────┐ └─────┘ └─────┘
┌─────┐ ┌─────┐ │  W  │ └─────┘ │  R  │ ┌─────┐                      ┌─────┐ │  U  │ └─────┘ │  O  │ ┌─────┐ ┌─────┐
│ TAB │ │  Q  │ └─────┘ ┌─────┐ └─────┘ │  T  │ ┌─────┐      ┌─────┐ │  Y  │ └─────┘ ┌─────┐ └─────┘ │  P  │ │  \  │
└─────┘ └─────┘ ┌─────┐ │  D  │ ┌─────┐ └─────┘ │  UP │      │ LEFT│ └─────┘ ┌─────┐ │  K  │ ┌─────┐ └─────┘ └─────┘
┌─────┐ ┌─────┐ │  S  │ └─────┘ │  F  │ ┌─────┐ └─────┘      └─────┘ ┌─────┐ │  J  │ └─────┘ │  L  │ ┌─────┐ ┌─────┐
│ CAPS│ │  A  │ └─────┘ ┌─────┐ └─────┘ │  G  │ ┌─────┐      ┌─────┐ │  H  │ └─────┘ ┌─────┐ └─────┘ │  ;  │ │  '  │
└─────┘ └─────┘ ┌─────┐ │  C  │ ┌─────┐ └─────┘ │ DOWN│      │RIGHT│ └─────┘ ┌─────┐ │  ,  │ ┌─────┐ └─────┘ └─────┘
┌─────┐ ┌─────┐ │  X  │ └─────┘ │  V  │ ┌─────┐ └─────┘      └─────┘ ┌─────┐ │  M  │ └─────┘ │  .  │ ┌─────┐ ┌─────┐
│LSHFT│ │  Z  │ └─────┘         └─────┘ │  B  │ ┌─────┐      ┌─────┐ │  N  │ └─────┘         └─────┘ │  /  │ │RSHFT│
└─────┘ └─────┘                         └─────┘ │ MUTE│      │ PLAY│ └─────┘                         └─────┘ └─────┘
                ┌─────┐ ┌─────┐ ┌─────┐         └─────┘      └─────┘         ┌─────┐ ┌─────┐ ┌─────┐
                │LCTRL│ │ LGUI│ │ LALT│ ┌─────┐ ┌─────┐      ┌─────┐ ┌─────┐ │  [  │ │  ]  │ │RCTRL│
                └─────┘ └─────┘ └─────┘ │MO(1)│ │ENTER│      │SPACE│ │ RALT│ └─────┘ └─────┘ └─────┘
                                        └─────┘ │     │      │     │ └─────┘
                                                └─────┘      └─────┘
```

> [!NOTE]
> **Legend:** `CAPS` = `KC_CAPSLOCK`, `LSHFT` = `KC_LSHIFT`, `RSHFT` = `KC_RSHIFT`, `BKSP` = `KC_BSPACE`, `MUTE` = left encoder press, `PLAY` = right encoder press (`KC_MPLY`).  
> **US ANSI scancodes:** Layer 0 sends standard US ANSI scancodes directly — no OS-level remapping, dead keys, or key overrides required.

**📐 Matrix coordinate reference (`sofle.vil`):**

*Left half (columns 0–6):*
| Row | Col 0 (pinky) | Col 1 | Col 2 | Col 3 | Col 4 | Col 5 (index) | Col 6 (inner) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **0 (numbers)** | `ESC` | `1` | `2` | `3` | `4` | `5` | — |
| **1 (top)** | `TAB` | `Q` | `W` | `E` | `R` | `T` | `UP` |
| **2 (home)** | `CAPSLOCK` | `A` | `S` | `D` | `F` | `G` | `DOWN` |
| **3 (bottom)** | `LSHIFT` | `Z` | `X` | `C` | `V` | `B` | `MUTE` (encoder) |
| **4 (thumbs)** | — | — | `LCTRL` | `LGUI` | `LALT` | **`MO(1)`** | `ENTER` |

*Right half (columns 8–14):*
| Row | Col 8 (inner) | Col 9 (index) | Col 10 | Col 11 | Col 12 | Col 13 | Col 14 (pinky) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **0 (numbers)** | — | `6` | `7` | `8` | `9` | `0` | `BSPACE` |
| **1 (top)** | `LEFT` | `Y` | `U` | `I` | `O` | `P` | `BSLASH` (`\`) |
| **2 (home)** | `RIGHT` | `H` | `J` | `K` | `L` | `SCOLON` (`;`) | `QUOTE` (`'`) |
| **3 (bottom)** | `PLAY` (encoder) | `N` | `M` | `COMMA` (`,`) | `DOT` (`.`) | `SLASH` (`/`) | `RSHIFT` |
| **4 (thumbs)** | `SPACE` | `RALT` | `LBRACKET` (`[`) | `RBRACKET` (`]`) | `RCTRL` | — | — |

---

### ⚡ Layer 1 — Function, Navigation & Symbols (lines `27–48`)
Activated via **`MO(1)`** (left, row 4 (thumbs), col 5 on Layer 0).

```text
                        ┌─────┐                                                      ┌─────┐
                ┌─────┐ │  F3 │ ┌─────┐                                      ┌─────┐ │  F8 │ ┌─────┐
┌─────┐ ┌─────┐ │  F2 │ └─────┘ │  F4 │ ┌─────┐                      ┌─────┐ │  F7 │ └─────┘ │  F9 │ ┌─────┐ ┌─────┐
│ ESC │ │  F1 │ └─────┘ ┌─────┐ └─────┘ │  F5 │                      │  F6 │ └─────┘ ┌─────┐ └─────┘ │ F10 │ │ DEL │
└─────┘ └─────┘ ┌─────┐ │  ·  │ ┌─────┐ └─────┘                      └─────┘ ┌─────┐ │  )  │ ┌─────┐ └─────┘ └─────┘
┌─────┐ ┌─────┐ │ F12 │ └─────┘ │  ·  │ ┌─────┐                      ┌─────┐ │  (  │ └─────┘ │  {  │ ┌─────┐ ┌─────┐
│ TAB │ │ F11 │ └─────┘ ┌─────┐ └─────┘ │  ·  │ ┌─────┐      ┌─────┐ │  `  │ └─────┘ ┌─────┐ └─────┘ │  }  │ │  |  │
└─────┘ └─────┘ ┌─────┐ │  ·  │ ┌─────┐ └─────┘ │ PGUP│      │ HOME│ └─────┘ ┌─────┐ │  _  │ ┌─────┐ └─────┘ └─────┘
┌─────┐ ┌─────┐ │  ·  │ └─────┘ │  ·  │ ┌─────┐ └─────┘      └─────┘ ┌─────┐ │  -  │ └─────┘ │  =  │ ┌─────┐ ┌─────┐
│ CAPS│ │  ·  │ └─────┘ ┌─────┐ └─────┘ │  ·  │ ┌─────┐      ┌─────┐ │  ~  │ └─────┘ ┌─────┐ └─────┘ │  +  │ │ENTER│
└─────┘ └─────┘ ┌─────┐ │  ·  │ ┌─────┐ └─────┘ │ PGDN│      │ END │ └─────┘ ┌─────┐ │  ·  │ ┌─────┐ └─────┘ └─────┘
┌─────┐ ┌─────┐ │  ·  │ └─────┘ │  ·  │ ┌─────┐ └─────┘      └─────┘ ┌─────┐ │  ·  │ └─────┘ │  :  │ ┌─────┐ ┌─────┐
│LSHFT│ │  ·  │ └─────┘         └─────┘ │  ·  │ ┌─────┐      ┌─────┐ │  #  │ └─────┘         └─────┘ │  ?  │ │RSHFT│
└─────┘ └─────┘                         └─────┘ │ MUTE│      │ INS │ └─────┘                         └─────┘ └─────┘
                ┌─────┐ ┌─────┐ ┌─────┐         └─────┘      └─────┘         ┌─────┐ ┌─────┐ ┌─────┐
                │LCTRL│ │ LGUI│ │ LALT│ ┌─────┐ ┌─────┐      ┌─────┐ ┌─────┐ │  ·  │ │  ·  │ │RCTRL│
                └─────┘ └─────┘ └─────┘ │MO(1)│ │ENTER│      │SPACE│ │ DEL │ └─────┘ └─────┘ └─────┘
                                        └─────┘ │     │      │     │ └─────┘
                                                └─────┘      └─────┘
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

## ⚙️ Meaning of `settings` (lines `316–343`)

<!-- vial-auto:settings:start -->
| ID (`qsid`) | Vial Category | Setting | Current value | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `"1"` | Grave Escape | Alt/Ctrl/GUI/Shift → Esc bitmask | `0` | `0` = disabled |
| `"2"` | Combo | `COMBO_TERM` (combo timeout) | `50` ms | Window to press combo keys together |
| `"3"` | Auto Shift | Auto Shift enable bitmask | `0` | `0` = disabled |
| `"4"` | Auto Shift | Auto Shift timeout | `175` ms | Hold duration to trigger Shift |
| `"5"` | One Shot Keys | Taps to lock key | `5` | Number of quick taps to lock OSM/OSL |
| `"6"` | One Shot Keys | One Shot release timeout | `5000` ms | Time before automatic cancellation |
| `"7"` | Tap-Hold | `TAPPING_TERM` | `200` ms | Threshold between *tap* and *hold* (Tap Dance / LT / MT) |
| `"9"` | Mouse Keys | Initial cursor movement delay | `10` ms | — |
| `"10"` | Mouse Keys | Interval between cursor movements | `20` ms | — |
| `"11"` | Mouse Keys | Step size (movement delta) | `8` | — |
| `"12"` | Mouse Keys | Maximum cursor speed | `10` | — |
| `"13"` | Mouse Keys | Time to reach max cursor speed | `30` ms | — |
| `"14"` | Mouse Keys | Initial mouse wheel delay | `10` ms | — |
| `"15"` | Mouse Keys | Interval between wheel ticks | `80` ms | — |
| `"16"` | Mouse Keys | Maximum wheel speed | `8` | — |
| `"17"` | Mouse Keys | Time to reach max wheel speed | `40` ms | — |
| `"18"` | Tap-Hold | `TAP_CODE_DELAY` | `50` ms | Delay when sending keycode on tap |
| `"19"` | Tap-Hold | `TAP_HOLD_CAPS_DELAY` | `80` ms | Delay for Caps Lock in tap-hold |
| `"20"` | Tap-Hold | `TAPPING_TOGGLE` | `5` | Number of taps for `TT(n)` |
| `"21"` | Magic | Magic options bitmask (mod swap / NKRO) | `0` | `0` = no option active |
| `"22"` | Tap-Hold | Permissive Hold | `0` | `0` = false, `1` = true |
| `"23"` | Tap-Hold | Hold On Other Key Press | `0` | `0` = false, `1` = true |
| `"24"` | Tap-Hold | Retro Tapping | `0` | `0` = false, `1` = true |
| `"25"` | Tap-Hold | `QUICK_TAP_TERM` | `200` ms | Window for auto-repeat on double tap |
| `"26"` | Tap-Hold | Chordal Hold | `0` | `0` = disabled |
| `"27"` | Tap-Hold | `FLOW_TAP_TERM` | `0` ms | `0` = disabled |
<!-- vial-auto:settings:end -->
