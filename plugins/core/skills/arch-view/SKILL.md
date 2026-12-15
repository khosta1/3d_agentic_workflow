---
name: arch-view
description: Rebuild docs/views/architecture.html - the declared layers as boxes and the real imports between them as arrows, red where a dependency breaks the declaration - and read it out. Use when the user asks to see the architecture, the layers, the dependencies, what imports what, or before a refactor that moves code between parts.
allowed-tools: Read
---

Run:

```
sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" arch_view.py
```

Open it for the user (`sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" open_page.py docs/views/architecture.html`) and
give the path as a relative markdown link, then read the picture in a few lines:

- **Red arrows**: each is a dependency the declaration forbids. Name the file
  and line (the page lists them) and whether the import or the declaration is
  wrong. Fixing the declaration is a decision: `/core:decide`.
- **The heaviest arrow** and whether the design expects it: a layer that half
  the code imports is either the core or a dumping ground.
- **Files in no layer**: new code nobody placed yet.
- **No layers declared**: the boxes are folders. Offer a first `<!-- layers -->`
  block for `docs/architecture.md` built from what the picture shows, as a
  proposal for the user, never written silently.

For the inside of a file (types, functions, includes) use `/core:map`; this
view is about the parts and the arrows between them.
