"""Tests for CLI helpers, cross-platform library discovery, error handling, and Makefile targets."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.helpers import REPO_ROOT, flash_vil, update_guide


class TestCliAndMakefile(unittest.TestCase):
    """Tests personal file discovery, cross-platform hidapi lookup, error handling, and Makefile."""

    def test_discover_personal_vil_files_ignores_examples(self) -> None:
        with tempfile.TemporaryDirectory(prefix="vial_disc_") as td:
            root = Path(td)
            (root / "examples" / "split-columnar" / "sofle").mkdir(parents=True)
            (root / "examples" / "split-columnar" / "sofle" / "sofle.vil").write_text("{}", encoding="utf-8")
            (root / "keyboards").mkdir()

            # 0 personal files (examples must never be returned)
            self.assertEqual(flash_vil.discover_personal_vil_files(root), [])

            # 1 personal file
            p1 = root / "keyboards" / "sofle" / "sofle.vil"
            p1.parent.mkdir(parents=True)
            p1.write_text("{}", encoding="utf-8")
            self.assertEqual(flash_vil.discover_personal_vil_files(root), [p1])

            # Multiple personal files
            p2 = root / "keyboards" / "corne" / "corne.vil"
            p2.parent.mkdir(parents=True)
            p2.write_text("{}", encoding="utf-8")
            self.assertEqual(flash_vil.discover_personal_vil_files(root), [p2, p1])

    def test_hidapi_candidates_per_operating_system(self) -> None:
        with mock.patch.object(flash_vil.ctypes.util, "find_library", return_value=None):
            with mock.patch.object(flash_vil.sys, "platform", "linux"):
                cands = flash_vil._hidapi_candidates()
                self.assertIn("libhidapi-hidraw.so.0", cands)

            with mock.patch.object(flash_vil.sys, "platform", "darwin"):
                cands = flash_vil._hidapi_candidates()
                self.assertIn("/opt/homebrew/lib/libhidapi.dylib", cands)
                self.assertIn("/usr/local/lib/libhidapi.dylib", cands)

            with mock.patch.object(flash_vil.sys, "platform", "win32"):
                cands = flash_vil._hidapi_candidates()
                self.assertTrue(any(c.endswith("hidapi.dll") for c in cands))

    def test_update_guide_handles_corrupt_vil_without_destroying_existing_guide(self) -> None:
        with tempfile.TemporaryDirectory(prefix="vial_corrupt_") as td:
            root = Path(td)
            vil_path = root / "keyboards" / "broken" / "broken.vil"
            guide_path = root / "keyboards" / "broken" / "broken_guide.md"
            vil_path.parent.mkdir(parents=True)
            guide_path.write_text("# Good Existing Guide\n", encoding="utf-8")
            st = update_guide.TermStyle(enabled=False)

            # Corrupt JSON
            vil_path.write_text("{not valid json", encoding="utf-8")
            rc = update_guide.sync_single_vil(vil_path, None, repo_root=root, out=st, err=st)
            self.assertEqual(rc, 2)
            self.assertEqual(guide_path.read_text(encoding="utf-8"), "# Good Existing Guide\n")

            # Missing layout key
            vil_path.write_text('{"version": 1, "uid": 1}', encoding="utf-8")
            rc = update_guide.sync_single_vil(vil_path, None, repo_root=root, out=st, err=st)
            self.assertEqual(rc, 2)
            self.assertEqual(guide_path.read_text(encoding="utf-8"), "# Good Existing Guide\n")

    def test_makefile_help_check_layer_and_new_keyboard_safety(self) -> None:
        if shutil.which("make") is None:
            self.skipTest("GNU make is not installed on this host")

        res_help = subprocess.run(["make", "help"], cwd=REPO_ROOT, capture_output=True, text=True, check=False)
        self.assertEqual(res_help.returncode, 0)
        self.assertIn("make test", res_help.stdout)
        self.assertIn("make flash", res_help.stdout)

        res_check = subprocess.run(["make", "check"], cwd=REPO_ROOT, capture_output=True, text=True, check=False)
        self.assertEqual(res_check.returncode, 0, res_check.stdout + res_check.stderr)

        res_layer = subprocess.run(
            ["make", "layer", "LAYER=0", "VIL=examples/macropads/macropad3x3/macropad3x3.vil"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res_layer.returncode, 0)
        self.assertIn("MUTE", res_layer.stdout)

        # new-keyboard without NAME must fail cleanly
        res_noname = subprocess.run(
            ["make", "new-keyboard"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(res_noname.returncode, 0)
        self.assertIn("Usage:", res_noname.stdout + res_noname.stderr)


if __name__ == "__main__":
    unittest.main()
