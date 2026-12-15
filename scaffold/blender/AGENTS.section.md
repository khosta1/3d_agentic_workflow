## Blender

- **Pinned to Blender {{BLENDER_VERSION}}.** A .blend saved by a newer version
  may lose data in an older one.
- **Claude in Blender:** the `blender` plugin's MCP tools (`blender_scene`,
  `blender_run`, `blender_status`). Not connected? `/blender:mcp-setup`. Read
  the scene before editing; each call is one undo step.
- Prefer `bpy.data` to `bpy.ops` in scripts: operators depend on UI context.
- Objects and data are named for what they are; nothing is left as `Cube.003`.
