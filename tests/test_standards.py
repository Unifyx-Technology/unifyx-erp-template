"""Exercise real Git repositories with file transport only."""

import io
import os
import subprocess
import tempfile
import unittest
from contextlib import chdir
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tools import standards


def git(*args: str, cwd: Path = Path(".")) -> str:
    return subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True, check=True
    ).stdout.strip()


def commit(repo: Path, version: str) -> str:
    (repo / "guide.md").write_text(version, encoding="utf-8")
    git("add", "guide.md", cwd=repo)
    git("commit", "-m", version, cwd=repo)
    return git("rev-parse", "HEAD", cwd=repo)


class StandardsTest(unittest.TestCase):
    def setUp(self) -> None:
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        env = {
            "PATH": os.environ["PATH"],
            "HOME": str(root),
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_ALLOW_PROTOCOL": "file",
            "GIT_AUTHOR_NAME": "Fixture",
            "GIT_AUTHOR_EMAIL": "fixture@users.noreply.github.com",
            "GIT_COMMITTER_NAME": "Fixture",
            "GIT_COMMITTER_EMAIL": "fixture@users.noreply.github.com",
        }
        self.enterContext(patch.dict(os.environ, env, clear=True))
        self.output = self.enterContext(redirect_stdout(io.StringIO()))
        self.upstream = root / "upstream"
        self.project = root / "project"
        self.docs = self.project / "docs"
        for path in (self.upstream, self.project):
            git("init", "-b", "main", str(path), cwd=root)
        self.enterContext(chdir(self.project))
        self.enterContext(patch.object(standards, "URL", str(self.upstream)))
        self.first = commit(self.upstream, "First")
        self.modules = Path(".gitmodules")
        self.modules.write_text(
            '[submodule "docs"]\n'
            f"  path = docs\n  url = {self.upstream}\n  branch = main\n",
            encoding="utf-8",
        )
        git("add", ".gitmodules")
        git("commit", "-m", "Template")

    def pin(self) -> None:
        git("update-index", "--add", "--cacheinfo", f"160000,{self.first},docs")
        git("commit", "-m", "Pin")

    def test_clone_preview_and_restore_index(self) -> None:
        self.pin()
        second = commit(self.upstream, "Second")
        standards.sync("init")
        self.assertEqual(git("rev-parse", "HEAD", cwd=self.docs), self.first)
        parent = git("rev-parse", "HEAD")
        standards.sync("latest")
        self.assertEqual(git("rev-parse", "HEAD", cwd=self.docs), second)
        self.assertEqual(git("rev-parse", ":docs"), self.first)
        self.assertIn(f"{self.first} -> {second}", self.output.getvalue())
        self.assertIn("Review", self.output.getvalue())
        standards.sync("pinned")
        self.assertEqual(git("status", "--porcelain"), "")
        standards.sync("latest")
        git("add", "docs")
        commit(self.upstream, "Third")
        standards.sync("latest")
        standards.sync("pinned")
        self.assertEqual(git("rev-parse", "HEAD", cwd=self.docs), second)
        self.assertEqual(git("rev-parse", "HEAD"), parent)

    def test_template_stages_only_missing_gitlink(self) -> None:
        for action in ("latest", "pinned"):
            with self.assertRaisesRegex(RuntimeError, "init first"):
                standards.sync(action)
        self.modules.write_text(self.modules.read_text() + "# Keep\n")
        Path("extra").write_text("preserve")
        git("add", "extra")
        standards.sync("init")
        self.assertEqual(git("rev-parse", ":docs"), self.first)
        self.assertEqual(git("rev-parse", "HEAD", cwd=self.docs), self.first)
        self.assertEqual(git("diff", "--cached", "--name-only"), "docs\nextra")
        self.assertEqual(git("diff", "--name-only"), ".gitmodules")
        self.assertIn("commit", self.output.getvalue())

    def test_local_changes_and_commits_are_preserved(self) -> None:
        self.pin()
        standards.sync("init")
        commit(self.upstream, "Upstream")
        (self.docs / "guide.md").write_text("work")
        with self.assertRaisesRegex(RuntimeError, "local changes"):
            standards.sync("latest")
        self.assertEqual((self.docs / "guide.md").read_text(), "work")
        local = commit(self.docs, "Local")
        for action in ("init", "latest", "pinned"):
            with self.assertRaisesRegex(RuntimeError, "local docs commits"):
                standards.sync(action)
            self.assertEqual(git("rev-parse", "HEAD", cwd=self.docs), local)
        (self.docs / "notes").write_text("draft")
        with self.assertRaisesRegex(RuntimeError, "local changes"):
            standards.sync("pinned")

    def test_unmanaged_docs_is_untouched(self) -> None:
        self.docs.mkdir()
        (self.docs / "notes").write_text("draft")
        with self.assertRaisesRegex(RuntimeError, "existing docs"):
            standards.sync("init")
        self.assertEqual((self.docs / "notes").read_text(), "draft")
        self.assertEqual(git("ls-files", "docs"), "")

    def test_untrusted_configuration_is_rejected(self) -> None:
        for key in ("url", "branch", "path"):
            name = f"submodule.docs.{key}"
            original = git("config", "-f", ".gitmodules", name)
            git("config", "-f", ".gitmodules", name, "unexpected")
            with self.assertRaisesRegex(RuntimeError, name):
                standards.sync("init")
            git("config", "-f", ".gitmodules", name, original)
        git("config", "submodule.docs.url", "unexpected")
        with self.assertRaisesRegex(RuntimeError, "override"):
            standards.sync("init")
        self.assertFalse(self.docs.exists())

    def test_reject_changed_origin(self) -> None:
        self.pin()
        standards.sync("init")
        git("remote", "set-url", "origin", "unexpected", cwd=self.docs)
        with self.assertRaisesRegex(RuntimeError, "docs origin"):
            standards.sync("latest")

    def test_reject_url_rewrite(self) -> None:
        git("config", "url.unexpected.insteadOf", str(self.upstream))
        with self.assertRaisesRegex(RuntimeError, "URL rewriting"):
            standards.sync("init")
        self.assertEqual(git("ls-files", "docs"), "")

    def test_protect_ignored_files(self) -> None:
        self.pin()
        standards.sync("init")
        excludes = self.project / "excludes"
        excludes.write_text("draft\n")
        git("config", "core.excludesFile", str(excludes), cwd=self.docs)
        (self.docs / "draft").write_text("my notes")
        self.assertEqual(git("status", "--porcelain", cwd=self.docs), "")
        with self.assertRaisesRegex(RuntimeError, "extra files"):
            standards.sync("latest")
        self.assertEqual((self.docs / "draft").read_text(), "my notes")

    def test_reject_duplicate_path(self) -> None:
        git("config", "-f", ".gitmodules", "submodule.other.path", "docs")
        with self.assertRaisesRegex(RuntimeError, "duplicate"):
            standards.sync("init")
        self.assertFalse(self.docs.exists())

    def test_reject_symlink(self) -> None:
        self.docs.symlink_to(self.upstream, target_is_directory=True)
        with self.assertRaisesRegex(RuntimeError, "symlink"):
            standards.sync("init")
        self.assertTrue(self.docs.is_symlink())

    def test_reject_staged_deletion(self) -> None:
        self.pin()
        git("read-tree", "HEAD^")
        with self.assertRaisesRegex(RuntimeError, "staged deletion"):
            standards.sync("init")
        self.assertEqual(git("ls-files", "docs"), "")

    def test_restore_new_pin_absent_locally(self) -> None:
        self.pin()
        standards.sync("init")
        second = commit(self.upstream, "Second")
        git("update-index", "--cacheinfo", f"160000,{second},docs")
        standards.sync("pinned")
        self.assertEqual(git("rev-parse", "HEAD", cwd=self.docs), second)
