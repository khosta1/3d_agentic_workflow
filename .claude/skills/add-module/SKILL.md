---
name: add-module
description: Add a module (cpp, python, teams, houdini, nuke, blender, ...) to a project made from this baseline, through a dry run first. Use when the user wants a project to gain a module, a plugin or an app bridge.
argument-hint: "<project folder> <module>"
---

1. The project must have `.ai-base.lock` (`sh tools/py.sh bootstrap.py status <folder>`);
   a legacy project stays read only.
2. Plan: `sh tools/py.sh bootstrap.py add <folder> --modules=<m> [--set KEY=VALUE ...]`.
   If it lists answers needed, ask them in one message. If it refuses because
   the project already has a module of the same group (one window library per
   project), the user is swapping: offer `/remove-module` for the old one first,
   then this add. Never edit the lock to get past it.
3. Show the plan; a CONFLICT line means the project already has a file of that
   name: it is kept, say so. Ask.
4. Apply with `--apply`. Nothing is committed: tell the user what changed
   (`git status` in the project).
5. If the module has a plugin, it is only declared: offer
   `sh tools/py.sh setup_claude.py --project=<folder>` (plan, ask, `--apply`),
   then `/reload-plugins` in the project's session.
