---
name: mcp-setup
description: Install, check or remove the Blender MCP bridge, so Claude can read and edit the open Blender session through the blender_run, blender_scene and blender_status tools. Use when the user wants Claude connected to Blender, when a blender_ tool says the bridge is not running or not installed, or when the user asks to set up, repair or uninstall the Blender MCP.
argument-hint: "[remove]"
allowed-tools: Read
---

The bridge has two halves. The **MCP server** comes with this plugin and is
already registered: enabling the plugin did that. The **Blender side** is
installed once per machine, into Blender's own user folder, and started by
hand from Blender's menu (`Claude > Start MCP bridge`).

## 1. Is it already working?

Call `blender_status`.
- "Bridge OK …": done. Say which version and file are open, and stop.
- "not running": the Blender side may be installed but not started. Ask the
  user to start it from the menu, call `blender_status` again. If there is no
  Claude menu in Blender, go to 2.
- The tool does not exist: the plugin is not enabled in this project, or no
  Python 3.11+ was found for the server (`/mcp` shows it failed). Say which.

## 2. Install the Blender side

Writing outside the project, so: **plan first, then ask.**

```
sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" install_bridge.py
```

It prints what it found and every file it would write; nothing is changed.
Show the plan to the user, in full, and ask before going on. Then:

```
sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" install_bridge.py --apply
```

It copies the add-on `claude_mcp_bridge` into the user add-ons folder of every
Blender version that has a config folder, then, if it finds the `blender`
executable, runs it once in the background to enable the add-on and save the
preferences. Otherwise the user enables it: Edit > Preferences > Add-ons,
search "Claude". `--target=<add-ons folder>` for one version.

Then the user restarts Blender and chooses `Claude > Start MCP bridge`;
call `blender_status` to confirm.

## 3. Remove

`install_bridge.py --remove` prints the plan, `--remove --apply` does it. It
deletes only what the install wrote (its folder, its marked block). To stop
Claude from reaching Blender without uninstalling, `Claude > Stop MCP bridge`.

## Working through it

- **Read before you write**: `blender_scene` first, then change.
- Every `blender_run` call is **one undo step** in Blender: tell the user
  Ctrl+Z undoes it.
- A call blocks while Blender is busy (render, long cook, modal dialog) and
  gives up after 300 s; say so instead of retrying in a loop.
- Prefer `bpy.data` over `bpy.ops`: operators depend on the UI context and
  fail from the bridge more often. `C` and `D` are `bpy.context` and `bpy.data`.
- Headless: `blender -b file.blend --python-expr "import claude_mcp_bridge as b; b.register(); b.serve()"`.

## Safety

Whatever reaches the bridge runs as Python in Blender with the user's
rights. It listens on 127.0.0.1 only, needs a token that is new at each start
(`~/.claude-bridges/blender.json`, readable only by the user), never starts by
itself, and stops when Blender quits. Port: 54412, or
`BLENDER_CLAUDE_BRIDGE_PORT` set in Blender's environment.

**Another Blender MCP server** (a studio one, a fuller product): register it
in the project's `.mcp.json` and disable this plugin for the project, so
Claude does not see two sets of Blender tools.
