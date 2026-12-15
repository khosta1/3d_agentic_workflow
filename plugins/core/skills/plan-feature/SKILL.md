---
name: plan-feature
description: Write an implementation plan before coding any non-trivial feature or refactor - docs/plans/<name>.md for the agent, its generated page with diagrams for the user - grounded in the architecture, decisions and gotchas, then stop for approval. Use when the user asks to plan, design or scope something, says "plan" at the end of a request, or when a change will touch more than one part of the system.
argument-hint: "<feature-name>"
allowed-tools: Read, Grep, Glob, Write, Edit, Bash
---

# Plan it, then stop — no code until it is approved

A reviewed plan before every feature is what keeps a months-long build on its
spec.

**A plan has two readers, so it has two forms, and one source.** The agent
reads `docs/plans/<name>.md`: complete and terse. The user reviews its page,
`docs/views/plans/<name>.html`: the same plan as figures, sections, diagrams
and question cards, **built from the markdown by a script, never written by
hand**. A hand-written page is a second copy of every fact and is wrong the
first time the plan changes; a generated one cannot disagree with the file.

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
- **Open questions** — numbered, each starting with the question in bold,
  then a recommendation. Their count is `asks:`. The page shows them as cards.

Tables for comparisons and file lists; a `>` quote for the one thing the user
must not miss (a decision the plan bends): the page shows it as a callout.

## 3. Draw what the user has to see

At least one diagram: the mechanism the plan turns on — what flows where,
what is added between which parts, before and after. One SVG file per
diagram in `docs/plans/$ARGUMENTS/`, referenced from the markdown by an image
line whose caption states what the picture shows:

```
![the cache sits between the reader and the store; writes invalidate it](<name>/flow.svg)
```

The agent reads the caption; the page inlines the drawing. In the SVG: a
`viewBox`, no fixed width; text 11–14px; `currentColor` for lines and text and
the page's colours for meaning (`var(--red)` the point at issue, `var(--slate)`
behaviour, `var(--mute)` secondary); labelled arrows; no `<script>` (the page
refuses it).

Then build the page:

```
sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" plan_page.py $ARGUMENTS
```

The page stays a local file: never publish it to an artifact or page server,
even when one is available. Open it for the user, then give its path as a
relative markdown link, `[<name>.html](docs/views/plans/<name>.html)`:

```
sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" open_page.py docs/views/plans/$ARGUMENTS.html
```

Never hand over only a `file://` link: some clients (VS Code's chat) do not
open it. Open it again after each rebuild the user should look at.

## 4. Stop

Present the page (its path) and the questions, and stop. Tag the
roadmap item `@plan:<name>` and, while questions are open, `@ask`. When the
user approves, set `status: approved`; when it is built, `status: done`;
rebuild the page each time.

Every change to the plan goes into the markdown or an SVG, then the page is
rebuilt. Never edit the page.

If the plan turns out to change a decision, record it with `/core:decide`
before coding, not after.
