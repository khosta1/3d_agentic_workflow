#!/usr/bin/env python3
"""SessionStart hook: what a new session would otherwise ask you.

Its stdout is added to Claude's context. One script for every SessionStart
source, branching on the `source` field Claude Code sends on stdin:

    startup, resume, clear   orientation: last commits, what is in flight,
                             open bugs and asks, stale docs
    compact                  the same, plus STATUS.md and the newest journal
                             entry, because compaction keeps conclusions and
                             loses state (half-done work, abandoned approaches,
                             the next step)

STATUS.md is already imported by CLAUDE.md; it is printed again after a
compaction anyway, because that is the one moment it must not be missing.

Also exports AGENTIC_CORE (this plugin's folder) through CLAUDE_ENV_FILE, so
later Bash commands and subagents can reach the scripts without knowing where
the plugin is installed.

Always exits 0: a hook that exits non-zero has its stdout dropped. Every section is skipped quietly when its file is absent,
so a project without a ROADMAP.md prints less, never an error.
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import PLUGIN_ROOT, git, project_root, setup_output  # noqa: E402

MAX_STATUS_LINES = 20       # git status --short beyond this is summarised
MAX_STALE_LINES = 25


def hook_input():
    if sys.stdin is None or sys.stdin.isatty():
        return {}
    try:
        return json.loads(sys.stdin.read() or "{}")
    except (ValueError, OSError):
        return {}


def export_env():
    env_file = os.environ.get("CLAUDE_ENV_FILE")
    if not env_file:
        return
    try:
        with open(env_file, "a", encoding="utf-8") as f:
            f.write('export AGENTIC_CORE="%s"\n' % PLUGIN_ROOT.as_posix())
    except OSError:
        pass


def section(title, body):
    body = body.rstrip()
    if body:
        print("## %s\n%s\n" % (title, body))


def roadmap_attention(root):
    """Open bugs and @ask items from ROADMAP.md.

    v7 format: one checkbox line per item (docs/decisions.md). A legacy
    roadmap without checkboxes still gets its `## Open bugs` block, as the v6
    hook printed it.
    """
    path = root / "ROADMAP.md"
    if not path.exists():
        return ""
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    bugs, asks, legacy, in_bugs, in_fence = [], [], [], False, False
    for line in lines:
        # A format example inside a code fence is not an item.
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if line.startswith("## "):
            in_bugs = line.lower().startswith("## open bugs")
            continue
        unchecked = re.match(r"\s*- \[ \] ", line)
        if in_bugs:
            if unchecked:
                bugs.append(line.strip())
            elif line.strip() and not re.fullmatch(r"[-*\s]*\(?none\)?\.?", line.strip(), re.I) and len(legacy) < 12:
                legacy.append(line.rstrip())
        if unchecked and "@ask" in line:
            asks.append(line.strip())
    out = []
    if bugs:
        out.append("Open bugs:\n" + "\n".join(bugs))
    elif legacy:
        out.append("Open bugs:\n" + "\n".join(legacy))
    if asks:
        out.append("Waiting on the user (@ask):\n" + "\n".join(asks))
    return "\n".join(out)


def stale_report(root):
    stale = Path(__file__).resolve().parent / "stale.py"
    try:
        proc = subprocess.run([sys.executable, str(stale)], cwd=str(root),
                              capture_output=True, text=True, timeout=60,
                              encoding="utf-8", errors="replace",
                              env={**os.environ, "CLAUDE_PROJECT_DIR": str(root)})
    except (OSError, subprocess.SubprocessError):
        return ""
    # stale.py exits 1 on drift: a report, not a failure.
    if proc.returncode != 1:
        return ""
    lines = proc.stdout.rstrip().splitlines()
    if len(lines) > MAX_STALE_LINES:
        lines = lines[:MAX_STALE_LINES] + ["… (%d more lines: /core:stale)" % (len(lines) - MAX_STALE_LINES)]
    return "\n".join(lines)


def newest_journal_entry(root):
    path = root / "docs" / "journal.md"
    if not path.exists():
        return ""
    text = path.read_text(encoding="utf-8", errors="replace")
    parts = re.split(r"(?m)^## ", text)
    if len(parts) < 2:
        return ""
    entry = "## " + parts[1]
    return re.sub(r"\n-{3,}\s*$", "", entry.rstrip())


def main():
    setup_output()
    source = hook_input().get("source", "startup")
    export_env()
    root = project_root()

    print("# Orientation (core plugin, %s) — %s\n" % (source, root.name))

    log = git(root, "log", "--oneline", "-5")
    if log is None:
        print("Not a git repository: no history or working-tree state.\n")
    else:
        section("Last commits", log)
        status = (git(root, "status", "--short") or "").splitlines()
        if len(status) > MAX_STATUS_LINES:
            status = status[:MAX_STATUS_LINES] + ["… %d more changed paths" % (len(status) - MAX_STATUS_LINES)]
        section("In flight (git status)", "\n".join(status) or "clean")

    section("Needs attention", roadmap_attention(root))
    section("Docs older than the code they cover", stale_report(root))

    if source == "compact":
        print("## Context was just compacted\n"
              "The summary keeps conclusions and loses state. If this session "
              "has work that is half-done, abandoned approaches, or a next step "
              "not yet in docs/journal.md, write the handoff now "
              "(/core:handoff) while it can still be reconstructed.\n")
        status_md = root / "docs" / "STATUS.md"
        if status_md.exists():
            section("docs/STATUS.md", status_md.read_text(encoding="utf-8", errors="replace"))
        section("Newest journal entry", newest_journal_entry(root))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # never let orientation break a session
        print("orientation failed: %s: %s" % (type(exc).__name__, exc))
    sys.exit(0)
