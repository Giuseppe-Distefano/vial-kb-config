# ⌨️ Keymap Guide for `sofle.vil`

The file [sofle.vil](sofle.vil) is a **Vial** export in standard **JSON** format (which does not support inline comments). It is formatted and column-aligned so that each pair of lines represents one physical row of the keyboard:
- **1st line** of each `[ ... ]` block = **left half** (columns `0..7`, outer to center)
- **2nd line** of each `[ ... ]` block = **right half** (columns `8..15`, center to outer)
- **`-1`** = position not physically present in the Sofle matrix (**do not modify `-1` entries**).

> [!CAUTION]
> **Never remove or alter `-1` placeholders** in `sofle.vil` — they represent absent matrix positions in the Sofle `5×16` layout and keep row/column alignment valid for Vial.

---

## 📑 Section Index in `sofle.vil`

<!-- sofle-auto:index:start -->
| Section | Lines | Description |
| :--- | :--- | :--- |
| Metadata (`version`, `uid`) | `2–3` | Format version and unique keyboard ID |
| **Layer 0** (Base) | `5–26` | Default QWERTY layer + center arrow keys |
| **Layer 1** (`MO(1)`) | `27–48` | Function keys (`F1`–`F12`), navigation (`PGUP`, `PGDN`, `HOME`, `END`, `INS`), and symbols (`-`, `_`, `=`, `+`, `` ` ``, `~`, `#`, `( )`, `{ }`, `\|`, `:`, `?`, `€`, `£`) |
| **Layer 2** (`MO(2)`) | `49–70` | Direct keycodes on vowels (`E`, `U`, `I`, `O`, `A`) for `è`/`é`, `ù`/`§`, `ì`/`^`, `ò`/`ç`, `à`/`°` on Italian OS layout |
| **Layer 3** (`LM(3, MOD_LSFT)`) | `71–92` | Active while holding `LSHIFT` (`LM(3, MOD_LSFT)`) for `;`→`:`, `/`→`?`, `[`→`{`, `]`→`}` |
| **Layer 4–7** | `93–180` | Unused layers (all set to `KC_TRNS`) |
| `encoder_layout` | `182–191` | Rotary encoder actions for each of the 8 layers (empty) |
| `macro` | `193–210` | 16 macro slots (empty) |
| `tap_dance` | `213–246` | 32 Tap Dance slots (`[tap, hold, double_tap, tap_hold, timeout_ms]`) |
| `combo` | `247–280` | 32 Combo slots (`[key1, key2, key3, key4, output]`) |
| `key_override` | `281–314` | 32 slots for overriding modifier combinations (14 active) |
| `alt_repeat_key` | `315` | Alt-Repeat Key rules |
| `settings` | `316–343` | QMK/Vial settings (tap-hold timings, combo term, mouse keys, etc.) |
<!-- sofle-auto:index:end -->

---

## 🗺️ Active Layer Maps

<!-- sofle-auto:layers:start -->
The diagrams below reproduce the physical geometry of the **Sofle**: two split halves with **columnar stagger** (middle-finger column highest), **3-key inner columns**, and **5-key thumb clusters** per side with `1.5u` vertical inner thumb keys (`ENTER` and `SPACE` on Layer 0).

### ⌨️ Layer 0 — Base (lines `5–26`)
Active at keyboard startup. The keys `MO(1)`, `MO(2)`, `LM(3, MOD_LSFT)` momentarily activate their respective layers while held.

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
│LSHFT│ │  Z  │ └─────┘         └─────┘ │  B  │ ┌─────┐      ┌─────┐ │  N  │ └─────┘         └─────┘ │  /  │ │ DEL │
└─────┘ └─────┘                         └─────┘ │ MUTE│      │MO(2)│ └─────┘                         └─────┘ └─────┘
                ┌─────┐ ┌─────┐ ┌─────┐         └─────┘      └─────┘         ┌─────┐ ┌─────┐ ┌─────┐
                │LCTRL│ │ LGUI│ │ LALT│ ┌─────┐ ┌─────┐      ┌─────┐ ┌─────┐ │  [  │ │  ]  │ │RCTRL│
                └─────┘ └─────┘ └─────┘ │MO(1)│ │ENTER│      │SPACE│ │ RALT│ └─────┘ └─────┘ └─────┘
                                        └─────┘ │     │      │     │ └─────┘
                                                └─────┘      └─────┘
```

> [!NOTE]
> **Legend:** `CAPS` = `KC_CAPSLOCK`, `LSHFT` = `KC_LSHIFT`, `BKSP` = `KC_BSPACE`, `DEL` = `KC_DELETE`, `MUTE` = left encoder press.  
> **Italian OS (`it`) mode with US keycaps:** Layer 0 keys are translated so physical US ANSI keycaps produce their printed symbols on Linux systems running the native Italian (`it`) layout (`;` → `LSFT(KC_COMMA)`, `'` → `KC_MINUS`, `\` → `KC_GRAVE`, `/` → `LSFT(KC_7)`, `[` → `RALT(KC_8)`, `]` → `RALT(KC_9)`). Holding `LSHIFT` (`LM(3, MOD_LSFT)`) also activates **Layer 3** to produce `:`, `?`, `{`, `}` on those same keys.

**🔀 Active Key Overrides on `Shift + key` (Layer 0 → US keycap labels on Italian OS):**

| Layer 0 key | With `Shift` | Sent keycode (`replacement`) |
| :--- | :--- | :--- |
| `2` (`KC_2`) | `@` | `RALT(KC_SCOLON)` |
| `3` (`KC_3`) | `#` | `RALT(KC_QUOTE)` |
| `6` (`KC_6`) | `^` | `LSFT(KC_EQUAL)` |
| `7` (`KC_7`) | `&` | `LSFT(KC_6)` |
| `8` (`KC_8`) | `*` | `LSFT(KC_RBRACKET)` |
| `9` (`KC_9`) | `(` | `LSFT(KC_8)` |
| `0` (`KC_0`) | `)` | `LSFT(KC_9)` |
| `,` (`KC_COMMA`) | `<` | `KC_NONUS_BSLASH` |
| `.` (`KC_DOT`) | `>` | `LSFT(KC_NONUS_BSLASH)` |
| `'` (`KC_MINUS`) | `"` | `LSFT(KC_2)` |
| `; (Layer 3)` (`KC_F13`) | `:` | `LSFT(KC_DOT)` |
| `/ (Layer 3)` (`KC_F14`) | `?` | `LSFT(KC_MINUS)` |
| `[ (Layer 3)` (`KC_F15`) | `{` | `RALT(KC_7)` |
| `] (Layer 3)` (`KC_F16`) | `}` | `RALT(KC_0)` |

**📐 Matrix coordinate reference (`sofle.vil`):**

*Left half (columns 0–6):*
| Row | Col 0 (pinky) | Col 1 | Col 2 | Col 3 | Col 4 | Col 5 (index) | Col 6 (inner) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **0 (numbers)** | `ESC` | `1` | `2` | `3` | `4` | `5` | — |
| **1 (top)** | `TAB` | `Q` | `W` | `E` | `R` | `T` | `UP` |
| **2 (home)** | `CAPSLOCK` | `A` | `S` | `D` | `F` | `G` | `DOWN` |
| **3 (bottom)** | `LM(3, MOD_LSFT)` | `Z` | `X` | `C` | `V` | `B` | `MUTE` (encoder) |
| **4 (thumbs)** | — | — | `LCTRL` | `LGUI` | `LALT` | **`MO(1)`** | `ENTER` |

*Right half (columns 8–14):*
| Row | Col 8 (inner) | Col 9 (index) | Col 10 | Col 11 | Col 12 | Col 13 | Col 14 (pinky) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **0 (numbers)** | — | `6` | `7` | `8` | `9` | `0` | `BSPACE` |
| **1 (top)** | `LEFT` | `Y` | `U` | `I` | `O` | `P` | `GRAVE` |
| **2 (home)** | `RIGHT` | `H` | `J` | `K` | `L` | `LSFT(KC_COMMA)` | `MINUS` |
| **3 (bottom)** | **`MO(2)`** | `N` | `M` | `COMMA` (`,`) | `DOT` (`.`) | `LSFT(KC_7)` | `DELETE` |
| **4 (thumbs)** | `SPACE` | `RALT` | `RALT(KC_8)` | `RALT(KC_9)` | `RCTRL` | — | — |

---

### ⚡ Layer 1 — Function, Navigation & Symbols (lines `27–48`)
Activated via **`MO(1)`** (left, row 4 (thumbs), col 5 on Layer 0).

```text
                        ┌─────┐                                                      ┌─────┐
                ┌─────┐ │  F3 │ ┌─────┐                                      ┌─────┐ │  F8 │ ┌─────┐
┌─────┐ ┌─────┐ │  F2 │ └─────┘ │  F4 │ ┌─────┐                      ┌─────┐ │  F7 │ └─────┘ │  F9 │ ┌─────┐ ┌─────┐
│ ESC │ │  F1 │ └─────┘ ┌─────┐ └─────┘ │  F5 │                      │  F6 │ └─────┘ ┌─────┐ └─────┘ │ F10 │ │ BKSP│
└─────┘ └─────┘ ┌─────┐ │  €  │ ┌─────┐ └─────┘                      └─────┘ ┌─────┐ │  )  │ ┌─────┐ └─────┘ └─────┘
┌─────┐ ┌─────┐ │ F12 │ └─────┘ │  R  │ ┌─────┐                      ┌─────┐ │  (  │ └─────┘ │  {  │ ┌─────┐ ┌─────┐
│ TAB │ │ F11 │ └─────┘ ┌─────┐ └─────┘ │  T  │ ┌─────┐      ┌─────┐ │  `  │ └─────┘ ┌─────┐ └─────┘ │  }  │ │  |  │
└─────┘ └─────┘ ┌─────┐ │  D  │ ┌─────┐ └─────┘ │ PGUP│      │ HOME│ └─────┘ ┌─────┐ │  _  │ ┌─────┐ └─────┘ └─────┘
┌─────┐ ┌─────┐ │  S  │ └─────┘ │  F  │ ┌─────┐ └─────┘      └─────┘ ┌─────┐ │  -  │ └─────┘ │  =  │ ┌─────┐ ┌─────┐
│ CAPS│ │  A  │ └─────┘ ┌─────┐ └─────┘ │  G  │ ┌─────┐      ┌─────┐ │  ~  │ └─────┘ ┌─────┐ └─────┘ │  +  │ │ENTER│
└─────┘ └─────┘ ┌─────┐ │  C  │ ┌─────┐ └─────┘ │ PGDN│      │ END │ └─────┘ ┌─────┐ │  ,  │ ┌─────┐ └─────┘ └─────┘
┌─────┐ ┌─────┐ │  X  │ └─────┘ │  V  │ ┌─────┐ └─────┘      └─────┘ ┌─────┐ │  £  │ └─────┘ │  :  │ ┌─────┐ ┌─────┐
│LSHFT│ │  Z  │ └─────┘         └─────┘ │  B  │ ┌─────┐      ┌─────┐ │  #  │ └─────┘         └─────┘ │  ?  │ │RSHFT│
└─────┘ └─────┘                         └─────┘ │ MUTE│      │ INS │ └─────┘                         └─────┘ └─────┘
                ┌─────┐ ┌─────┐ ┌─────┐         └─────┘      └─────┘         ┌─────┐ ┌─────┐ ┌─────┐
                │LCTRL│ │ LALT│ │ LGUI│ ┌─────┐ ┌─────┐      ┌─────┐ ┌─────┐ │ RALT│ │ RGUI│ │RCTRL│
                └─────┘ └─────┘ └─────┘ │MO(1)│ │ENTER│      │SPACE│ │ DEL │ └─────┘ └─────┘ └─────┘
                                        └─────┘ │     │      │     │ └─────┘
                                                └─────┘      └─────┘
```

**Main differences relative to Layer 0:**
- **Row 0, col 1 (left):** `1` → **`F1`**
- **Row 0, col 2 (left):** `2` → **`F2`**
- **Row 0, col 3 (left):** `3` → **`F3`**
- **Row 0, col 4 (left):** `4` → **`F4`**
- **Row 0, col 5 (left):** `5` → **`F5`**
- **Row 0, col 9 (right):** `6` → **`F6`**
- **Row 0, col 10 (right):** `7` → **`F7`**
- **Row 0, col 11 (right):** `8` → **`F8`**
- **Row 0, col 12 (right):** `9` → **`F9`**
- **Row 0, col 13 (right):** `0` → **`F10`**
- **Row 1, col 1 (left):** `Q` → **`F11`**
- **Row 1, col 2 (left):** `W` → **`F12`**
- **Row 1, col 3 (left):** `E` → **`€`** (`RALT(KC_E)`)
- **Row 1, col 6 (left):** `UP` → **`PGUP`**
- **Row 1, col 8 (right):** `LEFT` → **`HOME`**
- **Row 1, col 9 (right):** `Y` → **`` ` ``** (`RALT(KC_MINUS)`)
- **Row 1, col 10 (right):** `U` → **`(`** (`LSFT(KC_8)`)
- **Row 1, col 11 (right):** `I` → **`)`** (`LSFT(KC_9)`)
- **Row 1, col 12 (right):** `O` → **`{`** (`RALT(KC_7)`)
- **Row 1, col 13 (right):** `P` → **`}`** (`RALT(KC_0)`)
- **Row 1, col 14 (right):** `GRAVE` → **`|`** (`LSFT(KC_GRAVE)`)
- **Row 2, col 6 (left):** `DOWN` → **`PGDOWN`**
- **Row 2, col 8 (right):** `RIGHT` → **`END`**
- **Row 2, col 9 (right):** `H` → **`~`** (`RALT(KC_EQUAL)`)
- **Row 2, col 10 (right):** `J` → **`-`** (`KC_SLASH`)
- **Row 2, col 11 (right):** `K` → **`_`** (`LSFT(KC_SLASH)`)
- **Row 2, col 12 (right):** `L` → **`=`** (`LSFT(KC_0)`)
- **Row 2, col 13 (right):** `LSFT(KC_COMMA)` → **`+`** (`KC_RBRACKET`)
- **Row 2, col 14 (right):** `MINUS` → **`ENTER`**
- **Row 3, col 0 (left):** `LM(3, MOD_LSFT)` → **`LSHIFT`**
- **Row 3, col 8 (right):** `MO(2)` → **`INSERT`**
- **Row 3, col 9 (right):** `N` → **`#`** (`RALT(KC_QUOTE)`)
- **Row 3, col 10 (right):** `M` → **`£`** (`LSFT(KC_3)`)
- **Row 3, col 12 (right):** `DOT` → **`:`** (`LSFT(KC_DOT)`)
- **Row 3, col 13 (right):** `LSFT(KC_7)` → **`?`** (`LSFT(KC_MINUS)`)
- **Row 3, col 14 (right):** `DELETE` → **`RSHIFT`**
- **Row 4, col 3 (left):** `LGUI` → **`LALT`**
- **Row 4, col 4 (left):** `LALT` → **`LGUI`**
- **Row 4, col 9 (right):** `RALT` → **`DELETE`**
- **Row 4, col 10 (right):** `RALT(KC_8)` → **`RALT`**
- **Row 4, col 11 (right):** `RALT(KC_9)` → **`RGUI`**

---

### ✨ Layer 2 — Accented Vowels (Italian OS) (lines `49–70`)
Activated via **`MO(2)`** (right, row 3 (bottom), col 8 on Layer 0).
All keys marked `·` are `KC_TRNS` (fall through to the underlying layer), except the following:

```text
                        ┌─────┐                                                      ┌─────┐
                ┌─────┐ │  ·  │ ┌─────┐                                      ┌─────┐ │  ·  │ ┌─────┐
┌─────┐ ┌─────┐ │  ·  │ └─────┘ │  ·  │ ┌─────┐                      ┌─────┐ │  ·  │ └─────┘ │  ·  │ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ └─────┘ ┌─────┐ └─────┘ │  ·  │                      │  ·  │ └─────┘ ┌─────┐ └─────┘ │  ·  │ │  ·  │
└─────┘ └─────┘ ┌─────┐ │E → è│ ┌─────┐ └─────┘                      └─────┘ ┌─────┐ │I → ì│ ┌─────┐ └─────┘ └─────┘
┌─────┐ ┌─────┐ │  ·  │ └─────┘ │  ·  │ ┌─────┐                      ┌─────┐ │U → ù│ └─────┘ │O → ò│ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ └─────┘ ┌─────┐ └─────┘ │  ·  │ ┌─────┐      ┌─────┐ │  ·  │ └─────┘ ┌─────┐ └─────┘ │  ·  │ │  ·  │
└─────┘ └─────┘ ┌─────┐ │  ·  │ ┌─────┐ └─────┘ │  ·  │      │  ·  │ └─────┘ ┌─────┐ │  ·  │ ┌─────┐ └─────┘ └─────┘
┌─────┐ ┌─────┐ │  ·  │ └─────┘ │  ·  │ ┌─────┐ └─────┘      └─────┘ ┌─────┐ │  ·  │ └─────┘ │  ·  │ ┌─────┐ ┌─────┐
│  ·  │ │A → à│ └─────┘ ┌─────┐ └─────┘ │  ·  │ ┌─────┐      ┌─────┐ │  ·  │ └─────┘ ┌─────┐ └─────┘ │  ·  │ │  ·  │
└─────┘ └─────┘ ┌─────┐ │  ·  │ ┌─────┐ └─────┘ │  ·  │      │  ·  │ └─────┘ ┌─────┐ │  ·  │ ┌─────┐ └─────┘ └─────┘
┌─────┐ ┌─────┐ │  ·  │ └─────┘ │  ·  │ ┌─────┐ └─────┘      └─────┘ ┌─────┐ │  ·  │ └─────┘ │  ·  │ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ └─────┘         └─────┘ │  ·  │ ┌─────┐      ┌─────┐ │  ·  │ └─────┘         └─────┘ │  ·  │ │  ·  │
└─────┘ └─────┘                         └─────┘ │  ·  │      │(MO2)│ └─────┘                         └─────┘ └─────┘
                ┌─────┐ ┌─────┐ ┌─────┐         └─────┘      └─────┘         ┌─────┐ ┌─────┐ ┌─────┐
                │  ·  │ │  ·  │ │  ·  │ ┌─────┐ ┌─────┐      ┌─────┐ ┌─────┐ │  ·  │ │  ·  │ │  ·  │
                └─────┘ └─────┘ └─────┘ │  ·  │ │  ·  │      │  ·  │ │  ·  │ └─────┘ └─────┘ └─────┘
                                        └─────┘ │     │      │     │ └─────┘
                                                └─────┘      └─────┘
```

> [!NOTE]
> **Legend:** `·` = `KC_TRNS` (passes through the underlying layer); `(MO...)` / `(LSHF` = key held to activate this layer.
> **OS layout:** native **Italian (`it`)** — no macros: each vowel sends the corresponding native Italian keycode (holding `Shift` produces `°`, `é`, `^`, `ç`, `§`).

| Position (on Layer 0) | Sent keycode | Output on **Italian** OS layout | Output on **US** OS layout |
| :--- | :--- | :--- | :--- |
| `E` (row 1, col 3) | `KC_LBRACKET` | `è` (or `é` with Shift) | `[` |
| `U` (row 1, col 10) | `KC_BSLASH` | `ù` (or `§` with Shift) | `\` |
| `I` (row 1, col 11) | `KC_EQUAL` | `ì` (or `^` with Shift) | `=` |
| `O` (row 1, col 12) | `KC_SCOLON` | `ò` (or `ç` with Shift) | `;` |
| `A` (row 2, col 1) | `KC_QUOTE` | `à` (or `°` with Shift) | `'` |

---

### ⇧ Layer 3 — Shift + US Punctuation (Italian OS) (lines `71–92`)
Activated via **`LM(3, MOD_LSFT)`** (left, row 3 (bottom), col 0 on Layer 0).
All keys marked `·` are `KC_TRNS` (fall through to the underlying layer), except the following:

```text
                        ┌─────┐                                                      ┌─────┐
                ┌─────┐ │  ·  │ ┌─────┐                                      ┌─────┐ │  ·  │ ┌─────┐
┌─────┐ ┌─────┐ │  ·  │ └─────┘ │  ·  │ ┌─────┐                      ┌─────┐ │  ·  │ └─────┘ │  ·  │ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ └─────┘ ┌─────┐ └─────┘ │  ·  │                      │  ·  │ └─────┘ ┌─────┐ └─────┘ │  ·  │ │  ·  │
└─────┘ └─────┘ ┌─────┐ │  ·  │ ┌─────┐ └─────┘                      └─────┘ ┌─────┐ │  ·  │ ┌─────┐ └─────┘ └─────┘
┌─────┐ ┌─────┐ │  ·  │ └─────┘ │  ·  │ ┌─────┐                      ┌─────┐ │  ·  │ └─────┘ │  ·  │ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ └─────┘ ┌─────┐ └─────┘ │  ·  │ ┌─────┐      ┌─────┐ │  ·  │ └─────┘ ┌─────┐ └─────┘ │  ·  │ │  ·  │
└─────┘ └─────┘ ┌─────┐ │  ·  │ ┌─────┐ └─────┘ │  ·  │      │  ·  │ └─────┘ ┌─────┐ │  ·  │ ┌─────┐ └─────┘ └─────┘
┌─────┐ ┌─────┐ │  ·  │ └─────┘ │  ·  │ ┌─────┐ └─────┘      └─────┘ ┌─────┐ │  ·  │ └─────┘ │  ·  │ ┌─────┐ ┌─────┐
│  ·  │ │  ·  │ └─────┘ ┌─────┐ └─────┘ │  ·  │ ┌─────┐      ┌─────┐ │  ·  │ └─────┘ ┌─────┐ └─────┘ │; → :│ │  ·  │
└─────┘ └─────┘ ┌─────┐ │  ·  │ ┌─────┐ └─────┘ │  ·  │      │  ·  │ └─────┘ ┌─────┐ │  ·  │ ┌─────┐ └─────┘ └─────┘
┌─────┐ ┌─────┐ │  ·  │ └─────┘ │  ·  │ ┌─────┐ └─────┘      └─────┘ ┌─────┐ │  ·  │ └─────┘ │  ·  │ ┌─────┐ ┌─────┐
│(LSHF│ │  ·  │ └─────┘         └─────┘ │  ·  │ ┌─────┐      ┌─────┐ │  ·  │ └─────┘         └─────┘ │/ → ?│ │  ·  │
└─────┘ └─────┘                         └─────┘ │  ·  │      │  ·  │ └─────┘                         └─────┘ └─────┘
                ┌─────┐ ┌─────┐ ┌─────┐         └─────┘      └─────┘         ┌─────┐ ┌─────┐ ┌─────┐
                │  ·  │ │  ·  │ │  ·  │ ┌─────┐ ┌─────┐      ┌─────┐ ┌─────┐ │[ → {│ │] → }│ │  ·  │
                └─────┘ └─────┘ └─────┘ │  ·  │ │  ·  │      │  ·  │ │  ·  │ └─────┘ └─────┘ └─────┘
                                        └─────┘ │     │      │     │ └─────┘
                                                └─────┘      └─────┘
```

> [!NOTE]
> **Legend:** `·` = `KC_TRNS` (passes through the underlying layer); `(MO...)` / `(LSHF` = key held to activate this layer.

| Position | Keycode |
| :--- | :--- |
| right, row 2 (home), col 13 (Layer 0: `;`) | `KC_F13` → `:` (`LSFT(KC_DOT)`) |
| right, row 3 (bottom), col 13 (Layer 0: `/`) | `KC_F14` → `?` (`LSFT(KC_MINUS)`) |
| right, row 4 (thumbs), col 10 (Layer 0: `[`) | `KC_F15` → `{` (`RALT(KC_7)`) |
| right, row 4 (thumbs), col 11 (Layer 0: `]`) | `KC_F16` → `}` (`RALT(KC_0)`) |
<!-- sofle-auto:layers:end -->

---

## 🖐️ Efficient Finger Placement (Ergonomics & Speed)

The **Sofle** is a **columnar-staggered split keyboard**: unlike traditional row-staggered keyboards, keys are aligned vertically to match natural finger lengths. Each finger moves **strictly up and down along its own column**, reducing unnecessary lateral movement and typing errors.

### 🪑 Posture & Home Row Position
1. **Split spacing:** place the left and right halves at **shoulder width** and angle them slightly outward (10°–15°) so your forearms and wrists stay straight with no ulnar deviation.
2. **Resting fingers (marked in `[ ]` in the map below):**
   - **Left hand:** `A` (`L5` pinky), `S` (`L4` ring), `D` (`L3` middle), `F` (`L2` index) + **left thumb** (`L1`) resting across `MO(1)` and `ENTER`.
   - **Right hand:** `J` (`R2` index), `K` (`R3` middle), `L` (`R4` ring), `;` (`R5` pinky) + **right thumb** (`R1`) resting on `SPACE`.
3. **Keep wrists anchored:** always return to the tactile home keys `F` and `J` after reaching outer or inner columns.

### 🎯 Finger Assignment Map

```text
                        ┌─────┐                                                      ┌─────┐
                ┌─────┐ │  L3 │ ┌─────┐                                      ┌─────┐ │  R3 │ ┌─────┐
┌─────┐ ┌─────┐ │  L4 │ └─────┘ │  L2 │ ┌─────┐                      ┌─────┐ │  R2 │ └─────┘ │  R4 │ ┌─────┐ ┌─────┐
│  L5 │ │  L5 │ └─────┘ ┌─────┐ └─────┘ │  L2 │                      │  R2 │ └─────┘ ┌─────┐ └─────┘ │  R5 │ │  R5 │
└─────┘ └─────┘ ┌─────┐ │  L3 │ ┌─────┐ └─────┘                      └─────┘ ┌─────┐ │  R3 │ ┌─────┐ └─────┘ └─────┘
┌─────┐ ┌─────┐ │  L4 │ └─────┘ │  L2 │ ┌─────┐                      ┌─────┐ │  R2 │ └─────┘ │  R4 │ ┌─────┐ ┌─────┐
│  L5 │ │  L5 │ └─────┘ ┌─────┐ └─────┘ │  L2 │ ┌─────┐      ┌─────┐ │  R2 │ └─────┘ ┌─────┐ └─────┘ │  R5 │ │  R5 │
└─────┘ └─────┘ ┌─────┐ │ [L3]│ ┌─────┐ └─────┘ │  L2 │      │  R2 │ └─────┘ ┌─────┐ │ [R3]│ ┌─────┐ └─────┘ └─────┘
┌─────┐ ┌─────┐ │ [L4]│ └─────┘ │ [L2]│ ┌─────┐ └─────┘      └─────┘ ┌─────┐ │ [R2]│ └─────┘ │ [R4]│ ┌─────┐ ┌─────┐
│  L5 │ │ [L5]│ └─────┘ ┌─────┐ └─────┘ │  L2 │ ┌─────┐      ┌─────┐ │  R2 │ └─────┘ ┌─────┐ └─────┘ │ [R5]│ │  R5 │
└─────┘ └─────┘ ┌─────┐ │  L3 │ ┌─────┘ └─────┘ │  L2 │      │  R2 │ └─────┘ ┌─────┐ │  R3 │ ┌─────┐ └─────┘ └─────┘
┌─────┐ ┌─────┐ │  L4 │ └─────┘ │  L2 │ ┌─────┐ └─────┘      └─────┘ ┌─────┐ │  R2 │ └─────┘ │  R4 │ ┌─────┐ ┌─────┐
│  L5 │ │  L5 │ └─────┘         └─────┘ │  L2 │ ┌─────┐      ┌─────┐ │  R2 │ └─────┘         └─────┘ │  R5 │ │  R5 │
└─────┘ └─────┘                         └─────┘ │  L2 │      │R1/R2│ └─────┘                         └─────┘ └─────┘
                ┌─────┐ ┌─────┐ ┌─────┐         └─────┘      └─────┘         ┌─────┐ ┌─────┐ ┌─────┐
                │L1/L5│ │  L1 │ │  L1 │ ┌─────┐ ┌─────┐      ┌─────┐ ┌─────┐ │  R1 │ │  R1 │ │R1/R5│
                └─────┘ └─────┘ └─────┘ │ [L1]│ │ [L1]│      │ [R1]│ │  R1 │ └─────┘ └─────┘ └─────┘
                                        └─────┘ │     │      │     │ └─────┘
                                                └─────┘      └─────┘
```

> [!NOTE]
> **Finger code legend:** `L1`/`R1` = **Thumb**, `L2`/`R2` = **Index**, `L3`/`R3` = **Middle**, `L4`/`R4` = **Ring**, `L5`/`R5` = **Pinky** (`L` = left hand, `R` = right hand). Boxes with **`[ ]`** mark the home resting positions.

| Finger | Home key | Primary columns / keys (Layer 0) | Key role on Layers 1–3 |
| :--- | :--- | :--- | :--- |
| **`L5`** (Left Pinky) | `A` | `ESC`, `TAB`, `CAPS`, `LSHFT`, `1`, `Q`, `A`, `Z` | Holds `LSHFT` (`LM(3, MOD_LSFT)`) for uppercase and `:`, `?`, `{`, `}`; `A→à` (L2); `F1`, `F11` (L1) |
| **`L4`** (Left Ring) | `S` | `2`, `W`, `S`, `X` | `F2`, `F12` (L1) |
| **`L3`** (Left Middle) | `D` | `3`, `E`, `D`, `C` | `€` on `E` (L1); `è`/`é` on `E` (L2); `F3` (L1) |
| **`L2`** (Left Index) | `F` | `4`, `R`, `F`, `V` + inner `5`, `T`, `G`, `B` + `UP`, `DOWN`, `MUTE` | `PGUP`/`PGDN` on `UP`/`DOWN` (L1); `F4`, `F5` (L1) |
| **`L1`** (Left Thumb) | `MO(1)` / `ENTER` | `ENTER`, `MO(1)`, `LALT`, `LGUI` (and `LCTRL` at stretch) | **Activates Layer 1**, leaving all right-hand fingers free for symbols and numbers |
| **`R1`** (Right Thumb) | `SPACE` | `SPACE`, `RALT`, `[`, `]` (and **`MO(2)`** right above `SPACE`) | **Activates Layer 2** (`MO(2)`) without tying up the right index; `DEL` on `RALT` (L1) |
| **`R2`** (Right Index) | `J` | `7`, `U`, `J`, `M` + inner `6`, `Y`, `H`, `N` + `LEFT`, `RIGHT` | `HOME`/`END` on `LEFT`/`RIGHT` (L1); `` ` ``, `(`, `~`, `-`, `#`, `£` (L1); `ù` on `U` (L2) |
| **`R3`** (Right Middle) | `K` | `8`, `I`, `K`, `,` | `)`, `_`, `,` (L1); `ì` on `I` (L2); `F8` (L1) |
| **`R4`** (Right Ring) | `L` | `9`, `O`, `L`, `.` | `{`, `=`, `:` (L1); `ò` on `O` (L2); `F9` (L1) |
| **`R5`** (Right Pinky) | `;` | `0`, `P`, `;`, `/` + outer `BKSP`, `\`, `'`, `DEL` | `}`, `|`, `+`, `ENTER`, `?`, `RSHFT` (L1); `F10` (L1) |

### 💡 Practical Tips for Speed & Comfort

1. **Alternate hands for programming symbols (`L1` on `MO(1)` + right hand):**
   - While holding **`MO(1)` with your left thumb (`L1`)**, your right hand stays comfortably on the home row to reach `-` (`J`), `_` (`K`), `=` (`L`), `+` (`;`), `~` (`H`), `` ` `` (`Y`), `(` (`U`), `)` (`I`), `{` (`O`), `}` (`P`), `|` (`\`), `#` (`N`), `:` (`.`), and `?` (`/`).
   - This is significantly faster and less tiring than stretching for `LSHIFT` + number row or reaching the right thumb cluster for brackets.
2. **Type accented vowels with your right thumb on `MO(2)` (`R1`):**
   - `MO(2)` sits directly above `SPACE`. Holding it with **`R1` (right thumb)** keeps your right index, middle, and ring fingers completely free for `U` (`ù`), `I` (`ì`), and `O` (`ò`), while your left hand taps `E` (`è`) and `A` (`à`).
   - For acute **`é`** (as well as `°`, `^`, `ç`, `§`), use three independent fingers: **`L5` (`LSHFT`) + `R1` (`MO(2)`) + `L3` (`E`)**.
3. **Navigate and edit without leaving the home row:**
   - **Arrows:** `UP`/`DOWN` with **left index (`L2`)**, `LEFT`/`RIGHT` with **right index (`R2`)**.
   - **Page / line jumps:** add **`L1` (`MO(1)`)** → the same keys become `PGUP`/`PGDN` (`L2`) and `HOME`/`END` (`R2`).
   - **Fast forward delete:** `L1` (`MO(1)`) + `R1` (`RALT` → **`DEL`**) avoids stretching your right pinky to the bottom-right corner.
4. **Use opposite-hand `Ctrl` for shortcuts:**
   - Because `LCTRL` (col 2) and `RCTRL` (col 12) sit at the outer ends of the thumb clusters, always pair `Ctrl` with the **opposite hand**:
     - for `Ctrl + A / S / Z / X / C / V / W / T / F`, hold **`RCTRL`** with the right hand;
     - for `Ctrl + L / K / P / N / H / U`, hold **`LCTRL`** with the left hand.
5. **Single `LSHIFT` on Layer 0:**
   - Layer 0 has only **`LSHIFT`** (col 0, `L5`). It pairs effortlessly with the entire right half and most of the left half; for the three letters sharing the pinky column (`Q`, `A`, `Z`), briefly slide your left ring finger (`L4`) onto the letter while `L5` holds `LSHIFT`.

### ⚡ Fastest Path for Frequent Symbols

| Desired output | Fastest combination | Fingers used | Alternative |
| :--- | :--- | :--- | :--- |
| `-` `_` `=` `+` `~` | `MO(1)` + `J` / `K` / `L` / `;` / `H` | `L1` + `R2..R5` | — |
| `(` `)` `{` `}` `` ` `` `|` | `MO(1)` + `U` / `I` / `O` / `P` / `Y` / `\` | `L1` + `R2..R5` | `LSHIFT` + `9`/`0`/`[`/`]` (Layer 0/3) |
| `[` `]` | Dedicated right-thumb keys | `R1` | — |
| `:` `?` | `LSHIFT` + `;` / `/` *(or `MO(1)` + `.` / `/`)* | `L5` + `R5` *(or `L1` + `R4`/`R5`)* | Both direct |
| `@` `#` `&` `*` `"` `<` `>` | `LSHIFT` + `2`/`3`/`7`/`8`/`'`/`,`/`.` | `L5` + `L4`/`R2..R5` | `#` also on `MO(1)` + `N` |
| `à` `è` `ì` `ò` `ù` | `MO(2)` + vowel | `R1` + vowel | — |
| `é` | `LSHIFT` + `MO(2)` + `E` | `L5` + `R1` + `L3` | — |
| `€` `£` | `MO(1)` + `E` / `M` | `L1` + `L3` / `R2` | — |
| `HOME` / `END` / `PGUP` / `PGDN` | `MO(1)` + center arrows | `L1` + `R2` / `L2` | — |

---

## 🚀 Flashing the Keymap from the Terminal (`flash_vil.py`)

The [flash_vil.py](flash_vil.py) script loads [sofle.vil](sofle.vil) (or any other `.vil` file) directly into the keyboard's EEPROM over USB HID, **without needing the Vial desktop or web GUI**.

### ✅ Requirements
- **Linux** with **Python 3** (standard library only — no `pip` packages needed).
- System library `libhidapi-hidraw.so.0` (e.g. `libhidapi-hidraw0` on Debian/Ubuntu, `hidapi` on Arch/Fedora).
- Vial `udev` rules (`/lib/udev/rules.d/59-vial.rules`) for non-root access to `/dev/hidraw*`. On hosts without Vial `udev` rules, you can run the script with `sudo`.

### 📋 Recommended Workflow

```bash
# 1. After editing sofle.vil, regenerate the documentation:
python3 update_sofle_guide.py

# 2. Preview pending changes against the connected keyboard (read-only):
./flash_vil.py --dry-run

# 3. Write only the changed entries to the keyboard and verify automatically:
./flash_vil.py
```

### 🛠️ CLI Commands & Options

| Command / Option | Behavior |
| :--- | :--- |
| `./flash_vil.py` | Flashes `sofle.vil` to the detected Vial keyboard (writing only changed entries) and reads back to verify |
| `./flash_vil.py other.vil` *(or `--vil other.vil`)* | Flashes a specific `.vil` file instead of the default `sofle.vil` |
| `./flash_vil.py --list` (`-l`) | Lists all detected Vial keyboards (`/dev/hidraw*`, VID/PID, serial) and exits |
| `./flash_vil.py --dry-run` (`-n`) | Reads the keyboard state and prints a detailed diff **without writing anything** |
| `./flash_vil.py --verify` | Checks whether the keyboard matches the `.vil` file (exit code `0` if equal, `1` if different) |
| `./flash_vil.py --no-verify` | Skips the final read-back verification after writing |
| `./flash_vil.py --force` (`-f`) | Proceeds even if the `uid` in the `.vil` file differs from the connected keyboard |
| `--vid 0x55d4` / `--pid 0x0664` / `--path /dev/hidraw1` | Explicitly selects a device when multiple Vial keyboards are attached |
| `--no-color` | Disables ANSI colored output (also respects the `NO_COLOR` environment variable) |

### 🔒 Safety & Internals
- 🔒 **UID verification:** before writing, the script compares the `.vil` file's `uid` (`3904610095205992439`) with the connected keyboard's UID and aborts on mismatch unless `--force` is given.
- ⚡ **Incremental writes:** updates **only** keys, encoders, layout options, macros, tap dances, combos, key overrides, alt-repeat keys, and QMK settings that actually differ from the keyboard's current state (faster flashing and reduced EEPROM wear).
- 🔓 **On-demand Unlock:** regular keymap, key-override, and settings updates do not require unlocking. If the `.vil` file changes **macros** or assigns `QK_BOOT`, the script prints the matrix coordinates of the unlock keys and waits interactively for unlock completion.
- ✅ **Post-flash verification:** after writing, the script reads back the full keyboard state to verify that zero differences remain.

### 🩺 Troubleshooting

> [!WARNING]
> **Avoid concurrent HID access:** close the **Vial** desktop app (and any browser tabs using WebHID on `vial.rocks`) before running `flash_vil.py` so they do not contend for `/dev/hidraw*`.

- ❌ **Error — `No Vial keyboard found`:** ensure the keyboard (or USB receiver) is connected with a data-capable cable and check with `./flash_vil.py --list`.
- ❌ **Error — `Insufficient hidraw permissions`:** on a machine without `/lib/udev/rules.d/59-vial.rules`, run `sudo ./flash_vil.py` or install the official Vial `udev` rules.
- ⚠️ **Warning — `UID mismatch`:** make sure you are flashing the right `.vil` file for the connected keyboard; use `--force` only if you intentionally want to load a layout from another board.

---

## 🔧 Useful QMK Keycodes for Editing the Keymap

- **`KC_TRNS`** *(Transparent)*: falls through to the key on the underlying active layer.
- **`KC_NO`**: disables the key completely (sends nothing).
- **`MO(n)`** *(Momentary)*: activates layer `n` only while the key is held down.
- **`TG(n)`** *(Toggle)*: toggles layer `n` on/off with each press.
- **`LT(n, KC_...)`** *(Layer-Tap)*: sends `KC_...` on tap; activates layer `n` while held.
- **`LM(n, MOD_...)`** *(Layer-Mod)*: activates layer `n` while simultaneously holding the given modifier(s).

> [!NOTE]
> **OS keyboard layout:** QMK keycode names (`KC_SCOLON`, `KC_LBRACKET`, etc.) always refer to **US ANSI** physical scancodes. When the host OS uses an **Italian (`it`)** layout, those scancodes produce the corresponding Italian characters/accents.

---

## ⚙️ Meaning of `settings` (lines `316–343`)

<!-- sofle-auto:settings:start -->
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
<!-- sofle-auto:settings:end -->
