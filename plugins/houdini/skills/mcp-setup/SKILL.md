---
name: mcp-setup
description: Install, check or remove the Houdini MCP bridge, so Claude can read and edit the open Houdini session through the houdini_run, houdini_scene and houdini_status tools. Use when the user wants Claude connected to Houdini, when a houdini_ tool says the bridge is not running or not installed, or when the user asks to set up, repair or uninstall the Houdini MCP.
argument-hint: "[remove]"
allowed-tools: Read
---

The bridge has two halves. The **MCP server** comes with this plugin and is
already registered: enabling the plugin did that. The **Houdini side** is
installed once per machine, into Houdini's own user folder, and started by
hand from Houdini's menu (`Claude > Start MCP bridge`).

## 1. Is it already working?

Call `houdini_status`.
- "Bridge OK …": done. Say which version and file are open, and stop.
- "not running": the Houdini side may be installed but not started. Ask the
  user to start it from the menu, call `houdini_status` again. If there is no
  Claude menu in Houdini, go to 2.
- The tool does not exist: the plugin is not enabled in this project, or no
  Python 3.11+ was found for the server (`/mcp` shows it failed). Say which.

## 2. Install the Houdini side

Writing outside the project, so: **plan first, then ask.**

```
sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" install_bridge.py
```

It prints what it found and every file it would write; nothing is changed.
Show the plan to the user, in full, and ask before going on. Then:

```
sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" install_bridge.py --apply
```

It installs a Houdini **package** in every Houdini user pref folder found
(`houdiniXX.Y`): the bridge in `<pref>/claude_mcp_bridge/`, and
`<pref>/packages/claude_mcp_bridge.json` which adds it to `PYTHONPATH` and
`HOUDINI_PATH` (that is what adds the Claude menu). `--target=<pref folder>`
limits it to one version.

Then the user restarts Houdini and chooses `Claude > Start MCP bridge`;
call `houdini_status` to confirm.

## 3. Remove

`install_bridge.py --remove` prints the plan, `--remove --apply` does it. It
deletes only what the install wrote (its folder, its marked block). To stop
Claude from reaching Houdini without uninstalling, `Claude > Stop MCP bridge`.

## Working through it

- **Read before you write**: `houdini_scene` first, then change.
- Every `houdini_run` call is **one undo step** in Houdini: tell the user
  Ctrl+Z undoes it.
- A call blocks while Houdini is busy (render, long cook, modal dialog) and
  gives up after 300 s; say so instead of retrying in a loop.
- `houdini_scene` takes a `root` (`/obj/geo1`, `/stage`): list where the work is.
  Place new nodes with `node.moveToGoodPosition()`; set the display flag on
  what should be seen.
- Headless: `hython -c "import claude_bridge; claude_bridge.serve()"` runs the
  bridge without the UI (the package makes `claude_bridge` importable).

## Safety

Whatever reaches the bridge runs as Python in Houdini with the user's
rights. It listens on 127.0.0.1 only, needs a token that is new at each start
(`~/.claude-bridges/houdini.json`, readable only by the user), never starts by
itself, and stops when Houdini quits. Port: 54411, or
`HOUDINI_CLAUDE_BRIDGE_PORT` set in Houdini's environment.

**Another Houdini MCP server** (a studio one, a fuller product): register it
in the project's `.mcp.json` and disable this plugin for the project, so
Claude does not see two sets of Houdini tools.
