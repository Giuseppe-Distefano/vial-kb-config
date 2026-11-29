"""Tests verifying integrity and guide alignment for all example .vil templates."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

from tests.helpers import REPO_ROOT, flash_vil, update_guide


class TestExamplesIntegrity(unittest.TestCase):
    """Validates every tracked example under examples/ and its auto-generated guide."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.examples_dir = REPO_ROOT / "examples"
        cls.example_vils = sorted(cls.examples_dir.rglob("*.vil"))

    def test_examples_exist_in_per_keyboard_subfolders(self) -> None:
        self.assertGreaterEqual(len(self.example_vils), 10, "Expected example templates for common Vial boards")
        for vil_path in self.example_vils:
            rel = vil_path.relative_to(self.examples_dir)
            # Expected layout: examples/<category>/<keyboard>/<name>.vil
            self.assertEqual(
                len(rel.parts),
                3,
                f"Example {rel} should live inside examples/<category>/<keyboard>/<name>.vil",
            )

    def test_all_example_vils_pass_flash_safety_validation(self) -> None:
        """Every tracked example must parse cleanly, have valid keycodes, and pass safety checks."""
        for vil_path in self.example_vils:
            with self.subTest(vil=str(vil_path.relative_to(REPO_ROOT))):
                vil = json.loads(vil_path.read_text(encoding="utf-8"))
                self.assertEqual(vil.get("version"), 1)
                self.assertEqual(vil.get("uid"), 0, "Universal example templates must use placeholder uid: 0")
                warnings = flash_vil.validate_vil_for_keyboard(vil)
                self.assertEqual(warnings, [])

    def test_all_example_guides_exist_and_are_up_to_date(self) -> None:
        out = update_guide.TermStyle(enabled=False)
        for vil_path in self.example_vils:
            with self.subTest(vil=str(vil_path.relative_to(REPO_ROOT))):
                guide_path = update_guide.guide_path_for_vil(vil_path)
                self.assertTrue(guide_path.is_file(), f"Missing auto-generated guide: {guide_path}")
                rc = update_guide.sync_single_vil(
                    vil_path,
                    None,
                    repo_root=REPO_ROOT,
                    check=True,
                    out=out,
                    err=out,
                )
                self.assertEqual(rc, 0, f"Guide out of sync: {guide_path}")

    def test_guides_exclude_removed_sections_and_link_valid_docs(self) -> None:
        forbidden = [
            "Main differences relative to Layer 0",
            "Efficient Finger Placement Guide",
            "How to Flash",
        ]
        md_link_re = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]+)?\)")
        for vil_path in self.example_vils:
            guide_path = update_guide.guide_path_for_vil(vil_path)
            content = guide_path.read_text(encoding="utf-8")
            with self.subTest(guide=str(guide_path.relative_to(REPO_ROOT))):
                for phrase in forbidden:
                    self.assertNotIn(phrase, content)
                self.assertIn("docs/FLASHING.md", content)
                self.assertIn("docs/ERGONOMICS.md", content)
                # Every relative Markdown link in the guide must resolve on disk
                for target in md_link_re.findall(content):
                    if target.startswith(("http://", "https://")):
                        continue
                    resolved = (guide_path.parent / target).resolve()
                    self.assertTrue(resolved.exists(), f"Broken link '{target}' in {guide_path}")


if __name__ == "__main__":
    unittest.main()
