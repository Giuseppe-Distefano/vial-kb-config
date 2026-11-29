# ⌨️ Keymap Guide for `macropad3x3.vil`

> [!TIP]
> **Example template:** `macropad3x3.vil` is a clean baseline configuration tracked in Git. Copy it into your own subfolder under `keyboards/` (for example `keyboards/macropad3x3/macropad3x3.vil`, ignored by Git) — with the file watcher enabled, your personal `keyboards/macropad3x3/macropad3x3_guide.md` will be created and kept in sync automatically.

The file [macropad3x3.vil](macropad3x3.vil) is a **Vial** export in standard **JSON** format (`3×3` matrix, 4 layers).

---

## 🔗 Related Guides

<!-- vial-auto:related:start -->
- 🚀 **[Flashing, Prerequisites & Cross-Platform Setup (../../../docs/FLASHING.md)](../../../docs/FLASHING.md)** — step-by-step installation of Python 3, `hidapi`, and OS permissions on **Linux, macOS, and Windows**, plus `Makefile` targets, CLI options, and automatic watcher setup.
  - **File UID:** `0` *(example template placeholder — copy into `keyboards/<your-keyboard>/` and set your keyboard's UID, or pass `--force`)*
  - **Quick flash command:** `make flash VIL=examples/macropads/macropad3x3/macropad3x3.vil FORCE=1` *(preview first with `make dry-run VIL=examples/macropads/macropad3x3/macropad3x3.vil`; without `make`: `python3 src/flash_vil.py examples/macropads/macropad3x3/macropad3x3.vil --force`)*
- 🖐️ **[Ergonomics, Body Posture & Efficient Finger Placement (../../../docs/ERGONOMICS.md)](../../../docs/ERGONOMICS.md)** — desk posture, wrist alignment, split spacing/tenting, finger-to-column map, and speed tips.
<!-- vial-auto:related:end -->

---

## 📑 Section Index in `macropad3x3.vil`

<!-- vial-auto:index:start -->
| Section | Lines | Description |
| :--- | :--- | :--- |
| Metadata (`version`, `uid`) | `2–3` | Format version and unique keyboard ID |
| **Layer 0** (Base) | `5–9` | Default base layer with media and shortcut keys |
| **Layer 1** (`MO(1)`) | `10–14` | Navigation (`HOME`, `END`, `UP`, `DOWN`, `LEFT`, `RIGHT`) and custom shortcuts |
| **Layer 2–3** | `15–24` | Unused layers (all set to `KC_TRNS`) |
| `encoder_layout` | `26` | Rotary encoder actions for each of the 4 layers (empty) |
| `macro` | `28` | 8 macro slots (empty) |
| `tap_dance` | `31` | 0 Tap Dance slots (`[tap, hold, double_tap, tap_hold, timeout_ms]`) |
| `combo` | `32` | 0 Combo slots (`[key1, key2, key3, key4, output]`) |
| `key_override` | `33` | 0 slots for overriding modifier combinations |
| `alt_repeat_key` | `34` | Alt-Repeat Key rules |
| `settings` | `35–38` | QMK/Vial settings (tap-hold timings, combo term, mouse keys, etc.) |
<!-- vial-auto:index:end -->

---

## 🗺️ Active Layer Maps

<!-- vial-auto:layers:start -->
The diagrams below show the `3×3` keyboard matrix across all active layers.

### 🎛️ Layer 0 — Base (Media & Shortcuts) (lines `5–9`)
Active at keyboard startup. The key `MO(1)` momentarily activates its layer while held.

```text
┌─────┐ ┌─────┐ ┌─────┐
│ PREV│ │ PLAY│ │ NEXT│
└─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐
│ VOL-│ │ MUTE│ │ VOL+│
└─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐
│ C+C │ │ C+V │ │MO(1)│
└─────┘ └─────┘ └─────┘
```

> [!NOTE]
> **Legend:** `PLAY` = `KC_MPLY` (Play/Pause).  
> **US ANSI scancodes:** Layer 0 sends standard US ANSI scancodes directly — no OS-level remapping, dead keys, or key overrides required.

**📐 Matrix coordinate reference (`macropad3x3.vil`):**

| Row | Col 0 | Col 1 | Col 2 |
| :--- | :--- | :--- | :--- |
| **0** | `MPRV` | `MPLY` (`PLAY`) | `MNXT` |
| **1** | `VOLD` | `MUTE` | `VOLU` |
| **2** | `LCTL(KC_C)` | `LCTL(KC_V)` | **`MO(1)`** |

---

### 🧭 Layer 1 — Navigation & Shortcuts (lines `10–14`)
Activated via **`MO(1)`** (row 2, col 2 on Layer 0).

```text
┌─────┐ ┌─────┐ ┌─────┐
│ C+Z │ │ C+Y │ │ C+S │
└─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐
│ HOME│ │  UP │ │ END │
└─────┘ └─────┘ └─────┘
┌─────┐ ┌─────┐ ┌─────┐
│ LEFT│ │ DOWN│ │RIGHT│
└─────┘ └─────┘ └─────┘
```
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

## ⚙️ Meaning of `settings` (lines `35–38`)

<!-- vial-auto:settings:start -->
| ID (`qsid`) | Vial Category | Setting | Current value | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `"2"` | Combo | `COMBO_TERM` (combo timeout) | `50` ms | Window to press combo keys together |
| `"7"` | Tap-Hold | `TAPPING_TERM` | `200` ms | Threshold between *tap* and *hold* (Tap Dance / LT / MT) |
<!-- vial-auto:settings:end -->
