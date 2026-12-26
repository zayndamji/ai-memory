---
name: template-design
description: Read before changing setup.py, check_memory.py, SETUP.md or what goes in template/ and options/. The design choices and why
metadata:
  type: project
  updated: 2026-12-26T06:33:20Z
  covers: [setup.py, SETUP.md, template/context/check_memory.py, template/CLAUDE.md, options]
---

- **Copies, not links or a plugin.** A project must work alone: on another machine, for a collaborator, and with agents other than Claude Code. The cost is that a template change doesn't reach existing projects.
- **`--update` replaces only `check_memory.py`.** Projects tune their guidelines and git rules, so those belong to the project after setup.
- **The agent asks, the script copies.** `SETUP.md` holds the questions, because the right suggestion depends on what the agent sees. `setup.py` stays free of prompts so it can be tested and run by hand.
- **`setup.py` stops if a git project has no `--memory` choice.** Committing personal notes to a public repository can't be undone, and private notes have no backup, so neither is a safe silent default. A project that already has `context/MEMORY.md` keeps its choice.
- **Shared and private use the same files.** The only difference is `.gitignore`, so a project can switch by editing it.
- **The ignore patterns have no trailing slash** (`/context`), so they also match a link to `context` in a worktree.
- **`check_memory.py` uses file modification times for local memory,** because git has no record of when the memory changed. A commit made after confirming a memory therefore doesn't flag it. A branch switch or a fresh copy of the files can.
- **A subfolder links to a parent's memory only inside the same repository** (or when neither has one). A separate repository nested in the folder may be public, so it must not name its parent.
- **Personal preferences are suggestions with alternatives** in `options/workspace.md`, never defaults.
