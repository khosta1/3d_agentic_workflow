## Agent teams

- **On** (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` in `.claude/settings.json`;
  experimental in Claude Code). A **subagent** for a question or a task with one
  report; a **team** only for parallel owners who must talk to each other or
  that {{USER}} wants to steer. `/teams:team` staffs one from a plan.
- At most **{{TEAM_MAX}}** teammates. Each is spawned from an agent type
  (`implementer`, `tester`, `reviewer`, `researcher`, `explorer`) and **owns the
  files named at spawn**; two teammates never edit one file. `AGENTS.md`,
  `ROADMAP.md` and `docs/` belong to the lead.
- Teammates report to the lead with `SendMessage`: done, partial or blocked, the
  files touched, the proof. The lead runs the build or check on the whole before
  calling it done, then `/core:handoff`.
- Teammates take the lead's permission mode; their prompts come to the lead.
  Talk to one: Up/Down in the agent panel, Enter; Ctrl+T shows the task list.
  Panes instead: `"teammateMode": "tmux"` in `.claude/settings.local.json`.
