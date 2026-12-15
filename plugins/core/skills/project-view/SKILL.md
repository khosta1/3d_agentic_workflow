---
name: project-view
description: Rebuild docs/views/project.html - the project on one page - what it is, every skill, agent, hook and MCP tool it has, how its code is laid out, where it stands, which doc owns what, and links to the other views - and say what it shows. Use when the user asks for an overview of the project, what Claude can do here, which tools or skills exist, or a page to show someone.
allowed-tools: Read
---

Run:

```
sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" project_view.py
```

Open it for the user (`sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" open_page.py docs/views/project.html`) and give
the path as a relative markdown link, then in two or
three lines what the page makes visible:

- **What waits on the user** and the next roadmap items.
- **A plugin enabled but not described** ("not from this marketplace"), or a
  doc in AGENTS.md's table that is **missing**: either the settings or the
  table is wrong. Offer to fix the file, never the page.
- **Layers broken** (red in the Code section): name the first one and offer
  /core:arch-view for the full picture.

The page summarises and links; the roadmap and architecture pages are their
own views (/core:plan-view, /core:arch-view). It is generated and gitignored:
never edit it. /core:handoff rebuilds it at the end of every session.
