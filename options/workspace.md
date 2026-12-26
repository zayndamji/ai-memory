# Suggestions for workspace-specific memory

Building blocks for a project's `context/workspace-specific-memory.md`. SETUP.md says when to offer them. Copy only what the person chose, in their words where they gave any. `A` and `B` are alternatives.

## Commits

- When, A: Commit without asking as soon as a feature or milestone is finished and checked. Group small related fixes into the commit of the feature they serve.
- When, B: Never commit unless asked.
- Contents: Each commit builds and passes the tests. Fold README and memory edits into the code commit they belong to.
- Message, A: 5 to 10 words, lowercase except acronyms, plain ASCII, no body.
- Message, B: Follow the style already in `git log`.
- Attribution: Never add yourself as an author or co-author.
- Amending: Run `git status -sb` before amending or squashing. Amend only commits that aren't pushed.

## Branches

- A: Commit straight to the main branch; don't make a branch unless asked.
- B: Work on a branch named plainly after the work. Merge it once it builds, passes its tests and has been checked running.

## Remote (only with one, such as GitHub)

- Push, A: Push only with permission.
- Push, B: Push right after every commit.
- Pull requests: Open one only when asked. Give it a title in the commit style and an empty body.
- Never delete a remote branch unless asked, even once it is merged.

## Checking and sharing work

- Test in a visible browser with real clicks and typing, so the person can watch.
- Don't publish pages to a hosting service unless asked. Show them locally.
- Ask before running anything that spends money or usage: paid APIs, model calls, cloud jobs.

## This machine

Facts only this machine has: tool versions and paths, ports in use, how to start the app here, low disk space, permission problems and their workaround. Date anything that will change. One to offer on a Mac when the project is in `~/Documents` and the person uses the Claude desktop app:

- `preview_start` can't start a dev server for a project in `~/Documents` (macOS privacy, `uv_cwd` EPERM). Start the server from a terminal, then open its `http://localhost:<port>` with `preview_start` and `url`.
