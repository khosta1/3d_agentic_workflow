---
name: register
description: Record a project in the registry - one folder, or every GitHub repo not yet known (scan) - and correct an entry (state, path, note). Use when the user mentions a project the registry does not know, asks to register or scan projects, or moves a project.
argument-hint: "<folder> | --scan"
---

- One folder: `sh tools/py.sh registry.py add <folder> [--id=..] [--state=..] [--note=..]`
  — plan first, then `--apply`. Without `.ai-base.lock` it is registered as
  **legacy**: known, read only, never migrated.
- GitHub: `sh tools/py.sh registry.py scan [--owner=<owner>]` lists repos not in
  the books (needs `gh` logged in); `--apply` adds them as legacy.
- Correct: `registry.py set <id> state=paused path=<folder> note="…"` (plan,
  then `--apply`).

Only id, remote, path, modules, version, state, language and note are stored.
Never add a computed field (branch, status, dates of activity).
