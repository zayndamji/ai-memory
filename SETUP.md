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
- Run `python3 <this repo>/setup.py --list` for the optional notes and workspace choices.

## 2. Ask

Ask the four essential questions in one round, with your question tool if you have one. The other four have defaults: ask the ones that apply in a second round, or if the person says "use the defaults", apply them and say what you chose. Skip anything step 1 or the person already answered. Give a suggestion and its reason with each question.

### Essential

**1. What is this project?** What it is for, who it is for, the first goal and how they will know it is done. Also any rule for every task: what must never be committed, what must always be checked.

**2. Should memory be synced with git?** Skip it if the project doesn't use git and won't: memory is then ordinary files in the folder. If they want git but don't have it yet, ask before running `git init`.

| Choice | Suggest it when | Trade-off |
| --- | --- | --- |
| Shared: memory and instructions are committed | The repository is private, has several people, or is used on several machines | Everyone who can read the repository can read the notes, and history keeps them |
| Private: git ignores them | The repository is public or may become public, or the notes will be personal | They exist only in this folder unless backed up (question 5) |

**3. What belongs to the project, and what only to this person?** Shared memory is for everyone working on the project. Workspace-specific memory is for one person on one machine, is never committed and overrides the shared rules. Suggest this split and let them move items. It helps with private memory too, because the project part can be shared later.

| Shared | Workspace-specific |
| --- | --- |
| What the project is, goals, decisions and reasons | When to commit, message style, attribution |
| How to run, test and deploy it | Branch habits, when pushing is allowed |
| Design and writing rules | How to check and share work with this person |
| Known problems and findings | Spending limits for paid APIs and model calls |
| Rules a team agreed on, such as branch names | Local paths, tool versions, ports, machine problems |

**4. When may you commit and push?** Offer the `commit`, `message`, `branch` and `push` choices from `--list`. Skip it without git, and leave out pushing if there will be no remote.

### Has a default

**5. Where should private memory be backed up?** Ask when memory is private or there is no git. Default: no backup, and say that the notes then exist only on this machine. Suggest a separate private repository, or a folder on another drive or in a synced folder. Choosing one means agents upload memory there after each change, so say so.

**6. Should git ignore any other files?** Ask when memory is private or the project has planning documents, exports or personal files. Default: none. Name the folders you saw that look private, such as `docs/` or `notes/`.

**7. Which optional notes?** Default: `ui-design` for anything with a screen, `testing` for code, `ranges` for measurements or research, `best-option-first` for open-ended building. Suggest `issue-tracker` only if they track tasks in GitHub Issues or something similar, or plan to.

**8. Do any subfolders need their own memory?** Default: no. The top folder's memory serves every subfolder. Suggest yes for a subfolder that is a project of its own, such as one course in a study folder or one app in a monorepo.

## 3. Set it up

Run it with `--dry-run` first if the folder already has files, and show what would change.

```bash
python3 <this repo>/setup.py <project> --memory private --with ui-design testing \
  --workspace commit=ask push=ask --also-private docs --backup
```

- Leave out `--memory` without git, and every option they didn't choose.
- `--workspace` alone writes the default preferences. Add `KEY=CHOICE` for each that differs, or `KEY=none` to leave one out.
- For each subfolder from question 8, run it again on that subfolder, after the top folder.
- Resolve every line marked `CHECK`. In an existing project, keep the instructions it already has: merge, don't replace. If they are in `AGENTS.md`, `.cursorrules` or another agent's file, move the shared ones to `CLAUDE.md` and leave a pointer, after asking.
- If the project already has notes or memory elsewhere, offer to move what is still true into `context/`.

Then write what the script can't know:
1. Replace the `TODO:` lines in `CLAUDE.md` and `context/goals.md` with the answer to question 1.
2. Add preferences the choices don't cover, and facts about this machine, to `context/workspace-specific-memory.md`.
3. Put team-wide rules from question 3 in `CLAUDE.md`, or in a note with a line in `context/MEMORY.md`.
4. Adjust the copied notes where the person's answers differ from them.

## 4. Check and report

- Run `python3 context/check_memory.py --touch` on the notes you wrote, then `python3 context/check_memory.py`. It should print "All memory current".
- With git, run `git status --short --ignored` and confirm that private files are ignored. Read shared notes for secrets and personal details before the first commit.
- Tell the person what was created, which choices were defaults, and how to change them. Commit only if their answers allow it.
- If they chose a backup, run `python3 context/backup_memory.py --to <their repository or folder>`, with `--also` for the folders from question 6. Creating a repository for it is theirs to do or approve, and it must be private.
- Delete the temporary clone if you made one.
- Read the new `CLAUDE.md` and follow it from then on.

## Updating a project that already has the system

Get the files as in step 0, then run `python3 <this repo>/setup.py <project> --update`. It replaces the scripts and lists the notes that differ from this version. Compare each one, tell the person what is new, and merge what they want. Don't overwrite a note: the project may have changed it on purpose.
