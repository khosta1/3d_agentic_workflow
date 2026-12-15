---
name: skill-writing
description: Write, fix or judge a skill for this project — decide whether a procedure should be a skill at all, write the description that makes it fire, and keep it from rotting. Use when asked to make, add, write or fix a skill, when a procedure has been explained twice in two sessions, or when a skill exists and never seems to trigger.
---

# Writing a skill here

A skill is a procedure that loads itself. Only its `description` is in context
at startup; the body arrives when the description matches what is happening, or
when someone types `/<name>`. That is the whole economic argument: a long
procedure costs three sentences until the moment it is relevant.

It is also the whole failure mode. **A skill with a bad description is a file
nobody reads**, and unlike a stale doc it never even gets the chance to mislead
anyone — it just quietly does nothing.

## First: should it be a skill at all

| The thing you have | Where it belongs |
|---|---|
| a procedure with steps, needed only sometimes | **a skill** |
| something to run on demand, by name, with an argument | a slash command, `.claude/commands/` |
| something that must happen on an event, every time | a hook, `.claude/settings.json` |
| a fact about the project | `docs/` — and a pointer in `AGENTS.md` |
| a rule that applies to *every* change | `AGENTS.md` §How to work here |
| a personal preference of the user's | Claude's memory, never a project file |

The line that matters is **every time vs. sometimes**. A rule that applies to
every change has to be in `AGENTS.md`, where it is paid every session, because a
skill might not fire. A procedure that applies to one kind of work in ten should
never be in `AGENTS.md`, because you would pay for it in the nine.

If a procedure has now been explained twice in two sessions, that is the signal.
Write it down before the third.

## The description is the only thing that fires it

Write it for the words that will be *in the air* when the skill is needed —
what someone types, and what the situation looks like — not the words you would
use once you already understood the problem.

> ❌ `description: Build system documentation and conventions.`
>
> ✅ `description: How to build this project, who is allowed to build it, what
> a failure looks like, and what "done" may and may not claim. Use whenever a
> change is about to be called finished, when a build or compile is requested,
> or when a build fails and the error needs reading.`

The shape that works: **what it holds**, then **"Use when…"** with two or three
concrete triggers. The first half decides relevance, the second half decides
timing. Both halves earn their tokens — this is the one part of a skill that is
never lazy-loaded, so it is the one part worth rewriting three times.

Name the artefacts, too. `ROADMAP.md`, `hython`, `.hip`, `vcpkg` — a rare word
in the description is worth a paragraph of explanation, because it is what the
match actually catches.

## The file

A project's own skills live in `.claude/skills/<name>/SKILL.md`, tracked in git
like the rest of `.claude/`. Skills shared by every project come from the
plugins of the baseline instead: change those there, never by copying
one into a project. The folder name is the `/command` name. Frontmatter needs `name` and
`description`; everything below is optional and mostly unused here:

| field | what it is for | use it when |
|---|---|---|
| `allowed-tools` | tools pre-approved while the skill runs | the skill's own steps would otherwise prompt |
| `disable-model-invocation` | never auto-fires; only `/name` | the procedure is destructive or expensive |
| `paths` | globs that gate auto-loading | the skill only ever applies to one subtree |
| `context: fork` | runs in a subagent, separate window | the procedure reads a lot and returns a little |
| `model`, `effort` | override for this skill | rarely — say why in a comment if you do |

Body under **500 lines**. Past that, split: `SKILL.md` keeps the procedure and
the judgement, and the long reference goes in a sibling file linked from it —
`reference.md`, `examples.md` — which loads only when the body sends the reader
there. Scripts go in `scripts/` and are run, not read.

`` !`command` `` in the body runs before the skill is read, and its output
replaces the placeholder inline. Use it when the procedure should open with the
real state instead of an instruction to go and fetch it: `` !`git status --short` ``
at the top of a review skill beats "first, check what changed".

## The register is the same as every other doc here

`docs/conventions.md` applies — a skill is documentation that happens to be
lazy-loaded, not a different species.

- **Argue, do not paraphrase.** A skill that restates the obvious steps of a
  tool is dead the day the tool changes. A skill that says *what went wrong the
  last time someone did this by hand* survives.
- **Date anything that can change**, and keep the old rule in the sentence when
  one flips.
- **Say what is not verified.** A procedure written from a plan, never run,
  says so at the top.
- **One owner per fact.** If the reasoning already lives in `docs/decisions.md`
  or `docs/gotchas.md`, link it; do not copy it in so the two can disagree.

## Never leave a placeholder

Per-project skills copied from a module (build-and-report, run-and-shot) ship
with `{{…}}` in them, and a `{{tools\build.bat}}` sitting inside a code fence
reads as a real command that does not exist. Every
skill in this folder is in one of exactly two states:

- **filled** — every `{{…}}` replaced with something true, or
- **deleted** — because it does not apply to this project yet.

There is no third state. A half-filled skill is worse than an absent one: the
absent one sends the reader to find out, the half-filled one answers wrongly and
is believed. If a skill only half applies, cut it down to the half that is true
and say in one line what is not covered.

## Before you call it written

1. **Read the description cold.** If you did not know the project, would you
   guess this file holds what it holds? Would you know *when* it matters?
2. **Does it argue, or does it list?** A list of steps the agent would have
   worked out anyway is not worth loading.
3. **Any `{{…}}` left?** `grep -c "{{" .claude/skills/*/SKILL.md`.
4. **Does it overlap an existing skill?** Two skills on one subject means
   neither is complete, and the one that fires is the one with the luckier
   description. Merge them.
5. **Is it under 500 lines**, with the long reference split out?

Then say plainly that it has not been triggered in anger yet — writing a skill
and watching it fire are two different events, and only the second one is
evidence.
