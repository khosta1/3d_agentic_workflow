#!/usr/bin/env python3
"""What each document costs, against the tier budgets.

The four-tier model (guides/context-budget.md) only means something if someone
measures it. This is the someone.

    sh "$AGENTIC_CORE/scripts/py.sh" budget.py            the report
    sh "$AGENTIC_CORE/scripts/py.sh" budget.py --strict   exit 1 if a budget is exceeded

Token counts are an ESTIMATE -- characters divided by a per-kind ratio, no
tokeniser, no dependency. It is accurate to about 10%, which is far more
precision than a budget decision needs: the question is never "is it 14.2k or
15.8k", it is "has tier 1 quietly become tier 3".

For an exact count of a generated pack, read the number repomix printed when
pack.py built it.
"""

import re
import sys
from pathlib import Path

# The project, not this file's folder: the script lives in the plugin
# (see _common.project_root).
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import project_root, setup_output  # noqa: E402
ROOT = project_root()
setup_output()

# Prose tokenises at roughly 4 chars/token; code, with its punctuation and
# short identifiers, closer to 3.2. Splitting the two keeps the estimate honest
# for packs, which are mostly code, and for docs, which are mostly not.
CHARS_PER_TOKEN_PROSE = 4.0
CHARS_PER_TOKEN_CODE = 3.2

# Tier 0 is paid on every session of the project's life. The cap is a line
# count because that is what you can see while editing.
STARTUP_MAX_LINES = 150

# Files CLAUDE.md pulls in with an `@path` line are paid every session too.
# v6 never counted them; in v7 CLAUDE.md imports docs/STATUS.md, which must
# stay short precisely because of that.
IMPORT_MAX_LINES = {"docs/STATUS.md": 40}
IMPORT_RE = re.compile(r"^@(\S+)\s*$")

TIER1 = ["docs/architecture.md", "docs/decisions.md", "docs/gotchas.md"]
TIER1_MAX_TOKENS = 15_000
PACK_MAX_TOKENS = 80_000


def estimate(path, code=False):
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return 0, 0
    ratio = CHARS_PER_TOKEN_CODE if code else CHARS_PER_TOKEN_PROSE
    return int(len(text) / ratio), text.count("\n") + 1


# The cap applies to the FILLED router, not to the shipped template: the
# <!-- TEMPLATE --> blocks are instructions to the person bootstrapping and are
# deleted on the way past. Counting them made a fresh copy fail /budget on day
# one, which teaches the reader to ignore the tool (found 2026-09-13).
def strip_template_blocks(text):
    out, pending, depth = [], 0, 0
    for ln in text.splitlines(True):
        if "<!--" in ln and "TEMPLATE" in ln:
            depth += 1
        if depth:
            pending += 1
            if "-->" in ln:
                depth = 0
            continue
        out.append(ln)
    return "".join(out), pending


def line(name, tokens, extra="", flag=""):
    print("  %-34s %8s tokens  %s%s" % (name, "{:,}".format(tokens), extra, flag))


def main():
    over = []

    print("TIER 0 -- paid every session")
    # Count the shared router once and the adapter's own text separately.
    # Legacy CLAUDE-only projects remain supported by copied tool updates.
    startup = [ROOT / name for name in ("AGENTS.md", "CLAUDE.md")
               if (ROOT / name).exists()]
    total_lines = total_tokens = 0
    if not startup:
        print("  AGENTS.md missing -- no shared router or legacy CLAUDE.md found")
        over.append("startup router missing")
    elif not (ROOT / "AGENTS.md").exists():
        print("  Legacy CLAUDE.md only -- Codex shared startup is not configured")
    for path in startup:
        filled, pending = strip_template_blocks(
            path.read_text(encoding="utf-8", errors="replace"))
        tokens = int(len(filled) / CHARS_PER_TOKEN_PROSE)
        lines = len(filled.splitlines())
        total_lines += lines
        total_tokens += tokens
        extra = "%d lines" % lines
        if pending:
            extra += "  (+%d still in TEMPLATE blocks -- delete them)" % pending
        line(path.name, tokens, extra)
    flag = ""
    if total_lines > STARTUP_MAX_LINES:
        flag = "   <-- OVER: cap is %d lines" % STARTUP_MAX_LINES
        over.append("startup context")
    line("ROUTER (AGENTS.md + CLAUDE.md)", total_tokens,
         "%d lines" % total_lines, flag)

    imports = []
    claude = ROOT / "CLAUDE.md"
    if claude.exists():
        for ln in claude.read_text(encoding="utf-8", errors="replace").splitlines():
            m = IMPORT_RE.match(ln.strip())
            if m and m.group(1) != "AGENTS.md":
                imports.append(m.group(1))
    for rel in imports:
        path = ROOT / rel
        if not path.exists():
            line(rel, 0, "(imported by CLAUDE.md, absent)")
            continue
        filled, _ = strip_template_blocks(
            path.read_text(encoding="utf-8", errors="replace"))
        tokens = int(len(filled) / CHARS_PER_TOKEN_PROSE)
        lines = len(filled.splitlines())
        total_tokens += tokens
        flag = ""
        cap = IMPORT_MAX_LINES.get(rel)
        if cap and lines > cap:
            flag = "   <-- OVER: cap is %d lines" % cap
            over.append(rel)
        line(rel + " (@import)", tokens, "%d lines" % lines, flag)
    line("STARTUP TOTAL", total_tokens, "")

    print("\nTIER 1 -- read almost every session")
    total = 0
    for rel in TIER1:
        path = ROOT / rel
        if not path.exists():
            print("  %-34s   (absent)" % rel)
            continue
        tokens, lines = estimate(path)
        total += tokens
        line(rel, tokens, "%d lines" % lines)
    flag = ""
    if total > TIER1_MAX_TOKENS:
        flag = "   <-- OVER budget of %s" % "{:,}".format(TIER1_MAX_TOKENS)
        over.append("tier 1")
    line("TOTAL", total, "", flag)

    print("\nTIER 2 -- subsystem docs, loaded on demand")
    docs = sorted((ROOT / "docs").glob("*.md")) if (ROOT / "docs").exists() else []
    for path in docs:
        rel = path.relative_to(ROOT).as_posix()
        if rel in TIER1:
            continue
        tokens, lines = estimate(path)
        line(rel, tokens, "%d lines" % lines)

    print("\nTIER 3 -- generated packs")
    context = ROOT / "context"
    if not context.exists():
        print("  none built (packs module not enabled)")
    else:
        for path in sorted(context.glob("*.md")):
            tokens, _ = estimate(path, code=True)
            flag = ""
            if tokens > PACK_MAX_TOKENS:
                flag = "   <-- over %dk, probably two topics" % (PACK_MAX_TOKENS // 1000)
            line("context/" + path.name, tokens, "", flag)

    if over:
        print("\nOver budget: " + ", ".join(over))
        print("The fix for tier 0 is never compression -- it is moving an "
              "explanation into docs/ and leaving a pointer.")
        if "--strict" in sys.argv:
            sys.exit(1)


if __name__ == "__main__":
    main()
