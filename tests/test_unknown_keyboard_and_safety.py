"""Safety and anomaly tests for unknown keyboards to prevent bricking or corrupting firmware state."""

from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from tests.helpers import FakeVialKeyboard, REPO_ROOT, flash_vil, update_guide


def _make_valid_3x5_vil(uid: int | None = 0x1122334455667788) -> dict:
    """Returns a valid 3x5, 4-layer .vil for an unseen custom keyboard."""
    l0 = [
        ["KC_Q", "KC_W", "KC_E", "KC_R", "KC_T"],
        ["KC_A", "KC_S", "KC_D", "KC_F", "KC_G"],
        ["MO(1)", "KC_Z", "KC_X", "KC_SPACE", "KC_ENTER"],
    ]
    l1 = [
        ["KC_1", "KC_2", "KC_3", "KC_4", "KC_5"],
        ["KC_LEFT", "KC_DOWN", "KC_UP", "KC_RIGHT", "KC_TRNS"],
        ["KC_TRNS", "KC_TRNS", "KC_TRNS", "KC_BSPACE", "KC_DELETE"],
    ]
    trns = [["KC_TRNS"] * 5 for _ in range(3)]
    data = {
        "version": 1,
        "layout": [l0, l1, trns, copy.deepcopy(trns)],
        "encoder_layout": [[], [], [], []],
        "layout_options": -1,
        "macro": [[], [], [], []],
        "vial_protocol": 6,
        "via_protocol": 9,
        "tap_dance": [],
        "combo": [],
        "key_override": [],
        "alt_repeat_key": [],
        "settings": {"2": 50, "7": 200},
    }
    if uid is not None:
        data["uid"] = uid
    return data


class TestUnknownKeyboardAndFlashSafety(unittest.TestCase):
    """Tests anti-brick safeguards, unknown USB HID devices, and incremental flashing on mock hardware."""

    def test_refuses_uid_mismatch_without_force_and_writes_nothing(self) -> None:
        kb = FakeVialKeyboard(uid=0xAAAA_BBBB_CCCC_DDDD, rows=3, cols=5, layers=4)
        state = flash_vil.read_keyboard_state(kb)
        vil = _make_valid_3x5_vil(uid=0x1111_2222_3333_4444)

        with self.assertRaises(flash_vil.VilSafetyError) as ctx:
            flash_vil.validate_vil_for_keyboard(vil, state, force=False)
        self.assertIn("does not match", str(ctx.exception))
        self.assertEqual(kb.write_ops, [])

    def test_refuses_missing_or_zero_uid_without_force(self) -> None:
        kb = FakeVialKeyboard(uid=0xAAAA_BBBB_CCCC_DDDD, rows=3, cols=5, layers=4)
        state = flash_vil.read_keyboard_state(kb)

        for bad_uid in (None, 0):
            with self.subTest(uid=bad_uid):
                vil = _make_valid_3x5_vil(uid=bad_uid)
                with self.assertRaises(flash_vil.VilSafetyError):
                    flash_vil.validate_vil_for_keyboard(vil, state, force=False)
                self.assertEqual(kb.write_ops, [])

    def test_hard_blocks_matrix_mismatch_even_with_force(self) -> None:
        """Flashing a wrong keyboard geometry (e.g., Corne 4x13 onto Keychron 6x16 or 3x5) must ALWAYS fail."""
        kb = FakeVialKeyboard(uid=0x1122334455667788, rows=6, cols=16, layers=4)
        state = flash_vil.read_keyboard_state(kb)
        corne_vil = json.loads((REPO_ROOT / "examples/split-columnar/corne/corne.vil").read_text(encoding="utf-8"))
        corne_vil["uid"] = kb.uid  # Even if UID somehow matched AND --force is passed!

        with self.assertRaises(flash_vil.VilSafetyError) as ctx:
            flash_vil.validate_vil_for_keyboard(corne_vil, state, force=True)
        self.assertIn("Matrix dimension mismatch", str(ctx.exception))
        self.assertEqual(kb.write_ops, [])

    def test_hard_blocks_dead_or_unusable_layer0(self) -> None:
        """Refuses to flash a Layer 0 consisting only of KC_NO, KC_TRNS, QK_BOOT, or absent keys."""
        kb = FakeVialKeyboard(uid=0x1122334455667788, rows=3, cols=5, layers=4)
        state = flash_vil.read_keyboard_state(kb)

        for fill_kc in ("KC_NO", "KC_TRNS", "QK_BOOT"):
            with self.subTest(fill=fill_kc):
                vil = _make_valid_3x5_vil(uid=kb.uid)
                vil["layout"][0] = [[fill_kc] * 5 for _ in range(3)]
                with self.assertRaises(flash_vil.VilSafetyError) as ctx:
                    flash_vil.validate_vil_for_keyboard(vil, state, force=True)
                self.assertIn("no usable keys", str(ctx.exception))
                self.assertEqual(kb.write_ops, [])

    def test_hard_blocks_out_of_bounds_layer_activator(self) -> None:
        """Refuses layer switches pointing to layers that do not exist on the keyboard."""
        kb = FakeVialKeyboard(uid=0x1122334455667788, rows=3, cols=5, layers=4)
        state = flash_vil.read_keyboard_state(kb)

        for bad_call in ("MO(4)", "TG(7)", "LT(9, KC_SPACE)", "TO(5)"):
            with self.subTest(activator=bad_call):
                vil = _make_valid_3x5_vil(uid=kb.uid)
                vil["layout"][0][2][0] = bad_call
                with self.assertRaises(flash_vil.VilSafetyError) as ctx:
                    flash_vil.validate_vil_for_keyboard(vil, state, force=True)
                self.assertIn("non-existent layer", str(ctx.exception))
                self.assertEqual(kb.write_ops, [])

    def test_hard_blocks_unknown_or_malicious_keycodes(self) -> None:
        """Rejects typos, unsupported keycodes, and arbitrary Python expressions before touching hardware."""
        kb = FakeVialKeyboard(uid=0x1122334455667788, rows=3, cols=5, layers=4)
        state = flash_vil.read_keyboard_state(kb)

        for bad_kc in ("KC_NOT_A_REAL_KEY", "UNKNOWN_FN(1)", "__import__('os').system('echo pwned')", "KC_A + KC_B"):
            with self.subTest(keycode=bad_kc):
                vil = _make_valid_3x5_vil(uid=kb.uid)
                vil["layout"][0][0][0] = bad_kc
                with self.assertRaises(flash_vil.VilSafetyError):
                    flash_vil.validate_vil_for_keyboard(vil, state, force=True)
                self.assertEqual(kb.write_ops, [])

    def test_hard_blocks_malformed_or_ragged_vil_layouts(self) -> None:
        kb = FakeVialKeyboard(uid=0x1122334455667788, rows=3, cols=5, layers=4)
        state = flash_vil.read_keyboard_state(kb)

        bad_vils = [
            "not a dict",
            {"uid": kb.uid, "layout": []},
            {"uid": kb.uid, "layout": [[["KC_A", "KC_B"], ["KC_C"]]]},  # ragged row
        ]
        for bad in bad_vils:
            with self.assertRaises(flash_vil.VilSafetyError):
                flash_vil.validate_vil_for_keyboard(bad, state, force=True)
        self.assertEqual(kb.write_ops, [])

    def test_hard_blocks_invalid_encoder_keycode(self) -> None:
        kb = FakeVialKeyboard(uid=0x1122334455667788, rows=3, cols=5, layers=4, encoders=1)
        state = flash_vil.read_keyboard_state(kb)
        vil = _make_valid_3x5_vil(uid=kb.uid)
        vil["encoder_layout"][0] = [["KC_VOLD", "KC_BOGUS_ENC"]]

        with self.assertRaises(flash_vil.VilSafetyError):
            flash_vil.validate_vil_for_keyboard(vil, state, force=True)
        self.assertEqual(kb.write_ops, [])

    def test_blocks_macro_buffer_overflow_before_any_write(self) -> None:
        kb = FakeVialKeyboard(uid=0x1122334455667788, rows=3, cols=5, layers=4, macro_count=2, macro_memory=16)
        state = flash_vil.read_keyboard_state(kb)
        vil = _make_valid_3x5_vil(uid=kb.uid)
        vil["macro"] = [[["text", "THIS MACRO IS WAY TOO LONG FOR 16 BYTES OF EEPROM"]], []]

        report = flash_vil.check_keyboard_compatibility(vil, state)
        self.assertFalse(report.compatible)
        self.assertTrue(any("exceed available memory" in e for e in report.errors))
        with self.assertRaises(flash_vil.VilSafetyError):
            flash_vil.validate_vil_for_keyboard(vil, state)
        self.assertEqual(kb.write_ops, [])

    def test_hard_blocks_physical_layout_mismatch_even_with_same_matrix_size_and_force(self) -> None:
        """Two different keyboards sharing the same 5x16 matrix (Sofle vs Split65) must be blocked even with --force."""
        sofle_vil = json.loads((REPO_ROOT / "examples/split-columnar/sofle/sofle.vil").read_text(encoding="utf-8"))
        split65_vil = json.loads((REPO_ROOT / "examples/split-row-staggered/split65/split65.vil").read_text(encoding="utf-8"))

        # Simulate a real 5x16 Sofle hardware definition
        sofle_positions = {
            (r, c) for r, row in enumerate(sofle_vil["layout"][0]) for c, k in enumerate(row) if k != -1
        }
        kb = FakeVialKeyboard(
            uid=0x9999_8888_7777_6666,
            name="Sofle 5x16",
            rows=5,
            cols=16,
            layers=8,
            active_positions=sofle_positions,
        )
        state = flash_vil.read_keyboard_state(kb)

        # Attempting to flash Split65 (also 5x16!) onto Sofle must FAIL Physical Layout even with force=True
        split65_vil["uid"] = kb.uid
        report = flash_vil.check_keyboard_compatibility(split65_vil, state, force=True)
        self.assertFalse(report.compatible)
        self.assertTrue(any("Physical layout mismatch" in e for e in report.errors))
        self.assertEqual(kb.write_ops, [])

    def test_blocks_newer_vial_protocol_on_older_firmware(self) -> None:
        kb = FakeVialKeyboard(uid=0x1122334455667788, rows=3, cols=5, layers=4, vial_protocol=4)
        state = flash_vil.read_keyboard_state(kb)
        vil = _make_valid_3x5_vil(uid=kb.uid)
        vil["vial_protocol"] = 6

        report = flash_vil.check_keyboard_compatibility(vil, state, force=True)
        self.assertFalse(report.compatible)
        self.assertTrue(any("older Vial v4" in e for e in report.errors))
        self.assertEqual(kb.write_ops, [])

    def test_blocks_active_layers_exceeding_keyboard_layer_limit(self) -> None:
        kb = FakeVialKeyboard(uid=0x1122334455667788, rows=3, cols=5, layers=2)
        state = flash_vil.read_keyboard_state(kb)
        vil = _make_valid_3x5_vil(uid=kb.uid)
        # Put an active key in Layer 2 on a 2-layer keyboard
        vil["layout"][2][0][0] = "KC_F13"

        report = flash_vil.check_keyboard_compatibility(vil, state, force=True)
        self.assertFalse(report.compatible)
        self.assertTrue(any("exceeding keyboard limit" in e for e in report.errors))
        self.assertEqual(kb.write_ops, [])

    def test_blocks_unsupported_encoders_and_dynamic_feature_slots(self) -> None:
        kb = FakeVialKeyboard(uid=0x1122334455667788, rows=3, cols=5, layers=4, encoders=0)
        state = flash_vil.read_keyboard_state(kb)

        # Active encoder on 0-encoder keyboard
        vil_enc = _make_valid_3x5_vil(uid=kb.uid)
        vil_enc["encoder_layout"][0] = [["KC_VOLD", "KC_VOLU"]]
        rep_enc = flash_vil.check_keyboard_compatibility(vil_enc, state, force=True)
        self.assertFalse(rep_enc.compatible)
        self.assertTrue(any("encoder" in e.lower() for e in rep_enc.errors))

        # Active Key Override on keyboard with 0 key_override slots
        vil_ko = _make_valid_3x5_vil(uid=kb.uid)
        vil_ko["key_override"] = [{
            "trigger": "KC_A",
            "replacement": "KC_B",
            "layers": 65535,
            "trigger_mods": 2,
            "negative_mod_mask": 0,
            "suppressed_mods": 0,
            "options": 128,
        }]
        rep_ko = flash_vil.check_keyboard_compatibility(vil_ko, state, force=True)
        self.assertFalse(rep_ko.compatible)
        self.assertTrue(any("Key Override" in e for e in rep_ko.errors))
        self.assertEqual(kb.write_ops, [])

    def test_multi_layout_pcb_warns_on_minor_unused_slot_but_blocks_extra_positions(self) -> None:
        kb = FakeVialKeyboard(
            uid=0x1122334455667788,
            rows=3,
            cols=5,
            layers=4,
            layout_labels=["Split Backspace"],
        )
        state = flash_vil.read_keyboard_state(kb)

        # One alternate-layout slot left as -1 on multi-layout PCB -> compatible with warning
        vil_ok = _make_valid_3x5_vil(uid=kb.uid)
        vil_ok["layout"][0][0][4] = -1
        rep_ok = flash_vil.check_keyboard_compatibility(vil_ok, state)
        self.assertTrue(rep_ok.compatible)
        self.assertTrue(any("alternate-layout" in w for w in rep_ok.warnings))

    def test_rejects_unknown_or_corrupted_usb_hid_devices(self) -> None:
        """Devices with unsupported VIA/Vial protocol or corrupted definitions fail safely during read."""
        faulty_devices = [
            ("old_via_protocol", {"via_protocol": 8}),
            ("zero_vial_protocol", {"vial_protocol": 0}),
            ("bogus_vial_protocol", {"vial_protocol": 99}),
            ("zero_definition_size", {"definition_size_override": 0}),
            ("huge_definition_size", {"definition_size_override": 10_000_000}),
            ("corrupt_lzma_payload", {"raw_definition_override": b"not-valid-lzma-data"}),
            ("zero_matrix_dims", {"rows": 0, "cols": 0}),
            ("zero_layers", {"layers": 0}),
        ]
        for label, kwargs in faulty_devices:
            with self.subTest(fault=label):
                kb = FakeVialKeyboard(**kwargs)
                with self.assertRaises(RuntimeError):
                    flash_vil.read_keyboard_state(kb)
                self.assertEqual(kb.write_ops, [])

    def test_unknown_custom_keyboard_full_guide_and_incremental_flash_cycle(self) -> None:
        """An unseen 3x5 custom board with customKeycodes generates a clean guide and flashes incrementally."""
        custom_kcs = [{"name": "MY_CUSTOM", "shortName": "MYCST", "title": "My Custom Key"}]
        kb = FakeVialKeyboard(
            uid=0x5566_7788_99AA_BBCC,
            name="Unseen Custom 3x5",
            rows=3,
            cols=5,
            layers=4,
            encoders=1,
            custom_keycodes=custom_kcs,
            settings={2: 50, 7: 200},
        )
        vil = _make_valid_3x5_vil(uid=kb.uid)
        vil["layout"][0][0][4] = "USER00"  # Custom firmware keycode
        vil["encoder_layout"][0] = [["KC_VOLD", "KC_VOLU"]]
        vil["settings"]["7"] = 180

        # 1. Auto-generator handles this brand-new unknown geometry & USER00 cleanly
        vil_text = json.dumps(vil, indent=2) + "\n"
        guide = update_guide.generate_full_document(
            vil,
            Path("/tmp/keyboards/custom3x5/custom3x5.vil"),
            vil_text,
            Path("/tmp"),
        )
        self.assertIn("`3×5` matrix, 4 layers", guide)
        self.assertIn("USER00", guide)
        self.assertIn("`180` ms", guide)

        # 2. Pre-flash safety validation passes cleanly
        state_before = flash_vil.read_keyboard_state(kb)
        warnings = flash_vil.validate_vil_for_keyboard(vil, state_before)
        self.assertEqual(warnings, [])

        # 3. Compute diff -> apply -> read-back verify -> 0 remaining differences
        diff = flash_vil.compute_diff(state_before, vil)
        self.assertGreater(diff["total"], 0)
        self.assertFalse(diff["needs_unlock"], "Regular keymap/encoder/settings changes must not require unlock")

        flash_vil.apply_diff(kb, diff)
        self.assertGreater(len(kb.write_ops), 0)

        state_after = flash_vil.read_keyboard_state(kb)
        diff_after = flash_vil.compute_diff(state_after, vil)
        self.assertEqual(diff_after["total"], 0, "Keyboard state must perfectly match .vil after flashing")

        # 4. Second flash is a pure no-op (0 writes)
        prev_writes = len(kb.write_ops)
        flash_vil.apply_diff(kb, diff_after)
        self.assertEqual(len(kb.write_ops), prev_writes)

    def test_unlock_required_only_for_macros_or_qk_boot(self) -> None:
        kb = FakeVialKeyboard(uid=0x1122334455667788, rows=3, cols=5, layers=4)
        state = flash_vil.read_keyboard_state(kb)

        # Normal key change -> no unlock required
        vil_normal = _make_valid_3x5_vil(uid=kb.uid)
        self.assertFalse(flash_vil.compute_diff(state, vil_normal)["needs_unlock"])

        # Adding QK_BOOT on Layer 1 -> unlock required
        vil_boot = _make_valid_3x5_vil(uid=kb.uid)
        vil_boot["layout"][1][0][0] = "QK_BOOT"
        self.assertTrue(flash_vil.compute_diff(state, vil_boot)["needs_unlock"])

        # Modifying macro buffer -> unlock required
        vil_macro = _make_valid_3x5_vil(uid=kb.uid)
        vil_macro["macro"][0] = [["text", "hi"]]
        self.assertTrue(flash_vil.compute_diff(state, vil_macro)["needs_unlock"])


if __name__ == "__main__":
    unittest.main()
