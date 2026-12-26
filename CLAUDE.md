# CLAUDE.md

## Project

ai-memory is a generic template that gives any project an agent context system. An agent follows `SETUP.md` to interview the person, and `setup.py` copies the files.

- If someone in another project asked you to set it up with this repository, follow `SETUP.md`. The rest of this file is for working on ai-memory itself.
- `template/` and `options/` are the product. The `CLAUDE.md`, `AGENTS.md` and `context/` at the root are this repository's own copy: edit the product first, then make the same edit in the root copy.
- The product stays generic: no project names, people, emails or home folder paths. This repository's own link is the exception. A personal preference goes in `options/` as a suggestion, never in `template/`.
- People use this by giving an agent only the repository's GitHub link, so `README.md` must send agents to `SETUP.md`, and `SETUP.md` must assume nothing else.
- Everything must work with and without git, with and without a remote, and in a subfolder.
- Run `python3 -m unittest discover tests` after any change. Read `context/template-design.md` before changing how setup or the template works.

## Memory

Use the `context/` folder next to this file for **all** memory in this project, even when a session starts in a subfolder. Do not use the default per-user memory directory (e.g. `~/.claude/projects/.../memory/`). Paths and commands below are relative to the folder this file is in.

At the start of a session:
1. Read `context/workspace-specific-memory.md` if it exists. It holds one person's preferences on this machine, is never committed, and overrides shared instructions.
2. Read `context/MEMORY.md`, the index, then the memories your task needs.
3. Run `python3 context/check_memory.py`. If it lists a memory your task relies on, read the files that memory covers instead of trusting it.

When you learn something a future session needs, or change something a memory covers, update memory as part of the same work. Read `context/readme-and-memory-guidelines.md` first: it says what to write, where it goes, and how to confirm and back it up. Never store secrets or credentials in memory.
