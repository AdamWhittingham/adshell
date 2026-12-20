---
name: handover
description: Write or update HANDOVER.md so a later session or another agent can resume the work. Use when the user says they are stopping for a while, ending the session, closing it for now, or asks for handover, handoff or resume notes ("write any handover notes", "update the handoff doc", "write a doc another agent can resume from", "update my notes so we can resume this later", "write a summary note for future agents"). Also use at the start of work in a folder that has a HANDOVER.md, to read it and to update it as items are resolved.
---

# handover

The goal is a short file that lets a new session continue without this conversation. It records the state of the work, not the history of the session.

## Where the file goes

- In a git repo: `HANDOVER.md` at the repo root.
- In a plain folder (for example a folder of quotes or documents): `HANDOVER.md` in that folder.
- In the Obsidian vault (`~/Notes`): ask the user where it goes before you write it. The vault has no git history, so never overwrite an existing note to make room for it.
- If the work spans more than one repo or folder (for example a planning repo plus app repos), write one file in the main folder and give each other folder a short file that links to it.

## Gather the facts first

Collect these before you write. Do not guess them from memory of the conversation.

1. `git status --short` and `git log --oneline` since the last handover or since the session started.
2. `git worktree list` and `git branch --no-merged main` (or `master`). List each branch that is not merged and what it holds.
3. Other sessions started from this one (`list_sessions` with `linked: true`) and what each one left (a branch, a PR, or nothing).
4. Servers, watchers or background jobs still running that the next session must know about, with their ports or ids.
5. The existing `HANDOVER.md`, if there is one.

## What to write

Use these headings. Leave out a heading that has nothing under it.

```markdown
# Handover

Last updated: Sunday 20th December 2026

## Current state
What works now, what is half done, and which branch or folder holds it.

## Not verified
Things that were changed but not tested, or tested only partly. Say what the test would be.

## Open questions
Decisions that are the user's to make. Number them, and give each one a short trade-off.

## Next steps
In order. Each step says what "done" looks like.

## How to resume
The commands to run (`make init`, `make dev`, ports, hosts, devices to plug in), and the files to read first.

## Uncommitted or unmerged work
Each item with its path or branch, and whose it is if it was not made in this session.
```

## Rules

- Do not repeat what the project's `CLAUDE.md` already says. Link to it, and put durable facts (how the project works) in `CLAUDE.md` instead of here.
- When you update an existing file, rewrite it to show the state now. Remove items that are resolved. Do not add a log of sessions to the end.
- Use absolute dates (`dd/mm/yyyy` in lists, "Sunday 20th December 2026" in prose), never "yesterday" or "next week".
- Never put secret values in the file. Name the vault key or file that holds them.
- Leave uncommitted changes that you did not make alone, but list them under "Uncommitted or unmerged work".
- In a git repo, commit `HANDOVER.md` by explicit path (`git add HANDOVER.md && git commit -m "Update handover notes" -- HANDOVER.md`). Do not stage anything else.

## After writing

Tell the user the path, and give two or three sentences on the state and the first next step. If you found something that blocks the next session (an unmerged branch, a server still running, an unanswered question), say so.

## At the start of a session

If `HANDOVER.md` exists, read it before other work. When you resolve an item in it, update the file in the same piece of work.
