---
name: hython
description: Run Houdini headless with hython - load a .hip, run a Python script against it, check every node for errors, cook, export or render - with no window and no live session. Use for batch work, repeatable checks and tests of a tool or HDA, anything that must run the same way twice, or when Houdini is not open. For the session the user has open, use the houdini_ MCP tools instead.
argument-hint: "run <script> [--hip=FILE] | check <file.hip> [--cook] | find"
---

hython is Houdini's own Python with `hou` loaded and no interface. Each run
starts from a file on disk and ends when the script ends: it never sees what
the user has open, and the user never sees what it did unless it is saved.

**Live session or hython?** The user is working in Houdini and wants a change
there → the MCP tools (`houdini_scene`, `houdini_run`). Anything to repeat,
check, batch or test, or Houdini is closed → hython.

## Commands

```
sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" hython_run.py find [--version=X.Y]
sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" hython_run.py check FILE.hip [--cook]
sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" hython_run.py run SCRIPT.py [--hip=FILE.hip] [-- ARGS...]
sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" hython_run.py run --code="PY" [--hip=FILE.hip]
```

- `--version=X.Y`: prefer that build (the project's pinned version is in
  AGENTS.md). `--timeout=SEC` (default 600) stops a run that hangs.
- The exit code is the script's: 0 ok, 1 an error (traceback printed), 124
  stopped by the timeout. `check` exits 1 when any node has an error.

## How to work with it

1. **Find it first**, once per session: `find`. Nothing found → say so and how
   to fix it (`HYTHON=<path>` or Houdini's `bin` on PATH); do not guess paths.
2. **Scripts are files in the project**, not one-off `--code` strings, as soon
   as they are worth running twice: put them where the project keeps its tools
   (ask if unsure) so they are reviewed and kept. `--code` is for a quick look.
3. **Never overwrite the user's .hip.** A script that changes the scene saves to
   a new path (`hou.hipFile.save("…_out.hip")`) unless the user asked for the
   file itself to change. Exports and caches go where the user said.
4. **Long cooks block a licence.** Before a heavy cook, a render or a cache to
   disk, say what it will do and roughly how long, and ask.
5. **Report** what ran (build, file), what it printed that matters, and the
   result: files written, errors by node path. A licence error in the output
   means no licence was free: tell the user, do not retry in a loop.
