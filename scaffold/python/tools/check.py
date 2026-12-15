#!/usr/bin/env python3
"""The cheapest check of the Python in {{CODE_DIR}}/ : parse everything, import everything.

    python tools/check.py          exit 0 = clean

1. parse every .py (compile in memory: nothing written next to the sources)
2. import every module found under {{CODE_DIR}}/ (missing names, bad imports,
   a module that does work at import time and fails)

It runs no test and cooks nothing: a check that takes minutes stops being run.
"""
import importlib
import pkgutil
import sys
import traceback
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
CODE = ROOT / "{{CODE_DIR}}"


def main():
    if not CODE.is_dir():
        print(f"check: {CODE.relative_to(ROOT)}/ does not exist yet")
        return 0
    failures = []
    files = sorted(p for p in CODE.rglob("*.py") if "__pycache__" not in p.parts)
    for p in files:
        try:
            compile(p.read_text(encoding="utf-8"), str(p), "exec")
        except SyntaxError as e:
            failures.append(f"syntax  {p.relative_to(ROOT)}:{e.lineno}: {e.msg}")
    sys.path.insert(0, str(CODE))
    mods = [m.name for m in pkgutil.walk_packages([str(CODE)])]
    for name in mods:
        try:
            importlib.import_module(name)
        except Exception as e:
            tb = traceback.extract_tb(e.__traceback__)[-1]
            failures.append(f"import  {name}: {type(e).__name__}: {e}  ({Path(tb.filename).name}:{tb.lineno})")
    for f in failures:
        print(f)
    print(f"check: {len(files)} files parsed, {len(mods)} modules imported, {len(failures)} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
