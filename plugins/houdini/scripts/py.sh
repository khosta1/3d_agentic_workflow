#!/bin/sh
# Run a core script with Python 3.11 or newer, on Windows (Git Bash) and Linux.
#
#   sh py.sh <script.py> [args...]
#
# The floor is 3.11: tomllib is stdlib from
# 3.11, and Houdini 21 ships 3.11, so it is the version these projects already
# have. A Python that is too old is skipped, not used and allowed to fail
# halfway through a report.
#
# Order: an explicit choice first, then the
# Windows py launcher -- the one thing that is right on a machine with three
# Pythons -- then whatever is on PATH. The Microsoft Store "python3" stub fails
# the version probe and is skipped.
#
# Always exits 0 when no Python is found, with the reason in text: a hook that
# exits non-zero has its output dropped.

here=$(cd "$(dirname "$0")" && pwd)
script="$1"
shift

probe='import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)'

if [ -n "$AGENTIC_PYTHON" ] && "$AGENTIC_PYTHON" -c "$probe" >/dev/null 2>&1; then
    exec "$AGENTIC_PYTHON" "$here/$script" "$@"
fi

if py -3 -c "$probe" >/dev/null 2>&1; then
    exec py -3 "$here/$script" "$@"
fi

for cand in python3.14 python3.13 python3.12 python3.11 python3 python; do
    if "$cand" -c "$probe" >/dev/null 2>&1; then
        exec "$cand" "$here/$script" "$@"
    fi
done

echo "agentic plugin: no Python 3.11+ found for $script ($here)."
echo "Tried: \$AGENTIC_PYTHON, py -3, python3.14..python3.11, python3, python."
echo "Install Python 3.11 or newer, or set AGENTIC_PYTHON to its full path."
exit 0
