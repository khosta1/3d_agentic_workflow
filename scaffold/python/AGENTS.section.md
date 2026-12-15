## Python

- **Check:** `python tools/check.py` parses and imports every module under
  `{{CODE_DIR}}/` (no dependency, seconds). Tests: `{{TEST_CMD}}`. How to
  report: the `check` skill.
- Runs on Python **{{PY_MIN}}+**: no syntax or stdlib call newer than that.
- A module imports cleanly with no side effect: no work at import time beyond
  definitions.
