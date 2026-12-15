---
name: check
description: Check {{PROJECT_NAME}}'s Python before calling a change done - tools/check.py (every module parses and imports) and the tests - and report the result honestly. Use when a change is about to be called finished, when asked to check, test or verify, or when an import or syntax error needs reading.
---

1. `python tools/check.py` — every `.py` under `{{CODE_DIR}}/` parses, and
   every module imports. It runs nothing else, so it is always cheap enough
   to run. Exit 0 = clean.
2. Tests: `{{TEST_CMD}}` (when it says `none`, there are none yet: say so).

Report:
- **Clean** — say what ran.
- **Failed** — the first failure verbatim, file and line, and the intended fix.
- **Not run** — say so, and what is unverified as a result.

Passing proves the code loads; it proves nothing about behaviour. No test
written for the occasion without asking first. Then: `/core:invariants`.
