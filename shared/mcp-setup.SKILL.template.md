---
name: mcp-setup
description: Install, check or remove the {{LABEL}} MCP bridge, so Claude can read and edit the open {{LABEL}} session through the {{APP}}_run, {{APP}}_{{SCENE}} and {{APP}}_status tools. Use when the user wants Claude connected to {{LABEL}}, when a {{APP}}_ tool says the bridge is not running or not installed, or when the user asks to set up, repair or uninstall the {{LABEL}} MCP.
argument-hint: "[remove]"
allowed-tools: Read
---

The bridge has two halves. The **MCP server** comes with this plugin and is
already registered: enabling the plugin did that. The **{{LABEL}} side** is
installed once per machine, into {{LABEL}}'s own user folder, and started by
hand from {{LABEL}}'s menu (`Claude > Start MCP bridge`).

## 1. Is it already working?

Call `{{APP}}_status`.
- "Bridge OK …": done. Say which version and file are open, and stop.
- "not running": the {{LABEL}} side may be installed but not started. Ask the
  user to start it from the menu, call `{{APP}}_status` again. If there is no
  Claude menu in {{LABEL}}, go to 2.
- The tool does not exist: the plugin is not enabled in this project, or no
  Python 3.11+ was found for the server (`/mcp` shows it failed). Say which.

## 2. Install the {{LABEL}} side

Writing outside the project, so: **plan first, then ask.**

```
sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" install_bridge.py
```

It prints what it found and every file it would write; nothing is changed.
Show the plan to the user, in full, and ask before going on. Then:

```
sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" install_bridge.py --apply
```

{{INSTALL_NOTES}}

Then the user restarts {{LABEL}} and chooses `Claude > Start MCP bridge`;
call `{{APP}}_status` to confirm.

## 3. Remove

`install_bridge.py --remove` prints the plan, `--remove --apply` does it. It
deletes only what the install wrote (its folder, its marked block). To stop
Claude from reaching {{LABEL}} without uninstalling, `Claude > Stop MCP bridge`.

## Working through it

- **Read before you write**: `{{APP}}_{{SCENE}}` first, then change.
- Every `{{APP}}_run` call is **one undo step** in {{LABEL}}: tell the user
  Ctrl+Z undoes it.
- A call blocks while {{LABEL}} is busy (render, long cook, modal dialog) and
  gives up after 300 s; say so instead of retrying in a loop.
{{WORKING_NOTES}}

## Safety

Whatever reaches the bridge runs as Python in {{LABEL}} with the user's
rights. It listens on 127.0.0.1 only, needs a token that is new at each start
(`~/.claude-bridges/{{APP}}.json`, readable only by the user), never starts by
itself, and stops when {{LABEL}} quits. Port: {{PORT}}, or
`{{APPU}}_CLAUDE_BRIDGE_PORT` set in {{LABEL}}'s environment.

**Another {{LABEL}} MCP server** (a studio one, a fuller product): register it
in the project's `.mcp.json` and disable this plugin for the project, so
Claude does not see two sets of {{LABEL}} tools.
