"""Refuse anything in the product that only makes sense on one machine or for one person.

    python tools/check_portable.py              scan the product files of this repo (release.toml)
    python tools/check_portable.py --root=DIR   scan every file of a release copy

Exit 1 when something is found: this is a gate (release.py stops on it), not
a hook, so a non-zero exit is the point.

What it refuses:
1. Absolute home or drive paths: `C:\\...`, `/home/<name>`, `/Users/<name>`.
   A path that is right on the author's machine is wrong on every other one.
2. The owner and repo of baseline.toml outside baseline.toml and the two
   manifests (sync_manifests.py writes those). A fork changes one file, not a
   search across the tree.
3. The baseline's own name and marketplace name inside plugins/ and scaffold/:
   those parts land in other projects, where the scaffold uses {{BASELINE_NAME}}
   / {{MARKETPLACE_NAME}} and the plugin text says "the baseline".
4. The words listed in `forbidden` of private.toml in the per-user folder
   (names of people, private projects, hosts). They are kept out of the repo
   precisely because they are private, so the list itself cannot live here.

A line that must show such a string on purpose ends with `portable: ok`.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _baseline import REPO, config_dir, load_baseline, load_private, setup_output  # noqa: E402
from _release_set import product_files  # noqa: E402

IDENTITY_FILES = {"baseline.toml", ".claude-plugin/marketplace.json", ".claude/settings.json"}
# Built without the literal so this file does not trip its own rule 1.
PATH_RES = [
    # an upper-case drive, not after % ("%d:\n" in a format string is not a path)
    re.compile(r"(?<![A-Za-z0-9%])[A-Z]:" + r"\\{1,2}" + r"[A-Za-z]"),
    re.compile(r"/home" + r"/[a-z_][a-z0-9_-]*"),
    re.compile(r"/Users" + r"/[A-Za-z]"),
]
INSTALLED = ("plugins/", "scaffold/")
TEXT_EXT = {".md", ".py", ".sh", ".toml", ".json", ".html", ".txt", ".cmd", ".bat",
            ".yml", ".yaml", ".css", ".js", ".gitignore", ""}


def scan(root, files, cfg, private):
    m = cfg["marketplace"]
    identity = [s for s in {m["owner"], m["repo"], cfg.get("release", {}).get("repo", "")} if s]
    names = [s for s in {cfg["baseline"]["name"], m["name"], m.get("dev_name", "")} if s]
    forbidden = [w for w in private.get("forbidden", []) if w]
    hits = []
    for f in files:
        rel = f.relative_to(root).as_posix()
        if f.suffix.lower() not in TEXT_EXT:
            continue
        try:
            text = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        is_identity = rel in IDENTITY_FILES or rel.endswith(".claude-plugin/plugin.json")
        for n, line in enumerate(text.splitlines(), 1):
            if line.rstrip().endswith("portable: ok"):
                continue
            low = line.lower()
            for r in PATH_RES:
                if r.search(line):
                    hits.append((rel, n, "absolute path", r.search(line).group(0)))
            if not is_identity:
                for s in identity:
                    if s.lower() in low:
                        hits.append((rel, n, "identity (belongs in baseline.toml)", s))
            if rel.startswith(INSTALLED) and not is_identity:
                for s in names:
                    if s.lower() in low:
                        hits.append((rel, n, "baseline name in installed part", s))
            for w in forbidden:
                if re.search(r"(?<![A-Za-z0-9])" + re.escape(w.lower()) + r"(?![A-Za-z0-9])", low):
                    hits.append((rel, n, "private word", w))
    return hits


def main(argv):
    setup_output()
    root = REPO
    for a in argv:
        if a.startswith("--root="):
            root = Path(a.split("=", 1)[1]).resolve()
    cfg = load_baseline(root)
    private = load_private(load_baseline(REPO))
    files = product_files(root) if (root / "release.toml").exists() and root == REPO else \
        [f for f in root.rglob("*") if f.is_file() and ".git" not in f.parts]
    hits = scan(root, files, cfg, private)
    for rel, n, why, s in hits:
        print(f"{rel}:{n}: {why}: {s}")
    pv = config_dir(load_baseline(REPO)) / "private.toml"
    note = "" if private else f" (no private word list: {pv.name} not found in the per-user folder)"
    print(f"portable: {len(files)} files scanned, {len(hits)} problem(s){note}")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
