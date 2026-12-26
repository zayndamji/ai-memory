#!/usr/bin/env python3
"""Find memories in context/ that may be out of date. Times are UTC only.

Each memory's front matter says when it was last confirmed true and what it
describes:

  metadata:
    type: reference
    updated: 2026-10-26T21:30:00Z        # UTC, written by this script, never by hand
    covers: [src/server.py, src/worlds/*.xml]

A memory is flagged when something it covers changed after its `updated` time.
How that is decided depends on whether git tracks the memory:

- committed memory: a later commit changed a covered file but not the memory,
  or a covered file has uncommitted changes while the memory has none;
- local memory (git ignores it, or the project isn't in a git repository):
  a covered file's content differs from when the memory was last confirmed.
  --touch records the contents in context/.confirmed.json, which stays on this
  machine. A memory with no record yet is judged by modification times once.

Memories in folders inside context/ count too. The project may be a subfolder of
a larger repository. A memory is also flagged when a path in `covers` matches nothing. It prints
"All memory current" when none are flagged.

  python3 context/check_memory.py               # once per session, before relying on a memory
  python3 context/check_memory.py --touch FILE  # after editing a memory, or confirming it's right
  python3 context/check_memory.py --pre-commit  # for an optional git pre-commit hook: stamps
                                                # `updated` on memories in the commit and warns
                                                # about covered files committed without them
See context/readme-and-memory-guidelines.md.

Plain Python 3, and git where there is a repository. No other dependencies.
This file comes from the ai-memory template, whose setup.py --update refreshes it.
"""

import argparse
import datetime
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).absolute().parents[1]   # not resolve(): context/ may be a link in a worktree
CONTEXT = REPO / "context"
RECORD = CONTEXT / ".confirmed.json"
GENERATED = {".git", ".DS_Store", "__pycache__", "node_modules", ".venv", "dist", "build"}
UTC = datetime.timezone.utc
STAMP = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")   # the only accepted form


def git(*args):
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, encoding="utf-8").stdout


def now():
    return datetime.datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def front_matter(path):
    """(updated as a UTC datetime, or an error string; covers list or None) of one memory."""
    text = path.read_text(encoding="utf-8")
    head = text.split("---", 2)[1] if text.startswith("---") else ""
    updated = re.search(r"^\s*updated:\s*(\S+)", head, re.M)
    covers = re.search(r"^\s*covers:\s*\[(.*)\]", head, re.M)
    paths = [p.strip() for p in covers.group(1).split(",") if p.strip()] if covers else None
    if not updated:
        return "no `updated`", paths
    if not STAMP.match(updated.group(1)):
        return f"`updated: {updated.group(1)}` isn't UTC in the form 2026-10-26T21:30:00Z", paths
    return datetime.datetime.strptime(updated.group(1), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC), paths


def specs(covers):
    return [f":(glob){p}" for p in covers]


def commits_touching(pathspecs, *options):
    """(hash, UTC commit time, subject) of commits that changed these paths, newest first."""
    out = git("log", *options, "--format=%H%x09%ct%x09%s", "--", *pathspecs)
    return [(h, datetime.datetime.fromtimestamp(int(t), UTC), s)
            for h, t, s in (line.split("\t", 2) for line in out.splitlines())]


def dirty(pathspecs):
    """Files with uncommitted changes (new files included) among these paths."""
    out = git("status", "--porcelain", "-z", "--no-renames", "--untracked-files=all", "--", *pathspecs)
    return [entry[3:] for entry in out.split("\0") if entry]


def is_local(rel):
    """True when git doesn't track this memory: it is ignored, or there is no repository."""
    if git("rev-parse", "--is-inside-work-tree").strip() != "true":
        return True
    return bool(git("check-ignore", "context").strip() or git("check-ignore", rel).strip())


def matches(pattern):
    """Files on disk that one `covers` entry names; a folder means everything in it."""
    found = []
    for path in REPO.glob(pattern.rstrip("/")):
        inside = path.rglob("*") if path.is_dir() else [path]
        found += [f for f in inside if f.is_file() and not GENERATED & set(f.relative_to(path).parts)]
    return found


def modified(path):
    """When a file last changed on disk, in whole seconds like `updated`."""
    return datetime.datetime.fromtimestamp(int(path.stat().st_mtime), UTC)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def covered(covers):
    """{path in the project: file} for everything these `covers` entries name."""
    return {f.relative_to(REPO).as_posix(): f for p in covers for f in matches(p)}


def load_record():
    """{memory: {covered file: [modification time, content hash]}} as last confirmed."""
    try:
        return json.loads(RECORD.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def confirm(rel, covers):
    """Record what a local memory's covered files contain now."""
    record = {name: files for name, files in load_record().items() if (REPO / name).exists()}
    record[rel] = {name: [f.stat().st_mtime_ns, digest(f)] for name, f in covered(covers).items()}
    try:
        RECORD.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    except OSError:   # a read-only checkout can still be checked
        pass


def changed_since_confirmed(files, known):
    """Reasons from comparing covered files with their record. Hashes only files whose time moved."""
    changed = [name for name, f in files.items() if name not in known
               or (f.stat().st_mtime_ns != known[name][0] and digest(f) != known[name][1])]
    gone = [name for name in known if name not in files]
    return (["changed since: " + listed(changed)] if changed else []) + (["deleted: " + listed(gone)] if gone else [])


def listed(names):
    names = sorted(set(names))
    return ", ".join(names[:4]) + (f" and {len(names) - 4} more" if len(names) > 4 else "")


def commit_reason(h, when, subject):
    return f"commit {h[:7]} ({when:%Y-%m-%dT%H:%MZ}) \"{subject}\""


def memories():
    return [p for p in sorted(CONTEXT.rglob("*.md")) if p.name != "MEMORY.md"]


def check(memory):
    """Reasons this memory may be out of date; empty if it looks current."""
    updated, covers = front_matter(memory)
    if isinstance(updated, str):
        return [updated]
    if covers is None:
        return ["no `covers`"]
    if not covers:
        return []
    reasons = [f"`covers` names {p}, which matches nothing" for p in covers if not matches(p)]
    rel = memory.relative_to(REPO).as_posix()
    if is_local(rel):
        files, known = covered(covers), load_record().get(rel)
        if known is not None:
            return reasons + changed_since_confirmed(files, known)
        changed = [name for name, f in files.items() if modified(f) > updated]
        if changed:
            reasons.append("modified since: " + listed(changed))
        reasons += [commit_reason(*c) + " deleted covered files"
                    for c in commits_touching(specs(covers), "--diff-filter=D") if c[1] > updated]
        if not reasons:
            confirm(rel, covers)
        return reasons
    changed = dirty(specs(covers))
    if changed and not dirty([rel]):
        reasons.append("uncommitted changes to " + listed(changed))
    with_memory = {h for h, _, _ in commits_touching([rel])}
    for h, when, subject in commits_touching(specs(covers)):
        if when <= updated:
            break
        if h not in with_memory:
            reasons.append(commit_reason(h, when, subject))
    return reasons


def report(flagged):
    lines = ["Memories that may be out of date (what they cover changed after their `updated`, UTC):"]
    for memory, reasons in flagged:
        lines.append(f"- {memory.relative_to(REPO)}: " + "; ".join(reasons))
    lines.append("Only the ones your task relies on matter: read their covered files instead of "
                 "trusting them, fix them if the task touches that topic, and run "
                 "`python3 context/check_memory.py --touch FILE` after fixing or confirming one.")
    return "\n".join(lines)


def stamp(paths, when):
    for path in paths:
        text = path.read_text(encoding="utf-8")
        if re.search(r"^(\s*)updated:\s*\S+", text, re.M):
            text = re.sub(r"^(\s*)updated:\s*\S+", rf"\g<1>updated: {when}", text, count=1, flags=re.M)
        else:
            text = re.sub(r"^(\s*)type:(.*)$", rf"\g<0>\n\g<1>updated: {when}", text, count=1, flags=re.M)
        path.write_text(text, encoding="utf-8")


def pre_commit():
    staged = git("diff", "--cached", "--name-only", "--relative").splitlines()
    staged_memories = [REPO / p for p in staged
                       if p.startswith("context/") and p.endswith(".md") and Path(p).name != "MEMORY.md"
                       and (REPO / p).exists()]
    if staged_memories:
        stamp(staged_memories, now())
        git("add", *[str(p.relative_to(REPO)) for p in staged_memories])
    names = {str(m.relative_to(REPO)) for m in staged_memories}
    missing = []
    for memory in memories():
        rel = str(memory.relative_to(REPO))
        _, covers = front_matter(memory)
        if not covers or rel in names:
            continue
        hit = git("diff", "--cached", "--name-only", "--relative", "--", *specs(covers)).splitlines()
        if hit:
            missing.append(f"- {rel} covers {', '.join(hit[:3])}")
    if missing:
        print("check_memory: this commit changes files these memories describe, but not the "
              "memories (update them if they're now wrong):\n" + "\n".join(missing), file=sys.stderr)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--pre-commit", action="store_true")
    mode.add_argument("--touch", nargs="+", metavar="FILE", help="set updated to now (UTC)")
    args = parser.parse_args()
    if args.pre_commit:
        return pre_commit()
    if args.touch:
        when = now()
        stamp([Path(p) for p in args.touch], when)
        for path in args.touch:
            rel = (Path("context") / Path(path).resolve().relative_to(CONTEXT.resolve())).as_posix()
            covers = front_matter(REPO / rel)[1]
            if covers and is_local(rel):
                confirm(rel, covers)
        print(f"updated: {when}")
        return 0
    flagged = [(m, r) for m in memories() if (r := check(m))]
    print(report(flagged) if flagged else "All memory current")
    return 0


if __name__ == "__main__":
    sys.exit(main())
