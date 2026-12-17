"""Opt in to docs refresh without overriding a developer's existing hooks."""

import os
import subprocess
from pathlib import Path


def config(key: str, value: str) -> None:
    result = subprocess.run(
        ["git", "config", "--get-all", key],
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode == 0 and result.stdout.strip() != value:
        raise SystemExit(f"Keep existing {key}. Use make sync instead.")
    if result.returncode not in {0, 1}:
        raise SystemExit(f"Cannot inspect {key}.")


def main() -> None:
    hook = Path(".githooks/post-merge")
    if not hook.is_file() or not os.access(hook, os.X_OK):
        raise SystemExit("Restore the executable .githooks/post-merge.")
    directory = subprocess.check_output(
        ["git", "rev-parse", "--git-common-dir"], text=True
    )
    for file in (Path(directory.strip()) / "hooks").glob("*"):
        if not file.name.endswith(".sample") and os.access(file, os.X_OK):
            raise SystemExit("Keep existing Git hooks. Use make sync instead.")
    settings = {"core.hooksPath": ".githooks", "alias.sync": "!make sync"}
    for key, value in settings.items():
        config(key, value)
    for key, value in settings.items():
        subprocess.run(["git", "config", "--local", key, value], check=True)
    print("Enabled in this repository: git sync and post-merge.")


if __name__ == "__main__":
    main()
