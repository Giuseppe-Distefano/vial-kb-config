# ⌨️ sofle-config — Universal Vial Keyboard Configuration Hub

Universal configuration templates, cross-platform CLI flashing utility, and automatic Markdown documentation generator for **any Vial-compatible mechanical keyboard** — driven by a single root [`Makefile`](Makefile) with all Python automation cleanly organized under [`src/`](src/).

> [!TIP]
> **New here?** Check the dedicated guides before getting started:
> - 🚀 **[Flashing, Prerequisites & Cross-Platform Setup](docs/FLASHING.md)** — easy installation of Python 3 & `hidapi`, flashing instructions, and watcher setup for **Linux, macOS, and Windows** (plus the zero-CLI Vial GUI option).
> - 🖐️ **[Ergonomics, Body Posture & Efficient Finger Placement](docs/ERGONOMICS.md)** — desk posture, neutral wrists, split positioning/tenting, and finger-to-column assignments.

---

## 📂 Examples vs. Personal Keyboards

This repository cleanly separates **tracked example templates** from your **private personal configurations**:

| Folder | Git Status | Purpose |
| :--- | :--- | :--- |
| 📁 [`examples/`](examples/) | **Tracked in Git** | Organized by category → one subfolder per keyboard model (`examples/<category>/<board>/`) containing its `.vil` config and auto-generated `_guide.md` |
| 🔒 [`keyboards/`](keyboards/README.md) | **Ignored by Git** *(except `README.md`)* | Your personal configurations — put each keyboard in its own subfolder together with its auto-generated guide (e.g., `keyboards/sofle/sofle.vil` + `keyboards/sofle/sofle_guide.md`) |

### Included Example Categories & Keyboards (`examples/`)

| Category | Included Keyboards (Config + Auto-Generated Guide) |
| :--- | :--- |
| 👐 **[Split Columnar](examples/split-columnar/README.md)** | [**Sofle**](examples/split-columnar/sofle/sofle_guide.md) · [**Corne (CRKBD)**](examples/split-columnar/corne/corne_guide.md) · [**Silakka54**](examples/split-columnar/silakka54/silakka54_guide.md) · [**Lily58**](examples/split-columnar/lily58/lily58_guide.md) · [**Ferris Sweep**](examples/split-columnar/ferris-sweep/ferris_sweep_guide.md) |
| 🔀 **[Split Row-Staggered](examples/split-row-staggered/README.md)** | [**Split 65% (Quefrency / Sinc)**](examples/split-row-staggered/split65/split65_guide.md) · [**Alice / Arisu (Keychron Q8 / V8)**](examples/split-row-staggered/alice/alice_guide.md) |
| 🧱 **[Ortholinear](examples/ortholinear/README.md)** | [**Planck (40%)**](examples/ortholinear/planck/planck_guide.md) · [**Preonic (50%)**](examples/ortholinear/preonic/preonic_guide.md) |
| ⌨️ **[Standard Staggered](examples/standard/README.md)** | [**ANSI 60%**](examples/standard/ansi60/ansi60_guide.md) · [**Keychron Q1 / V1 (75% + knob)**](examples/standard/keychron-q1-75/keychron_q1_guide.md) · [**Keychron Q3 / V3 (TKL 80%)**](examples/standard/keychron-q3-tkl/keychron_q3_guide.md) |
| 🎛️ **[Macropads & Numpads](examples/macropads/README.md)** | [**3×3 Macropad**](examples/macropads/macropad3x3/macropad3x3_guide.md) · [**20-Key Numpad (Keychron Q0)**](examples/macropads/numpad/numpad_guide.md) |

> [!NOTE]
> **Custom OS layouts, accents, macros, or key overrides?** Customize your personal `.vil` files freely inside `keyboards/<your-keyboard>/` (directly in JSON or exported from Vial). [`src/update_guide.py`](src/update_guide.py) works with any matrix size (`R×C`) and automatically adapts diagrams, tables, and tips in `<name>_guide.md`.

---

## 🚀 Quick Start (`Makefile` — Linux, macOS & Windows)

Run `make` (or `make help`) at any time to see all available commands.

### 1️⃣ Install Prerequisites

- **For generating/watching guides & running tests:** **Python 3.10+** (standard library only, zero `pip` packages) and optionally **`make`**.
- **For CLI flashing:** Python 3.10+ **and** the native `hidapi` library for your OS.

See **[`docs/FLASHING.md`](docs/FLASHING.md)** for beginner-friendly, copy-paste installation commands for **Linux** (Debian/Ubuntu, Arch, Fedora, openSUSE + `udev` rules), **macOS** (Homebrew + Input Monitoring), and **Windows** (`winget` + `hidapi.dll`), or use the **Vial desktop app / `vial.rocks`** with zero setup.

### 2️⃣ Create Your Personal Configuration

Create a subfolder for your keyboard inside [`keyboards/`](keyboards/README.md) from any example template in one command (or save your `.vil` exported directly from Vial into `keyboards/<name>/`):

```bash
# Example: create keyboards/sofle/sofle.vil + keyboards/sofle/sofle_guide.md
make new-keyboard NAME=sofle FROM=examples/split-columnar/sofle/sofle.vil

# Example: create a personal Corne or Keychron Q1 configuration
make new-keyboard NAME=corne FROM=examples/split-columnar/corne/corne.vil
make new-keyboard NAME=keychron-q1 FROM=examples/standard/keychron-q1-75/keychron_q1.vil
```

Update `"uid"` inside your personal `.vil` to match your keyboard's UID (or export your keyboard's `.vil` from Vial once so the UID is populated automatically). Everything under `keyboards/` (except `keyboards/README.md`) is ignored by Git.

### 3️⃣ Enable Automatic Documentation Updates

[`src/update_guide.py`](src/update_guide.py) recursively watches `keyboards/` and `examples/` (including newly created subfolders) and automatically creates or updates `<name>_guide.md` right next to `<name>.vil` whenever a `.vil` file is created or saved — using native zero-dependency Linux `inotify` on Linux and automatic polling on macOS & Windows:

```bash
# Linux (recommended): install & start background systemd user service
make install-watcher
make watcher-status
make watcher-logs

# Stop & remove the systemd service later (if needed)
make uninstall-watcher

# Linux / macOS / Windows: run the real-time watcher in the foreground
make watch
```

> [!TIP]
> Want the watcher to start automatically at login on **macOS (`launchd`)** or **Windows (Startup folder)**? Copy-paste templates are provided in [`docs/FLASHING.md`](docs/FLASHING.md).

**Manual one-shot guide commands:**
```bash
# Regenerate guides for all *.vil files (or a single file with VIL=...)
make guides
make guides VIL=keyboards/sofle/sofle.vil

# Check whether all guides are in sync (useful in CI / pre-commit)
make check

# Print a single layer's ASCII diagram to the terminal
make layer LAYER=0 VIL=keyboards/sofle/sofle.vil
```

### 4️⃣ Flash Your Keymap

> [!WARNING]
> **Close the Vial desktop app (and any WebHID tabs on `vial.rocks`)** before flashing so the CLI has exclusive access to the USB HID interface.

```bash
# List detected Vial keyboards
make list

# Test full compatibility with the connected keyboard before flashing (read-only)
make check-compat VIL=keyboards/sofle/sofle.vil

# Preview pending changes without writing (read-only)
make dry-run VIL=keyboards/sofle/sofle.vil

# Flash only changed entries and verify by reading back from the keyboard
make flash VIL=keyboards/sofle/sofle.vil

# Verify whether the keyboard matches your .vil file (exit 0 if equal, 1 if different)
make verify VIL=keyboards/sofle/sofle.vil
```

> [!NOTE]
> - If you have only **one** personal `.vil` file under `keyboards/`, you can omit `VIL=...` (simply run `make dry-run`, `make flash`, or `make verify`).
> - On Windows without `make` installed, invoke the scripts in `src/` directly (e.g., `python src\flash_vil.py --dry-run` or `python src\update_guide.py --watch`).

- 🛡️ **Automatic 8-point pre-flash compatibility test (`make check-compat`):** runs before every flash and aborts with **0 writes** on protocol mismatch, UID mismatch/missing UID (unless `FORCE=1`), matrix dimension mismatch, **physical key layout mask mismatch** (even on boards sharing the same `R×C` matrix), extra active layers, out-of-bounds activators, unusable Layer 0, invalid keycodes, or exceeded hardware encoder/macro/dynamic-entry slots.
- ⚡ **Incremental flashing:** writes only changed entries to minimize EEPROM wear.
- 🔓 **On-demand unlock:** prompts for interactive Vial unlock only when macros or `QK_BOOT` are modified.
- ✅ **Automatic verification:** reads back the keyboard state after writing to confirm zero remaining differences.

---

## 🧪 Automated Tests & Safety Verification

Run the zero-dependency test suite (uses Python's built-in `unittest`) at any time:

```bash
make test
```

*(Without `make`: `python3 -m unittest discover -s tests -v`, or `python -m unittest discover -s tests -v` on Windows.)*

The suite in [`tests/`](tests/README.md) verifies:
- **Template & guide integrity:** all 14 examples under `examples/` pass validation and match their auto-generated guides with zero broken links.
- **Custom keyboard workflow:** creating & customizing keyboards from templates (keys, layers, encoders, settings, UID, Italian OS mode) and verifying exact correspondence with generated guides, plus live recursive watcher tests.
- **Unknown keyboards & anti-brick safety:** uses an in-memory binary VIA/Vial mock keyboard ([`FakeVialKeyboard`](tests/helpers.py)) to guarantee **zero EEPROM writes** on unknown/corrupted HID devices, matrix mismatches, missing/wrong UIDs, dead Layer 0, invalid keycodes, out-of-bounds layers, or macro overflows — and verifies a full incremental flash + read-back cycle on an unseen custom board.
- **CLI & `Makefile` helpers:** personal file discovery, cross-platform `hidapi` lookup, corrupt `.vil` resilience, and `Makefile` targets.

---

## 🗂️ Repository Structure

| Path | Description |
| :--- | :--- |
| ⚙️ [`Makefile`](Makefile) | Main CLI entrypoint (`make test`, `make guides`, `make watch`, `make install-watcher`, `make flash`, `make verify`, …) |
| 🐍 [`src/`](src/) | Standalone Python 3 automation scripts ([`src/update_guide.py`](src/update_guide.py) & [`src/flash_vil.py`](src/flash_vil.py)) |
| 🧪 [`tests/`](tests/README.md) | Zero-dependency automated unit, workflow, watcher, and anti-brick safety test suite |
| 📁 [`examples/`](examples/) | Tracked example configurations organized by category and model (`examples/<category>/<board>/`) |
| 🔒 [`keyboards/`](keyboards/README.md) | Gitignored personal workspace — one subfolder per keyboard with its `.vil` and auto-generated `_guide.md` |
| 🚀 [`docs/FLASHING.md`](docs/FLASHING.md) | Prerequisite installation, Linux/macOS/Windows flashing instructions, Vial GUI guide, `Makefile`/CLI options, watcher setup, and troubleshooting |
| 🖐️ [`docs/ERGONOMICS.md`](docs/ERGONOMICS.md) | Body/desk posture, neutral wrist alignment, split spacing/tenting, and efficient finger-placement map |
| 📜 [`LICENSE`](LICENSE) | MIT License |

---

## 📜 License

This project is licensed under the [MIT License](LICENSE).
