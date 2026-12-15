#!/usr/bin/env python3
"""Install the Houdini side of the bridge, for this user, as a Houdini package.

    install_bridge.py                       print the plan, change nothing
    install_bridge.py --apply               do it
    install_bridge.py --remove [--apply]    take it out again
    install_bridge.py --target=PREFDIR      one Houdini user pref folder (default: every one found)

For each Houdini user preference folder (houdiniXX.Y) it copies bridge/ to
<pref>/claude_mcp_bridge/ and writes <pref>/packages/claude_mcp_bridge.json,
which puts that folder on PYTHONPATH and HOUDINI_PATH. Nothing else in the
Houdini install or the user's prefs is touched; removing the two is a full undo.

Pref folders: $HOUDINI_USER_PREF_DIR, else ~/houdiniXX.Y (Linux),
~/Documents/houdiniXX.Y (Windows), ~/Library/Preferences/houdini/XX.Y (macOS).
"""
import glob
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from install_common import Plan, args, program_files, setup_output, which_any  # noqa: E402

HERE = Path(__file__).resolve().parent.parent / "bridge"


def pref_dirs(target):
    if target:
        return [Path(target).expanduser()]
    env = os.environ.get("HOUDINI_USER_PREF_DIR", "").replace("__HVER__", "*")
    pats = [env] if env else []
    home = Path.home()
    pats += [str(home / "houdini[0-9]*.[0-9]*"), str(home / "Documents" / "houdini[0-9]*.[0-9]*"),
             str(home / "Library" / "Preferences" / "houdini" / "[0-9]*.[0-9]*")]
    found = []
    for p in pats:
        found += [Path(x) for x in glob.glob(p) if Path(x).is_dir()]
    return sorted(set(found))


def find_houdini():
    pats = ["/opt/hfs*/bin/houdini", "/Applications/Houdini/Houdini*/Frameworks/Houdini.framework/Versions/Current/Resources/bin/houdini"]
    pats += [os.path.join(p, "Side Effects Software", "Houdini*", "bin", "houdini.exe") for p in program_files()]
    return which_any(["houdini"], pats)


def main():
    setup_output()
    a = args()
    prefs = pref_dirs(a["target"])
    print(f"Houdini: {find_houdini() or 'not found in the usual places'}")
    if not prefs:
        print("No Houdini user pref folder found (houdiniXX.Y). Start Houdini once so it creates "
              "one, or pass --target=<pref folder>.")
        return 0
    plan = Plan(a["apply"])
    for pref in prefs:
        dest, pkg = pref / "claude_mcp_bridge", pref / "packages" / "claude_mcp_bridge.json"
        if a["remove"]:
            plan.remove(dest)
            plan.remove(pkg)
            continue
        for f in sorted(HERE.iterdir()):
            if f.is_file() and f.suffix in (".py", ".xml"):
                plan.copy(f, dest / f.name)
        plan.write(pkg, json.dumps({
            "enable": True,
            "env": [{"PYTHONPATH": {"value": "$HOUDINI_USER_PREF_DIR/claude_mcp_bridge", "method": "append"}}],
            "hpath": "$HOUDINI_USER_PREF_DIR/claude_mcp_bridge",
        }, indent=2) + "\n")
    plan.report(("remove" if a["remove"] else "install") + " Houdini bridge in " + ", ".join(p.name for p in prefs))
    if a["apply"] and not a["remove"]:
        print("Next: restart Houdini, then menu Claude > Start MCP bridge. Check with the houdini_status tool.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
