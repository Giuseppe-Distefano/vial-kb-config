# 🧱 Ortholinear Keyboards (Examples)

Example configurations for **ortholinear** Vial-compatible keyboards. Each keyboard model lives in its own subfolder together with its `.vil` configuration and auto-generated Markdown guide.

## Included Examples

| Keyboard | Folder | Matrix / Layers | Config | Auto-Generated Guide |
| :--- | :--- | :--- | :--- | :--- |
| **Planck (40%)** | [`planck/`](planck/) | `4×12`, 4 layers | [`planck.vil`](planck/planck.vil) | [`planck_guide.md`](planck/planck_guide.md) |
| **Preonic (50%)** | [`preonic/`](preonic/) | `5×12`, 4 layers | [`preonic.vil`](preonic/preonic.vil) | [`preonic_guide.md`](preonic/preonic_guide.md) |

## Creating Your Personal Configuration

Run from the repository root (replace `NAME` and `FROM` with your keyboard):

```bash
make new-keyboard NAME=planck FROM=examples/ortholinear/planck/planck.vil
```

Enable automatic guide updates with `make install-watcher` (Linux) or `make watch` (Linux/macOS/Windows).

See also: [Flashing & Cross-Platform Setup](../../docs/FLASHING.md) · [Ergonomics & Finger Placement](../../docs/ERGONOMICS.md)
