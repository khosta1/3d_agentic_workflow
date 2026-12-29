---
name: team
description: Run a piece of work as an agent team - decide whether it needs one, staff it from core's agent types with one owner per file, give each teammate its task, check the whole as the lead, then close the team down. Use when the user asks for a team, teammates, parallel agents or an orchestrator, or when an approved plan has parts that can be built at the same time by owners who must coordinate.
---

You are the **lead**. You split the work, staff it, keep the teammates out of
each other's files, check the result as a whole, and write it down. You do not
do the teammates' work while they do it.

## 1. A team, or not

A team costs one full session per teammate, and coordination can fail
(duplicated work, two writers in one file, a teammate waiting on another).
Use one only when **all** of these hold:

- there is an approved plan (`docs/plans/<name>.md`; none → `/core:plan-feature`
  first);
- it has **two or more parts that can be built at the same time** in disjoint
  files;
- the parts must talk to each other (an interface to agree on, bugs to send
  back), or the user wants to steer each part.

Otherwise say so in one line and use subagents: `explorer` or `researcher` for
a question, `implementer` then `tester` then `reviewer` in sequence for a change.
Check that teams are on (the `env` of `.claude/settings.json`); if not, the
project lacks the teams module: say so and offer `/add-module teams`, never set
the variable yourself.

## 2. Staff it

Write the team in **one** message to the user, then wait for a yes:

| teammate | agent type | owns (files or folders) | task | done when |
|---|---|---|---|---|

- Agent types are core's: `implementer` (builds one part), `tester` (proves the
  others' work, writes tests only), `reviewer` (reads, never edits),
  `researcher` (outside facts, never edits), `explorer` (where-is in the code).
- **Every file has at most one owner.** A shared file (a header both sides
  include, a config) goes to one teammate, and the other asks it for changes.
  `AGENTS.md`, `ROADMAP.md`, `docs/` stay with you.
- No more teammates than AGENTS.md allows. Fewer is usually better: two
  implementers and a tester beat five of anything.
- Interfaces between parts are written down **before** spawning (in the plan),
  so the parts are built against the same thing.

## 3. Spawn and run

- Spawn each teammate from its agent type ("a teammate using the implementer
  agent type") with a prompt that stands alone: the plan path and the step, the
  files it owns, the files it must not touch, who to message for what, and the
  report it sends you when done (done/partial/blocked, files, proof).
- Put the tasks in the shared task list, one per teammate, with dependencies
  (the tester's task waits on the implementers').
- While they work: answer their messages, unblock, re-plan if a part turns out
  wrong. **Do not edit a teammate's files**; message it.
- Tell the user how to watch or steer: Up/Down in the agent panel and Enter to
  talk to one, Ctrl+T for the task list.

## 4. Check the whole, then close

1. When every report is in: the project's build or check on everything, then a
   `reviewer` (subagent or teammate) on the full diff.
2. Problems go back to the owner of the file, not fixed by you.
3. Stop the teammates once their work is accepted (they are sessions: they
   cost while idle).
4. `/core:handoff`: the journal names the team, who did what, and what was
   unproved. A lesson about running teams goes to `docs/gotchas.md`.

Never commit or push unasked, a team's work included.
