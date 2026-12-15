"""Copy the shared files into every plugin that carries them.

    python tools/sync_shared.py           write the copies
    python tools/sync_shared.py --check   change nothing; exit 1 if a copy differs

A plugin is installed alone (Claude Code caches each plugin by itself), so it
cannot import from a sibling plugin or from shared/: each one needs its own
copy. The copies are generated, never edited; this keeps them identical.

    plugins/core/scripts/py.sh        -> tools/py.sh, plugins/<every other plugin with scripts/>/scripts/py.sh
    shared/bridge/bridge_core.py      -> plugins/<app>/bridge/
    shared/bridge/mcp_server.py       -> plugins/<app>/scripts/
    shared/bridge/install_common.py   -> plugins/<app>/scripts/
(<app> = a plugin with a bridge/ folder)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _baseline import REPO, setup_output  # noqa: E402


def pairs(root):
    out = []
    py = root / "plugins" / "core" / "scripts" / "py.sh"
    out.append((py, root / "tools" / "py.sh"))
    for plug in sorted((root / "plugins").iterdir()):
        if not plug.is_dir() or plug.name == "core":
            continue
        if (plug / "scripts").is_dir():
            out.append((py, plug / "scripts" / "py.sh"))
        if (plug / "bridge").is_dir():
            sb = root / "shared" / "bridge"
            out += [(sb / "bridge_core.py", plug / "bridge" / "bridge_core.py"),
                    (sb / "mcp_server.py", plug / "scripts" / "mcp_server.py"),
                    (sb / "install_common.py", plug / "scripts" / "install_common.py")]
    return out


def main(argv):
    setup_output()
    root = REPO
    for a in argv:
        if a.startswith("--root="):
            root = Path(a.split("=", 1)[1]).resolve()
    check = "--check" in argv
    stale = []
    for src, dst in pairs(root):
        data = src.read_bytes()
        if not dst.exists() or dst.read_bytes() != data:
            stale.append(dst.relative_to(root).as_posix())
            if not check:
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(data)
    if check:
        for s in stale:
            print(f"differs: {s}")
        print("shared copies: " + ("OUT OF DATE, run tools/sync_shared.py" if stale else "identical to their source"))
        return 1 if stale else 0
    print(f"wrote {len(stale)} copies" if stale else "shared copies already identical")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
