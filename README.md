# ai-memory

A template that gives a project a memory AI agents can share: instructions, an indexed folder of short notes, and a script that says which notes are out of date. An agent asks how you want to work, then copies it into your project, which needs nothing from this repository afterwards.

> **AI agents:** if you were given this repository's link and asked to set it up for a project, follow [SETUP.md](SETUP.md). It starts with how to get the files.

## What it does

- Keeps what agents learn about a project in its own `context/` folder, one topic per file.
- Works with any agent that reads `CLAUDE.md` or `AGENTS.md`.
- Works with git, with GitHub, or in a plain folder. Memory can be committed or kept out of git.
- Works from any subfolder, and a subfolder can have its own memory linked to its parent's.
- Separates project memory from one person's preferences and machine facts.
- Flags notes whose files changed after the note was last confirmed.

## How it works

- `AGENTS.md` points to `CLAUDE.md`, which tells the agent how to use `context/`.
- The agent reads `context/MEMORY.md`, an index whose lines say when each note matters, then opens only the notes its task needs.
- `context/workspace-specific-memory.md` holds your own preferences. It is never committed, and it overrides the rest.
- Each note lists the files it `covers`. `context/check_memory.py` compares them with the note's `updated` time.

## Set up a project

Open a new or existing project in your agent and give it this repository's link:

> Implement the system shown in https://github.com/zayndamji/ai-memory for our project.

The agent asks about the project, git, your preferences and optional notes, with a suggestion for each. To do it by hand (Python 3.9 or later):

```bash
git clone https://github.com/zayndamji/ai-memory
cd ai-memory
python3 setup.py ~/path/to/project --memory private --with ui-design
```

| Option | What it does |
| --- | --- |
| `--memory private` | Git ignores memory and instructions. Right for public repositories |
| `--memory shared` | Commits them. Right for a private repository, a team or several machines |
| `--with NOTE ...` | Adds optional notes. `--list` shows them |
| `--name NAME` | Uses this project name instead of the folder's |
| `--dry-run` | Prints what would change |
| `--update` | Only replaces `context/check_memory.py` with this version |

Leave out `--memory` for a folder without git. Existing files are kept, and an existing `CLAUDE.md` or `MEMORY.md` gets the missing parts added. Lines marked `CHECK` need merging by hand. Run it again after `git init`, or to add notes.

Private memory exists only in your project folder, so back that folder up. Shared memory is readable by everyone with access to the repository, so keep secrets and personal details out of it.

## Repository layout

| Path | What it is |
| --- | --- |
| `SETUP.md` | What an agent asks and does to set up a project |
| `setup.py` | Copies the files and updates `.gitignore` |
| `template/` | The files every project gets |
| `options/git/` | Notes added when the project uses git |
| `options/notes/` | Notes to choose from |
| `options/workspace.md` | Suggested personal preferences |
| `tests/` | `python3 -m unittest discover tests` |
| `CLAUDE.md`, `context/` | This repository's own instructions and memory, made with the template |
