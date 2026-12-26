# Setting up a project (instructions for agents)

Follow this when someone asks you to set up a project with this repository. The project is the folder they are working in, not this one. The person may have given you only a link to this repository. The choices below belong to the person: ask, suggest, and don't decide for them.

## 0. Get the files

Clone this repository to a temporary folder outside the project, so nothing of it ends up in the project. If you were given a local path instead of a link, use that folder and skip this step.

```bash
git clone --depth 1 https://github.com/zayndamji/ai-memory <temporary folder>/ai-memory
```

- `<this repo>` below means that folder. Read `setup.py` before you run it.
- Without git, download the repository as a ZIP from its page and unpack it there.
- If you can't run Python 3.9 or later, copy the files yourself: everything in `template/`, the notes in `options/git/` for a git project, and the chosen `options/notes/`. Replace `{{name}}`, add one line per note to `context/MEMORY.md`, and add the `.gitignore` lines listed under `IGNORE` in `setup.py`. The freshness check needs Python, so without it remove its instructions from `CLAUDE.md`.

## 1. Look before asking

- Does the project use git (`git rev-parse --show-toplevel`)? Is the project's folder the top of the repository or a subfolder?
- Does it have a remote (`git remote -v`)? Is it on GitHub, and is it public (`gh repo view --json visibility`, if `gh` is available)? Does `git shortlog -sn HEAD` show other contributors?
- Are there already a `CLAUDE.md`, `AGENTS.md`, `context/` or other agent instructions, here or in a folder above?
- What does the README or code say the project is?
- Run `python3 <this repo>/setup.py --list` for the optional notes.

## 2. Ask

Ask in one or two rounds, with your question tool if you have one. Skip what step 1 or the person already answered, and what doesn't apply. Give a suggestion with its reason for each question. If they say "use the defaults", use the suggestions and tell them what you chose.

**A. What is this project?** What it is for, who it is for, the first goal and how they will know it is done. Also any rule for every task: what must never be committed, what must always be checked.

**B. Should memory be synced with git?** Ask only if the project uses git or will soon.

| Choice | Suggest it when | Trade-off |
| --- | --- | --- |
| Shared: memory and instructions are committed | The repository is private, has several people, or is used on several machines | Everyone who can read the repository can read the notes, and history keeps them |
| Private: git ignores them | The repository is public or may become public, or the notes will be personal | They exist only in this folder, so they need another backup |

Without git there is nothing to choose: memory is ordinary files in the folder. If they want git but don't have it yet, ask before running `git init`.

**C. What belongs to the project, and what only to this person?** Shared memory is for everyone working on the project. Workspace-specific memory (`context/workspace-specific-memory.md`) is for one person on one machine, is never committed and overrides the shared rules. Suggest this split and let them move items:

| Shared | Workspace-specific |
| --- | --- |
| What the project is, goals, decisions and reasons | When to commit, message style, attribution |
| How to run, test and deploy it | Branch habits, when pushing is allowed |
| Design and writing rules | How to check and share work with this person |
| Known problems and findings | Spending limits for paid APIs and model calls |
| Rules a team agreed on, such as branch names | Local paths, tool versions, ports, machine problems |

With private memory or no git the split still helps: it lets them share the project part later.

**D. Which working preferences?** Offer the choices in `options/workspace.md` that apply: the commit and branch parts only with git, the remote part only with a remote. Ask at least when to commit, the message style, and when to push.

**E. Which optional notes?** Let them pick several from `--list`. Suggest `ui-design` for anything with a screen, `testing-guidelines` for code, `ranges` for measurements or research, `best-option-first` for open-ended building, and `issue-tracker` only if they track tasks in GitHub Issues or something similar.

**F. Do any subfolders need their own memory?** Suggest no unless a subfolder is a project of its own, such as one course in a study folder or one app in a monorepo. Otherwise the top folder's memory serves every subfolder.

## 3. Set it up

Run it with `--dry-run` first if the folder already has files, and show what would change.

```bash
python3 <this repo>/setup.py <project> --memory shared --with ui-design testing-guidelines
```

- Leave out `--memory` without git. Leave out `--with` if they chose none.
- For each subfolder from question F, run it again on that subfolder, after the top folder.
- Resolve every line marked `CHECK`. In an existing project, keep the instructions it already has: merge, don't replace. If they are in `AGENTS.md`, `.cursorrules` or another agent's file, move the shared ones to `CLAUDE.md` and leave a pointer, after asking.
- If the project already has notes or memory elsewhere, offer to move what is still true into `context/`.

Then write what the script can't know:
1. Replace the `TODO:` lines in `CLAUDE.md` and `context/goals.md` with the answers to A.
2. Write `context/workspace-specific-memory.md` from the answers to C and D, with the front matter below. Skip the file if they have no such preferences.
3. Put team-wide rules from C in `CLAUDE.md`, or in a note with a line in `context/MEMORY.md`.
4. Adjust the copied notes where the person's answers differ from them.

```markdown
---
name: workspace-specific-memory
description: Read right after CLAUDE.md. Instructions for this workspace only, not shared
metadata:
  type: feedback
  updated: 2026-01-01T00:00:00Z
  covers: []
---
```

## 4. Check and report

- Run `python3 context/check_memory.py --touch` on the notes you wrote, then `python3 context/check_memory.py`. It should print "All memory current".
- With git, run `git status --short --ignored` and confirm that private files are ignored. Read shared notes for secrets and personal details before the first commit.
- Tell the person what was created, which choices were defaults, and how to change them. Commit only if their answers allow it.
- Delete the temporary clone if you made one.
- Read the new `CLAUDE.md` and follow it from then on.
