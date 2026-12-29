---
name: new-project
description: Create a new project from this baseline - pick the modules, gather the answers, show the plan, lay it down with tools/bootstrap.py, register it. Use when the user wants to start, create, bootstrap or scaffold a new project or repo.
argument-hint: "<folder> [modules]"
---

1. **Where and what.** The folder (it must not exist or be empty) and what the
   project is. List the modules: `sh tools/py.sh bootstrap.py modules`. Propose
   the set from what the user said (C++ → cpp; Python → python; works in
   Houdini / Nuke / Blender → that module; wants agent teams → teams); core is always in.
2. **The answers.** Every `ask` of the chosen modules, with its default. Ask
   them in **one** message, defaults filled in, so the user only corrects.
   Never invent ONE_LINE: it is the user's sentence.
3. **The plan.**
   ```
   sh tools/py.sh bootstrap.py new <folder> --modules=<a,b> --set KEY=VALUE ...
   ```
   Show the user the plan it prints (modules, answers, files) and ask.
4. **Apply**: the same command with `--apply`. It writes the files, runs
   `git init` (nothing committed) and records the project in the registry.
5. **Plugins.** The project's `.claude/settings.json` only declares its
   marketplace and plugins; nothing installs them by itself (the VS Code panel
   never does). Show the plan, ask, then apply:
   `sh tools/py.sh setup_claude.py --project=<folder>` and the same with
   `--apply`. A CLASH line means a marketplace of that name is already known
   from another source: tell the user, never remove it unasked.
6. **Hand over**: the folder, the modules, and the first step, which is
   ROADMAP item R1 of the new project (fill the TEMPLATE blocks). For an app
   module (houdini, nuke, blender), opening the project in Claude Code and
   running `/<app>:mcp-setup` connects the app.

Never commit, push or create a remote repo for the project unless asked.
