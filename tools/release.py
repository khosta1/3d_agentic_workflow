"""Cut the clean release: a copy of the product only, checked, never pushed.

    python tools/release.py --out=DIR            copy, then check the copy
    python tools/release.py --out=DIR --list     only print what would be copied

The product is what release.toml includes. This repo's own record (journal,
STATUS, decisions, ROADMAP, machine.md, seed/, the design snapshot) and every
user's registry stay out: the release is what another person clones to make
projects, and none of that is theirs.

The copy is refused, and the folder left for inspection, when:
- the manifests do not match baseline.toml (run tools/sync_manifests.py);
- tools/check_portable.py finds a path, an identity string or a private word;
- `claude plugin validate` fails on the marketplace or a plugin (skipped with a
  note when `claude` is not on PATH).

It never commits or pushes. Pushing the copy to the release repo named in
baseline.toml is a separate, deliberate step: the /release skill shows the
diff against the previous release and asks first.
"""
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _baseline import REPO, install_repo, load_baseline, setup_output  # noqa: E402
from _release_set import product_files  # noqa: E402

PY = sys.executable


def run(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout + r.stderr).strip()


def main(argv):
    setup_output()
    out = None
    for a in argv:
        if a.startswith("--out="):
            out = Path(a.split("=", 1)[1]).expanduser().resolve()
    files = product_files(REPO)
    if "--list" in argv or out is None:
        for f in files:
            print(f.relative_to(REPO).as_posix())
        print(f"{len(files)} files" + ("" if out else "  (give --out=DIR to copy)"))
        return 0
    if out.exists() and any(out.iterdir()):
        print(f"refused: {out} exists and is not empty")
        return 1
    if REPO in out.parents or out == REPO:
        print("refused: the release cannot go inside the repo")
        return 1
    for f in files:
        dst = out / f.relative_to(REPO)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, dst)
    cfg = load_baseline(REPO)
    import json
    import tomllib
    with open(REPO / "release.toml", "rb") as f:
        spec = tomllib.load(f)
    ov = REPO / spec.get("overlay", "release/")
    n_ov = 0
    if ov.is_dir():
        for f in sorted(x for x in ov.rglob("*") if x.is_file()):
            dst = out / f.relative_to(ov)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dst)
            n_ov += 1
    # The copy publishes under the product marketplace name: drop dev_name
    # from its baseline.toml and rewrite its manifests from that.
    bt = out / "baseline.toml"
    bt.write_text("".join(l for l in bt.read_text(encoding="utf-8").splitlines(keepends=True)
                          if not l.lstrip().startswith(("dev_name", "# the release in one Claude Code"))),
                  encoding="utf-8")
    run([PY, str(out / "tools/sync_manifests.py"), f"--root={out}"])
    m = cfg["marketplace"]
    settings = {"extraKnownMarketplaces": {m["name"]: {"source": {"source": "github", "repo": install_repo(cfg)}}},
                "enabledPlugins": {f"core@{m['name']}": True}}
    (out / ".claude").mkdir(exist_ok=True)
    (out / ".claude" / "settings.json").write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
    print(f"copied {len(files)} files + {n_ov} overlay to {out}  ({cfg['baseline']['name']} {cfg['baseline']['version']})")

    ok = True
    code, txt = run([PY, str(out / "tools/sync_manifests.py"), "--check", f"--root={out}"])
    print(txt.splitlines()[-1]); ok &= code == 0
    code, txt = run([PY, str(out / "tools/sync_shared.py"), "--check", f"--root={out}"])
    print(txt.splitlines()[-1]); ok &= code == 0
    code, txt = run([PY, str(out / "tools/sync_catalog.py"), "--check", f"--root={out}"])
    print(txt.splitlines()[-1]); ok &= code == 0
    code, txt = run([PY, str(REPO / "tools/check_portable.py"), f"--root={out}"])
    print(txt if code else txt.splitlines()[-1]); ok &= code == 0
    claude = shutil.which("claude") or next(iter(sorted(Path.home().glob(
        ".vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude*"))), None)
    if claude:
        targets = [out] + sorted(p.parent.parent for p in out.glob("plugins/*/.claude-plugin/plugin.json"))
        for t in targets:
            code, txt = run([claude, "plugin", "validate", str(t)])
            print(f"plugin validate {t.relative_to(out).as_posix() or '.'}: {'ok' if code == 0 else 'FAILED'}")
            if code:
                print(txt); ok = False
    else:
        print("plugin validate: skipped (claude not on PATH)")
    rel = cfg.get("release", {}).get("repo") or "(release repo not set in baseline.toml)"
    print(("RELEASE READY: " if ok else "RELEASE REFUSED: ") + str(out) + f"  -> {rel}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
