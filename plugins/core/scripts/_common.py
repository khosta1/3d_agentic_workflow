"""Shared by every core script: where the project is, and safe output.

A script here lives in the plugin, not in the project it works on, so it must
never locate its subject relative to itself. In v6 every script did
`ROOT = Path(__file__).resolve().parent.parent`, which is the project when the
script sits in `tools/` and the plugin folder once it sits in a plugin: the
first run from the plugin measured the plugin instead of the project.
"""

import os
import subprocess
import sys
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent


def setup_output():
    # Windows consoles default to cp1252; one character outside it once killed
    # recall.py mid-report (UnicodeEncodeError). Every script that prints text it
    # did not write goes through this first.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def project_root():
    """The project being worked on.

    order: CLAUDE_PROJECT_DIR (set by Claude Code for hooks) -> git top level
    of the working dir -> the working dir.
    """
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    if env and Path(env).is_dir():
        return Path(env).resolve()
    try:
        proc = subprocess.run(["git", "rev-parse", "--show-toplevel"],
                              capture_output=True, text=True, timeout=10)
        if proc.returncode == 0 and proc.stdout.strip():
            return Path(proc.stdout.strip()).resolve()
    except (OSError, subprocess.SubprocessError):
        pass
    return Path.cwd().resolve()


def git(root, *args):
    """git output as text, or None when git or the repo is missing."""
    try:
        proc = subprocess.run(["git", *args], cwd=str(root),
                              capture_output=True, text=True, timeout=20,
                              encoding="utf-8", errors="replace")
    except (OSError, subprocess.SubprocessError):
        return None
    return proc.stdout if proc.returncode == 0 else None
