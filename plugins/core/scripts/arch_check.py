#!/usr/bin/env python3
"""Check the real imports against the layers declared in docs/architecture.md.

    sh "$AGENTIC_CORE/scripts/py.sh" arch_check.py           report, exit 1 on a violation
    sh "$AGENTIC_CORE/scripts/py.sh" arch_check.py --json    the graph as JSON (for arch_view.py)

The declaration is the `<!-- layers … -->` block of docs/architecture.md:

    core:  src/core/**          may import: (nothing)
    ui:    src/ui/**, src/app/* may import: core
    forbid: core -> PySide6, Qt

A file belongs to the first layer whose path globs match it (`**` any depth,
`*` one name). An import from layer A into layer B is allowed when B is A or
B is listed in A's `may import`. `forbid` names outside modules (a Python top
level package, the start of a C++ `<include>`) a layer must not use at all.

Python imports are read with `ast` (relative imports resolved); C++ includes
with a pattern on `#include "…"` / `<…>`, matched to a project file by path
suffix. Files under no layer are reported, not judged.

No block, or a block with only comments: nothing is declared, nothing is
checked, and it says so — an unfilled project is not a failing one.
"""
import ast
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import project_root, setup_output  # noqa: E402

SKIP = {".git", ".venv", "venv", "build", "dist", "__pycache__", "node_modules",
        "third_party", "extern", "vendor", ".claude", "docs"}
PY, CPP = {".py"}, {".h", ".hpp", ".hh", ".c", ".cpp", ".cc", ".cxx", ".inl"}
INCLUDE = re.compile(r'^\s*#\s*include\s*([<"])([^>"]+)[>"]')
LAYER = re.compile(r"^([\w-]+):\s*(.+?)\s+may import:\s*(.*)$")
FORBID = re.compile(r"^forbid:\s*([\w-]+)\s*->\s*(.+)$")


def glob_re(g):
    out, i = "", 0
    while i < len(g):
        if g[i:i + 3] == "**/":
            out += "(?:.*/)?"; i += 3
        elif g[i:i + 2] == "**":
            out += ".*"; i += 2
        elif g[i] == "*":
            out += "[^/]*"; i += 1
        elif g[i] == "?":
            out += "[^/]"; i += 1
        else:
            out += re.escape(g[i]); i += 1
    return re.compile(out + "$")


def read_layers(root):
    p = root / "docs" / "architecture.md"
    if not p.exists():
        return None, "no docs/architecture.md"
    m = re.search(r"<!--\s*layers\b(.*?)-->", p.read_text(encoding="utf-8", errors="replace"), re.S)
    if not m:
        return None, "no <!-- layers --> block in docs/architecture.md"
    layers, forbid = [], {}
    for line in m.group(1).splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        f = FORBID.match(line)
        if f:
            forbid.setdefault(f.group(1), []).extend(x.strip() for x in f.group(2).split(",") if x.strip())
            continue
        l = LAYER.match(line)
        if not l:
            print(f"arch_check: line not understood, ignored: {line}")
            continue
        may = [x.strip() for x in l.group(3).split(",") if x.strip() and x.strip() != "(nothing)"]
        layers.append({"name": l.group(1), "globs": [g.strip() for g in l.group(2).split(",") if g.strip()],
                       "may": may})
    if not layers:
        return None, "the layers block declares nothing yet (every line is a comment)"
    for l in layers:
        l["res"] = [glob_re(g) for g in l["globs"]]
    return {"layers": layers, "forbid": forbid}, None


def source_files(root):
    for p in sorted(root.rglob("*")):
        if p.is_file() and p.suffix in PY | CPP and not any(s in SKIP for s in p.relative_to(root).parts):
            yield p


def py_imports(path, rel):
    try:
        tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
    except SyntaxError:
        return []
    pkg = rel.rsplit("/", 1)[0].split("/") if "/" in rel else []
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            out += [(a.name, n.lineno, False) for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            if n.level:
                base = pkg[: len(pkg) - (n.level - 1)] if n.level > 1 else pkg
                mod = ".".join(base + ([n.module] if n.module else []))
                if n.module:
                    out.append((mod, n.lineno, True))
                    out += [(mod + "." + a.name, n.lineno, True) for a in n.names]
                else:
                    out += [(mod + "." + a.name, n.lineno, True) for a in n.names]
            elif n.module:
                out.append((n.module, n.lineno, False))
                out += [(n.module + "." + a.name, n.lineno, False) for a in n.names]
    return out


def build(root, decl):
    files = [p.relative_to(root).as_posix() for p in source_files(root)]
    fset = set(files)
    # dotted module name -> file, for every suffix of the path (src/pkg/a.py is
    # pkg.a and src.pkg.a), so imports resolve whatever the source root is
    modmap = {}
    for f in files:
        if f.endswith(".py"):
            parts = f[:-3].split("/")
            if parts[-1] == "__init__":
                parts = parts[:-1]
            for i in range(len(parts)):
                modmap.setdefault(".".join(parts[i:]), f)

    def layer_of(rel):
        for l in (decl or {}).get("layers", []):
            if any(r.match(rel) for r in l["res"]):
                return l["name"]
        return None

    edges, externals = [], []
    for f in files:
        path = root / f
        if f.endswith(".py"):
            for mod, line, rel_ in py_imports(path, f):
                tgt = modmap.get(mod)
                if tgt and tgt != f:
                    edges.append((f, tgt, line))
                elif not tgt and not rel_:
                    top = mod.split(".")[0]
                    if top not in modmap:
                        externals.append((f, top, line))
        else:
            for n, text in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                m = INCLUDE.match(text)
                if not m:
                    continue
                inc = m.group(2)
                local = (Path(f).parent / inc).as_posix()
                tgt = local if local in fset else next((x for x in files if x.endswith("/" + inc) or x == inc), None)
                if tgt:
                    edges.append((f, tgt, n))
                else:
                    externals.append((f, inc, n))
    edges = sorted(set(edges))
    lines = {f: sum(1 for _ in open(root / f, encoding="utf-8", errors="replace")) for f in files}
    return files, edges, externals, layer_of, lines


def check(decl, files, edges, externals, layer_of):
    by = {l["name"]: l for l in decl["layers"]}
    bad = []
    for a, b, line in edges:
        la, lb = layer_of(a), layer_of(b)
        if la and lb and la != lb and lb not in by[la]["may"]:
            bad.append(f"{a}:{line}: layer {la} imports layer {lb} ({b}); {la} may import: {', '.join(by[la]['may']) or '(nothing)'}")
    for f, mod, line in externals:
        la = layer_of(f)
        for name in decl["forbid"].get(la, []):
            # prefix of the first segment: "Qt" catches <QtWidgets/QWidget>
            if re.split(r"[/.]", mod)[0].startswith(name):
                bad.append(f"{f}:{line}: layer {la} uses forbidden {mod} (forbid: {la} -> {name})")
    unassigned = [f for f in files if not layer_of(f)]
    return bad, unassigned


def graph(root):
    """Everything arch_view.py draws. decl may be None (then: by top folder)."""
    decl, why = read_layers(root)
    files, edges, externals, layer_of, lines = build(root, decl)
    if decl:
        group = lambda f: layer_of(f) or "(no layer)"
        bad, unassigned = check(decl, files, edges, externals, layer_of)
    else:
        group = lambda f: f.split("/")[0] if "/" in f else "(root)"
        bad, unassigned = [], []
    return {"declared": bool(decl), "why": why,
            "layers": [{"name": l["name"], "globs": l["globs"], "may": l["may"]} for l in (decl or {}).get("layers", [])],
            "forbid": (decl or {}).get("forbid", {}),
            "files": [{"rel": f, "group": group(f), "lines": lines[f]} for f in files],
            "edges": [{"from": a, "to": b, "line": n} for a, b, n in edges],
            "violations": bad, "unassigned": unassigned}


def main(argv):
    setup_output()
    root = project_root()
    g = graph(root)
    if "--json" in argv:
        print(json.dumps(g, indent=1))
        return 0
    if not g["declared"]:
        print(f"arch_check: nothing declared ({g['why']}); nothing checked.")
        return 0
    for v in g["violations"]:
        print(v)
    if g["unassigned"]:
        print(f"arch_check: {len(g['unassigned'])} file(s) in no layer, not judged: "
              + ", ".join(g["unassigned"][:8]) + (" …" if len(g["unassigned"]) > 8 else ""))
    print(f"arch_check: {len(g['files'])} files, {len(g['edges'])} imports between them, "
          f"{len(g['layers'])} layers, {len(g['violations'])} violation(s)")
    return 1 if g["violations"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
