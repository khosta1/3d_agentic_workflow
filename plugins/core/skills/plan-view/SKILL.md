---
name: plan-view
description: Rebuild docs/views/roadmap.html - the roadmap as a page, from ROADMAP.md items, docs/plans/ frontmatter and docs/STATUS.md - and say what it shows that the files alone hide. Use when the user asks to see the roadmap, the plan, progress, what is left, or what waits on them.
allowed-tools: Read
---

Run:

```
sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" plan_view.py
```

Give the path it printed (the user opens it in a browser), then what the page
makes visible, in two or three lines:

- **What waits on the user** (`@ask` items): name them, they are the reason
  work stops.
- **Plans whose items are all ticked but whose status is not `done`**, and
  items tagged `@plan:x` with no `docs/plans/x.md`: either the plan or the tag
  is wrong. Offer to fix the file, never the page.
- **A section with nothing done** that STATUS.md calls current.

The page is generated: never edit `docs/views/roadmap.html`. When it is wrong,
the ROADMAP, a plan or STATUS is wrong; fix that and rebuild. /core:handoff
rebuilds it at the end of every session anyway.
