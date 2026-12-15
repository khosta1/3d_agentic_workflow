"""Read ROADMAP.md items and docs/plans/ frontmatter. Shared by plan_view.py.

Item format (one line each, the scaffold's ROADMAP.md explains it):
    - [ ] R4 Short title  @ask  @plan:name  free note
    - [x] R3 Title        @done:2026-12-10
Lines inside ``` fences are examples of the format, not items: a fence in the
ROADMAP once made orient.py report a made-up @ask as real.
"""
import re
from pathlib import Path

ITEM = re.compile(r"^\s*-\s\[([ xX])\]\s+(\S+)\s+(.*)$")
TAG = re.compile(r"@([A-Za-z][\w-]*)(?::(\S+))?")


def parse_roadmap(path):
    """[(section, item_dict)] in file order. Missing file -> []."""
    p = Path(path)
    if not p.exists():
        return []
    items, section, fence = [], "", False
    for n, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if line.lstrip().startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        if line.startswith("## "):
            section = line[3:].strip()
            continue
        m = ITEM.match(line)
        if not m:
            continue
        done, rid, rest = m.group(1) != " ", m.group(2), m.group(3)
        tags = {}
        for t in TAG.finditer(rest):
            tags.setdefault(t.group(1), []).append(t.group(2) or "")
        first = TAG.search(rest)
        title = rest[: first.start()].strip() if first else rest.strip()
        note = TAG.sub("", rest[first.start():]).strip() if first else ""
        items.append({"section": section, "done": done, "id": rid, "title": title,
                      "tags": tags, "note": note, "line": n,
                      "bug": "bug" in section.lower()})
    return items


def parse_frontmatter(path):
    """The `---` block at the top of a plan, as {key: str | list}. Tiny YAML subset."""
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end < 0:
        return {}, text
    meta = {}
    for line in text[3:end].splitlines():
        line = line.split("#", 1)[0].rstrip()
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        v = v.strip()
        if v.startswith("[") and v.endswith("]"):
            v = [x.strip().strip("'\"") for x in v[1:-1].split(",") if x.strip()]
        else:
            v = v.strip("'\"")
        meta[k.strip()] = v
    body = text[end + 4:]
    return meta, body


def plans(root):
    out = []
    for p in sorted((Path(root) / "docs" / "plans").glob("*.md")):
        if p.name.lower() == "readme.md":
            continue
        meta, body = parse_frontmatter(p)
        title = next((l[2:].strip() for l in body.splitlines() if l.startswith("# ")), p.stem)
        out.append({"name": p.stem, "title": title, "meta": meta, "path": p})
    return out
