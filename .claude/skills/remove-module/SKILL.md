---
name: remove-module
description: Remove a module from a project made from this baseline - its unedited files, its AGENTS.md section, its gitignore lines, its plugin - through a dry run first. Use when the user wants a project to drop a module or an app bridge.
argument-hint: "<project folder> <module>"
---

1. Plan: `sh tools/py.sh bootstrap.py remove <folder> --modules=<m>`. core
   cannot be removed; a module another one requires cannot either.
2. Show the plan. Files **edited** since they were laid down are kept and
   listed: ask the user whether to delete them by hand.
3. Apply with `--apply`. Nothing is committed.
4. An app module's bridge stays installed in the app (it is per machine, not
   per project): `/<app>:mcp-setup remove` takes it out, if the user wants.
