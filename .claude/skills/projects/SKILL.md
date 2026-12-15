---
name: projects
description: List every project in the registry with its state computed live - branch, uncommitted files, baseline version and whether an update is available, STATUS phase, items waiting on the user. Use when the user asks what projects exist, where a project is, what state they are in, or which need attention.
---

Run `sh tools/py.sh registry.py list` (one project in full:
`registry.py show <id>`). Then say what needs attention, not the whole table:
projects with uncommitted work, an update available, or `@ask` items waiting
on the user. Legacy projects are listed but never touched.

The registry is per user (`registry.py where`), outside this repo.
