#!/usr/bin/env python3
"""Install the Blender side of the bridge, for this user, as an add-on.

    install_bridge.py                       print the plan, change nothing
    install_bridge.py --apply               do it (and enable the add-on if Blender is found)
    install_bridge.py --remove [--apply]    take it out again
    install_bridge.py --target=ADDONS_DIR   one add-ons folder (default: every Blender version found)

Copies bridge/ to <config>/<version>/scripts/addons/claude_mcp_bridge/ for each
Blender version that has a user config folder:
  Linux    $XDG_CONFIG_HOME/blender or ~/.config/blender
  Windows  %APPDATA%\\Blender Foundation\\Blender
  macOS    ~/Library/Application Support/Blender
With --apply and a Blender executable found, it then runs Blender in the
background once to enable the add-on and save the preferences. Otherwise:
Edit > Preferences > Add-ons, search "Claude", tick it.
"""
import glob
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from install_common import Plan, args, program_files, setup_output, which_any  # noqa: E402

HERE = Path(__file__).resolve().parent.parent / "bridge"
ENABLE = ("import addon_utils, bpy; addon_utils.enable('claude_mcp_bridge', default_set=True, persistent=True); "
          "bpy.ops.wm.save_userpref(); print('claude_mcp_bridge enabled')")


def config_roots():
    home = Path.home()
    roots = [Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config") / "blender",
             home / "Library" / "Application Support" / "Blender"]
    if os.environ.get("APPDATA"):
        roots.append(Path(os.environ["APPDATA"]) / "Blender Foundation" / "Blender")
    return [r for r in roots if r.is_dir()]


def addon_dirs(target):
    if target:
        return [Path(target).expanduser()]
    out = []
    for r in config_roots():
        out += [Path(v) / "scripts" / "addons" for v in glob.glob(str(r / "[0-9]*.[0-9]*")) if Path(v).is_dir()]
    return sorted(out)


def find_blender():
    pats = ["/opt/blender*/blender", "/usr/local/blender*/blender", "/Applications/Blender.app/Contents/MacOS/Blender"]
    pats += [os.path.join(p, "Blender Foundation", "Blender*", "blender.exe") for p in program_files()]
    return which_any(["blender"], pats)


def main():
    setup_output()
    a = args()
    exe = find_blender()
    print(f"Blender: {exe or 'not found in the usual places'}")
    dirs = addon_dirs(a["target"])
    if not dirs:
        print("No Blender user config folder found. Start Blender once so it creates one, "
              "or pass --target=<add-ons folder>.")
        return 0
    plan = Plan(a["apply"])
    for d in dirs:
        dest = d / "claude_mcp_bridge"
        if a["remove"]:
            plan.remove(dest)
            continue
        for f in sorted(HERE.glob("*.py")):
            plan.copy(f, dest / f.name)
    verb = "remove" if a["remove"] else "install"
    plan.report(f"{verb} Blender add-on in " + ", ".join(d.parent.parent.name for d in dirs))
    if a["apply"] and not a["remove"]:
        if exe:
            r = subprocess.run([exe, "-b", "--python-expr", ENABLE], capture_output=True, text=True, timeout=180)
            ok = "claude_mcp_bridge enabled" in r.stdout
            print("enable add-on: " + ("done" if ok else "FAILED, enable it by hand (Preferences > Add-ons > Claude)"))
        else:
            print("Enable it: Edit > Preferences > Add-ons, search \"Claude\", tick it.")
        print("Next: Claude > Start MCP bridge in Blender's top bar. Check with the blender_status tool.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
