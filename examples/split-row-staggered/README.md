# 🔀 Split Row-Staggered Keyboards (Examples)

Example configurations for **split, row-staggered** and ergonomic **Alice / Arisu** Vial-compatible keyboards. Each keyboard model lives in its own subfolder together with its `.vil` configuration and auto-generated Markdown guide.

## Included Examples

| Keyboard | Folder | Matrix / Layers | Config | Auto-Generated Guide |
| :--- | :--- | :--- | :--- | :--- |
| **Split 65%** *(Quefrency / Sinc)* | [`split65/`](split65/) | `5×16`, 4 layers | [`split65.vil`](split65/split65.vil) | [`split65_guide.md`](split65/split65_guide.md) |
| **Alice / Arisu** *(Keychron Q8 / V8)* | [`alice/`](alice/) | `5×15`, 4 layers | [`alice.vil`](alice/alice.vil) | [`alice_guide.md`](alice/alice_guide.md) |

## Creating Your Personal Configuration

Run from the repository root (replace `NAME` and `FROM` with your keyboard):

```bash
make new-keyboard NAME=alice FROM=examples/split-row-staggered/alice/alice.vil
```

Enable automatic guide updates with `make install-watcher` (Linux) or `make watch` (Linux/macOS/Windows).

See also: [Flashing & Cross-Platform Setup](../../docs/FLASHING.md) · [Ergonomics & Finger Placement](../../docs/ERGONOMICS.md)
