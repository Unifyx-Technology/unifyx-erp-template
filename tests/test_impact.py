"""Offline regression tests for the read-only component queries."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools.impact import diagram
from tools.impact import impact
from tools.quality import registry


def component(path, **fields):
    return {
        "path": path,
        "lint": ["make", "lint"],
        "build": ["make", "build"],
        "test": ["make", "test"],
        **fields,
    }


def project(*items):
    return {
        "mode": "project",
        "profile": "base",
        "owner": "@team",
        "register": "#1",
        "component": list(items),
    }


class ImpactTest(unittest.TestCase):
    def test_checks_dependency_types_membership_and_duplicates(self):
        app, lib = "apps/web", "packages/lib"
        for deps in (lib, [1], [[]], ["missing"], [app], [lib, lib]):
            config = project(component(app, depends_on=deps), component(lib))
            with (
                self.subTest(deps=deps),
                self.assertRaisesRegex(ValueError, "depends_on"),
            ):
                registry(config)

    def query(self, *args):
        env = os.environ.copy()
        for key in ("MAKEFLAGS", "MFLAGS", "BASE", "FILE"):
            env.pop(key, None)
        result = subprocess.run(
            [
                "make",
                "--no-print-directory",
                *args,
                "EXAMPLE=1",
                f"PYTHON={sys.executable}",
            ],
            capture_output=True,
            text=True,
            env=env,
            timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_example_map_points_from_caller_to_dependency(self):
        graph = self.query("map")
        self.assertTrue(graph.startswith("flowchart LR\n"))
        for line in (
            'c0["apps/console"]',
            'c1["services/orders"]',
            'c2["packages/contracts"]',
            "c0 --> c1",
            "c1 --> c2",
        ):
            self.assertIn(line, graph)

    def test_example_impact_reaches_indirect_consumers_only(self):
        report = self.query("impact", "FILE=packages/contracts/order.json")
        self.assertEqual(
            json.loads(report),
            {
                "direct": ["packages/contracts"],
                "dependents": ["apps/console", "services/orders"],
                "unmapped": [],
                "undeclared": [],
                "full_review": False,
            },
        )
        report = self.query("impact", "FILE=apps/console/order form.ts")
        self.assertEqual(json.loads(report)["dependents"], [])

    def test_cycle_terminates_and_direct_hits_are_not_duplicated(self):
        config = project(
            component("apps/x", depends_on=["services/y"]),
            component("services/y", depends_on=["packages/z"]),
            component("packages/z", depends_on=["apps/x"]),
            component("infra/outside", depends_on=[]),
        )
        report = impact(
            registry(config), {"apps/x", "packages/z/test", "apps/x/file"}
        )
        self.assertEqual(report["direct"], ["apps/x", "packages/z"])
        self.assertEqual(report["dependents"], ["services/y"])
        self.assertFalse(report["full_review"])

    def test_omitted_edges_empty_registries_and_shared_files_force_review(self):
        self.assertTrue(impact([], set())["full_review"])
        report = impact([component("api")], {"api/file"})
        self.assertEqual(report["undeclared"], ["api"])
        self.assertTrue(report["full_review"])
        self.assertIn("依赖未声明", diagram([component("api")]))
        for path in (
            "Makefile",
            "api-v2/file",
            "api/../other",
            "api//file",
            "api/./file",
            "api/.env",
            "api/a\\b",
            "/api/file",
        ):
            with self.subTest(path=path):
                report = impact([component("api", depends_on=[])], {path})
                self.assertEqual(report["direct"], [])
                self.assertEqual(report["unmapped"], [path])
                self.assertTrue(report["full_review"])

    def test_mermaid_keeps_untrusted_syntax_inside_node_labels(self):
        name = '中文/模块"] --> click; %% <x> #quot;'
        graph = diagram([component(name, depends_on=[])])
        self.assertIn("中文/模块", graph)
        self.assertEqual(graph.count('"'), 2)
        for forbidden in ("-->", "%%", "<x>", "#quot;"):
            self.assertNotIn(forbidden, graph)

    def test_cli_combines_paths_without_running_registry_commands(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "unifyx.toml").write_text(
                'mode="project"\nprofile="base"\nowner="team"\nregister="demo"\n'
                '[[component]]\npath="apps/web"\ndepends_on=[]\n'
                'lint=["touch","ran"]\nbuild=["touch","ran"]\ntest=["touch","ran"]\n',
                encoding="utf-8",
            )
            (root / "apps/web").mkdir(parents=True)
            result = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-m",
                    "tools.impact",
                    "impact",
                    "--path",
                    "apps/web/new.py",
                    "--path",
                    "shared",
                ],
                cwd=tmp,
                env={**os.environ, "PYTHONPATH": str(Path.cwd())},
                text=True,
                capture_output=True,
                check=True,
                timeout=10,
            )
            report = json.loads(result.stdout)
            self.assertEqual(report["direct"], ["apps/web"])
            self.assertEqual(report["unmapped"], ["shared"])
            self.assertFalse((root / "apps/web/ran").exists())
            self.assertFalse((root / "ran").exists())
