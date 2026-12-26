---
name: feedback-untracked-files
description: Read before deleting files, cleaning a checkout, or removing a worktree or branch. Never lose untracked or ignored files
metadata:
  type: feedback
  updated: 2026-12-25T00:00:00Z
  covers: []
---

Never delete untracked files by accident, in the main checkout or a worktree. Before anything that removes files (removing a worktree, switching or deleting a branch, resetting), list what isn't committed: `git status --short --ignored`. Keep or move anything that isn't build output, and ask when unsure.
- No `git clean`, `git worktree remove --force`, `git reset --hard`, `git checkout -- .` or `rm -rf` on a checkout unless the maintainer asks for that exact command.
- Ignored files count too: `git worktree remove` deletes them without asking, and they can hold things that exist nowhere else (`context/workspace-specific-memory.md`, `.env`, `local/`, and all of `context/` when it is gitignored).
- Delete only files you made yourself in this session and have checked are copies or build output, and say which.

A new worktree doesn't get ignored files. Link the memory in from the main checkout:
- `context/` is committed: `ln -s <main checkout>/context/workspace-specific-memory.md <worktree>/context/`
- `context/` is gitignored: link `context`, `CLAUDE.md` and `AGENTS.md` into the worktree the same way.

Removing a link leaves the main checkout's file.
