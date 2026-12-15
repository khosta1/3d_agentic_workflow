<!-- No `covers:` line on purpose. This file describes no source, so it cannot
     drift from any; tools/stale.py correctly ignores it. -->

# Conventions

How comments and docs are written in this project. Unlike the other files in
`docs/`, this one **ships filled** — these rules are project-independent, so
there is nothing to fill in and nothing to delete.

It is a **copy** of the baseline's version, laid down once by bootstrap: editable for this project, but edits should be
recorded at the bottom or the next update will quietly take them back. The
baseline guide argues the case to a person deciding whether to adopt the rule;
this file states the conclusion to whoever is applying it.

---

## Caveman for WHAT, prose for WHY

Added to the baseline **2026-09-12**.

> **A comment that describes is written in caveman. A comment that argues is
> written in prose, and is never compressed.**

Caveman drops articles, copulas, pronouns standing in for code, and hedges. It
keeps identifiers exact, numbers exact, and units. `->` instead of "becomes",
a colon instead of "means". The rule is about the English, not the language the
code is in — it reads the same in C++, Python or a shell script.


```python
# CAVEMAN - describes. No argument in it to lose.
# decode: shared pool. write: own pool, 1 thread.
# src ext -> slot via texture_slots.json, first match wins.

# PROSE - argues. Compressing this destroys the reason.
# Twenty 8K TIFFs occupy every thread for a minute, and a write job queued
# behind them never starts, so the progress dialog sits there forever and
# the signal that would close it never fires.
```

**Why the two halves are not the same material.** The arguing half is the only
thing in a repo that cannot be recovered by reading the code. The descriptive
half restates the line below it and goes stale the moment that line moves.
Compressing both treats a thing worth forty tokens and a thing worth an
afternoon as the same thing.

**Exempt, and not by judgement call:**

- any comment giving a reason, a history, or a thing that failed before
- every document under `docs/` — they argue by definition
- user-facing strings: window text, tooltips, dialogs, status messages. They
  are read while something is going wrong, not while studying the code.
- data: config keys, schema field names, anything a machine parses

**Never a retroactive sweep.** The convention governs new code and any comment
whose line is being touched anyway. Rewriting every comment in a mature tree
produces hundreds of diffs nobody asked for, and each one is a chance to delete
an argument by mistake.

---

## CHANGED HERE

Edits made for this project, so the next baseline update does not silently
revert them.

  (nothing yet)
