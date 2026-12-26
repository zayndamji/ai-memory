"""Run with: python3 -m unittest discover tests"""

import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAST = "2026-01-01T00:00:00Z"
NOTES = ["ui-design", "ranges", "best-option-first", "issue-tracker", "testing-guidelines"]


class SetupTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name).resolve() / "My App"
        self.dir.mkdir()

    def run_in(self, *command):
        result = subprocess.run(command, cwd=self.dir, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def git(self, *args, later=0):
        """Run git. `later` dates a commit that many seconds from now, so no test has to wait."""
        stamp = f"{int(time.time()) + later} +0000"
        os.environ["GIT_COMMITTER_DATE"] = os.environ["GIT_AUTHOR_DATE"] = stamp
        return self.run_in("git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args)

    def install(self, *args):
        return self.run_in(sys.executable, str(ROOT / "setup.py"), str(self.dir), *args)

    def check(self):
        return self.run_in(sys.executable, "context/check_memory.py")

    def write(self, rel, text):
        path = self.dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def memory(self, covers, updated=None):
        self.write("context/server.md", "---\nname: server\ndescription: Read when changing the server\n"
                   f"metadata:\n  type: reference\n  updated: {updated or PAST}\n  covers: [{covers}]\n---\n")
        if not updated:
            self.touch()

    def touch(self):
        self.run_in(sys.executable, "context/check_memory.py", "--touch", "context/server.md")

    def set_updated(self, later):
        path = self.dir / "context/server.md"
        stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + later))
        path.write_text(re.sub(r"updated: \S+", f"updated: {stamp}", path.read_text()))

    def age(self, path, seconds):
        os.utime(path, (time.time() + seconds,) * 2)

    def test_private_keeps_memory_out_of_git(self):
        self.git("init", "-q")
        self.assertIn("Fill in the TODO", self.install("--memory", "private"))
        self.assertIn("what My App is", (self.dir / "CLAUDE.md").read_text())
        self.assertEqual(self.git("status", "--porcelain", "-uall").split(), ["??", ".gitignore"])
        self.assertIn("All memory current", self.check())

    def test_shared_commits_all_but_the_workspace_file(self):
        self.git("init", "-q")
        self.install("--memory", "shared")
        self.git("add", ".")
        self.git("commit", "-qm", "x")
        tracked = self.git("ls-files").split("\n")
        self.assertIn("context/MEMORY.md", tracked)
        self.assertIn("CLAUDE.md", tracked)
        self.assertIn("All memory current", self.check())
        self.write("context/workspace-specific-memory.md", "mine")
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_every_memory_is_indexed(self):
        self.install("--memory", "shared", "--with", *NOTES)
        index = (self.dir / "context/MEMORY.md").read_text()
        for path in (self.dir / "context").glob("*.md"):
            if path.name not in ("MEMORY.md", "workspace-specific-memory.md"):
                self.assertIn(f"({path.name})", index)

    def test_existing_files_are_kept_and_joined(self):
        self.write("CLAUDE.md", "# Mine\n\nUse tabs.\n")
        self.write("context/MEMORY.md", "# Index\n\n- [Mine](mine.md) — mine\n")
        self.write("context/goals.md", "my goals\n")
        self.install("--with", "ranges")
        claude = (self.dir / "CLAUDE.md").read_text()
        self.assertTrue(claude.startswith("# Mine\n\nUse tabs.\n\n## Memory\n"))
        index = (self.dir / "context/MEMORY.md").read_text()
        self.assertIn("(mine.md)", index)
        self.assertIn("(feedback-ranges.md)", index)
        self.assertNotIn("(goals.md)", index)
        self.assertEqual((self.dir / "context/goals.md").read_text(), "my goals\n")
        self.assertFalse((self.dir / ".gitignore").exists())

    def test_running_twice_changes_nothing(self):
        self.install()
        before = {p: p.read_bytes() for p in self.dir.rglob("*") if p.is_file()}
        self.install()
        self.assertEqual(before, {p: p.read_bytes() for p in self.dir.rglob("*") if p.is_file()})

    def test_dry_run_writes_nothing(self):
        self.install("--dry-run")
        self.assertEqual(list(self.dir.iterdir()), [])

    def test_update_only_refreshes_the_checker(self):
        self.install()
        self.write("context/check_memory.py", "old")
        self.write("context/goals.md", "mine")
        self.install("--update")
        self.assertIn("All memory current", (self.dir / "context/check_memory.py").read_text())
        self.assertEqual((self.dir / "context/goals.md").read_text(), "mine")

    def check_local_memory(self):
        source = self.write("src/a file.py", "1")
        self.age(source, -60)
        self.memory("src")
        self.assertIn("All memory current", self.check())
        self.age(source, 60)
        self.assertIn("modified since: src/a file.py", self.check())
        return source

    def test_local_memory_without_git(self):
        self.install()
        self.check_local_memory()

    def test_local_memory_with_git(self):
        self.git("init", "-q")
        self.install("--memory", "private")
        source = self.check_local_memory()
        self.age(source, -60)
        self.git("add", ".")
        self.git("commit", "-qm", "commit after confirming", later=60)
        self.assertIn("All memory current", self.check())

    def test_committed_memory(self):
        self.git("init", "-q")
        self.install("--memory", "shared")
        source = self.write("src/a file.py", "1")
        self.memory("src/*.py")
        self.git("add", ".")
        self.git("commit", "-qm", "both")
        self.assertIn("All memory current", self.check())
        source.write_text("2")
        self.assertIn("uncommitted changes to src/a file.py", self.check())
        self.git("commit", "-qam", "code only", later=60)
        self.assertIn('"code only"', self.check())
        self.write("context/server.md", (self.dir / "context/server.md").read_text() + "New.\n")
        self.set_updated(120)
        self.git("commit", "-qam", "confirm", later=120)
        self.assertIn("All memory current", self.check())

    def test_covers_that_match_nothing_are_flagged(self):
        self.install()
        self.memory("src/gone.py")
        self.assertIn("src/gone.py, which matches nothing", self.check())

    def test_without_git_there_is_nothing_about_git(self):
        self.install()
        names = {p.name for p in self.dir.rglob("*")}
        self.assertNotIn(".gitignore", names)
        self.assertNotIn("git-guidelines.md", names)
        self.assertNotIn("git-guidelines", (self.dir / "context/MEMORY.md").read_text())
        self.assertIn("All memory current", self.check())

    def test_git_added_later(self):
        self.install()
        self.git("init", "-q")
        self.install("--memory", "private")
        self.assertIn("(git-guidelines.md)", (self.dir / "context/MEMORY.md").read_text())
        self.assertEqual(self.git("status", "--porcelain", "-uall").split(), ["??", ".gitignore"])

    def test_git_project_must_choose(self):
        self.git("init", "-q")
        result = subprocess.run([sys.executable, str(ROOT / "setup.py"), str(self.dir)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("ask whether memory should be committed", result.stderr)
        self.assertFalse((self.dir / "context").exists())

    def test_subfolder_links_both_ways(self):
        self.install()
        top = self.dir
        self.dir = top / "courses" / "Math 1"
        self.dir.mkdir(parents=True)
        self.install()
        self.install()
        self.assertIn("`../../context/MEMORY.md`", (self.dir / "CLAUDE.md").read_text())
        index = (top / "context/MEMORY.md").read_text()
        self.assertEqual(index.count("(../courses/Math%201/context/MEMORY.md)"), 1)

    def test_nested_repository_does_not_name_its_parent(self):
        self.install()
        top, before = self.dir, (self.dir / "context/MEMORY.md").read_text()
        self.dir = top / "public"
        self.dir.mkdir()
        self.git("init", "-q")
        self.install("--memory", "shared")
        self.assertNotIn("Parent project", (self.dir / "CLAUDE.md").read_text())
        self.assertEqual((top / "context/MEMORY.md").read_text(), before)

    def test_private_subfolder_is_not_listed_in_a_committed_index(self):
        self.git("init", "-q")
        self.install("--memory", "shared")
        top = self.dir
        self.dir = top / "app"
        self.dir.mkdir()
        self.assertIn("CHECK", self.install("--memory", "private"))
        self.assertNotIn("app/", (top / "context/MEMORY.md").read_text())

    def test_committed_memory_in_a_subfolder_of_a_repository(self):
        self.git("init", "-q")
        self.dir = self.dir / "app"
        self.dir.mkdir()
        self.install("--memory", "shared")
        source = self.write("src/a.py", "1")
        self.memory("src/*.py")
        self.git("add", ".")
        self.git("commit", "-qm", "both")
        self.assertIn("All memory current", self.check())
        source.write_text("2")
        self.assertIn("uncommitted changes", self.check())
        self.git("add", "src")
        result = subprocess.run([sys.executable, "context/check_memory.py", "--pre-commit"],
                                cwd=self.dir, capture_output=True, text=True)
        self.assertIn("context/server.md covers src/a.py", result.stderr)

    def test_memories_in_folders_are_checked(self):
        self.install()
        self.write("context/tunes/one.md", "no front matter\n")
        self.assertIn("context/tunes/one.md: no `updated`", self.check())


if __name__ == "__main__":
    unittest.main()
