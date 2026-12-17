"""Verify the ERP profile and its template navigation."""

import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class ErpLayoutTest(unittest.TestCase):
    def test_erp_instructions_link_to_the_shared_review_skill(self):
        path = ".agents/skills/unifyx-erp-review/SKILL.md"
        self.assertTrue((ROOT / path).is_file(), path)
        guide = (ROOT / "erp/AGENTS.md").read_text(encoding="utf-8")
        self.assertIn(f"](../{path})", guide)

    def test_profile_and_product_guides(self):
        with (ROOT / "unifyx.toml").open("rb") as stream:
            config = tomllib.load(stream)
        self.assertEqual(config["profile"], "erp")
        if config["mode"] == "project":
            return  # Adopted projects own their internal layout.

        guide = (ROOT / "erp/README.md").read_text(encoding="utf-8")
        for path in (
            "services/erp/AGENTS.md",
            "services/erp/src/modules/README.md",
            "services/erp/migrations/README.md",
            "services/erp/tests/README.md",
        ):
            with self.subTest(path=path):
                self.assertTrue((ROOT / path).is_file(), path)
                self.assertIn(f"](../{path})", guide)
