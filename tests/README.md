# 🧪 Test Suite (`tests/`)

Zero-dependency automated test suite built on Python's standard `unittest` module. Run all tests from the repository root with:

```bash
make test
```

*(Without `make`: `python3 -m unittest discover -s tests -v`, or `python -m unittest discover -s tests -v` on Windows.)*

## 📋 What Is Tested

| Module | Coverage |
| :--- | :--- |
| [`test_examples_integrity.py`](test_examples_integrity.py) | Verifies every example `.vil` under `examples/<category>/<board>/` is valid JSON, rectangular, passes pre-flash compatibility checks, has an up-to-date auto-generated guide, and has zero broken links |
| [`test_custom_keyboard_workflow.py`](test_custom_keyboard_workflow.py) | End-to-end creation and customization of keyboards from templates (Corne, Sofle, Keychron Q1, Planck, Macropad), verifying exact alignment between custom `.vil` mappings (keys, layers, encoders, settings, UID, Italian OS mode) and generated Markdown guides, plus a live recursive watcher test |
| [`test_unknown_keyboard_and_safety.py`](test_unknown_keyboard_and_safety.py) | Uses an in-memory binary VIA/Vial mock keyboard ([`FakeVialKeyboard`](helpers.py)) to test the full 8-point pre-flash compatibility gate (`make check-compat`) and guarantee **zero EEPROM writes** on UID mismatch/missing UID, matrix dimension mismatch, **physical key layout mask mismatch on boards with the same `R×C` matrix** (even with `--force`), older Vial firmware protocols, extra active layers, dead/unusable Layer 0 (`KC_NO`/`KC_TRNS`/`QK_BOOT`), out-of-bounds layer activators, unknown/malicious keycodes, ragged layouts, macro buffer overflow, unsupported encoders/dynamic feature slots, and corrupted/non-Vial USB HID devices — plus multi-layout PCB handling and a full incremental flash & read-back cycle on an unseen custom `3×5` board |
| [`test_cli_and_makefile.py`](test_cli_and_makefile.py) | Personal `.vil` auto-discovery (ignoring `examples/`), cross-platform `hidapi` lookup (Linux/macOS/Windows), graceful handling of corrupt `.vil` files without harming existing guides, and `Makefile` target checks |
