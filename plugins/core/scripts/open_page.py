#!/usr/bin/env python3
"""Open a generated page in the user's browser, and print its path.

    sh "$AGENTIC_CORE/scripts/py.sh" open_page.py docs/views/plans/cpp-3d.html

The view skills used to hand the user a file:// link. In VS Code's chat that
link is not clickable, and a relative link opens the HTML source in the
editor, not the page (found 2026-12-15, reviewing a plan page). So the agent
opens the page itself, with the standard library's webbrowser: xdg-open on
Linux, the default app on Windows and macOS, and $BROWSER when it is set
(VS Code sets it in remote sessions to open on the client).

Relative paths are read from the project root. Prints the path relative to the
project, for the agent to give as a markdown link, and whether a browser
took it. No browser (an SSH shell, CI) is not an error: the path is still
printed. AGENTIC_NO_OPEN=1 prints without opening, for scripted runs.
Always exits 0.
"""
import os
import sys
import webbrowser
from pathlib import Path

from _common import project_root, setup_output


def main(argv):
    setup_output()
    if not argv:
        print("open_page: give the page's path")
        return 0
    root = project_root()
    for arg in argv:
        path = Path(arg)
        if not path.is_absolute():
            path = root / path
        path = path.resolve()
        try:
            shown = path.relative_to(root).as_posix()
        except ValueError:
            shown = str(path)
        if not path.is_file():
            print(f"open_page: {shown}: no such page")
            continue
        if os.environ.get("AGENTIC_NO_OPEN") == "1":
            print(f"open_page: {shown} (not opened: AGENTIC_NO_OPEN)")
            continue
        try:
            opened = webbrowser.open(path.as_uri())
        except (OSError, webbrowser.Error):
            opened = False
        state = "opened in the browser" if opened else "not opened: no browser here"
        print(f"open_page: {shown} ({state})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
