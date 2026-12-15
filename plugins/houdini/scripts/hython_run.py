"""Run Houdini headless with hython: no window, no live session, a .hip on disk.

    hython_run.py find  [--version=X.Y]
        the hython this machine has, and the one that would be used
    hython_run.py run   SCRIPT|--code=PY [--hip=FILE] [--version=X.Y] [--timeout=SEC] [-- ARGS...]
        load FILE (if given), then run the script as __main__ with ARGS in sys.argv
    hython_run.py check HIP [--cook] [--version=X.Y] [--timeout=SEC]
        load HIP and list every node error and warning; --cook also cooks the
        display node of each network first. Exit 1 when there is an error.

Nothing is saved unless the script saves (hou.hipFile.save(path)). hython takes
a Houdini licence for as long as it runs.

Which hython: $HYTHON, else `hython` on PATH, else $HFS/bin, else the standard
install folders (newest first; --version=X.Y prefers that build).
"""
import glob
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from install_common import program_files, setup_output  # noqa: E402

EXE = "hython.exe" if os.name == "nt" else "hython"

# Runs inside hython (Houdini's own Python, older than 3.11 in older builds):
# keep it plain. The job arrives as JSON in an environment variable.
WRAPPER = r'''
import json, os, runpy, sys, traceback
job = json.loads(os.environ["CLAUDE_HYTHON_JOB"])
import hou
print("[hython] Houdini %s, Python %s" % (hou.applicationVersionString(), sys.version.split()[0]))
if job.get("hip"):
    try:
        hou.hipFile.load(job["hip"], suppress_save_prompt=True, ignore_load_warnings=True)
    except hou.LoadWarning as w:
        print("[hython] load warnings: %s" % w)
    print("[hython] loaded %s" % hou.hipFile.path())

def report():
    errors = warnings = 0
    for n in hou.node("/").allSubChildren():
        for kind, msgs in (("ERROR", n.errors()), ("warning", n.warnings())):
            for m in msgs:
                print("%-7s %s: %s" % (kind, n.path(), " ".join(str(m).split())))
                if kind == "ERROR":
                    errors += 1
                else:
                    warnings += 1
    print("[hython] check: %d error(s), %d warning(s)" % (errors, warnings))
    return errors

code = 0
try:
    if job["mode"] == "run":
        sys.argv = [job["script"]] + job["args"]
        runpy.run_path(job["script"], run_name="__main__")
    else:
        if job.get("cook"):
            for net in hou.node("/").allSubChildren():
                disp = getattr(net, "displayNode", None)
                d = disp() if callable(disp) else None
                if d is not None:
                    try:
                        d.cook(force=True)
                    except hou.OperationFailed:
                        pass  # reported below with the node's errors
        code = 1 if report() else 0
except SystemExit as e:
    code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
except Exception:
    traceback.print_exc()
    code = 1
sys.stdout.flush()
os._exit(code)
'''


def candidates():
    pats = ["/opt/hfs*/bin/hython",
            "/Applications/Houdini/Houdini*/Frameworks/Houdini.framework/Versions/Current/Resources/bin/hython"]
    pats += [os.path.join(p, "Side Effects Software", "Houdini*", "bin", EXE) for p in program_files()]
    found = []
    for pat in pats:
        found += sorted((h for h in glob.glob(pat) if os.path.isfile(h)), reverse=True)
    return found


def find(version=None):
    """(path, where it came from) or (None, why not)."""
    env = os.environ.get("HYTHON")
    if env:
        return (env, "$HYTHON") if os.path.isfile(env) else (None, f"$HYTHON points at nothing: {env}")
    import shutil
    on_path = shutil.which("hython")
    hfs = os.environ.get("HFS")
    from_hfs = os.path.join(hfs, "bin", EXE) if hfs else None
    pool = [p for p in [on_path, from_hfs] if p and os.path.isfile(p)] + candidates()
    if not pool:
        return None, "no hython found: set HYTHON=<path to hython>, or put Houdini's bin folder on PATH"
    if version:
        for p in pool:
            if version in p:
                return p, f"matches {version}"
        return pool[0], f"no build matching {version}; using the first found"
    return pool[0], "PATH" if pool[0] == on_path else ("$HFS" if pool[0] == from_hfs else "install folder")


def opts(argv):
    o = {"version": None, "timeout": 600, "hip": None, "code": None, "cook": False, "pos": [], "args": []}
    if "--" in argv:
        i = argv.index("--")
        argv, o["args"] = argv[:i], argv[i + 1:]
    for a in argv:
        if a.startswith("--version="):
            o["version"] = a.split("=", 1)[1]
        elif a.startswith("--timeout="):
            o["timeout"] = int(a.split("=", 1)[1])
        elif a.startswith("--hip="):
            o["hip"] = a.split("=", 1)[1]
        elif a.startswith("--code="):
            o["code"] = a.split("=", 1)[1]
        elif a == "--cook":
            o["cook"] = True
        elif a.startswith("--"):
            raise SystemExit(f"unknown option {a}\n\n{__doc__}")
        else:
            o["pos"].append(a)
    return o


def launch(hython, job, timeout):
    with tempfile.TemporaryDirectory(prefix="claude-hython-") as tmp:
        wrapper = Path(tmp) / "claude_hython_wrapper.py"
        wrapper.write_text(WRAPPER, encoding="utf-8")
        if job["mode"] == "run" and job.get("code") is not None:
            script = Path(tmp) / "claude_code.py"
            script.write_text(job.pop("code"), encoding="utf-8")
            job["script"] = str(script)
        env = dict(os.environ, CLAUDE_HYTHON_JOB=json.dumps(job), PYTHONUNBUFFERED="1")
        try:
            p = subprocess.run([hython, str(wrapper)], env=env, timeout=timeout)
        except subprocess.TimeoutExpired:
            print(f"[hython] stopped after {timeout} s (--timeout=SEC to allow more)")
            return 124
        return p.returncode


def main(argv):
    setup_output()
    if not argv or argv[0] not in ("find", "run", "check"):
        print(__doc__)
        return 2
    cmd, o = argv[0], opts(argv[1:])
    hython, why = find(o["version"])
    if cmd == "find":
        for c in candidates():
            print(f"  found  {c}")
        print(f"use: {hython} ({why})" if hython else why)
        return 0 if hython else 1
    if not hython:
        print(why)
        return 1
    if cmd == "run":
        if o["code"] is None and len(o["pos"]) != 1:
            print("run needs one SCRIPT or --code=PY")
            return 2
        script = None if o["code"] is not None else str(Path(o["pos"][0]).resolve())
        if script and not os.path.isfile(script):
            print(f"no such script: {script}")
            return 2
        job = {"mode": "run", "script": script, "code": o["code"], "args": o["args"],
               "hip": str(Path(o["hip"]).resolve()) if o["hip"] else None}
    else:
        if len(o["pos"]) != 1:
            print("check needs one HIP file")
            return 2
        hip = Path(o["pos"][0]).resolve()
        if not hip.is_file():
            print(f"no such file: {hip}")
            return 2
        job = {"mode": "check", "hip": str(hip), "cook": o["cook"]}
    if job.get("hip") and not os.path.isfile(job["hip"]):
        print(f"no such file: {job['hip']}")
        return 2
    print(f"[hython] {hython} ({why})", flush=True)
    return launch(hython, job, o["timeout"])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
