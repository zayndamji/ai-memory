#!/usr/bin/env python3
"""Give a project the agent context system. SETUP.md has the questions to ask first.

  python3 setup.py --list                              # the optional notes and workspace choices
  python3 setup.py DIR                                 # a folder without git
  python3 setup.py DIR --memory private                # git project, memory never committed
  python3 setup.py DIR --memory shared --with ranges   # memory committed, plus an optional note
  python3 setup.py DIR --workspace commit=ask          # also write the personal preferences
  python3 setup.py DIR --update                        # refresh the scripts, list notes that differ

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
WORKSPACE = ROOT / "options/workspace.md"
CHECKER = "context/check_memory.py"
WORKSPACE_NOTE = "context/workspace-specific-memory.md"
SCRIPTS = {CHECKER: TEMPLATE / CHECKER, "context/backup_memory.py": ROOT / "options/backup/backup_memory.py"}
OLD_NAMES = {"feedback-testing.md": "testing-guidelines.md", "feedback-issue-tracker.md": "issue-tracker.md"}
INDEX = "context/MEMORY.md"
IGNORE = {
    "shared": ("# Workspace-specific agent memory, kept per machine",
               ["/context/workspace-specific-memory.md", "/context/.confirmed.json"]),
    "private": ("# Agent memory and instructions stay in this checkout",
                ["/context", "/CLAUDE.md", "/AGENTS.md"]),
}
COMMON_IGNORE = ("# Each person's Claude Code settings, and agent worktrees",
                 [".claude/settings.local.json", ".claude/worktrees/"])
BACKUP_IGNORE = ("# History of the separate memory backup", ["/.ai-memory-backup"])
WORKSPACE_HEAD = """---
name: workspace-specific-memory
description: Read right after CLAUDE.md. Instructions for this workspace only, not shared
metadata:
  type: feedback
  updated: 2026-01-01T00:00:00Z
  covers: []
---
"""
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


def workspace_choices():
    """[(heading, git only, key, choice, is default, text)] from options/workspace.md."""
    found, heading = [], ""
    for line in read(WORKSPACE).splitlines():
        if line.startswith("## "):
            heading = line[3:]
        elif m := re.match(r"- `([\w-]+)=([\w-]+)`( \(default\))? (.*)", line):
            found.append((heading.removesuffix(" (git)"), heading.endswith(" (git)"), m[1], m[2], bool(m[3]), m[4]))
    return found


def workspace_text(picks, uses_git):
    """The workspace note: defaults, with the KEY=CHOICE picks applied."""
    text, last = WORKSPACE_HEAD, ""
    for heading, git_only, key, choice, default, line in workspace_choices():
        if (git_only and not uses_git) or not (picks[key] == choice if key in picks else default):
            continue
        text += (f"\n## {heading}\n\n" if heading != last else "") + f"- {line}\n"
        last = heading
    return text


def comparable(text):
    return re.sub(r"^  updated: .*$", "", text, flags=re.M).strip()


def note_title(note):
    title = note.stem.removeprefix("feedback-").replace("-", " ").capitalize()
    return re.sub(r"\bUi\b", "UI", title)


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
        old = OLD_NAMES.get(Path(rel).name)
        if (self.target / rel).exists():
            self.say("keep", rel, "already exists")
        elif old and (self.target / "context" / old).exists():
            self.say("keep", f"context/{old}", f"the older name of {rel}")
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
            when = hook(note).removeprefix("Read ")
            lines.append(f"- [{note_title(note)}]({note.name}) — {when}")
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

    def update(self):
        """Refresh the scripts, and list notes that differ from this version."""
        for rel, source in SCRIPTS.items():
            if (self.target / rel).exists():
                same = read(self.target / rel) == read(source)
                if not same:
                    self.write(rel, read(source))
                self.say("current" if same else "update", rel)
        sources = [p for p in (TEMPLATE / "context").glob("*.md") if p.name not in ("MEMORY.md", "goals.md")]
        differ = []
        for source in sorted([*sources, *GIT_NOTES.glob("*.md"), *NOTES.glob("*.md")], key=lambda p: p.name):
            names = [source.name, OLD_NAMES.get(source.name, source.name)]
            mine = next((p for n in names if (p := self.target / "context" / n).exists()), None)
            if mine and comparable(read(mine)) != comparable(read(source)):
                differ.append((f"context/{mine.name}", source))
        claude = self.target / "CLAUDE.md"
        section = self.template("CLAUDE.md")
        if claude.exists() and section[section.index("## Memory"):].strip() not in read(claude):
            differ.append(("CLAUDE.md", TEMPLATE / "CLAUDE.md"))
        for rel, source in differ:
            self.say("differs", rel, f"compare with {source}")
        if differ:
            print("Nothing above marked \"differs\" was changed. The project may have tuned it on purpose: merge what is useful.")

    def ignore(self, mode, private_paths, backup):
        path = self.target / ".gitignore"
        text = read(path) if path.exists() else ""
        present = {line.strip().strip("/") for line in text.splitlines()}
        if mode == "shared" and "context" in present:
            self.say("CHECK", ".gitignore", "still ignores context: remove those lines to share memory")
        groups = [IGNORE[mode], COMMON_IGNORE] if mode else []
        if private_paths:
            groups.append(("# Private, kept in this checkout", [f"/{p}" for p in private_paths]))
        if backup:
            groups.append(BACKUP_IGNORE)
        for comment, patterns in groups:
            missing = [p for p in patterns if p.strip("/") not in present]
            if missing:
                text = (text.rstrip() + "\n\n" if text.strip() else "") + "\n".join([comment, *missing]) + "\n"
                self.write(".gitignore", text)
                self.say("ignore", " ".join(missing))
        private = (["context", "CLAUDE.md", "AGENTS.md"] if mode == "private" else []) + private_paths
        tracked = git(self.target, "ls-files", "--", *private).splitlines() if private else []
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
    parser.add_argument("--workspace", nargs="*", metavar="KEY=CHOICE",
                        help="write the personal preferences: the defaults in options/workspace.md, plus these")
    parser.add_argument("--also-private", nargs="+", default=[], metavar="PATH",
                        help="more files or folders in the project for git to ignore, such as docs")
    parser.add_argument("--backup", action="store_true",
                        help="add context/backup_memory.py, which copies private memory to its own repository")
    parser.add_argument("--name", help="project name (default: the folder's name)")
    parser.add_argument("--list", action="store_true", help="list the optional notes and workspace choices")
    parser.add_argument("--update", action="store_true", help="only refresh the scripts, and list notes that differ from this version")
    parser.add_argument("--dry-run", action="store_true", help="change nothing")
    args = parser.parse_args()

    if args.list:
        for name, path in options.items():
            print(f"{name:<20} {hook(path)}")
        print("\nWorkspace choices (* is the default):")
        for *_, key, choice, default, text in workspace_choices():
            print(f"{'*' if default else ' '} {key + '=' + choice:<24} {text}")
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
        setup.update()
        return 0

    had_memory = (target / INDEX).exists()
    uses_git = bool(args.memory or repository(target))
    if uses_git and not args.memory and not had_memory:
        parser.error("this folder is in a git repository: ask whether memory should be committed, "
                     "then pass --memory shared or --memory private")

    picks = dict(p.partition("=")[::2] for p in args.workspace or [])
    allowed = {(key, choice) for _, _, key, choice, _, _ in workspace_choices()}
    for key, choice in picks.items():
        if (key, choice) not in allowed and not (choice == "none" and key in {k for k, _ in allowed}):
            parser.error(f"unknown workspace choice {key}={choice}; see --list")
    private_paths = []
    for path in args.also_private:
        inside = (target / path).resolve()
        if target not in inside.parents:
            parser.error(f"--also-private {path} is not inside {target}")
        private_paths.append(inside.relative_to(target).as_posix())
    if args.backup and uses_git and args.memory != "private" and not git(target, "check-ignore", "context"):
        parser.error("--backup is for memory that git ignores: this project's memory is committed with it")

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
    if args.workspace is not None:
        setup.copy(WORKSPACE_NOTE, workspace_text(picks, uses_git))
    if args.backup:
        setup.copy("context/backup_memory.py", read(SCRIPTS["context/backup_memory.py"]))

    if "CLAUDE.md" not in setup.created:
        setup.join_claude_md(claude)
    if "AGENTS.md" not in setup.created and "CLAUDE.md" not in read(target / "AGENTS.md"):
        setup.say("CHECK", "AGENTS.md", "doesn't mention CLAUDE.md: move its instructions there and point to it")
    setup.index(notes)
    if uses_git and (args.memory or private_paths or args.backup):
        setup.ignore(args.memory, private_paths, args.backup)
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
    if args.backup:
        also = f" --also {' '.join(private_paths)}" if private_paths else ""
        print(f"Once the notes are filled in, start the backup: python3 context/backup_memory.py --to PRIVATE_REPO{also}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
