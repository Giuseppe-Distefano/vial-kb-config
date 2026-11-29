# ⌨️ Standard Staggered Keyboards (Examples)

Example configurations for **standard staggered** Vial-compatible keyboards (60%, 75%, TKL 80%, Keychron Q/V/K Pro series). Each keyboard model lives in its own subfolder together with its `.vil` configuration and auto-generated Markdown guide.

## Included Examples

| Keyboard | Folder | Matrix / Layers | Config | Auto-Generated Guide |
| :--- | :--- | :--- | :--- | :--- |
| **ANSI 60%** | [`ansi60/`](ansi60/) | `5×14`, 4 layers | [`ansi60.vil`](ansi60/ansi60.vil) | [`ansi60_guide.md`](ansi60/ansi60_guide.md) |
| **Keychron Q1 / V1 (75% + knob)** | [`keychron-q1-75/`](keychron-q1-75/) | `6×16`, 4 layers + encoder | [`keychron_q1.vil`](keychron-q1-75/keychron_q1.vil) | [`keychron_q1_guide.md`](keychron-q1-75/keychron_q1_guide.md) |
| **Keychron Q3 / V3 (TKL 80%)** | [`keychron-q3-tkl/`](keychron-q3-tkl/) | `6×17`, 4 layers | [`keychron_q3.vil`](keychron-q3-tkl/keychron_q3.vil) | [`keychron_q3_guide.md`](keychron-q3-tkl/keychron_q3_guide.md) |

## Creating Your Personal Configuration

Run from the repository root (replace `NAME` and `FROM` with your keyboard):

```bash
make new-keyboard NAME=keychron-q1 FROM=examples/standard/keychron-q1-75/keychron_q1.vil
```

Enable automatic guide updates with `make install-watcher` (Linux) or `make watch` (Linux/macOS/Windows).

See also: [Flashing & Cross-Platform Setup](../../docs/FLASHING.md) · [Ergonomics & Finger Placement](../../docs/ERGONOMICS.md)
