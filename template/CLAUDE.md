# CLAUDE.md

## Project

TODO: two or three sentences on what {{name}} is and who it is for, then any rule that applies to every task (what must never be committed, what must always be tested). Goals and status go in `context/goals.md`.

## Memory

Use the `context/` folder next to this file for **all** memory in this project, even when a session starts in a subfolder. Do not use the default per-user memory directory (e.g. `~/.claude/projects/.../memory/`). Paths and commands below are relative to the folder this file is in.

At the start of a session:
1. Read `context/workspace-specific-memory.md` if it exists. It holds one person's preferences on this machine, is never committed, and overrides shared instructions.
2. Read `context/MEMORY.md`, the index, then the memories your task needs.
3. Run `python3 context/check_memory.py`. If it lists a memory your task relies on, read the files that memory covers instead of trusting it.

When you learn something a future session needs, or change something a memory covers, update memory as part of the same work. Read `context/readme-and-memory-guidelines.md` first: it says what to write, where it goes, and how to confirm and back it up. Never store secrets or credentials in memory.
