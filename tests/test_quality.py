"""Check both the empty scaffold and an adopted project."""

import unittest
from unittest.mock import patch

from tools.quality import run
from tools.quality import validate

CONFIG = {"mode": "template", "profile": "base"}
PART = {
    "path": "services/orders",
    "lint": ["make", "lint"],
    "build": ["make", "build"],
    "test": ["make", "test"],
}
PROJECT = dict(
    CONFIG, mode="project", owner="@team", register="Lark #1", component=[PART]
)


class QualityTest(unittest.TestCase):
    def test_template_rejects_business_files_and_secrets(self):
        self.assertEqual(
            [],
            validate(
                CONFIG, {"docs/unifyx-docs", "docs/README.md", "AGENTS.md"}
            ),
        )
        for path in (
            "services/orders/api.ts",
            "tests/.env",
            "erp/model.py",
            "docs/.env",
            "docs/unifyx-docs/README.md",
            "docs",
        ):
            with self.subTest(path=path), self.assertRaises(ValueError):
                validate(CONFIG, {path})

    def test_project_requires_real_commands_for_all_stages(self):
        paths = {"services/orders/api.ts"}
        self.assertEqual([PART], validate(PROJECT, paths))
        for broken in (
            dict(PROJECT, component=[]),
            dict(PROJECT, owner=""),
            dict(PROJECT, component=[dict(PART, test=["true"])]),
            dict(PROJECT, component=[PART, PART]),
            dict(PROJECT, component=[dict(PART, path="../app")]),
        ):
            with self.subTest(config=broken), self.assertRaises(ValueError):
                validate(broken, paths)
        with self.assertRaises(ValueError):
            validate(PROJECT, {"services/orders2/file.py"})

    def test_extensions_must_include_incremental_contracts(self):
        with self.assertRaisesRegex(ValueError, "Profile contract"):
            validate(dict(CONFIG, profile="erp"), {"docs/README.md"})
        config = dict(CONFIG, profile="sample")
        files = {"sample/README.md", "sample/AGENTS.md", "sample/CHECKLIST.md"}
        with self.assertRaisesRegex(ValueError, "Missing contract tests"):
            validate(config, files)
        validate(config, files | {"sample/tests/test_invariants.py"})
        with self.assertRaisesRegex(ValueError, "Invalid profile"):
            validate(dict(CONFIG, profile="../sample"), files)

    def test_registry_dispatches_argv_and_uses_component_as_cwd(self):
        from pathlib import Path

        with (
            patch("tools.quality.tomllib.load", return_value=PROJECT),
            patch("tools.quality.subprocess.check_output", return_value=b""),
            patch("tools.quality.subprocess.run") as execute,
            patch.object(Path, "is_dir", return_value=True),
        ):
            run("build")
            execute.assert_called_once_with(
                ["make", "build"],
                cwd=Path(PART["path"]),
                check=True,
                timeout=600,
            )

    def test_agent_directories_only_accept_scoped_markdown(self):
        valid = {
            ".agents/skills/brief/SKILL.md",
            ".claude/skills/start/SKILL.md",
            ".claude/agents/reviewer.md",
            ".claude/rules/quality.md",
        }
        self.assertEqual([], validate(CONFIG, valid))
        for other in (
            ".claude/settings.local.json",
            ".claude/agents/run.py",
            ".agents/skills/brief/command.sh",
            ".agents/skills/brief/.env",
        ):
            with self.subTest(other=other), self.assertRaises(ValueError):
                validate(CONFIG, {other})

    def test_agent_entry_points_and_review_permissions(self):
        from pathlib import Path

        for client in ("GEMINI.md", "CLAUDE.md"):
            self.assertIn(
                Path(client).read_text().splitlines()[0],
                ("@AGENTS.md", "@./AGENTS.md"),
            )
        for root, name in (
            (".claude", "unifyx-start"),
            (".agents", "unifyx-brief"),
        ):
            path = Path(root, "skills", name, "SKILL.md")
            meta, body = path.read_text().split("\n---\n", 1)
            self.assertIn(f"name: {name}", meta.splitlines())
            self.assertIn("docs/agents.md", body)
            self.assertIn("AGENTS.md", body)
        reviewer = Path(".claude/agents/unifyx-reviewer.md").read_text()
        self.assertIn(
            "tools: Read, Grep, Glob", reviewer.split("\n---\n")[0].splitlines()
        )
