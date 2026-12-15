# Agentic workflow baseline

The baseline for new coding projects worked on with Claude Code: a plugin
marketplace (skills, agents, hooks, MCP bridges to Houdini, Nuke and
Blender), a scaffold of modules a project is assembled from (core, cpp,
python, houdini, nuke, blender), and the tools that lay projects down, update
them by three-way merge and keep a per-user registry of them.

**Open `index.html` in a browser** for the architecture and every tool
(`docs/workflow.html`); no server needed.

To start a project: open this folder in Claude Code and run `/new-project`, or
`python tools/bootstrap.py` for the commands. Python 3.11+, standard library
only. Everything that writes shows its plan first and writes only with
`--apply`.

The identity of this copy (name, version, marketplace, repo) is in
`baseline.toml`; `CHANGELOG.md` has every release with its reasoning.
