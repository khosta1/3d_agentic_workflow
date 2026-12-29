# Agentic workflow baseline

This repository makes and maintains coding projects that are worked on with
AI agents (Claude Code first). It is not itself a project to change: it is
the tool that lays projects down and keeps them current.

## What it holds

| path | what |
|---|---|
| `baseline.toml` | the identity of this baseline: name, version, marketplace, the repo it is published from. Change it to fork. |
| `plugins/` | a Claude Code plugin marketplace: `core` (every project) and one plugin per module that has behaviour (`cpp`: stack and perf skills; `teams`: running agent teams; `houdini`, `nuke`, `blender`: MCP bridges to the app) |
| `scaffold/<module>/` | the files a project owns, copied once and then edited by the project; `module.toml` says what each module asks |
| `shared/` | the source of files several plugins carry (the bridge, `py.sh`); `tools/sync_shared.py` copies them |
| `tools/` | `bootstrap.py` (new, add, remove, update, status), `registry.py` (the books), `setup_claude.py` (installs the plugins a settings file declares), `sync_catalog.py` (what each plugin brings, for the project page), `release.py` and its checks |
| `docs/workflow.html` | every skill, agent, hook and script, and the architecture. Open it in a browser. |

## How to use it

**First, once:** `python tools/setup_claude.py --apply` installs the plugin
marketplace and the core plugin that `.claude/settings.json` declares (nothing
installs them by itself; the VS Code panel never does). If a user's session
has no `/core:` skills, this is why: offer the plan (`python tools/setup_claude.py`),
then `--apply`, then `/reload-plugins`.

Open this folder in Claude Code, then:

| to | skill |
|---|---|
| start a project | `/new-project` |
| add or drop a module | `/add-module`, `/remove-module` |
| bring a project up to this version | `/update-project` |
| see every project and what needs attention | `/projects` |
| record an existing project | `/register` |

Or without Claude: `python tools/bootstrap.py` and `python tools/registry.py`
print their usage. Python 3.11+, standard library only.

## Rules

- **Never write into a project without a dry run and a yes.** Every command
  prints its plan first and writes only with `--apply`. Nothing is ever
  committed or pushed in a project unasked.
- **Projects older than the baseline are legacy**: registered so they are
  known, never migrated.
- **The registry is per user** (`python tools/registry.py where`): it lists
  your projects and local paths, so it never lives in this repo.
