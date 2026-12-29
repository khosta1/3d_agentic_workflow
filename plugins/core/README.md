# core

The plugin every project made from the baseline enables. It carries the
behaviour; the project carries its own docs (AGENTS.md, docs/, ROADMAP.md).

| part | what |
|---|---|
| skills | `handoff`, `plan-feature`, `decide`, `gotcha`, `retire` (user only), `invariants`, `recall`, `stale`, `project-view`, `map`, `plan-view`, `chart`, `arch-view`, `doc-ritual`, `skill-writing` |
| agents | `explorer` (read-only "where is X"), `doc-writer` (brings docs in line with a diff), `implementer` (one decided change in its files, every tool), `tester` (proves a change, writes tests only), `reviewer` (read-only review against the project's record), `researcher` (outside facts from current sources, never edits). Each works as a subagent, and as a teammate in a project with the teams module |
| hooks | SessionStart orientation (also after compaction), PreCompact warning, Stop doc-drift note — reasoning in `HOOKS.md` |
| scripts | `stale.py`, `recall.py`, `budget.py`, `codemap.py`; views `plan_view.py`, `chart.py`, `arch_view.py` (+ `arch_check.py`) on `viewkit.py`; the hook scripts; `py.sh` (finds Python 3.11+) |

## Requirements

- **Python 3.11 or newer**, found by `scripts/py.sh` in this order:
  `$AGENTIC_PYTHON`, `py -3`, `python3.14`…`python3.11`, `python3`, `python`.
  Standard library only. When none is found the hooks print why and do nothing.
- `git` and `sh` (Git Bash on Windows, which Claude Code needs anyway).

## Enable it in a project

`MARKETPLACE` and `OWNER/REPO` below are the `[marketplace]` values of the
baseline's `baseline.toml`: the name of the marketplace and the GitHub repo it
is published from.

For yourself, in any project: `/plugin marketplace add OWNER/REPO`, then
`/plugin install core@MARKETPLACE`.
For everyone who opens the project, commit this in its `.claude/settings.json`
(`bootstrap.py` writes it for a new project):

```json
{
  "extraKnownMarketplaces": {
    "MARKETPLACE": { "source": { "source": "github", "repo": "OWNER/REPO" } }
  },
  "enabledPlugins": { "core@MARKETPLACE": true }
}
```

If the repo is private, git on the machine must be able to clone it
(`gh auth setup-git`, or Git Credential Manager on Windows).

## Paths a project is expected to have

Each one is optional; a missing file means less output, never an error.
`AGENTS.md`, `CLAUDE.md`, `ROADMAP.md`, `docs/STATUS.md`, `docs/journal.md`,
`docs/decisions.md`, `docs/gotchas.md`, `docs/features.md`, `docs/architecture.md`,
`docs/History/`.
