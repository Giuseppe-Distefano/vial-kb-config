# 👐 Split Columnar-Staggered Keyboards (Examples)

Example configurations for **split, columnar-staggered** Vial-compatible keyboards. Each keyboard model lives in its own subfolder together with its `.vil` configuration and auto-generated Markdown guide.

## Included Examples

| Keyboard | Folder | Matrix / Layers | Config | Auto-Generated Guide |
| :--- | :--- | :--- | :--- | :--- |
| **Sofle** | [`sofle/`](sofle/) | `5×16`, 8 layers (58 keys + 2 encoders) | [`sofle.vil`](sofle/sofle.vil) | [`sofle_guide.md`](sofle/sofle_guide.md) |
| **Corne (CRKBD)** | [`corne/`](corne/) | `4×13`, 4 layers (42 keys) | [`corne.vil`](corne/corne.vil) | [`corne_guide.md`](corne/corne_guide.md) |
| **Silakka54** | [`silakka54/`](silakka54/) | `5×13`, 4 layers (54 keys) | [`silakka54.vil`](silakka54/silakka54.vil) | [`silakka54_guide.md`](silakka54/silakka54_guide.md) |
| **Lily58** | [`lily58/`](lily58/) | `5×15`, 4 layers (58 keys) | [`lily58.vil`](lily58/lily58.vil) | [`lily58_guide.md`](lily58/lily58_guide.md) |
| **Ferris Sweep** | [`ferris-sweep/`](ferris-sweep/) | `4×11`, 4 layers (34 keys, home-row mods) | [`ferris_sweep.vil`](ferris-sweep/ferris_sweep.vil) | [`ferris_sweep_guide.md`](ferris-sweep/ferris_sweep_guide.md) |

## Creating Your Personal Configuration

Run from the repository root (replace `NAME` and `FROM` with your keyboard):

```bash
make new-keyboard NAME=corne FROM=examples/split-columnar/corne/corne.vil
```

Enable automatic guide updates with `make install-watcher` (Linux) or `make watch` (Linux/macOS/Windows).

See also: [Flashing & Cross-Platform Setup](../../docs/FLASHING.md) · [Ergonomics & Finger Placement](../../docs/ERGONOMICS.md)
