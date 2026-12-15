---
name: map
description: Regenerate docs/views/codemap.html (every type, field, function and include, with a weight chart per file) and report what moved - the heaviest files, types with no home, and whether AGENTS.md's code table still matches. Use when the user says map, codemap, where is the weight, or after files were added, split or moved.
argument-hint: "[source dirs, if the default is wrong]"
allowed-tools: Bash(scc:*), Read
---

Run:

```
sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" codemap.py $ARGUMENTS
```

and report the summary line: files, lines, types. When the user asked to see
the map, open it (`sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" open_page.py docs/views/codemap.html`) and give the
path as a relative markdown link; after a routine regeneration, do not.

Then say what is worth saying about the shape rather than repeating the
numbers:

- **The heaviest files**, and whether the weight sits where the design says it
  should. A file that has quietly become the biggest in the tree is usually
  three subsystems that never got separated.
- **A type with no home** — something defined in a file whose name has nothing
  to do with it.
- **Whether `AGENTS.md`'s code table still matches.** That table is the map an
  agent reads before opening anything; when it drifts, every session starts
  with a wrong turn. Line counts in it come from `scc` or from this run —
  never typed by hand.

`docs/views/codemap.html` is gitignored: regenerate, never commit. A map of code that
has moved is worse than no map, because it is believed.
