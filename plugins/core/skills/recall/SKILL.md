---
name: recall
description: Search past Claude Code session transcripts for a decision, a symptom or an earlier attempt, then promote what is found into the right doc. Use when the user asks "did we already try", "what did we decide about", "last time", or half-remembers something from an earlier session.
argument-hint: "<what you half-remember>"
allowed-tools: Read, Edit
---

Search the transcripts:

```
sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" recall.py $ARGUMENTS
```

If this project's sessions turn up nothing, widen once with `--all` before
concluding it never happened — work often starts in a neighbouring project or
in a session that ran from a different directory.

## Read the hits carefully

A transcript is a record of what was **said**, not of what is **true**. An idea
discussed enthusiastically three weeks ago may never have been built, or may
have been built and reverted. Check the claim against the code or the git log
before repeating it as fact.

## Then promote it

This is the part that matters. A fact you had to dig a transcript for will be
dug for again, by you, in a month:

| what you found | where it belongs now |
|---|---|
| a trap that cost time | `docs/gotchas.md` |
| a choice and its reasoning | `docs/decisions.md` |
| an idea considered and turned down | `docs/decisions.md`, *Rejected* |
| something built and removed | `docs/History/` |
| something built and switched off | `docs/features.md`, DORMANT |

Report what you found, and what you wrote down. If the answer was already in a
doc and you simply did not look, say that too — it means the doc is in the
wrong place or badly titled, which is worth knowing.
