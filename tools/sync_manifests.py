"""Write the plugin manifests from baseline.toml.

    python tools/sync_manifests.py           write .claude-plugin/marketplace.json
                                             and every plugins/*/.claude-plugin/plugin.json
    python tools/sync_manifests.py --check   change nothing; exit 1 if either is out of date

The manifests carry the identity (marketplace name, owner, repo URL, version)
that baseline.toml owns. Edited by hand they drift from it, and a fork would
publish under the original owner's name. Only the identity fields are written;
descriptions, keywords and the plugin list stay as written.

The marketplace is named [marketplace] dev_name when baseline.toml has one
(the development repo), else [marketplace] name (a release copy: release.py
removes dev_name from it).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _baseline import REPO, install_repo, load_baseline, setup_output  # noqa: E402


def expected(root):
    cfg = load_baseline(root)
    b, m = cfg["baseline"], cfg["marketplace"]
    url = f"https://github.com/{install_repo(cfg)}"
    out = {}
    mp = root / ".claude-plugin" / "marketplace.json"
    data = json.loads(mp.read_text(encoding="utf-8"))
    data["name"] = m.get("dev_name") or m["name"]  # the release copy has no dev_name
    data["owner"] = {"name": m["owner"]}
    data.setdefault("metadata", {})["version"] = b["version"]
    data["metadata"]["description"] = b["description"]
    for p in data.get("plugins", []):
        p["version"] = b["version"]
    out[mp] = data
    for pj in sorted(root.glob("plugins/*/.claude-plugin/plugin.json")):
        d = json.loads(pj.read_text(encoding="utf-8"))
        d["version"] = b["version"]
        d["author"] = {"name": m["owner"]}
        d["homepage"] = url
        d["repository"] = url
        out[pj] = d
    return out


def main(argv):
    setup_output()
    check = "--check" in argv
    root = REPO
    for a in argv:
        if a.startswith("--root="):
            root = Path(a.split("=", 1)[1]).resolve()
    stale = []
    for path, data in expected(root).items():
        text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
        if path.read_text(encoding="utf-8") != text:
            stale.append(path.relative_to(root))
            if not check:
                path.write_text(text, encoding="utf-8")
    if check:
        for s in stale:
            print(f"out of date: {s}")
        print("manifests: " + ("OUT OF DATE, run tools/sync_manifests.py" if stale else "in sync with baseline.toml"))
        return 1 if stale else 0
    print(f"wrote {len(stale)} manifest(s)" if stale else "manifests already in sync")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
