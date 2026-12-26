#!/usr/bin/env python3
"""Give a project the agent context system. SETUP.md has the questions to ask first.

  python3 setup.py --list                              # the optional notes
  python3 setup.py DIR                                 # a folder without git
  python3 setup.py DIR --memory private                # git project, memory never committed
  python3 setup.py DIR --memory shared --with ranges   # memory committed, plus an optional note
  python3 setup.py DIR --update                        # only refresh context/check_memory.py

DIR can be a subfolder of a project. Files are copied, so the project needs nothing
from this repository afterwards, and files that already exist are kept. Run it again
to add notes, or after `git init`. Plain Python 3; git only where the project uses it.
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEMPLATE, GIT_NOTES, NOTES = ROOT / "template", ROOT / "options/git", ROOT / "options/notes"
CHECKER = "context/check_memory.py"
INDEX = "context/MEMORY.md"
IGNORE = {
    "shared": ("# Workspace-specific agent memory, kept per machine",
               ["/context/workspace-specific-memory.md"]),
    "private": ("# Agent memory and instructions stay in this checkout",
                ["/context", "/CLAUDE.md", "/AGENTS.md"]),
}
COMMON_IGNORE = ("# Each person's Claude Code settings, and agent worktrees",
                 [".claude/settings.local.json", ".claude/worktrees/"])
PARENT = """
### Parent project

This folder is part of a larger project whose instructions are in `{up}/CLAUDE.md` and whose memory index is `{up}/context/MEMORY.md`. Read both too. What matters only in this folder goes in this folder's `context/`; what other folders need goes in the parent's. Where the two conflict, this folder's win.
"""


def read(path):
    return path.read_text(encoding="utf-8")


def git(folder, *args):
    try:
        return subprocess.run(["git", "-C", str(folder), *args], capture_output=True, encoding="utf-8").stdout.strip()
    except FileNotFoundError:   # git isn't installed
        return ""


def repository(folder):
    """The top folder of the git repository this folder is in, or ""."""
    while not folder.exists():
        folder = folder.parent
    return git(folder, "rev-parse", "--show-toplevel")


def find_parent(target):
    """The nearest folder above with this system, in the same repository (or also in none)."""
    for folder in target.parents:
        if (folder / INDEX).exists():
            return folder if repository(folder) == repository(target) else None
    return None


def optional_notes():
    """{short name: path} of options/notes."""
    return {p.stem.removeprefix("feedback-"): p for p in sorted(NOTES.glob("*.md"))}


def hook(path):
    return re.search(r"^description: (.*)$", read(path), re.M).group(1)


class Setup:
    def __init__(self, target, name, dry_run):
        self.target, self.name, self.dry_run = target, name, dry_run
        self.created = []

    def say(self, action, path, note=""):
        print(f"  {action:<8} {path}" + (f"  ({note})" if note else ""))

    def write(self, rel, text):
        if not self.dry_run:
            path = self.target / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")

    def template(self, rel):
        return read(TEMPLATE / rel).replace("{{name}}", self.name)

    def copy(self, rel, text):
        if (self.target / rel).exists():
            self.say("keep", rel, "already exists")
        else:
            self.write(rel, text)
            self.say("create", rel)
            self.created.append(rel)

    def join_claude_md(self, claude):
        """Add the Memory section to a CLAUDE.md that was there before."""
        text = read(self.target / "CLAUDE.md")
        if INDEX in text:
            return
        if re.search(r"^## Memory\b", text, re.M):
            self.say("CHECK", "CLAUDE.md", "has its own Memory section: merge template/CLAUDE.md's by hand")
            return
        self.write("CLAUDE.md", text.rstrip() + "\n\n" + claude[claude.index("## Memory"):])
        self.say("append", "CLAUDE.md", "Memory section")

    def index(self, notes):
        """The index, with a line for each note this run created that has none."""
        path = self.target / INDEX
        text = read(path) if path.exists() else self.template(INDEX)
        lines = self.template(INDEX).splitlines()
        for note in notes:
            title = note.stem.removeprefix("feedback-").replace("-", " ").capitalize()
            when = hook(note).removeprefix("Read ")
            lines.append(f"- [{title}]({note.name}) — {when}")
        new = [line for line in lines if (m := re.search(r"\]\((.+?)\)", line))
               and f"context/{m.group(1)}" in self.created and f"({m.group(1)})" not in text]
        if new or not path.exists():
            self.write(INDEX, text.rstrip() + "\n" + "".join(line + "\n" for line in new))
            self.say("append" if path.exists() and INDEX not in self.created else "create", INDEX)

    def link_from(self, parent):
        """List this subfolder in the parent's index."""
        rel = self.target.relative_to(parent).as_posix()
        text, link = read(parent / INDEX), f"(../{rel}/{INDEX})".replace(" ", "%20")
        if link in text:
            return
        if not self.dry_run:
            (parent / INDEX).write_text(
                text.rstrip() + f"\n- [{rel}/]{link} — before working in {rel}/, which keeps its own memory\n", encoding="utf-8")
        self.say("append", str(parent / INDEX), f"a line for {rel}/")

    def ignore(self, mode):
        path = self.target / ".gitignore"
        text = read(path) if path.exists() else ""
        present = {line.strip().strip("/") for line in text.splitlines()}
        if mode == "shared" and "context" in present:
            self.say("CHECK", ".gitignore", "still ignores context: remove those lines to share memory")
        for comment, patterns in (IGNORE[mode], COMMON_IGNORE):
            missing = [p for p in patterns if p.strip("/") not in present]
            if missing:
                text = (text.rstrip() + "\n\n" if text.strip() else "") + "\n".join([comment, *missing]) + "\n"
                self.write(".gitignore", text)
                self.say("ignore", " ".join(missing))
        if mode == "private":
            tracked = git(self.target, "ls-files", "context", "CLAUDE.md", "AGENTS.md").splitlines()
            if tracked:
                self.say("CHECK", ".gitignore", f"git already tracks {len(tracked)} of these files, so they are still committed")


def main():
    options = optional_notes()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("dir", type=Path, nargs="?", help="the project's folder (created if missing)")
    parser.add_argument("--memory", choices=["private", "shared"],
                        help="whether git ignores memory or commits it. Needed once in a git project")
    parser.add_argument("--with", dest="notes", nargs="+", choices=list(options), default=[], metavar="NOTE",
                        help="optional notes to add: " + ", ".join(options))
    parser.add_argument("--name", help="project name (default: the folder's name)")
    parser.add_argument("--list", action="store_true", help="list the optional notes")
    parser.add_argument("--update", action="store_true", help=f"only refresh {CHECKER}")
    parser.add_argument("--dry-run", action="store_true", help="change nothing")
    args = parser.parse_args()

    if args.list:
        for name, path in options.items():
            print(f"{name:<20} {hook(path)}")
        return 0
    if not args.dir:
        parser.error("name the project's folder")
    target = args.dir.expanduser().resolve()
    if target.exists() and not target.is_dir():
        parser.error(f"{target} is not a folder")
    setup = Setup(target, args.name or target.name, args.dry_run)

    if args.update:
        if not (target / CHECKER).exists():
            parser.error(f"{target} has no {CHECKER}; run without --update first")
        same = read(target / CHECKER) == read(TEMPLATE / CHECKER)
        if not same:
            setup.write(CHECKER, read(TEMPLATE / CHECKER))
        setup.say("current" if same else "update", CHECKER)
        return 0

    had_memory = (target / INDEX).exists()
    uses_git = bool(args.memory or repository(target))
    if uses_git and not args.memory and not had_memory:
        parser.error("this folder is in a git repository: ask whether memory should be committed, "
                     "then pass --memory shared or --memory private")

    print(f"{target}" + (" (dry run)" if args.dry_run else ""))
    parent = find_parent(target)
    claude = setup.template("CLAUDE.md")
    if parent:
        claude += PARENT.format(up="/".join([".."] * len(target.relative_to(parent).parts)))
    setup.copy("CLAUDE.md", claude)
    setup.copy("AGENTS.md", setup.template("AGENTS.md"))
    for source in sorted((TEMPLATE / "context").iterdir()):
        if source.suffix in (".md", ".py") and source.name != "MEMORY.md":
            setup.copy(f"context/{source.name}", setup.template(f"context/{source.name}"))
    notes = (sorted(GIT_NOTES.glob("*.md")) if uses_git else []) + [options[n] for n in dict.fromkeys(args.notes)]
    for note in notes:
        setup.copy(f"context/{note.name}", read(note))

    if "CLAUDE.md" not in setup.created:
        setup.join_claude_md(claude)
    if "AGENTS.md" not in setup.created and "CLAUDE.md" not in read(target / "AGENTS.md"):
        setup.say("CHECK", "AGENTS.md", "doesn't mention CLAUDE.md: move its instructions there and point to it")
    setup.index(notes)
    if args.memory:
        setup.ignore(args.memory)
    if parent:
        if args.memory == "private" and not git(parent, "check-ignore", "context"):
            setup.say("CHECK", INDEX, "the parent's index is committed, so it doesn't list this private folder")
        else:
            setup.link_from(parent)
    if args.dry_run:
        return 0

    stamp = [str(target / rel) for rel in setup.created if rel.startswith("context/") and rel.endswith(".md")]
    if stamp:
        subprocess.run([sys.executable, str(target / CHECKER), "--touch", *stamp], check=True, stdout=subprocess.DEVNULL)
    todo = [rel for rel in setup.created if rel.endswith(".md") and "TODO:" in read(target / rel)]
    if todo:
        print("Fill in the TODO lines in " + " and ".join(todo) + ".")
    return 0


if __name__ == "__main__":
    sys.exit(main())
