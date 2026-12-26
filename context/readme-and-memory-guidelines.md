---
name: readme-and-memory-guidelines
description: Read before editing README.md or any file in context/. How to write them, what to leave out, and the freshness check
metadata:
  type: feedback
  updated: 2026-12-26T06:46:02Z
  covers: [context/check_memory.py]
---

## README

`README.md` is the first thing a visitor to the project reads, and the front page for newcomers and the maintainer.
- The top is an overview anyone can take in at a glance, in this order: what this project is (two or three short sentences), "What it does" (bullets), "How it works" (bullets), "Repository layout" (a table). No paragraph-long blobs; details go further down or in `context/`.
- Say what the project does and has. Leave out what it doesn't do, what we don't use, and comparisons with what we replaced. Security and privacy steps stay, phrased as what to do.
- Give only the correct way, not what fails: the right command, with the reason and symptom in `context/`.
- No process notes, no "draft" labels.
- Short: commands with one line on what they do, bullets over paragraphs.
- Measured results, limits, edge cases, design reasons and gotchas go in `context/`.
- Update it together with the code it describes.

## Writing style (README and memories)

- Plain words ("use", not "leverage"), active voice, one idea per sentence. Say what it does, with a mechanism or number, not how it feels.
- No em or en dashes as punctuation: use a period or a comma. The separator in `MEMORY.md` lines is the exception.
- Headings in sentence case. No decorative emoji or bold; goal status marks (✅ 🟡 ⬜ ⛔) and warnings are the exceptions.
- No stock AI words (crucial, robust, seamless, delve, showcase, enhance), filler ("in order to"), stacked hedges or generic wrap-ups.
- No arrows or symbol shorthand in prose; write the sentence out.

## Goals and progress

`context/goals.md` is the only place for goals and their status; the README and other memories don't repeat them.
- A few wide goals, each a `###` heading in plain words, no numbers. New work goes under an existing goal.
- A summary table at the top: Goal | Status | Next step.
- Under each goal, bullets only: "Done when:" first, then one per milestone with ✅ done, 🟡 in progress, ⬜ not started or ⛔ blocked. Name the command or file, don't explain it.
- Update it when the work lands. No progress log.
- Adding, removing, merging or redefining a goal, or changing a "Done when", is the maintainer's call: propose and ask. Ticking milestones needs no approval.

## Writing memories

A memory tells a future agent what is true now and how to act on it. Write the final state, not the story of how we got there.

**Keep**
- Current facts and instructions: how to run, what each setting is and why.
- Findings that would save someone from repeating work: a measured limit, a bug's cause when the fix constrains future changes, an option tried and rejected with the one-line reason.
- The current baseline numbers, naming where they come from.
- Open questions and next steps, briefly.

**Leave out**
- History: "built on", "since", "changed on X, then on Y", "the old flag is gone", results from before a fix. If something was replaced, describe only what's there now.
- Provenance on every line. Note who decided only where it limits what an agent may change (e.g. "the maintainer chose this; ask before changing it").
- Copies of what the code or config already says: full flag lists (`--help` has them), parameter tables, limits that live in a config file. Name the file and give the reason behind the value instead.
- Anything the README already says, and one-off mistakes that aren't expected to recur. When someone hits a problem, fix the code or docs if that helps everyone.

**Which file**
- Each memory is its own Markdown file in `context/`, with one line in the index: `- [Title](file.md) — short hook`. Update the index when you add, rename or remove one.
- Shared memory: what anyone working on the project needs. Facts, decisions, design rules, how to test, known problems.
- `workspace-specific-memory.md`: what is true only for this person or machine. Commit and push habits, local paths, accounts, tool problems.
- A subfolder's own `context/`, if it has one: what matters only when working in that subfolder.

**Form**
- `description` is a hook: when to read the memory ("Read when changing the sync engine"), not a table of contents or its backstory. The `MEMORY.md` line says the same in fewer words.
- Short: aim for under about 30 lines; split a memory that covers two topics an agent wouldn't need together.
- A large set of similar notes can go in a folder inside `context/`, with one index line for the folder. The freshness check includes them.
- One file per topic, never per ticket or session. One place per fact: others link with `[[name]]` instead of repeating it, because copies drift.
- A lasting preference or correction from the maintainer goes in its own `feedback-<topic>.md`: the rule, then **Why:** and **How to apply:**.
- Dates absolute (2026-10-26), only where the date matters (e.g. "unchecked as of"). Say "the maintainer", not "the user". Name the OS, device or version for anything platform-specific.
- Front matter: `name` (file name without `.md`), `description`, `metadata.type` (user, feedback, project or reference), `metadata.updated`, `metadata.covers`. The workspace-specific memory isn't listed in the index.

## Keeping memories current

`context/check_memory.py` (plain Python 3) flags memories whose covered files changed after they were last confirmed. Its docstring says how it decides.
- `metadata.updated`: UTC only (`2026-10-26T21:30:00Z`), written by the script, never by hand.
- `metadata.covers`: project paths or globs whose changes can make the memory wrong, on one line. `[]` for memories about things outside the project (web docs, research, people); the script skips them.
- "All memory current" means nothing is flagged. Fix a flagged memory if your task touches its topic. Leave unrelated flagged ones alone.
- After editing a memory, or confirming a flagged one, run `python3 context/check_memory.py --touch FILE`. Add new paths to `covers` when a memory starts describing new code.
- When you change something a memory covers, update that memory, and the README if it's affected. In a git repository they go in the same commit, unless git ignores `context/`: then never commit memory.
- If `context/backup_memory.py` exists, run it after changing memory. It uploads to the private backup the maintainer chose. If it reports a problem, tell them; don't change where it uploads.
- Optional, for committed memory in git only: `python3 context/check_memory.py --pre-commit` from `.git/hooks/pre-commit` stamps memories in each commit and warns about covered files committed without them.
