#!/usr/bin/env python3
"""Install the Nuke side of the bridge, for this user.

    install_bridge.py            print the plan, change nothing
    install_bridge.py --apply    do it
    install_bridge.py --remove [--apply]   take it out again

What it does: copies bridge/*.py into ~/.nuke/claude_mcp_bridge/ and adds a
marked block to ~/.nuke/menu.py that puts that folder on sys.path and adds the
Claude menu. Nuke reads ~/.nuke on every platform (Windows: %USERPROFILE%\\.nuke).
--target=DIR uses another .nuke folder (NUKE_PATH setups).
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from install_common import Plan, args, program_files, setup_output, which_any  # noqa: E402

HERE = Path(__file__).resolve().parent.parent / "bridge"


def find_nuke():
    pats = ["/opt/Nuke*/Nuke*", "/usr/local/Nuke*/Nuke*", "/Applications/Nuke*/Nuke*.app/Contents/MacOS/Nuke*"]
    pats += [os.path.join(p, "Nuke*", "Nuke*.exe") for p in program_files()]
    return which_any([], pats)


def main():
    setup_output()
    a = args()
    dot = Path(a["target"]).expanduser() if a["target"] else Path.home() / ".nuke"
    dest = dot / "claude_mcp_bridge"
    plan = Plan(a["apply"])
    if a["remove"]:
        plan.remove(dest)
        plan.unblock(dot / "menu.py", "nuke")
        plan.report("remove Nuke bridge")
        return 0
    exe = find_nuke()
    print(f"Nuke: {exe or 'not found in the usual places (fine: only ~/.nuke is needed)'}")
    print(f".nuke folder: {dot}{'' if dot.exists() else ' (does not exist yet; Nuke creates it on first start)'}")
    for f in sorted(HERE.glob("*.py")):
        plan.copy(f, dest / f.name)
    plan.block(dot / "menu.py", "nuke",
               "import sys as _sys\n"
               f"_sys.path.append({str(dest)!r})\n"
               "import claude_bridge\nclaude_bridge.add_menu()")
    plan.report("install Nuke bridge")
    if a["apply"]:
        print("Next: restart Nuke, then menu Claude > Start MCP bridge. Check with the nuke_status tool.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
