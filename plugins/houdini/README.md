# houdini

The houdini module's plugin: an MCP bridge to the open houdini session, and the `mcp-setup`
skill that installs houdini's side of it. Design and security: `shared/bridge/README.md`
of the baseline (the same for every app).

| part | what |
|---|---|
| MCP server `houdini` | `scripts/mcp_server.py` + `scripts/app.py`: tools `houdini_run`, `houdini_status` and the scene listing |
| `bridge/` | what runs inside houdini; installed by `scripts/install_bridge.py` |
| skill `mcp-setup` | install, check, remove, with a dry run first |
| skill `hython` | headless runs: `scripts/hython_run.py` (find, run a script against a .hip, check every node) |

`scripts/py.sh`, `mcp_server.py`, `install_common.py` and `bridge/bridge_core.py` are
generated copies (`tools/sync_shared.py`): edit them in `shared/`.
