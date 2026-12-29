# teams

The teams module's plugin. The module (`scaffold/teams/`) turns Claude Code's
agent teams on in the project's `.claude/settings.json` and writes the team
rules into AGENTS.md; this plugin carries how a team is run.

| part | what |
|---|---|
| skill `team` | staff a team from a plan: subagent or team, roles from core's agent types, one owner per file, the task list, the lead's checks, the close-down |

The agent types a team is made of (`implementer`, `tester`, `reviewer`,
`researcher`, `explorer`, `doc-writer`) are core's: they work as subagents in
every project and as teammates in a project with this module.

Agent teams are **experimental** in Claude Code: one team per session, no
nested teams, in-process teammates do not survive an exit. Split panes need
tmux or iTerm2 (on Windows, tmux inside WSL); otherwise every teammate is in
the agent panel of the lead's session.
