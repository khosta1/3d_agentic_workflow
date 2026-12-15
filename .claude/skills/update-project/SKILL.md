---
name: update-project
description: Bring a project made from this baseline up to the current baseline version - a three-way merge of every scaffold file against the copy laid down - through a dry run, resolving conflicts with the user. Use when the user wants a project updated, when /projects shows "update available", or after a baseline release.
argument-hint: "<project folder>"
---

1. `sh tools/py.sh bootstrap.py status <folder>`: the version it is on, what
   the user edited.
2. Plan: `sh tools/py.sh bootstrap.py update <folder>`. Read it as:
   `update` (user never touched it: replaced), `merge` (both changed,
   different lines: merged), `merge!` (same lines: conflict markers),
   `side` (`.baseline-new` written next to it).
3. Show the plan and the CHANGELOG entries between the two versions, so the
   user knows *why* each file changes. Ask.
4. Apply with `--apply`. Then for each conflict: show both sides, propose the
   resolution, edit only after the user agrees. Delete `.baseline-new` files
   once merged.
5. Plugins (skills, hooks, MCP servers) are not part of this: they update
   through Claude Code's plugin update. Nothing is committed.
