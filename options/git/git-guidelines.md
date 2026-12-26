---
name: git-guidelines
description: Read whenever using git in any way, such as committing, merging, rebasing, or reviewing or opening a pull request
metadata:
  type: feedback
  updated: 2026-12-25T00:00:00Z
  covers: []
---

**Committing:** each commit that changes code also updates the memories that cover it (their `covers`) and the README if affected. Run `python3 context/check_memory.py --touch FILE` for each memory edited ([[readme-and-memory-guidelines]]). If git ignores `context/`, update memory but never commit it. Commit style, branches and pushing: `context/workspace-specific-memory.md` if it exists; otherwise ask before the first commit and before every push.

**Pull requests and merges:** don't stop at the git diff or at textual conflicts. Read the changed code on both sides and look for where their intent conflicts, even where git merges cleanly:
- a function, message, data format or setting whose meaning, units, defaults or arguments changed on one side, still used the old way on the other;
- an assumption one side relies on that the other changed (a schema, a timezone, a timing, which process owns a write);
- the same behavior changed in two places in different ways, or something removed on one side that the other now depends on;
- memories, README and tests that describe one side's version and are now wrong.
After merging, run the tests.

Never lose untracked files: [[feedback-untracked-files]].
