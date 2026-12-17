"""Initialize, preview, or restore the docs submodule from the project root."""

import argparse
import subprocess
import sys
from pathlib import Path

DOCS = Path("docs")
URL = "https://github.com/Unifyx-Technology/docs.git"
MAIN = "refs/remotes/origin/main"


def git(*args: str, cwd: Path = Path("."), optional: bool = False) -> str:
    result = subprocess.run(
        ["git", "-c", "submodule.recurse=false", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    if optional and result.returncode == 1:
        return ""
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"git {args[0]} failed")
    return result.stdout.removesuffix("\n")


def validate_config() -> None:
    if git("rev-parse", "--show-toplevel") != str(Path.cwd()):
        raise RuntimeError("Run this command from the repository root.")
    modules = Path(".gitmodules")
    if modules.is_symlink() or not modules.is_file():
        raise RuntimeError("Restore the project's .gitmodules file first.")
    for key, value in (("path", "docs"), ("url", URL), ("branch", "main")):
        name = f"submodule.docs.{key}"
        actual = git(
            "config", "--file", ".gitmodules", "--get-all", name, optional=True
        )
        if actual != value:
            raise RuntimeError(f"Expected {name} = {value} in .gitmodules.")
        override = git("config", "--get-all", name, optional=True)
        if override and override != value:
            raise RuntimeError(f"Check the Git config override for {name}.")
    owner = git(
        "config",
        "--file",
        ".gitmodules",
        "--get-regexp",
        r"^submodule\..*\.path$",
        "^docs$",
    )
    if owner != "submodule.docs.path docs":
        raise RuntimeError("Resolve duplicate docs paths in .gitmodules.")
    if git("ls-remote", "--get-url", URL) != URL:
        raise RuntimeError(f"Check Git URL rewriting for {URL}.")


def index_pin() -> str:
    entry = git("ls-files", "--stage", "--", "docs")
    if not entry:
        if git("rev-parse", "--verify", "--quiet", "HEAD", optional=True):
            if git("ls-tree", "HEAD", "--", "docs"):
                raise RuntimeError("Review the staged deletion of docs first.")
        return ""
    fields = entry.split()
    if len(fields) != 4 or fields[0] != "160000" or fields[2:] != ["0", "docs"]:
        raise RuntimeError("Resolve ordinary files or conflicts in docs first.")
    return fields[1]


def check_checkout(pin: str) -> bool:
    if DOCS.is_symlink() or (DOCS.exists() and not DOCS.is_dir()):
        raise RuntimeError("Move the file or symlink at docs to a safe place.")
    populated = DOCS.exists() and any(DOCS.iterdir())
    metadata = Path(git("rev-parse", "--git-path", "modules/docs")).resolve()
    if populated:
        link = DOCS / ".git"
        if not pin or link.is_symlink() or not link.is_file():
            raise RuntimeError("Move existing docs contents to a safe place.")
        git_dir = Path(git("rev-parse", "--absolute-git-dir", cwd=DOCS))
        top = Path(git("rev-parse", "--show-toplevel", cwd=DOCS))
        if git_dir != metadata or top != DOCS.resolve():
            raise RuntimeError("Check docs/.git before updating this worktree.")
        if git(
            "status",
            "--porcelain",
            "--untracked-files=all",
            "--ignored",
            "--ignore-submodules=none",
            cwd=DOCS,
        ):
            raise RuntimeError("Save local changes and extra files in docs.")
    if metadata.exists():
        # A deinitialized submodule can still have an unpublished HEAD.
        repo = f"--git-dir={metadata}"
        if git(repo, "remote", "get-url", "--all", "origin") != URL:
            raise RuntimeError(f"Restore the docs origin to {URL}.")
        head = git(repo, "rev-parse", "HEAD")
        if head != pin and git(repo, "rev-list", "-1", f"{MAIN}..HEAD"):
            raise RuntimeError(
                "Save local docs commits on a branch, then check out the pin."
            )
    return populated


def sync(action: str) -> None:
    validate_config()
    pin = index_pin()
    populated = check_checkout(pin)
    if not pin:
        if action != "init":
            raise RuntimeError("Run python3 tools/standards.py init first.")
        # GitHub template generation can omit the gitlink. Stage only that
        # entry, keeping .gitmodules and the rest of the index untouched.
        pin = git("ls-remote", "--exit-code", URL, "refs/heads/main").split()[0]
        git("update-index", "--add", "--cacheinfo", f"160000,{pin},docs")
        print(f"Restored docs at {pin}. Review and commit the staged gitlink.")
    if not populated:
        git("submodule", "update", "--init", "--checkout", "--", "docs")
        if not check_checkout(pin):
            raise RuntimeError("Check whether the docs submodule is active.")
    old = git("rev-parse", "HEAD", cwd=DOCS)
    target = pin
    if action == "latest":
        git("fetch", "--no-tags", "origin", f"refs/heads/main:{MAIN}", cwd=DOCS)
        target = git("rev-parse", MAIN, cwd=DOCS)
    elif old != pin and not git(
        "rev-parse",
        "--verify",
        "-q",
        f"{pin}^{{commit}}",
        cwd=DOCS,
        optional=True,
    ):
        git("fetch", "--no-tags", "origin", pin, cwd=DOCS)
    if old != target:
        git("checkout", "--detach", "--no-overwrite-ignore", target, cwd=DOCS)
    current = git("rev-parse", "HEAD", cwd=DOCS)
    if current != target:
        raise RuntimeError("Check the docs submodule configuration and retry.")
    print(f"docs: {old} -> {current}")
    if current != pin:
        print("Review with git diff --submodule=log -- docs.")
        print("Run git add docs to accept or use pinned to restore the index.")
    else:
        print("docs matches the index.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("init", "latest", "pinned"))
    args = parser.parse_args()
    try:
        sync(args.action)
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        print(f"standards: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
