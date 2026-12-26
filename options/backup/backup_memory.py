#!/usr/bin/env python3
"""Back up private memory to a separate private git repository.

  python3 context/backup_memory.py --to git@github.com:me/my-app-memory.git   # first time
  python3 context/backup_memory.py --to ~/Backups/my-app-memory.git --also docs
  python3 context/backup_memory.py                                            # after changing memory

It commits context/, CLAUDE.md, AGENTS.md and any --also paths, and pushes them.
The project's own repository isn't touched: the history is kept in
.ai-memory-backup/, which must be gitignored there. A local folder is created if
it doesn't exist. Use one backup repository per project. To restore, clone the
backup and copy its files into the project.

It never force-pushes, and refuses a repository that anyone can read.
From the ai-memory template. Plain Python 3 and git.
"""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).absolute().parents[1]
STORE = REPO / ".ai-memory-backup"
PATHS = ["context", "CLAUDE.md", "AGENTS.md"]
SKIP = [f":(exclude,glob)**/{p}" for p in (".DS_Store", "__pycache__/**", "node_modules/**", ".env", ".env.*")]


def run(*command, **env):
    return subprocess.run(command, cwd=REPO, capture_output=True, encoding="utf-8",
                          env={**os.environ, "GIT_TERMINAL_PROMPT": "0", **env})


def store(*args):
    """Run git on the backup's history, with the project's folder as its files."""
    return run("git", "-c", f"core.hooksPath={os.devnull}", "--git-dir", str(STORE), "--work-tree", str(REPO), *args)


def need(result):
    if result.returncode:
        sys.exit(f"Backup failed: {(result.stderr or result.stdout).strip()}")
    return result.stdout.strip()


def is_url(to):
    return "://" in to or bool(re.match(r"[^/\\]{2,}:", to))


def anyone_can_read(url):
    """True when the repository answers without any login."""
    https = re.sub(r"^(?:ssh://)?(?:[^@/]+@)?([^:/]+)[:/](?!/)", r"https://\1/", url) if not url.startswith("http") else url
    if not https.startswith("http"):
        return False
    return run("git", "-c", "credential.helper=", "-c", "core.askPass=", "ls-remote", https,
               GIT_ASKPASS="", SSH_ASKPASS="").returncode == 0


def connect(to, also):
    if not is_url(to):
        folder = Path(to).expanduser().absolute()
        if folder == REPO or REPO in folder.parents:
            sys.exit("Choose a place outside the project: a backup inside it is lost with it.")
        if folder.exists() and any(folder.iterdir()) and run("git", "-C", str(folder), "rev-parse", "--git-dir").returncode:
            sys.exit(f"{folder} has files that aren't a git repository. Choose an empty or new folder.")
        if not folder.exists() or not any(folder.iterdir()):
            need(run("git", "init", "-q", "--bare", str(folder)))
            need(run("git", "-C", str(folder), "symbolic-ref", "HEAD", "refs/heads/main"))
        to = str(folder)
    if to.removesuffix(".git") in [url.removesuffix(".git") for url in run("git", "remote", "-v").stdout.split()]:
        sys.exit("That is the project's own repository. Use a separate private one.")
    if is_url(to) and anyone_can_read(to):
        sys.exit("Anyone can read that repository. Make it private first.")
    if not STORE.exists():
        need(run("git", "init", "-q", "--bare", str(STORE)))
        need(store("symbolic-ref", "HEAD", "refs/heads/main"))
    known = store("remote").stdout.split()
    need(store("remote", "set-url" if "origin" in known else "add", "origin", to))
    for path in also:
        if not (REPO / path).exists():
            sys.exit(f"{path} doesn't exist in {REPO}")
        if path not in store("config", "--get-all", "backup.also").stdout.splitlines():
            need(store("config", "--add", "backup.also", path))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--to", metavar="REPO", help="private repository link, or a folder outside the project")
    parser.add_argument("--also", nargs="+", default=[], metavar="PATH", help="more private paths to back up")
    args = parser.parse_args()

    if (REPO / "context").is_symlink():
        sys.exit("context/ is a link here. Run this in the main checkout.")
    in_git = run("git", "rev-parse", "--is-inside-work-tree").stdout.strip() == "true"
    if in_git and run("git", "check-ignore", "-q", STORE.name).returncode:
        sys.exit(f"Add /{STORE.name} to .gitignore first, so the project never commits it.")
    if args.to:
        connect(args.to, [p.strip("/") for p in args.also])
    elif args.also or not STORE.exists():
        sys.exit("Say where to back up with --to. See --help.")

    url = need(store("remote", "get-url", "origin"))
    if not args.to and is_url(url) and anyone_can_read(url):
        sys.exit("Anyone can read the backup repository now. Make it private first.")
    paths = [p for p in PATHS + store("config", "--get-all", "backup.also").stdout.splitlines()
             if (REPO / p).exists() or store("ls-files", "--", p).stdout]
    need(store("add", "-A", "-f", "--", *paths, *SKIP))
    if store("diff", "--cached", "--quiet").returncode:
        need(store("commit", "-q", "-m", "back up memory"))
    pushed = store("push", "-q", "origin", "HEAD:refs/heads/main")
    if pushed.returncode:
        sys.exit(f"Saved in {STORE.name}/ but not uploaded: {pushed.stderr.strip()}")
    print(f"Backed up {', '.join(paths)} to {url}")


if __name__ == "__main__":
    main()
