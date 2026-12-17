"""Verify the selected profile and dispatch each registered component check."""

import argparse
import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path
from pathlib import PurePosixPath

from tools.scope import sensitive
from tools.standards import DOCS

STEPS = ("lint", "build", "test")
SCAFFOLD = {
    ".github",
    ".githooks",
    ".agents",
    ".claude",
    "tools",
    "tests",
    "examples",
    "prompts",
    ".editorconfig",
    ".gitattributes",
    ".gitignore",
    ".gitmodules",
    ".python-version",
    "LICENSE",
    "NOTICE",
    "Makefile",
    "requirements-dev.txt",
    "pyproject.toml",
    "unifyx.toml",
    str(DOCS.parent),
}


def registry(config: dict) -> list[dict]:
    """Validate the registry without accessing the worktree or running checks."""
    profile = config.get("profile")
    if (
        not isinstance(profile, str)
        or not re.fullmatch("[a-z][a-z0-9-]*", profile)
        or profile in SCAFFOLD
    ):
        raise ValueError("Invalid profile directory")
    components = config.get("component", [])
    if config.get("mode") == "project":
        if not components or not isinstance(components, list):
            raise ValueError("Register at least one [[component]]")
        for key in ("owner", "register"):
            if not isinstance(config.get(key), str) or not config[key].strip():
                raise ValueError(f"Set {key} in unifyx.toml")
    elif config.get("mode") != "template" or "component" in config:
        raise ValueError("Set mode to project before adding components")
    roots = set()
    for item in components:
        if not isinstance(item, dict):
            raise ValueError("Expected a component table")
        root = item.get("path")
        if not isinstance(root, str) or not root.strip():
            raise ValueError("Missing component path")
        name = PurePosixPath(root)
        if (
            name.is_absolute()
            or not name.parts
            or str(name) != root
            or ".." in name.parts
            or "\\" in root
            or not root.isprintable()
            or sensitive(root)
            or name.parts[0] in SCAFFOLD
            or (profile != "base" and name.parts[0] == profile)
            or any(
                name.is_relative_to(r) or r.is_relative_to(name) for r in roots
            )
        ):
            raise ValueError(f"Invalid or overlapping component path: {root}")
        roots.add(name)
        for step in STEPS:
            args = item.get(step)
            if (
                not isinstance(args, list)
                or not args
                or not all(isinstance(x, str) and x.strip() for x in args)
                or args[0] in {"true", "echo", ":"}
            ):
                raise ValueError(f"{root}: specify real {step} argv")
    names = {item["path"] for item in components}
    for item in components:
        deps = item.get("depends_on", [])
        if (
            not isinstance(deps, list)
            or not all(isinstance(d, str) and d in names for d in deps)
            or item["path"] in deps
            or len(deps) != len(set(deps))
        ):
            raise ValueError(f"{item['path']}: invalid depends_on")
    return components


def validate(config: dict, paths: set[str]) -> list[dict]:
    """A template check alone must never turn an unregistered app green."""
    components = registry(config)
    roots = {PurePosixPath(item["path"]) for item in components}
    allowed = SCAFFOLD.copy()
    profile = config["profile"]
    if profile != "base":
        for file in ("AGENTS.md", "README.md", "CHECKLIST.md"):
            if f"{profile}/{file}" not in paths:
                raise ValueError(f"Profile contract missing: {profile}/{file}")
        if not any(
            re.fullmatch(rf"{profile}/tests/test_[^/]+\.py", p) for p in paths
        ):
            raise ValueError(f"Missing contract tests for {profile}")
        allowed.add(profile)
    for path in sorted(paths):
        if sensitive(path):
            raise ValueError(f"Restricted path: {path!r}")
        if path == str(DOCS.parent) or path.startswith(f"{DOCS}/"):
            raise ValueError(f"Expected a single submodule at {DOCS}: {path!r}")
        first = path.split("/", 1)[0]
        if first == "prompts" and (
            not re.fullmatch(r"prompts/(?:[\w-]+/)*[\w-][\w -]*\.md", path)
            or sensitive(path.removesuffix(".md"))
            or Path(path).is_symlink()
            or os.access(path, os.X_OK)
        ):
            raise ValueError(f"Expected plain Markdown in prompts: {path!r}")
        if first in {".agents", ".claude"} and not re.fullmatch(
            r"\.(?:agents|claude)/skills/[a-z0-9-]+/SKILL\.md"
            r"|\.claude/(?:rules|agents)/[a-z0-9-]+\.md",
            path,
        ):
            raise ValueError(f"Unexpected agent configuration: {path!r}")
        if first in allowed or ("/" not in path and path.endswith(".md")):
            continue
        if not any(PurePosixPath(path).is_relative_to(root) for root in roots):
            raise ValueError(f"{path!r} has no component in unifyx.toml")
    return components


def run(step: str) -> None:
    data = subprocess.check_output(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"]
    )
    paths = {os.fsdecode(p) for p in data.split(b"\0") if p}
    with Path("unifyx.toml").open("rb") as stream:
        config = tomllib.load(stream)
    components = validate(config, paths)
    if step == "lint":
        subprocess.run([sys.executable, "tools/forms.py"], check=True)
        license_path = DOCS / "LICENSE"
        if Path("LICENSE").read_bytes() != license_path.read_bytes():
            raise ValueError(
                f"Review the license change against {license_path}"
            )
    profile = config["profile"]
    if profile != "base":
        if step == "build":
            subprocess.run(
                [sys.executable, "-m", "compileall", "-q", "-f", profile],
                check=True,
            )
        if step == "test":
            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "unittest",
                    "discover",
                    "-s",
                    f"{profile}/tests",
                    "-v",
                ],
                check=True,
            )
    for component in components:
        root = Path(component["path"])
        if not root.resolve().is_relative_to(Path.cwd()) or not root.is_dir():
            raise ValueError(f"Invalid component directory: {root}")
        print(f"{step}: {root}", flush=True)
        subprocess.run(component[step], cwd=root, check=True, timeout=600)
    if not components:
        print(
            f"{step}: {config['profile']} scaffold only; no application registered."
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=STEPS)
    try:
        run(parser.parse_args().step)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        raise SystemExit(str(error)) from error
