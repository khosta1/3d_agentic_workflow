# {{PROJECT_NAME}}

{{ONE_LINE}}

<!-- TEMPLATE: add the one fact that makes the rest make sense - the
     constraint a newcomer would get wrong first. For a tree-rigging tool it
     might be: "The modeller builds every branch as its own disconnected tube,
     so one connected piece of the bark is one branch." Two or three sentences at most; the detail belongs in
     docs/architecture.md. Delete this block when done. -->

Shared instructions for every coding agent. `CLAUDE.md` imports this file;
edit here, not there.

## Read this first

**`docs/architecture.md` is the source of truth.** It describes the *joins*
between the parts, marks design rules **RULE**, and ends with the
**invariants** every change is checked against. Do not duplicate it here.

| doc | subject |
|---|---|
| `docs/STATUS.md` | where we are, what is next — loaded every session |
| `docs/architecture.md` | the map + the invariants — **read before touching anything** |
| `docs/decisions.md` | what was decided, why, and what is **rejected and not reopened** |
| `docs/gotchas.md` | traps that cost an hour once |
| `docs/features.md` | what is LIVE / DORMANT / VESTIGIAL / REMOVED |
| `docs/History/` | removed code and *why* — check before proposing an idea |
| `docs/plans/` | plans written before non-trivial work: the `.md` for the agent, its built page `docs/views/plans/<name>.html` for {{USER}} |
| `docs/conventions.md` | how comments and docs are written here |
| `docs/machine.md` | paths, versions, disks — the only machine-specific file |
| `docs/sources.md` | papers, libraries and references consulted |
| `docs/journal.md` | one dated entry per session |
| `ROADMAP.md` | what we build, in order; open bugs; what waits on {{USER}} |

## The code

<!-- TEMPLATE: one row per entry point or subsystem - where to START, not
     every file (the full map is `/core:map`). Line counts, if any, come from
     the map, never typed by hand. Delete this block when the table is true. -->

| path | role |
|---|---|
| `{{CODE_DIR}}/` | |

## Build, run, check

<!-- TEMPLATE: the exact commands, and who runs them (the agent, or only
     {{USER}}). Modules add their own section below; write here only what no
     module covers. Delete this block when done. -->

## Rules

- **Before debugging, `docs/gotchas.md`**: the symptom may already be written.
  **Before proposing an idea, `docs/History/`**: it may have been tried and
  removed. **Before proposing a design, `docs/decisions.md`**: the rejected
  list exists so the same debate does not happen twice. **Before calling it
  done**, the invariants at the end of `docs/architecture.md` (`/core:invariants`).
- **No verification loops.** Do not write or run a test, benchmark or probe
  program without asking first. One pass, one report; {{USER}} watches the
  real behaviour.
- **Compiling or importing is not testing.** It proves the code is well-formed,
  nothing about whether it does the right thing. Say which one was done.
- **Comments argue.** Caveman for the WHAT, prose for the WHY, never a
  paraphrase of the next line (`docs/conventions.md`).
- **Write the gotcha when it bites**, not at the end of the session.
- **Not built means not built.** A doc that describes something designed but
  not implemented says so in the sentence.

## How to work here

The `core` plugin (enabled in `.claude/settings.json`) brings the rituals:

| when | skill |
|---|---|
| something is decided, or turned down | `/core:decide` |
| an hour was lost to a trap | `/core:gotcha` |
| non-trivial work is about to start | `/core:plan-feature` |
| a change is about to be called done | `/core:invariants` |
| code is removed or switched off | `/core:retire` |
| the session ends, or a compaction happened | `/core:handoff` |
| "did we already try…" | `/core:recall` |

Keywords at the end of a request change the mode: **`plan`** = plan only, no
edits; **`short`** = fewest words; **`ask`** = gather every open question into
one multiple-choice block before working.

English everywhere.

<!-- modules: bootstrap.py adds one section per module below this line, and
     removes it with the module. Edit inside a section freely; keep its two
     marker lines. -->
