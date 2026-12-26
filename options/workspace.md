# Choices for workspace-specific memory

`setup.py DIR --workspace` writes `context/workspace-specific-memory.md` from these lines: the ones marked default, with any `KEY=CHOICE` given after it. `KEY=none` leaves one out. Lines under a heading marked "(git)" are used only in a git project. Preferences not listed here are added to the file by hand.

## Commits (git)

- `commit=milestone` (default) Commit without asking as soon as a feature or milestone is finished and checked. Group small related fixes into the commit of the feature they serve.
- `commit=ask` Never commit unless asked.
- `contents=whole` (default) Each commit builds and passes the tests. Fold README and memory edits into the code commit they belong to.
- `message=short` (default) Commit messages are 5 to 10 words, lowercase except acronyms, plain ASCII, with no body.
- `message=existing` Commit messages follow the style already in `git log`.
- `attribution=none-added` (default) Never add yourself as an author or co-author.
- `amend=unpushed` (default) Run `git status -sb` before amending or squashing. Amend only commits that aren't pushed.

## Branches (git)

- `branch=main` (default) Commit straight to the main branch; don't make a branch unless asked.
- `branch=feature` Work on a branch named plainly after the work. Merge it once it builds, passes its tests and has been checked running.

## Remote (git)

- `push=ask` (default) Push only with permission.
- `push=always` Push right after every commit.
- `pr=ask` (default) Open a pull request only when asked. Give it a title in the commit style and an empty body.
- `delete=ask` (default) Never delete a remote branch unless asked, even once it is merged.

## Checking and sharing work

- `spend=ask` (default) Ask before running anything that spends money or usage: paid APIs, model calls, cloud jobs.
- `publish=ask` (default) Don't publish pages to a hosting service unless asked. Show them locally.
- `test=visible` Test in a visible browser with real clicks and typing, so the person can watch.

## This machine

- `preview=mac-documents` The Claude desktop app's `preview_start` can't start a dev server for a project in `~/Documents` (macOS privacy, `uv_cwd` EPERM). Start the server from a terminal, then open its `http://localhost:<port>` with `preview_start` and `url`.
