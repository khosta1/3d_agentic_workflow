## Houdini

- **Pinned to Houdini {{HOUDINI_VERSION}}.** A file saved by a newer build may
  not open in it; say which build saved what.
- **Claude in Houdini:** the `houdini` plugin's MCP tools (`houdini_scene`,
  `houdini_run`, `houdini_status`). Not connected? `/houdini:mcp-setup`. Read
  the scene before editing; each call is one undo step.
- **Headless (`/houdini:hython`):** batch work, checks and tests run with
  hython against a .hip on disk, never the open session. Never overwrite the
  user's .hip: save to a new path unless asked.
- Networks are laid out (`moveToGoodPosition`), nodes named for what they do,
  and the display flag left on the result.
- A cook that takes minutes blocks the session: ask before cooking heavy
  networks or caching to disk.
