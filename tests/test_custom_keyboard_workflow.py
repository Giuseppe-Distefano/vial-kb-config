"""End-to-end tests for creating & customizing keyboards from examples and verifying doc accuracy."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

from tests.helpers import REPO_ROOT, SRC_DIR, flash_vil, update_guide


class TestCustomKeyboardWorkflow(unittest.TestCase):
    """Creates personal keyboards from example templates, customizes them, and verifies guide accuracy."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="vial_cfg_test_"))
        # Mirror docs/ so relative doc links in generated guides resolve identically
        (self.tmp / "docs").mkdir()
        (self.tmp / "docs" / "FLASHING.md").write_text("# Flashing\n", encoding="utf-8")
        (self.tmp / "docs" / "ERGONOMICS.md").write_text("# Ergonomics\n", encoding="utf-8")
        (self.tmp / "keyboards").mkdir()
        self.st = update_guide.TermStyle(enabled=False)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _copy_example_to_personal(self, example_rel: str, board_name: str) -> Path:
        src = REPO_ROOT / example_rel
        dst_dir = self.tmp / "keyboards" / board_name
        dst_dir.mkdir(parents=True, exist_ok=True)
        dst = dst_dir / f"{board_name}.vil"
        shutil.copy2(src, dst)
        return dst

    def test_create_and_customize_corne_documentation_matches_mapping(self) -> None:
        """Copies Corne example, customizes keys/layers/encoders/settings/UID, and checks every detail in the guide."""
        vil_path = self._copy_example_to_personal("examples/split-columnar/corne/corne.vil", "my_corne")
        vil = json.loads(vil_path.read_text(encoding="utf-8"))

        # Personalize UID, Layer 0 keys, Layer 3 custom keys, encoder, and TAPPING_TERM setting
        custom_uid = 987654321012345
        vil["uid"] = custom_uid
        vil["layout"][0][0][1] = "KC_F13"       # Replace Q with F13 on Layer 0
        vil["layout"][0][2][12] = "KC_DELETE"   # Replace ESC with DELETE on Layer 0
        vil["layout"][3][0][0] = "KC_F14"       # Add F14 on Layer 3
        vil["encoder_layout"][0] = [["KC_VOLD", "KC_VOLU"]]
        vil["settings"]["7"] = 175              # Custom TAPPING_TERM = 175 ms

        # Confirm the customized .vil still passes safety validation
        self.assertEqual(flash_vil.validate_vil_for_keyboard(vil), [])
        vil_path.write_text(json.dumps(vil, indent=2) + "\n", encoding="utf-8")

        # Generate guide
        rc = update_guide.sync_single_vil(vil_path, None, repo_root=self.tmp, out=self.st, err=self.st)
        self.assertEqual(rc, 0)
        guide_path = update_guide.guide_path_for_vil(vil_path)
        self.assertTrue(guide_path.is_file())
        guide = guide_path.read_text(encoding="utf-8")

        # 1. Personal guide must NOT show the "Example template" banner or FORCE=1 flag
        self.assertNotIn("Example template:", guide)
        self.assertIn(f"`{custom_uid}`", guide)
        self.assertIn("make flash VIL=keyboards/my_corne/my_corne.vil`", guide)
        self.assertNotIn("FORCE=1", guide)

        # 2. Customized keycodes must appear in ASCII diagrams and coordinate table
        self.assertIn("F13", guide)
        self.assertIn("`F13`", guide)
        self.assertIn("`DELETE`", guide)
        self.assertIn("F14", guide)

        # 3. Encoder & updated setting must be reflected accurately
        self.assertIn("1 configured", guide)
        self.assertIn("['KC_VOLD', 'KC_VOLU']", guide)
        self.assertIn("`175` ms", guide)

        # 4. --check passes right after generation
        self.assertEqual(
            update_guide.sync_single_vil(vil_path, None, repo_root=self.tmp, check=True, out=self.st, err=self.st),
            0,
        )

        # 5. Editing the .vil causes --check to detect drift (exit 1), and regenerating fixes it
        vil["layout"][0][0][2] = "KC_F15"
        vil_path.write_text(json.dumps(vil, indent=2) + "\n", encoding="utf-8")
        self.assertEqual(
            update_guide.sync_single_vil(vil_path, None, repo_root=self.tmp, check=True, out=self.st, err=self.st),
            1,
        )
        self.assertEqual(
            update_guide.sync_single_vil(vil_path, None, repo_root=self.tmp, out=self.st, err=self.st),
            0,
        )
        self.assertIn("F15", guide_path.read_text(encoding="utf-8"))

    def test_customize_multiple_categories_reflects_exact_mapping(self) -> None:
        """Verifies customization -> guide sync across Sofle, Keychron Q1, Planck, and Macropad templates."""
        cases = [
            ("examples/split-columnar/sofle/sofle.vil", "work_sofle", (0, 1, 1), "KC_F16", "F16", "5×16"),
            ("examples/standard/keychron-q1-75/keychron_q1.vil", "desk_q1", (0, 2, 1), "KC_F17", "F17", "6×16"),
            ("examples/ortholinear/planck/planck.vil", "travel_planck", (0, 0, 1), "KC_F18", "F18", "4×12"),
            ("examples/macropads/macropad3x3/macropad3x3.vil", "stream_pad", (0, 0, 0), "KC_F19", "F19", "3×3"),
        ]
        for example_rel, board_name, (l, r, c), new_kc, expected_label, expected_dim in cases:
            with self.subTest(board=board_name):
                vil_path = self._copy_example_to_personal(example_rel, board_name)
                vil = json.loads(vil_path.read_text(encoding="utf-8"))
                vil["uid"] = 424242
                vil["layout"][l][r][c] = new_kc
                vil_path.write_text(json.dumps(vil, indent=2) + "\n", encoding="utf-8")

                rc = update_guide.sync_single_vil(vil_path, None, repo_root=self.tmp, out=self.st, err=self.st)
                self.assertEqual(rc, 0)
                guide = update_guide.guide_path_for_vil(vil_path).read_text(encoding="utf-8")
                self.assertIn(expected_dim, guide)
                self.assertIn(expected_label, guide)
                self.assertIn(f"`{new_kc[3:]}`", guide)

    def test_italian_os_mode_customization_auto_detected_in_guide(self) -> None:
        """Customizing Sofle for Italian OS scancodes automatically enables Italian OS documentation."""
        vil_path = self._copy_example_to_personal("examples/split-columnar/sofle/sofle.vil", "it_sofle")
        vil = json.loads(vil_path.read_text(encoding="utf-8"))
        vil["uid"] = 123456
        # Apply Italian OS signature mappings on Layer 0 + Layer 3 Shift layer
        vil["layout"][0][2][13] = "LSFT(KC_COMMA)"   # ; on IT OS
        vil["layout"][0][2][14] = "KC_MINUS"         # ' on IT OS
        vil["layout"][0][3][13] = "LSFT(KC_7)"       # / on IT OS
        vil["layout"][0][4][12] = "RALT(KC_8)"       # [ on IT OS
        vil["layout"][0][4][13] = "RALT(KC_9)"       # ] on IT OS
        vil["layout"][0][3][0] = "LM(3, MOD_LSFT)"   # LShift activating Layer 3
        vil["layout"][3][2][13] = "KC_F13"           # : override trigger
        vil["layout"][3][3][13] = "KC_F14"           # ? override trigger
        vil_path.write_text(json.dumps(vil, indent=2) + "\n", encoding="utf-8")

        rc = update_guide.sync_single_vil(vil_path, None, repo_root=self.tmp, out=self.st, err=self.st)
        self.assertEqual(rc, 0)
        guide = update_guide.guide_path_for_vil(vil_path).read_text(encoding="utf-8")
        self.assertIn("Italian OS (`it`) mode", guide)
        self.assertIn("Layer 3 — Shift + US Punctuation (Italian OS)", guide)

    def test_live_watcher_creates_and_updates_guide_in_new_subfolder(self) -> None:
        """Starts update_guide.py --watch on an isolated temp dir and verifies real-time create & update."""
        proc = subprocess.Popen(
            [
                sys.executable,
                str(SRC_DIR / "update_guide.py"),
                "--watch",
                "--watch-dir",
                str(self.tmp),
                "--debounce",
                "0.05",
                "--poll-interval",
                "0.1",
                "--no-color",
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            # Give the watcher a brief moment to initialize watches
            time.sleep(0.35)
            board_dir = self.tmp / "keyboards" / "live_silakka"
            board_dir.mkdir(parents=True, exist_ok=True)
            time.sleep(0.15)

            vil_path = board_dir / "live_silakka.vil"
            guide_path = board_dir / "live_silakka_guide.md"
            data = json.loads((REPO_ROOT / "examples/split-columnar/silakka54/silakka54.vil").read_text(encoding="utf-8"))
            data["uid"] = 777777
            vil_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

            deadline = time.time() + 5.0
            while not guide_path.exists() and time.time() < deadline:
                time.sleep(0.05)
            self.assertTrue(guide_path.is_file(), "Watcher failed to auto-create guide in newly created subfolder")
            self.assertIn("`777777`", guide_path.read_text(encoding="utf-8"))

            # Modify a keycode and confirm live auto-update
            data["layout"][0][1][1] = "KC_F20"
            vil_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            deadline = time.time() + 5.0
            updated = False
            while time.time() < deadline:
                if "F20" in guide_path.read_text(encoding="utf-8"):
                    updated = True
                    break
                time.sleep(0.05)
            self.assertTrue(updated, "Watcher failed to auto-update guide after .vil modification")
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
            if proc.stdout:
                proc.stdout.close()
            if proc.stderr:
                proc.stderr.close()


if __name__ == "__main__":
    unittest.main()
