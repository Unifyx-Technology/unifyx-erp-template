"""Exercise the ERP build boundary, with a Docker smoke test in CI."""

import os
import subprocess
import tempfile
import unittest
from contextlib import chdir
from pathlib import Path

from tools.quality import validate

TEMPLATE = {"profile": "erp", "mode": "template"}
COMPOSE = ["docker", "compose", "-f", "../../compose.yaml", "build"]


def component(path, service):
    return {
        "path": path,
        "lint": ["make", "lint"],
        "build": [*COMPOSE, service],
        "test": ["make", "test"],
    }


class ErpBuildTest(unittest.TestCase):
    def setUp(self):
        tmp = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(chdir(tmp))
        self.paths = set()
        for name in (
            "erp/README.md",
            "erp/AGENTS.md",
            "erp/CHECKLIST.md",
            "erp/tests/test_shipment.py",
            "erp/tests/reference.py",
            "Dockerfile",
            ".dockerignore",
        ):
            self.add(name)
        self.add(
            "compose.yaml",
            """services:
  erp-contract:
    build: .
    network_mode: none
    read_only: true
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
""",
        )

    def add(self, name, content="sample"):
        path = Path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        self.paths.add(name)

    def project(self):
        for name in ("Dockerfile", ".dockerignore", "src/App.java"):
            self.add("services/orders/" + name)
        for name in ("Dockerfile", ".dockerignore", "app.ts"):
            self.add("apps/shop/" + name)
        with Path("compose.yaml").open("a") as stream:
            stream.write(
                "  orders:\n    build: ./services/orders\n"
                "  shop:\n    build:\n      context: ./apps/shop\n"
            )
        return dict(
            TEMPLATE,
            mode="project",
            owner="@team",
            register="demo",
            component=[
                component("services/orders", "orders"),
                component("apps/shop", "shop"),
            ],
        )

    def test_template_needs_only_its_own_docker_inputs(self):
        self.assertEqual(validate(TEMPLATE, self.paths), [])
        for name in ("Dockerfile", ".dockerignore", "compose.yaml"):
            with (
                self.subTest(name=name),
                self.assertRaisesRegex(ValueError, name),
            ):
                validate(TEMPLATE, self.paths - {name})
        for extra in ("Dockerfile/local", "compose.local.yaml", "config.yaml"):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                validate(TEMPLATE, self.paths | {extra})

    def test_contract_service_cannot_skip_tests_or_mount_the_host(self):
        config = Path("compose.yaml").read_text()
        for extra in (
            "command: ['true']",
            "entrypoint: ['true']",
            "volumes: ['./:/checks']",
            "privileged: true",
            "env_file: .env",
        ):
            self.add("compose.yaml", config + "    " + extra + "\n")
            with (
                self.subTest(extra=extra),
                self.assertRaisesRegex(ValueError, "erp-contract"),
            ):
                validate(TEMPLATE, self.paths)
        self.add(
            "compose.yaml",
            config.replace("network_mode: none", "network_mode: host"),
        )
        with self.assertRaisesRegex(ValueError, "erp-contract"):
            validate(TEMPLATE, self.paths)

    def test_shared_package_can_supply_a_build_context_without_a_runtime(self):
        project = self.project()
        project["component"].append(component("packages/shared", "shared"))
        project["component"][0]["depends_on"] = ["packages/shared"]
        for name in ("Dockerfile", ".dockerignore", "request.proto"):
            self.add("packages/shared/" + name)
        config = (
            Path("compose.yaml")
            .read_text()
            .replace(
                "build: ./services/orders",
                "build:\n      context: ./services/orders\n"
                "      additional_contexts:\n        shared: ./packages/shared",
            )
        )
        self.add(
            "compose.yaml", config + "  shared:\n    build: ./packages/shared\n"
        )
        self.assertEqual(validate(project, self.paths), project["component"])

    def test_product_can_build_different_languages_and_service_names(self):
        project = self.project()
        self.assertEqual(validate(project, self.paths), project["component"])
        for name in (
            "services/orders/Dockerfile",
            "apps/shop/.dockerignore",
            "apps/shop/app.ts",
        ):
            with (
                self.subTest(name=name),
                self.assertRaisesRegex(ValueError, "orders|shop"),
            ):
                validate(project, self.paths - {name})

    def test_cannot_replace_component_build_with_contract_or_local_compile(
        self,
    ):
        project = self.project()
        for cmd in (
            ["make", "build"],
            [*COMPOSE, "erp-contract"],
            [*COMPOSE, "missing"],
            [*COMPOSE, "shop"],
            [*COMPOSE, "--help"],
        ):
            project["component"][0]["build"] = cmd
            with (
                self.subTest(cmd=cmd),
                self.assertRaisesRegex(ValueError, "orders"),
            ):
                validate(project, self.paths)

    def test_image_only_service_or_wrong_context_cannot_pass_build(self):
        project = self.project()
        original = Path("compose.yaml").read_text()
        for entry in ("image: existing", "build: .", "build: ../unrelated"):
            self.add(
                "compose.yaml",
                original.replace("build: ./services/orders", entry),
            )
            with (
                self.subTest(entry=entry),
                self.assertRaisesRegex(ValueError, "orders"),
            ):
                validate(project, self.paths)

    @unittest.skipUnless(
        os.getenv("ERP_COMPOSE_TEST") == "1", "requires Docker"
    )
    def test_compose_builds_two_artifacts_and_reports_missing_input(self):
        project = self.project()
        for component, source in zip(
            project["component"], ("src/App.java", "app.ts"), strict=True
        ):
            root = component["path"]
            self.add(
                f"{root}/Dockerfile", f"FROM scratch\nCOPY {source} /source\n"
            )
            self.add(f"{root}/.dockerignore", ".env\n")
        for component in validate(project, self.paths):
            subprocess.run(
                component["build"], cwd=component["path"], check=True
            )
        Path("apps/shop/app.ts").rename("apps/shop/unavailable")
        with self.assertRaises(subprocess.CalledProcessError):
            subprocess.run(
                project["component"][1]["build"],
                cwd="apps/shop",
                check=True,
                capture_output=True,
            )

    def test_empty_or_linked_docker_inputs_fail_before_dispatch(self):
        project = self.project()
        self.add("apps/shop/.dockerignore", " ")
        with self.assertRaisesRegex(ValueError, "dockerignore"):
            validate(project, self.paths)
        self.add("apps/shop/.dockerignore")
        path = Path("services/orders/Dockerfile")
        path.rename("other")
        path.symlink_to("../../other")
        with self.assertRaisesRegex(ValueError, "Dockerfile"):
            validate(project, self.paths)
