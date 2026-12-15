---
name: mcp-setup
description: Install, check or remove the Nuke MCP bridge, so Claude can read and edit the open Nuke session through the nuke_run, nuke_graph and nuke_status tools. Use when the user wants Claude connected to Nuke, when a nuke_ tool says the bridge is not running or not installed, or when the user asks to set up, repair or uninstall the Nuke MCP.
argument-hint: "[remove]"
allowed-tools: Read
---

The bridge has two halves. The **MCP server** comes with this plugin and is
already registered: enabling the plugin did that. The **Nuke side** is
installed once per machine, into Nuke's own user folder, and started by
hand from Nuke's menu (`Claude > Start MCP bridge`).

## 1. Is it already working?

Call `nuke_status`.
- "Bridge OK …": done. Say which version and file are open, and stop.
- "not running": the Nuke side may be installed but not started. Ask the
  user to start it from the menu, call `nuke_status` again. If there is no
  Claude menu in Nuke, go to 2.
- The tool does not exist: the plugin is not enabled in this project, or no
  Python 3.11+ was found for the server (`/mcp` shows it failed). Say which.

## 2. Install the Nuke side

Writing outside the project, so: **plan first, then ask.**

```
sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" install_bridge.py
```

It prints what it found and every file it would write; nothing is changed.
Show the plan to the user, in full, and ask before going on. Then:

```
sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" install_bridge.py --apply
```

It copies the bridge into `~/.nuke/claude_mcp_bridge/` and adds a marked block
to `~/.nuke/menu.py` (the block says how to remove it). The user's own lines
in `menu.py` are left alone. `--target=<.nuke folder>` for a NUKE_PATH setup.

Then the user restarts Nuke and chooses `Claude > Start MCP bridge`;
call `nuke_status` to confirm.

## 3. Remove

`install_bridge.py --remove` prints the plan, `--remove --apply` does it. It
deletes only what the install wrote (its folder, its marked block). To stop
Claude from reaching Nuke without uninstalling, `Claude > Stop MCP bridge`.

## Working through it

- **Read before you write**: `nuke_graph` first, then change.
- Every `nuke_run` call is **one undo step** in Nuke: tell the user
  Ctrl+Z undoes it.
- A call blocks while Nuke is busy (render, long cook, modal dialog) and
  gives up after 300 s; say so instead of retrying in a loop.
- `nuke_graph` with `group` lists inside a Group or gizmo. Place new nodes
  near the ones they connect to (`setXYpos`), not at the origin.
- `Nuke -t` (terminal mode) needs a render license: the bridge is meant for
  the interactive session.

## Safety

Whatever reaches the bridge runs as Python in Nuke with the user's
rights. It listens on 127.0.0.1 only, needs a token that is new at each start
(`~/.claude-bridges/nuke.json`, readable only by the user), never starts by
itself, and stops when Nuke quits. Port: 54410, or
`NUKE_CLAUDE_BRIDGE_PORT` set in Nuke's environment.

**Another Nuke MCP server** (a studio one, a fuller product): register it
in the project's `.mcp.json` and disable this plugin for the project, so
Claude does not see two sets of Nuke tools.
