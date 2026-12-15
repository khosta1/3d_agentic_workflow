# blender

The blender module's plugin: an MCP bridge to the open blender session, and the `mcp-setup`
skill that installs blender's side of it. Design and security: `shared/bridge/README.md`
of the baseline (the same for every app).

| part | what |
|---|---|
| MCP server `blender` | `scripts/mcp_server.py` + `scripts/app.py`: tools `blender_run`, `blender_status` and the scene listing |
| `bridge/` | what runs inside blender; installed by `scripts/install_bridge.py` |
| skill `mcp-setup` | install, check, remove, with a dry run first |

`scripts/py.sh`, `mcp_server.py`, `install_common.py` and `bridge/bridge_core.py` are
generated copies (`tools/sync_shared.py`): edit them in `shared/`.
