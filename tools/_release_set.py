"""The list of product files, from release.toml. Shared by release.py and check_portable.py."""
import fnmatch
import tomllib
from pathlib import Path


def product_files(root):
    root = Path(root)
    with open(root / "release.toml", "rb") as f:
        spec = tomllib.load(f)
    files = []
    for entry in spec["include"]:
        p = root / entry.rstrip("/")
        if p.is_dir():
            files += [q for q in p.rglob("*") if q.is_file()]
        elif p.is_file():
            files.append(p)
        else:
            print(f"release.toml: {entry} does not exist (skipped)")
    keep = []
    for f in sorted(set(files)):
        rel = f.relative_to(root).as_posix()
        if not any(fnmatch.fnmatch(rel, pat) for pat in spec.get("exclude", [])):
            keep.append(f)
    return keep
