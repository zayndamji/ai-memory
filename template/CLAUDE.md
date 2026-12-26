# CLAUDE.md

## Project

TODO: two or three sentences on what {{name}} is and who it is for, then any rule that applies to every task (what must never be committed, what must always be tested). Goals and status go in `context/goals.md`.

## Memory

Use the `context/` folder next to this file for **all** memory in this project, even when a session starts in a subfolder. Do not use the default per-user memory directory (e.g. `~/.claude/projects/.../memory/`). Paths and commands below are relative to the folder this file is in.

- Store each memory as its own Markdown file in `context/`.
- Keep the memory index at `context/MEMORY.md` (one line per memory: `- [Title](file.md) — short hook`). This replaces the `MEMORY.md` index that would normally be kept internally.
- Read `context/MEMORY.md` at the start of a session, then the memories your task needs. Update it whenever you add, rename or remove a memory file.
- Never store secrets or credentials in memory.

### Workspace-specific memory

`context/workspace-specific-memory.md` holds memory for this workspace only (one person's copy on one machine). It is optional and never committed. If it exists, read it right after this file, before `context/MEMORY.md`, and follow it; it overrides shared instructions where they conflict. Add workspace-only facts or preferences there, not in a shared memory, and don't list it in `context/MEMORY.md`.

### Updating memory and the README

Full rules: `context/readme-and-memory-guidelines.md` (read it before editing either).
- Memories are short, current facts and instructions: the final state and findings worth keeping, not the history of changes. Each `description` says when to read it. Each fact lives in one memory; others link to it with `[[name]]`. Dates are absolute.
- Each memory's front matter has `metadata.updated` (UTC only, `2026-10-26T21:30:00Z`, never written by hand) and `metadata.covers` (project paths or globs it describes; `[]` for things outside the project).
- Before relying on a memory, run `python3 context/check_memory.py` once per session. It prints "All memory current" when nothing needs checking. Act only on listed memories your task relies on: read their covered files instead of trusting them, fix them if the task touches that topic, and leave unrelated ones alone.
- After editing a memory, or confirming a listed one is still right, run `python3 context/check_memory.py --touch FILE`.
- When you change something a memory covers, update that memory, and the README if it's affected, as part of the same work. In a git repository that means the same commit, unless git ignores `context/`: then update memory but never commit it.
