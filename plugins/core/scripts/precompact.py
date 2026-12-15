#!/usr/bin/env python3
"""PreCompact hook: tell the user a compaction is about to happen.

v6 printed its reminder to stdout. For PreCompact, plain stdout is not shown
in the normal view and never reaches the model, so the
reminder most likely went unseen. It is now a `systemMessage`, which the user
sees. The model side is handled after the compaction instead, by orient.py on
SessionStart `compact`, which is the moment it can actually act.
"""

import json
import sys

MESSAGE = ("Compacting. If this session has unfinished state, run /core:handoff "
           "now: the summary keeps conclusions and loses what is half-done. "
           "Afterwards the orientation hook restores STATUS.md and the newest "
           "journal entry.")

if __name__ == "__main__":
    try:
        sys.stdin.read()
    except (OSError, ValueError):
        pass
    print(json.dumps({"systemMessage": MESSAGE}))
    sys.exit(0)
