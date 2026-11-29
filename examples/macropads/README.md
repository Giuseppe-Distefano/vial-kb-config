# 🎛️ Macropads & Numpads (Examples)

Example configurations for **Vial-compatible macropads and numpads**. Each model lives in its own subfolder together with its `.vil` configuration and auto-generated Markdown guide.

## Included Examples

| Device | Folder | Matrix / Layers | Config | Auto-Generated Guide |
| :--- | :--- | :--- | :--- | :--- |
| **3×3 Media & Editing Macropad** | [`macropad3x3/`](macropad3x3/) | `3×3`, 4 layers | [`macropad3x3.vil`](macropad3x3/macropad3x3.vil) | [`macropad3x3_guide.md`](macropad3x3/macropad3x3_guide.md) |
| **20-Key Numpad** *(Keychron Q0 style)* | [`numpad/`](numpad/) | `5×4`, 4 layers | [`numpad.vil`](numpad/numpad.vil) | [`numpad_guide.md`](numpad/numpad_guide.md) |

## Creating Your Personal Configuration

Run from the repository root (replace `NAME` and `FROM` with your device):

```bash
make new-keyboard NAME=macropad FROM=examples/macropads/macropad3x3/macropad3x3.vil
```

Enable automatic guide updates with `make install-watcher` (Linux) or `make watch` (Linux/macOS/Windows).

See also: [Flashing & Cross-Platform Setup](../../docs/FLASHING.md) · [Ergonomics & Finger Placement](../../docs/ERGONOMICS.md)
