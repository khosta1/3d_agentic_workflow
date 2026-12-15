"""Installer helpers shared by every app bridge (copied into each plugin's scripts/).

Everything an installer does is first collected as a plan and printed; it
changes nothing unless --apply is given. The installer writes outside the
project (the app's own user folder), so the mcp-setup skill shows the plan to
the user and asks before running it again with --apply.

Source: shared/bridge/ of the baseline; overwritten by tools/sync_shared.py.
"""
import glob
import os
import shutil
import sys
from pathlib import Path

BEGIN = "# >>> claude mcp bridge (installed by the {app} plugin; delete this block to remove)"
END = "# <<< claude mcp bridge"


def setup_output():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


class Plan:
    def __init__(self, apply):
        self.apply = apply
        self.steps = []

    def copy(self, src, dst):
        self.steps.append(f"copy   {src.name} -> {dst}")
        if self.apply:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)

    def write(self, dst, text):
        self.steps.append(f"write  {dst}")
        if self.apply:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(text, encoding="utf-8")

    def remove(self, path):
        if path.exists():
            self.steps.append(f"remove {path}")
            if self.apply:
                shutil.rmtree(path) if path.is_dir() else path.unlink()

    def block(self, path, app, body):
        """Put `body` between the marker lines at the end of `path` (replaces an earlier block)."""
        old = path.read_text(encoding="utf-8") if path.exists() else ""
        new = strip_block(old, app).rstrip("\n")
        new = (new + "\n\n" if new else "") + BEGIN.format(app=app) + "\n" + body.rstrip("\n") + "\n" + END + "\n"
        if new != old:
            self.steps.append(f"edit   {path} (marked block{' replaced' if BEGIN.format(app=app) in old else ' added'})")
            if self.apply:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(new, encoding="utf-8")

    def unblock(self, path, app):
        if path.exists():
            old = path.read_text(encoding="utf-8")
            new = strip_block(old, app)
            if new != old:
                self.steps.append(f"edit   {path} (marked block removed)")
                if self.apply:
                    path.write_text(new, encoding="utf-8")

    def report(self, what):
        if not self.steps:
            print(f"{what}: nothing to do.")
            return
        print(f"{what}: {'done' if self.apply else 'PLAN (nothing changed; run again with --apply)'}")
        for s in self.steps:
            print("  " + s)


def strip_block(text, app):
    b = BEGIN.format(app=app)
    i = text.find(b)
    if i < 0:
        return text
    j = text.find(END, i)
    j = len(text) if j < 0 else j + len(END)
    return (text[:i].rstrip("\n") + "\n" + text[j:].lstrip("\n")).lstrip("\n") if text[:i].strip() else text[j:].lstrip("\n")


def which_any(names, patterns):
    """First executable found on PATH (names) or by glob (patterns), newest-looking first."""
    for n in names:
        p = shutil.which(n)
        if p:
            return p
    hits = []
    for pat in patterns:
        hits += [h for h in glob.glob(os.path.expanduser(pat)) if os.path.isfile(h)]
    return sorted(hits)[-1] if hits else None


def program_files():
    """Windows install roots from the environment (never a hard-coded drive)."""
    return [os.environ[k] for k in ("ProgramFiles", "ProgramW6432", "ProgramFiles(x86)") if os.environ.get(k)]


def args():
    a = sys.argv[1:]
    return {"apply": "--apply" in a, "remove": "--remove" in a,
            "target": next((x.split("=", 1)[1] for x in a if x.startswith("--target=")), None)}
