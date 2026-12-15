# shared/bridge — the one design every app bridge uses

Source of the files the app plugins (houdini, nuke, blender) carry. Never
edit the copies in `plugins/*/`: edit here, then `python tools/sync_shared.py`
(release.py refuses a release where a copy differs).

```
Claude Code ──stdio──> scripts/mcp_server.py ──TCP 127.0.0.1:<port>──> bridge inside the app
                       (+ scripts/app.py)          token from ~/.claude-bridges/<app>.json
```

| file | copied to | what |
|---|---|---|
| `bridge_core.py` | `plugins/<app>/bridge/` | runs inside the app: localhost server, token, runs code like the app's script editor (value of the last expression returned), one undo step per call |
| `mcp_server.py` | `plugins/<app>/scripts/` | MCP over stdio, standard library only; tools `<app>_run`, `<app>_status` plus the app's own from `app.py` |
| `install_common.py` | `plugins/<app>/scripts/` | dry-run-first installer helpers: copy files, insert/remove a marked block, find an executable |

Per app, in the plugin: `scripts/app.py` (name, port, extra tools),
`bridge/claude_bridge*` (the adapter: main thread, undo, menu),
`scripts/install_bridge.py`, and the `mcp-setup` skill.

**Security, the same everywhere.** Whatever reaches the port runs as Python in
the app with the user's rights. So: it binds 127.0.0.1 only; it needs a token
that is new at each start and written to a file only the user can read; it is
started by hand from the app's menu, never automatically; and it stops when
the app quits.
