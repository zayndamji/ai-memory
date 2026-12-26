---
name: template-design
description: Read before changing setup.py, check_memory.py, SETUP.md or what goes in template/ and options/. The design choices and why
metadata:
  type: project
  updated: 2026-12-26T06:46:02Z
  covers: [setup.py, SETUP.md, template/context/check_memory.py, template/CLAUDE.md, options]
---

- **Copies, not links or a plugin.** A project must work alone: on another machine, for a collaborator, and with agents other than Claude Code. The cost is that a template change doesn't reach existing projects.
- **`--update` replaces only the scripts,** and lists the notes that differ. Projects tune their notes, so those belong to the project after setup, and the script can't tell tuning from an old version.
- **The agent asks, the script copies.** `SETUP.md` holds the questions, because the right suggestion depends on what the agent sees. `setup.py` stays free of prompts so it can be tested and run by hand.
- **`setup.py` stops if a git project has no `--memory` choice.** Committing personal notes to a public repository can't be undone, and private notes have no backup, so neither is a safe silent default. A project that already has `context/MEMORY.md` keeps its choice.
- **Shared and private use the same files.** The only difference is `.gitignore`, so a project can switch by editing it.
- **The ignore patterns have no trailing slash** (`/context`), so they also match a link to `context` in a worktree.
- **`check_memory.py` compares file contents for local memory,** because git has no record of when the memory changed, and pulls and branch switches change modification times without changing content. `context/.confirmed.json` holds the hashes. It is per machine, so shared projects ignore it.
- **The backup is a second git history over the same folder,** not a repository inside `context/`, because `CLAUDE.md` and folders such as `docs/` sit outside it. It checks before each upload that nobody can read the repository without a login, and it never force-pushes.
- **`CLAUDE.md` holds only what every session needs,** since it is loaded each time. Rules for writing memory live in the guidelines note.
- **A subfolder links to a parent's memory only inside the same repository** (or when neither has one). A separate repository nested in the folder may be public, so it must not name its parent.
- **Personal preferences are suggestions with alternatives** in `options/workspace.md`. `setup.py` writes them only when `--workspace` is given.
