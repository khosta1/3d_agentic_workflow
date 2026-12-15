---
name: handoff
description: Close the session in writing - a journal entry, a rewritten docs/STATUS.md, ROADMAP.md items ticked or added, gotchas and feature states caught up. Use before ending a session, before switching to another agent, when the orientation hook reports a compaction, or whenever the user says handoff, wrap up, end of session or "write it down".
argument-hint: "[optional: anything to emphasise in the entry]"
allowed-tools: Bash(git status:*), Bash(git log:*), Bash(git diff:*), Read, Edit, Write
---

Close the session in writing. This is the only thing standing between a
compaction and a lost day of reasoning.

Current state, for reference:

- branch and changes: !`git status --short`
- recent commits: !`git log --oneline -8`

## 1. The journal

Append a new entry at the TOP of the newest-first list in `docs/journal.md`,
dated today, with exactly these four fields:

**Done.** What landed. One line each, naming the file or the commit. Not a
narrative — a reader three weeks from now wants the list, not the story.

**Decided.** Choices taken, each with its reason in the same sentence. If a
choice will still matter in a month, put it in `docs/decisions.md` and link it
from here instead of repeating it. If an idea was rejected, record it in the
*Rejected — do not reopen* table, stated as its advocate would state it.

**Open.** What is half-done, and in exactly what state — mid-refactor, built
but not wired up, working but slow, three approaches tried and two abandoned.
**This is the field that compaction destroys and that costs a morning to
rebuild.** Specific enough that tomorrow's session resumes without
re-deriving anything.

**Next.** The one thing to do first next session. One, not five.

## 2. docs/STATUS.md — rewrite, do not append

It is loaded into every session, so it holds *now* and nothing else, under
~40 lines: **Last updated** (date + one clause), **Phase**, **Done** (this
stretch only), **In progress**, **Next** (numbered, first one first), **Open,
not blocking**, **Blockers**. What stops being current moves out — the journal
already has it.

## 3. ROADMAP.md

One checkbox line per item, stable id, optional tags:

```
- [x] R3 Verify the exit fix  @done:2026-12-10
- [ ] R6 Docking the browser  @ask
```

Tick what landed with `@done:<today>` (never delete an item), move what was
reordered or parked, add any bug seen today under `## Open bugs` in the words
you would use watching it happen, and tag `@ask` what now waits on the user.

## 4. The rest of the ritual

- **`docs/gotchas.md`** — if an hour was lost today and it is not written
  down, write it now (the gotcha skill). At the end of the week it will be
  remembered as "something with the paths".
- **`docs/features.md`** — if a feature shipped, was switched off or deleted,
  move its line. A DORMANT entry names its switch.

## 5. The views

Rebuild them, last, from the files just updated:

```
sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" plan_view.py
sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" project_view.py
```

They write `docs/views/roadmap.html` and `docs/views/project.html`
(gitignored). Report their lines; if one says nothing was written, say why.

## Rules

- Do **not** commit. Writing the handoff and committing are separate decisions.
- Do not invent completeness. If something was abandoned half-way, the entry
  says so — a journal that only records successes is not trusted when it
  matters.
- Keep it short. Anything still true in a month gets promoted to a real doc;
  the journal is what was true that day.

$ARGUMENTS
