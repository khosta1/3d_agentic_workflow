---
name: plan-feature
description: Write an implementation plan in docs/plans/<name>.md before coding any non-trivial feature or refactor, grounded in the architecture, decisions and gotchas, then stop for approval. Use when the user asks to plan, design or scope something, says "plan" at the end of a request, or when a change will touch more than one part of the system.
argument-hint: "<feature-name>"
allowed-tools: Read, Grep, Glob, Write, Edit
---

# Plan it, then stop — no code until it is approved

A reviewed plan before every feature is what keeps a months-long build on its
spec.

## 1. Read before writing

- `docs/architecture.md` — the pieces and joins this touches, the layers block,
  the invariants.
- `docs/decisions.md` — especially *Rejected*: do not plan what was turned down.
- `docs/gotchas.md` and `docs/History/` — traps and removed attempts on this
  subject.
- `ROADMAP.md` — the item(s) this plan delivers; any `.claude/rules/` file for
  the paths involved.

## 2. Write `docs/plans/$ARGUMENTS.md`

Frontmatter first, exactly this shape (the roadmap view reads it):

```
---
status: in-review
date: <today>
roadmap: [<item ids>]
asks: <number of open questions below>
---
```

Then:

- **Goal** — one paragraph: what exists afterwards that does not now.
- **Files** — to create or change, grouped by part, checked against the layers
  block: name any import that would cross a layer the wrong way.
- **Interfaces** — signatures, data structures, file formats.
- **Effects outside the code** — what is written to disk, a share, a scene;
  how it stays safe if interrupted.
- **Failure modes** — what can go wrong, and what the user sees.
- **How it will be checked** — a list only. Writing tests or probes needs
  the user's OK (AGENTS.md, no verification loops).
- **Not in this plan** — what is deliberately left out.
- **Open questions** — numbered, each with a recommendation. Their count is
  `asks:`.

## 3. Stop

Present the plan and the questions, and stop. Tag the roadmap item
`@plan:<name>` and, while questions are open, `@ask`. When the user approves,
set `status: approved`; when it is built, `status: done`.

If the plan turns out to change a decision, record it with `/core:decide`
before coding, not after.
