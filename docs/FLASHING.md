# 🚀 Prerequisites, Flashing & Automation Guide (Linux, macOS, Windows)

This guide explains how to:
1. **Install the required libraries and permissions** on **Linux**, **macOS**, or **Windows** (step by step).
2. **Flash any `.vil` keymap** directly to a Vial-compatible keyboard using the root [`Makefile`](../Makefile) (which invokes [`src/flash_vil.py`](../src/flash_vil.py)) — or via the Vial GUI if you prefer no CLI setup.
3. **Enable automatic Markdown guide updates** whenever a `.vil` file is created or modified ([`src/update_guide.py`](../src/update_guide.py)).

---

## 🧰 1. Understanding the Prerequisites

All scripts in [`src/`](../src/) use **only the Python standard library** (zero `pip` packages required):

| Component | Why it is needed | Required for guides (`make guides` / `make watch`)? | Required for flashing (`make flash`)? |
| :--- | :--- | :---: | :---: |
| **Python 3** (`3.10+`) | Runs [`src/update_guide.py`](../src/update_guide.py) and [`src/flash_vil.py`](../src/flash_vil.py) | ✅ Yes | ✅ Yes |
| **`make`** *(GNU Make)* | Lets you run short commands from the root [`Makefile`](../Makefile) (`make flash`, `make watch`, …) | ☑️ Recommended *(direct `python3 src/...` works too)* | ☑️ Recommended |
| **`hidapi` native library** | Lets Python talk directly to your keyboard's raw USB HID interface (`libhidapi-hidraw.so.0` on Linux, `libhidapi.dylib` on macOS, `hidapi.dll` on Windows) | ❌ No | ✅ Yes |
| **OS USB/HID permissions** | Allows non-admin access to raw HID keyboards (`udev` rules on Linux; *Input Monitoring* on macOS) | ❌ No | ✅ Yes (Linux/macOS) |

> [!TIP]
> **Prefer not to install `hidapi` or use the CLI?**
> You can always load any `.vil` file from this repository using the official **[Vial Desktop App](https://get.vial.today/)** or **[vial.rocks](https://vial.rocks/)** (in Chrome / Edge / Brave via WebHID): open Vial → **File → Load saved layout…** → select your `.vil` file.

---

## 💻 2. Step-by-Step Installation by Operating System

### 🐧 Linux

#### Step A — Install Python 3, `make`, and `hidapi`
Pick the command for your distribution:

- **Debian / Ubuntu / Linux Mint / Pop!_OS:**
  ```bash
  sudo apt update
  sudo apt install -y python3 make libhidapi-hidraw0
  ```
- **Arch Linux / Manjaro / EndeavourOS:**
  ```bash
  sudo pacman -S --needed python make hidapi
  ```
- **Fedora / RHEL / CentOS Stream:**
  ```bash
  sudo dnf install -y python3 make hidapi
  ```
- **openSUSE (Tumbleweed / Leap):**
  ```bash
  sudo zypper install -y python3 make libhidapi-hidraw0
  ```

#### Step B — Allow non-root access to Vial keyboards (`udev` rules)
Without Vial `udev` rules, Linux restricts `/dev/hidraw*` to `root`. Install the official rule once with:

```bash
export USER_GID="$(id -g)"
sudo tee /etc/udev/rules.d/99-vial.rules >/dev/null <<EOF
KERNEL=="hidraw*", SUBSYSTEM=="hidraw", ATTRS{serial}=="*vial:f64c2b3c*", MODE="0660", GROUP="$USER_GID", TAG+="uaccess", TAG+="udev-acl"
EOF
sudo udevadm control --reload-rules
sudo udevadm trigger
```

Then **unplug and replug your keyboard** (or wireless USB dongle).

> [!NOTE]
> If you skip Step B (for example on a temporary machine), you can still run commands with `sudo make flash` (or `sudo python3 src/flash_vil.py ...`).

#### Step C — Verify installation
```bash
python3 --version
make list
```

---

### 🍎 macOS (Apple Silicon & Intel)

#### Step A — Install Homebrew (if not already installed)
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```
*(If `make` is not already available, install Apple's Command Line Tools with `xcode-select --install`.)*

#### Step B — Install Python 3 and `hidapi`
```bash
brew install python hidapi
```
Homebrew installs `libhidapi.dylib` in `/opt/homebrew/lib` (Apple Silicon) or `/usr/local/lib` (Intel), both of which [`src/flash_vil.py`](../src/flash_vil.py) detects automatically.

#### Step C — Grant Input Monitoring permission
macOS requires explicit permission for terminal apps to open raw HID keyboard devices:
1. Open **System Settings → Privacy & Security → Input Monitoring**.
2. Enable **Terminal** (or **iTerm2** / **Warp** / **VS Code**, whichever terminal you run commands from).
3. Quit and reopen your terminal app.

#### Step D — Verify installation
```bash
python3 --version
make list
```

---

### 🪟 Windows (10 / 11)

#### Step A — Install Python 3 (and optionally `make`)
Open **PowerShell** (or **Windows Terminal**) and run:
```powershell
winget install -e --id Python.Python.3.12
# Optional — enables `make flash`, `make guides`, `make watch`, etc.
winget install -e --id GnuWin32.Make
```
*(Alternatively, download Python from [python.org/downloads](https://www.python.org/downloads/windows/) and make sure to check **"Add python.exe to PATH"** on the first screen.)*

Restart PowerShell after installation and verify:
```powershell
python --version
```

#### Step B — Install `hidapi.dll`
1. Go to the official **[libusb/hidapi Releases](https://github.com/libusb/hidapi/releases)** page on GitHub.
2. Download the latest `hidapi-win.zip` archive.
3. Open the zip, go into the **`x64`** folder (matching 64-bit Python), and copy **`hidapi.dll`** into the **root folder** of this repository (or into `src/`).

#### Step C — Verify installation
```powershell
# With Make installed:
make list

# Or directly with Python (no Make needed):
python src\flash_vil.py --list
```
No special drivers or Zadig setup are needed — Windows exposes Vial's raw HID interface natively.

---

## ⚡ 3. Flashing a Custom `.vil` Configuration

> [!WARNING]
> **Avoid concurrent HID access:** close the **Vial desktop app** (and any browser tabs open to `vial.rocks`) before flashing so they do not contend for the keyboard's HID interface.

### 📋 Recommended Workflow (`Makefile` — Linux, macOS & Windows)

```bash
# 1. List connected Vial keyboards
make list

# 2. Run the pre-flash compatibility test against the connected keyboard (read-only)
make check-compat VIL=keyboards/sofle/sofle.vil

# 3. Preview pending changes against the connected keyboard (read-only)
make dry-run VIL=keyboards/sofle/sofle.vil

# 4. Write only the changed entries to the keyboard and verify automatically
make flash VIL=keyboards/sofle/sofle.vil

# 5. Verify whether the keyboard matches your .vil file (exit 0 if equal, 1 if different)
make verify VIL=keyboards/sofle/sofle.vil
```

> [!TIP]
> **Automatic default `.vil` detection:** if you only have **one** personal `.vil` file under `keyboards/` (e.g., `keyboards/sofle/sofle.vil`), you can omit `VIL=...` and simply run `make dry-run`, `make flash`, or `make verify`.

**Without `make` (direct Python fallback):**
- Linux / macOS: `python3 src/flash_vil.py keyboards/sofle/sofle.vil --dry-run`
- Windows PowerShell: `python src\flash_vil.py keyboards\sofle\sofle.vil --dry-run`

### 🛠️ `Makefile` Targets & Direct CLI Options

| `Makefile` Target | Equivalent Direct Command (`src/flash_vil.py`) | Behavior |
| :--- | :--- | :--- |
| `make list` | `python3 src/flash_vil.py --list` | Lists all detected Vial keyboards (device path, VID/PID, serial) |
| `make check-compat [VIL=...]` | `python3 src/flash_vil.py --check-compat [...]` | Runs the full 8-point pre-flash compatibility test against the keyboard without writing (exit `0` compatible, `2` incompatible) |
| `make dry-run [VIL=...]` | `python3 src/flash_vil.py --dry-run [...]` | Runs compatibility tests and prints a detailed diff **without writing anything** |
| `make flash [VIL=...]` | `python3 src/flash_vil.py [...]` | Flashes only changed entries and reads back to verify |
| `make flash VIL=... FORCE=1` | `python3 src/flash_vil.py ... --force` | Proceeds even if the `.vil` UID differs (required when flashing a `uid: 0` template from `examples/`) |
| `make verify [VIL=...]` | `python3 src/flash_vil.py --verify [...]` | Checks whether the keyboard matches the `.vil` file (exit `0` if equal, `1` if different) |
| `VID=0x55d4 PID=0x0664 DEV=/dev/hidraw1` | `--vid 0x55d4 --pid 0x0664 --path <dev>` | Explicitly selects a device when multiple Vial keyboards are attached |

### 🔒 Safety & Internals
- 🛡️ **Automatic 8-point pre-flash compatibility test:** before every flash, the script verifies JSON structure, VIA/Vial protocol version, UID, matrix dimensions (`rows × cols`), **physical switch coordinate mask** (blocking different keyboard models even if they share the same `R×C` matrix), layer count & activator bounds, keycode validity & Layer 0 usability (anti-brick), and hardware capabilities (encoders, macros, tap-dance, combos, key overrides, alt-repeat slots). Any failure aborts with **0 EEPROM writes**.
- ⚡ **Incremental writes:** updates **only** keys, encoders, layout options, macros, tap dances, combos, key overrides, alt-repeat keys, and QMK settings that actually differ from the keyboard's current EEPROM state.
- 🔓 **On-demand Unlock:** regular keymap, key-override, and settings updates do not require unlocking. If the `.vil` file modifies **macros** or assigns `QK_BOOT`, the script prints the matrix coordinates of the unlock keys and waits interactively for unlock completion.
- ✅ **Post-flash verification:** after writing, the script reads back the full keyboard state to confirm zero differences remain.

---

## 👀 4. Automatic Guide Updates on `.vil` Creation or Modification

[`src/update_guide.py`](../src/update_guide.py) watches both `keyboards/` and `examples/` recursively (including newly created subfolders) and regenerates the matching `<name>_guide.md` whenever any `<name>.vil` file is created or saved.

### 🐧 Linux (Recommended: Background `systemd` User Service)
Uses native Linux `inotify` (zero CPU idle overhead, instant reaction):

```bash
# Install, enable, and start the background watcher service
make install-watcher

# Check service status and follow live logs
make watcher-status
make watcher-logs

# Stop and remove the service later (if needed)
make uninstall-watcher
```

Or run in the foreground:
```bash
make watch
```

### 🍎 macOS
Run the foreground watcher (uses low-overhead polling automatically):
```bash
make watch
```

To run it automatically in the background at login via **`launchd`**, save the following file as `~/Library/LaunchAgents/com.vial-config.guide-watcher.plist` (replacing `/PATH/TO/REPO` with your repository path) and run `launchctl load ~/Library/LaunchAgents/com.vial-config.guide-watcher.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>com.vial-config.guide-watcher</string>
  <key>ProgramArguments</key>
  <array>
    <string>/usr/bin/env</string>
    <string>python3</string>
    <string>/PATH/TO/REPO/src/update_guide.py</string>
    <string>--watch</string>
    <string>--no-color</string>
  </array>
  <key>WorkingDirectory</key>
  <string>/PATH/TO/REPO</string>
  <key>RunAtLoad</key>
  <true/>
  <key>KeepAlive</key>
  <true/>
</dict>
</plist>
```

### 🪟 Windows (PowerShell / CMD)
Run the real-time watcher in a terminal window (uses automatic polling fallback):
```powershell
# With Make installed:
make watch

# Or directly with Python:
python src\update_guide.py --watch
```

To start it silently on login, create a shortcut to `pythonw.exe C:\path\to\repo\src\update_guide.py --watch --no-color` inside your Windows Startup folder (`Win + R` → `shell:startup`).

---

## 🩺 5. Troubleshooting

- ❌ **`Failed to load hidapi`:**
  - **Linux:** install `libhidapi-hidraw0` (Debian/Ubuntu) or `hidapi` (Arch/Fedora).
  - **macOS:** run `brew install hidapi`.
  - **Windows:** place 64-bit `hidapi.dll` in the repository root (or in `src/`).
- ❌ **`No Vial keyboard found`:**
  - Make sure you are using a **data-capable** USB cable (not a charge-only cable) or that the wireless dongle is plugged in, and verify your keyboard firmware has Vial enabled (`make list`).
- ❌ **`Failed to open ...` / Permission denied:**
  - **Linux:** install the `udev` rule in Step B above and replug the keyboard (or run with `sudo make flash`).
  - **macOS:** enable **Input Monitoring** for your terminal app and restart the terminal.
  - **All OSes:** close the Vial desktop app and any `vial.rocks` browser tabs.
- ⚠️ **`File UID (...) does not match keyboard UID (...)`:**
  - Confirm you are flashing the right `.vil` file for the connected keyboard. If intentionally loading a template from `examples/` or a layout from another board, pass `FORCE=1` (e.g., `make flash VIL=... FORCE=1`).

---

## 🔗 See Also
- [Repository Overview](../README.md)
- [Ergonomics, Body Posture & Finger Placement](ERGONOMICS.md)
