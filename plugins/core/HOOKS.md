# The three hooks

`hooks/hooks.json` is strict JSON and cannot carry comments, so the reasoning
lives here. This file owns it; do not restate it elsewhere.

Rewritten for v7 on 2026-12-15. v6 ran inline PowerShell one-liners from each
project's `.claude/settings.json`; v7 runs Python scripts from the plugin, so
the hooks work on Windows and Linux and change in one place.

Every hook goes through `scripts/py.sh`, which finds Python 3.11+ and **always
exits 0**. Every script does too. The harness treats a non-zero hook as failed
and drops its stdout, so a report that is also a verdict vanishes at exactly
the moment it has something to say (`stale.py` exits 1 on drift, and a drift
report was once lost exactly that way).

## Where each hook's output goes

This decides how each hook speaks, and v6 got it wrong for two of three:

| hook | plain stdout | used here |
|---|---|---|
| SessionStart | **added to Claude's context** | plain text |
| PreCompact | not shown in the normal view, never reaches the model | `{"systemMessage": …}` for the user |
| Stop | not shown in the normal view, never reaches the model | `{"systemMessage": …}` for the user |

v6 printed plain text from PreCompact and Stop. By the documented behaviour,
neither reminder was ever seen outside the transcript view (still to be
confirmed in a live session). That is the strongest argument for the change below.

---

## SessionStart — orientation, and recovery after a compaction

`orient.py`, for every source. It reads the `source` field from stdin:

| part | answers | when |
|---|---|---|
| `git log --oneline -5` | what happened last | always |
| `git status --short` (20 lines max) | what is in flight | always |
| ROADMAP `## Open bugs` + every unchecked `@ask` item | what is broken, what waits on the user | always |
| `stale.py` | which docs can no longer be trusted | always, only when it found drift |
| "context was just compacted" + `docs/STATUS.md` + the newest journal entry | what the summary threw away | `compact` only |

v6 also printed the first 40 lines of the journal on every start. In v7
`docs/STATUS.md` is imported by `CLAUDE.md`, so "where are we" is already in
context; the journal comes back only after a compaction, when it is the record
of what the summary lost.

**The compaction defence moved here.** A PreCompact hook cannot run a skill and
cannot reach the model; SessionStart with source `compact` runs right after the
summary, and its stdout lands in context. So the instruction to write the
handoff, and the state needed to write it, arrive at the one moment the model
can act on them.

It also appends `export AGENTIC_CORE="<plugin folder>"` to `$CLAUDE_ENV_FILE`,
so later Bash commands (and subagents, which do not get `${CLAUDE_SKILL_DIR}`)
can run `sh "$AGENTIC_CORE/scripts/py.sh" <script>`.

If it ever gets slow or noisy, cut a section rather than the hook. The
orientation is worth more than any single item in it.

---

## PreCompact — tell the user

`precompact.py` prints one `systemMessage`: compaction is starting, run the
handoff now if the session has unfinished state. For an automatic compaction
the user cannot act in time, which is why the real defence is the SessionStart
`compact` branch above; this message is for the manual `/compact`, and so the
user knows what just happened.

---

## Stop — catching drift while it is cheap

`doc_drift.py`: if the working tree has changes **outside** the docs
(`docs/`, `ROADMAP.md`, `AGENTS.md`, `CLAUDE.md`, `CHANGELOG.md`, `README.md`)
and none inside them, say so as a `systemMessage`, naming three of the files
and where a note would go.

It is a prompt, not a gate. Plenty of changes legitimately touch no doc — a
typo fix, a rename, a build tweak. The message costs a line; the omission it
catches costs an afternoon three weeks later.

**The test is negative** — anything not a doc counts as code — because a shared
hook cannot know a project's layout. v6 first tested `^.. src/` and was inert
in the first project without `src/`.

**Stop fires after every response, not at the end of the session.** v6 assumed
the latter and would have repeated itself every turn once code changed. v7
remembers, per session under `$CLAUDE_PLUGIN_DATA`, the set of files it last
warned about, and speaks again only when that set changes.

---

## Changing them

- **Add a hook only when it answers a question you keep asking.** Every hook
  runs forever, in every project that enables the plugin.
- **Never make a hook write to a file the agent also writes to.** The hook runs
  outside the conversation; a concurrent edit is invisible to both. (The
  `doc_drift` memory file lives in plugin data, which no agent edits.)
- **Test a change on a project with none of the expected files**, and on one
  that is not a git repo. A hook that errors there will error in a fresh clone.
