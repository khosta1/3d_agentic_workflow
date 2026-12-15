#!/usr/bin/env python3
"""Build docs/views/architecture.html: the layers and what really imports what.

    sh "$AGENTIC_CORE/scripts/py.sh" arch_view.py

With a `<!-- layers -->` block in docs/architecture.md, the boxes are the
declared layers and every arrow is a real import between them, red where it
breaks the declaration (arch_check.py's rules). Without one, the boxes are
the top-level folders and the page only shows what is, which is the first
thing to look at before declaring anything.

Boxes are stacked so that what imports nothing sits at the bottom: an arrow
pointing up is a dependency going the wrong way, visible without reading.
Always exits 0.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import project_root, setup_output  # noqa: E402
from arch_check import graph  # noqa: E402
from viewkit import esc, page, write  # noqa: E402

DASH = ' stroke-dasharray="6 4"'
NOT_OK = '<span class="tag t-ask">not allowed</span>'


def depths(groups, gedges):
    """Longest path down to a group that imports nothing; cycles cut."""
    out = {}

    def d(g, seen):
        if g in out:
            return out[g]
        if g in seen:
            return 0
        tg = [b for (a, b) in gedges if a == g and b != g]
        v = 0 if not tg else 1 + max(d(b, seen | {g}) for b in tg)
        out[g] = v
        return v
    for g in groups:
        d(g, frozenset())
    return out


def svg(g):
    files = g["files"]
    groups = list(dict.fromkeys([l["name"] for l in g["layers"]] + [f["group"] for f in files]))
    grp = {f["rel"]: f["group"] for f in files}
    gedges = {}
    for e in g["edges"]:
        a, b = grp[e["from"]], grp[e["to"]]
        if a != b:
            gedges[(a, b)] = gedges.get((a, b), 0) + 1
    bad_pairs = set()
    may = {l["name"]: set(l["may"]) for l in g["layers"]}
    for (a, b) in gedges:
        if a in may and b in may and b not in may[a]:
            bad_pairs.add((a, b))
    # declared layers stack by what they MAY import, so a wrong import points
    # up; undeclared folders stack by what they do import
    if g["layers"]:
        dep = depths(groups, {(l["name"], m): 1 for l in g["layers"] for m in l["may"]})
    else:
        dep = depths(groups, gedges)
    rows = {}
    for gname in groups:
        rows.setdefault(dep[gname], []).append(gname)
    nrows = max(rows) + 1 if rows else 1
    BW, BH, GX, GY, W = 190, 70, 40, 90, 900
    pos = {}
    for r, names in rows.items():
        y = 20 + (nrows - 1 - r) * (BH + GY)
        total = len(names) * BW + (len(names) - 1) * GX
        x0 = max(10, (W - total) / 2)
        for i, n in enumerate(names):
            pos[n] = (x0 + i * (BW + GX), y)
    H = 20 + nrows * (BH + GY)
    stats = {n: (sum(1 for f in files if f["group"] == n), sum(f["lines"] for f in files if f["group"] == n)) for n in groups}
    s = [f'<svg viewBox="0 0 {W} {H}" width="{W}" font-size="13" fill="var(--ink)">',
         '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
         '<path d="M0,0L10,5L0,10z" fill="context-stroke"/></marker></defs>']
    for (a, b), n in sorted(gedges.items()):
        (x1, y1), (x2, y2) = pos[a], pos[b]
        off = 14 if (b, a) in gedges else 0
        off = off if a < b else -off
        cx1, cx2 = x1 + BW / 2 + off, x2 + BW / 2 + off
        sy1 = y1 + BH if y2 > y1 else (y1 if y2 < y1 else y1 + BH / 2)
        sy2 = y2 if y2 > y1 else (y2 + BH if y2 < y1 else y2 + BH / 2)
        bad = (a, b) in bad_pairs
        col = "var(--red)" if bad else "var(--slate)"
        s.append(f'<path d="M{cx1:.0f},{sy1:.0f} C{cx1:.0f},{(sy1+sy2)/2:.0f} {cx2:.0f},{(sy1+sy2)/2:.0f} {cx2:.0f},{sy2:.0f}" '
                 f'fill="none" stroke="{col}" stroke-width="{1.5 + min(n, 20) / 5:.1f}" marker-end="url(#ah)"'
                 f'{DASH if bad else ""}><title>{esc(a)} → {esc(b)}: {n} import(s){" — NOT ALLOWED" if bad else ""}</title></path>')
        s.append(f'<text x="{(cx1+cx2)/2 + 6:.0f}" y="{(sy1+sy2)/2:.0f}" font-size="11.5" fill="{col}">{n}</text>')
    for n, (x, y) in pos.items():
        nf, nl = stats[n]
        s.append(f'<rect x="{x:.0f}" y="{y}" width="{BW}" height="{BH}" fill="var(--panel)" stroke="var(--ink)"/>'
                 f'<text x="{x + 12:.0f}" y="{y + 28}" font-weight="600" font-size="15">{esc(n)}</text>'
                 f'<text x="{x + 12:.0f}" y="{y + 50}" fill="var(--mute)">{nf} files · {nl:,} lines</text>')
    s.append("</svg>")
    return "".join(s), gedges, bad_pairs


def build(root):
    g = graph(root)
    if not g["files"]:
        return None, "no Python or C/C++ source found"
    pic, gedges, bad_pairs = svg(g)
    b = []
    if g["declared"]:
        b.append(f'<p>Boxes are the layers declared in <code>docs/architecture.md</code>; arrows are real imports, '
                 f'<b style="color:var(--red)">red and dashed</b> where the declaration does not allow them. '
                 f'What imports nothing sits at the bottom.</p>')
    else:
        b.append(f'<p>No layers declared ({esc(g["why"])}), so the boxes are top-level folders and nothing is judged. '
                 'Declare layers in the <code>&lt;!-- layers --&gt;</code> block of <code>docs/architecture.md</code> '
                 'to have the arrows checked.</p>')
    b.append('<div class="figs">'
             f'<div><b>{len(g["files"])}</b>source files</div>'
             f'<div><b>{len(g["edges"])}</b>imports inside the project</div>'
             f'<div><b>{len(g["layers"]) or len(set(f["group"] for f in g["files"]))}</b>{"layers" if g["declared"] else "folders"}</div>'
             f'<div><b style="color:var(--red)">{len(g["violations"])}</b>violations</div></div>')
    b.append(f'<figure style="margin:0;overflow-x:auto">{pic}</figure>')
    if g["violations"]:
        b.append('<h2>Violations</h2><table><tr><th>where</th><th>what</th></tr>')
        for v in g["violations"]:
            where, _, what = v.partition(": ")
            b.append(f'<tr><td><code>{esc(where)}</code></td><td>{esc(what)}</td></tr>')
        b.append('</table>')
    if g["declared"]:
        b.append('<h2>Declared</h2><table><tr><th>layer</th><th>paths</th><th>may import</th><th>forbidden</th></tr>')
        for l in g["layers"]:
            b.append(f'<tr><td>{esc(l["name"])}</td><td><code>{esc(", ".join(l["globs"]))}</code></td>'
                     f'<td>{esc(", ".join(l["may"]) or "(nothing)")}</td><td>{esc(", ".join(g["forbid"].get(l["name"], [])))}</td></tr>')
        b.append('</table>')
        if g["unassigned"]:
            b.append(f'<p class="note">In no layer, not judged: {esc(", ".join(g["unassigned"][:30]))}{" …" if len(g["unassigned"]) > 30 else ""}</p>')
    b.append('<h2>Imports between boxes</h2><table><tr><th>from</th><th>to</th><th>imports</th><th></th></tr>')
    for (a, c), n in sorted(gedges.items(), key=lambda kv: -kv[1]):
        b.append(f'<tr><td>{esc(a)}</td><td>{esc(c)}</td><td>{n}</td><td>{NOT_OK if (a, c) in bad_pairs else ""}</td></tr>')
    b.append('</table>')
    srcs = ["source files"] + (["docs/architecture.md layers"] if g["declared"] else [])
    return page(f"Architecture of {root.name}", "architecture view", "\n".join(b), root, srcs, "arch_view.py"), None


def main():
    setup_output()
    root = project_root()
    text, why = build(root)
    if text is None:
        print(f"arch_view: nothing written ({why}).")
        return 0
    out = write(root, "architecture.html", text)
    print(f"arch_view: wrote {out.relative_to(root).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
