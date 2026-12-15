---
paths:
  - "**/*.py"
---

# Python rules

- Standard library first; a new dependency is a `/core:decide`, not an import.
- Type hints on public functions; a docstring says what it is for, not how.
- No bare `except:`. Catch what you expect and let the rest surface.
- Paths with `pathlib`, text files with an explicit `encoding="utf-8"`
  (Windows defaults to cp1252).
