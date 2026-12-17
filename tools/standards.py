"""Initialize, preview, or restore the docs submodule from the project root."""

import argparse
import re
import subprocess
import sys
from pathlib import Path

DOCS = Path("docs/unifyx-docs")
URL = "https://github.com/Unifyx-Technology/unifyx-docs.git"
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
    for key, value in (("path", str(DOCS)), ("url", URL), ("branch", "main")):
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
        f"^{DOCS.parent}(/{DOCS.name})?$",
    )
    if owner != f"submodule.docs.path {DOCS}":
        raise RuntimeError("Resolve duplicate docs paths in .gitmodules.")
    if git("ls-remote", "--get-url", URL) != URL:
        raise RuntimeError(f"Check Git URL rewriting for {URL}.")


def index_pin() -> str:
    entry = git("ls-files", "--stage", "--", str(DOCS))
    if not entry:
        # Never turn a legacy gitlink, file or symlink into a directory.
        parent = str(DOCS.parent)
        if parent in git("ls-files", "--", parent).splitlines():
            raise RuntimeError(f"Resolve the index entry at {parent} first.")
        if git("rev-parse", "--verify", "--quiet", "HEAD", optional=True):
            if git("ls-tree", "HEAD", "--", str(DOCS)) or git(
                "ls-tree", "HEAD", "--", parent
            ).startswith("160000 "):
                raise RuntimeError(
                    f"Review the staged deletion of {DOCS} first."
                )
        return ""
    fields = entry.split()
    if (
        len(fields) != 4
        or fields[0] != "160000"
        or fields[2:] != ["0", str(DOCS)]
    ):
        raise RuntimeError(
            f"Resolve ordinary files or conflicts in {DOCS} first."
        )
    return fields[1]


def check_layout() -> None:
    for path in (DOCS.parent, DOCS):
        if path.is_symlink() or (path.exists() and not path.is_dir()):
            raise RuntimeError(
                f"Move the file or symlink at {path} to a safe place."
            )
    legacy = DOCS.parent / ".git"
    if legacy.exists() or legacy.is_symlink():
        raise RuntimeError(f"Resolve the existing checkout at {legacy} first.")


def check_checkout(pin: str) -> bool:
    check_layout()
    populated = DOCS.exists() and any(DOCS.iterdir())
    # The submodule name remains "docs" even though its worktree moved.
    metadata = Path(git("rev-parse", "--git-path", "modules/docs")).resolve()
    if populated:
        link = DOCS / ".git"
        if not pin or link.is_symlink() or not link.is_file():
            raise RuntimeError(
                f"Move existing {DOCS} contents to a safe place."
            )
        git_dir = Path(git("rev-parse", "--absolute-git-dir", cwd=DOCS))
        top = Path(git("rev-parse", "--show-toplevel", cwd=DOCS))
        if git_dir != metadata or top != DOCS.resolve():
            raise RuntimeError(f"Check {link} before updating this worktree.")
        if git(
            "status",
            "--porcelain",
            "--untracked-files=all",
            "--ignored",
            "--ignore-submodules=none",
            cwd=DOCS,
        ):
            raise RuntimeError(f"Save local changes and extra files in {DOCS}.")
    if metadata.exists():
        # A deinitialized submodule can still have an unpublished HEAD.
        repo = f"--git-dir={metadata}"
        if not populated:
            # Git would reuse modules/docs and silently retarget core.worktree.
            worktree = git(
                repo, "config", "--get-all", "core.worktree", optional=True
            )
            if worktree and (metadata / worktree).resolve() != DOCS.resolve():
                raise RuntimeError(
                    f"Check the existing worktree in {metadata}."
                )
        if git(repo, "remote", "get-url", "--all", "origin") != URL:
            raise RuntimeError(f"Restore the docs origin to {URL}.")
        head = git(repo, "rev-parse", "HEAD")
        if head != pin and git(repo, "rev-list", "-1", f"{MAIN}..HEAD"):
            # Fetching a newer pin by SHA leaves origin/main stale. Refresh
            # before treating it as unpublished work on the return trip.
            git(repo, "fetch", "--no-tags", "origin", f"refs/heads/main:{MAIN}")
            if git(repo, "rev-list", "-1", f"{MAIN}..HEAD"):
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
        # An independent template copy may lack the gitlink while the
        # corresponding standards are still a release candidate.
        pin = git(
            "config",
            "-f",
            ".gitmodules",
            "--get-all",
            "submodule.docs.bootstrap",
            optional=True,
        )
        if not pin:
            pin = git(
                "ls-remote", "--exit-code", URL, "refs/heads/main"
            ).split()[0]
        if not re.fullmatch("[0-9a-f]{40}", pin) or pin == "0" * 40:
            raise RuntimeError("Invalid submodule.docs.bootstrap SHA.")
        git("update-index", "--add", "--cacheinfo", f"160000,{pin},{DOCS}")
        print(
            f"Restored {DOCS} at {pin}. Review and commit the staged gitlink."
        )
    if not populated:
        git("submodule", "update", "--init", "--checkout", "--", str(DOCS))
        if not check_checkout(pin):
            raise RuntimeError("Check whether the docs submodule is active.")
    old = git("rev-parse", "HEAD", cwd=DOCS)
    target = pin
    if old != pin and not git(
        "rev-parse",
        "--verify",
        "-q",
        f"{pin}^{{commit}}",
        cwd=DOCS,
        optional=True,
    ):
        git("fetch", "--no-tags", "origin", pin, cwd=DOCS)
    if action == "latest":
        git("fetch", "--no-tags", "origin", f"refs/heads/main:{MAIN}", cwd=DOCS)
        if git("rev-list", "-1", f"{MAIN}..{pin}", cwd=DOCS):
            print(
                "Standards main does not yet include the pin. Keeping the pin."
            )
        else:
            target = git("rev-parse", MAIN, cwd=DOCS)
    if old != target:
        git("checkout", "--detach", "--no-overwrite-ignore", target, cwd=DOCS)
    current = git("rev-parse", "HEAD", cwd=DOCS)
    if current != target:
        raise RuntimeError("Check the docs submodule configuration and retry.")
    print(f"{DOCS}: {old} -> {current}")
    if current != pin:
        print(f"Review with git diff --submodule=log -- {DOCS}.")
        print(
            f"Run git add {DOCS} to accept or use pinned to restore the index."
        )
    else:
        print(f"{DOCS} matches the index.")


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
