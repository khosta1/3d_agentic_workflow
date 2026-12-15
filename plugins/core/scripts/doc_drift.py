#!/usr/bin/env python3
"""Stop hook: code changed, no doc did — say where the note would go.

A prompt, not a gate. Plenty of changes legitimately touch no doc; the message
costs a line and the omission it catches costs an afternoon three weeks later.

The test is negative: anything that is not a doc counts as code. A shared hook
cannot name a project's layout — v6 tested `^.. src/` and was inert in the
first project that had no src/.

Stop fires when Claude finishes each response, not when the session ends. v6
would have repeated itself every turn; this version speaks once per new set of
undocumented files, remembered per session under CLAUDE_PLUGIN_DATA. Its
output is a `systemMessage` for the user: plain stdout of a Stop hook is not
shown in the normal view.
"""

import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import git, project_root  # noqa: E402

DOC_PREFIXES = ("docs/", "ROADMAP.md", "AGENTS.md", "CLAUDE.md", "CHANGELOG.md", "README.md")

MESSAGE = ("Code changed, no doc did: %s. If something was decided, lost an hour, "
           "switched off or removed, it has a place: the doc-ritual skill's table "
           "(decisions.md, gotchas.md, features.md, History/).")


def changed_paths(root):
    out = git(root, "status", "--porcelain")
    if not out:
        return []
    paths = []
    for line in out.splitlines():
        path = line[3:]
        if " -> " in path:
            path = path.split(" -> ", 1)[1]
        paths.append(path.strip('"'))
    return paths


def already_said(session, key):
    base = os.environ.get("CLAUDE_PLUGIN_DATA") or tempfile.gettempdir()
    mark = Path(base) / "doc_drift" / ("%s.txt" % (session or "nosession"))
    try:
        if mark.exists() and mark.read_text() == key:
            return True
        mark.parent.mkdir(parents=True, exist_ok=True)
        mark.write_text(key)
    except OSError:
        pass
    return False


def main():
    try:
        data = json.loads(sys.stdin.read() or "{}")
    except (ValueError, OSError):
        data = {}
    root = project_root()
    paths = changed_paths(root)
    docs = [p for p in paths if p.startswith(DOC_PREFIXES)]
    code = [p for p in paths if not p.startswith(DOC_PREFIXES)]
    if not code or docs:
        return
    key = hashlib.sha1("\n".join(sorted(code)).encode()).hexdigest()
    if already_said(data.get("session_id"), key):
        return
    shown = ", ".join(code[:3]) + (" and %d more" % (len(code) - 3) if len(code) > 3 else "")
    print(json.dumps({"systemMessage": MESSAGE % shown}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
