#!/usr/bin/env python3
"""Ad-hoc analysis charts: one data file in, one self-contained HTML page out.

    sh "$AGENTIC_CORE/scripts/py.sh" chart.py DATA --kind KIND --x COL [--y COL[,COL...]]
                                              [--group COL] [--title T] [--name N] [--keep] [--note TEXT]

DATA   .csv (header row) or .json (a list of objects). Numbers are parsed when
       every non-empty value of a column parses.
KIND   bar      one bar per --x category, --y summed per category (several --y: grouped)
       line     --y against a numeric or date --x, one line per --y column,
                or per value of --group COL
       scatter  --y against --x, both numeric
       hist     the distribution of --x (numeric), 20 bins unless --bins N
       heat     a grid: --x and --y are categories, --value COL summed per cell

Output: docs/views/charts/<name>.html, gitignored — scratch, for looking at
once. With --keep: docs/charts/<name>.html, meant to be committed because a
doc argues from it; the footer then names the data file and its SHA-1, so
anyone can tell whether the chart still matches its data.

No dependency: SVG written by hand, in the same page shell as the other views.
Exits 1 on a bad column or data file (it is run by hand, not by a hook).
"""
import argparse
import csv
import datetime
import hashlib
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import project_root, setup_output  # noqa: E402
from viewkit import esc, page  # noqa: E402

COLORS = ["var(--slate)", "var(--red)", "var(--ok)", "var(--warn)", "var(--mute)"]
W, H, L, R, T, B = 860, 420, 70, 20, 20, 60


def load(path):
    p = Path(path)
    if p.suffix.lower() == ".json":
        rows = json.loads(p.read_text(encoding="utf-8"))
        if isinstance(rows, dict):
            rows = next((v for v in rows.values() if isinstance(v, list)), [])
    else:
        with open(p, newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
    return [dict(r) for r in rows]


def num(v):
    if v is None or v == "":
        return None
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(str(v).replace(",", ""))
    except ValueError:
        return None


def date(v):
    try:
        return datetime.date.fromisoformat(str(v)[:10])
    except ValueError:
        return None


def column(rows, col):
    if rows and col not in rows[0]:
        raise SystemExit(f"chart: no column '{col}'. Columns: {', '.join(rows[0].keys())}")
    return [r.get(col) for r in rows]


def nice_ticks(lo, hi, n=5):
    if lo == hi:
        lo, hi = lo - 1, hi + 1
    step = 10 ** math.floor(math.log10((hi - lo) / n))
    for m in (1, 2, 2.5, 5, 10):
        if (hi - lo) / (step * m) <= n:
            step *= m
            break
    start = math.floor(lo / step) * step
    ticks, v = [], start
    while True:
        ticks.append(round(v, 10))
        if v >= hi - step * 0.001:
            return ticks
        v += step


def fmt(v):
    if abs(v) >= 1e6:
        return f"{v/1e6:g}M"
    if abs(v) >= 1e3:
        return f"{v/1e3:g}k"
    return f"{v:g}"


def frame(ylo, yhi, ylabel):
    ticks = nice_ticks(ylo, yhi)
    ylo, yhi = min(ticks[0], ylo), max(ticks[-1], yhi)
    sy = lambda v: T + (H - T - B) * (1 - (v - ylo) / ((yhi - ylo) or 1))
    s = [f'<svg viewBox="0 0 {W} {H}" width="{W}" role="img" font-size="12" fill="var(--ink)">']
    for t in ticks:
        y = sy(t)
        s.append(f'<line x1="{L}" x2="{W-R}" y1="{y:.1f}" y2="{y:.1f}" stroke="var(--rule)"/>'
                 f'<text x="{L-6}" y="{y+4:.1f}" text-anchor="end" fill="var(--mute)">{fmt(t)}</text>')
    s.append(f'<text x="14" y="{T+(H-T-B)/2}" transform="rotate(-90 14 {T+(H-T-B)/2})" text-anchor="middle" fill="var(--mute)">{esc(ylabel)}</text>')
    return s, sy


def legend(names):
    if len(names) < 2:
        return ""
    return '<p>' + " ".join(f'<span class="tag" style="border-color:{COLORS[i % 5]};color:{COLORS[i % 5]}">■ {esc(n)}</span>' for i, n in enumerate(names)) + "</p>"


def bar(rows, x, ys):
    cats, agg = [], {}
    for r in rows:
        c = str(r.get(x))
        if c not in agg:
            cats.append(c); agg[c] = [0.0] * len(ys)
        for i, y in enumerate(ys):
            agg[c][i] += num(r.get(y)) or 0
    vals = [v for c in cats for v in agg[c]]
    s, sy = frame(min(0, min(vals)), max(0, max(vals)), ", ".join(ys))
    bw = (W - L - R) / len(cats)
    gw = bw * 0.8 / len(ys)
    for ci, c in enumerate(cats):
        for i, v in enumerate(agg[c]):
            x0 = L + ci * bw + bw * 0.1 + i * gw
            y0, y1 = sy(max(v, 0)), sy(min(v, 0))
            s.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{gw-1:.1f}" height="{max(y1-y0,0.5):.1f}" fill="{COLORS[i % 5]}"><title>{esc(c)}: {v:g}</title></rect>')
        if len(cats) <= 40:
            s.append(f'<text x="{L+ci*bw+bw/2:.1f}" y="{H-B+16}" text-anchor="end" transform="rotate(-35 {L+ci*bw+bw/2:.1f} {H-B+16})">{esc(c[:18])}</text>')
    s.append("</svg>")
    return "".join(s) + legend(ys)


def xy(rows, x, ys, lines, group=""):
    xs = column(rows, x)
    if group:
        # one series per value of the group column: rows of three teams on one
        # line zigzag between them and mean nothing
        keys = list(dict.fromkeys(str(r.get(group)) for r in rows))
        y = ys[0]
        rows = [{x: r.get(x), f"{y} · {k}": r.get(y)} for k in keys for r in rows if str(r.get(group)) == k]
        ys = [f"{y} · {k}" for k in keys]
    dates = all(date(v) for v in xs if v not in (None, ""))
    conv = (lambda v: date(v).toordinal() if date(v) else None) if dates and num(xs[0]) is None else num
    pts = [[(conv(r.get(x)), num(r.get(y))) for r in rows] for y in ys]
    pts = [sorted((a, b) for a, b in p if a is not None and b is not None) for p in pts]
    allx = [a for p in pts for a, _ in p]; ally = [b for p in pts for _, b in p]
    if not allx:
        raise SystemExit("chart: no numeric points; check --x and --y")
    s, sy = frame(min(ally), max(ally), ", ".join(ys))
    xlo, xhi = min(allx), max(allx)
    sx = lambda v: L + (W - L - R) * ((v - xlo) / ((xhi - xlo) or 1))
    for t in nice_ticks(xlo, xhi, 8):
        if xlo <= t <= xhi and sx(t) < W - R - 30:
            lab = datetime.date.fromordinal(int(t)).isoformat() if dates and conv is not num else fmt(t)
            s.append(f'<text x="{sx(t):.1f}" y="{H-B+18}" text-anchor="middle" fill="var(--mute)">{lab}</text>')
    s.append(f'<text x="{L+(W-L-R)/2}" y="{H-12}" text-anchor="middle" fill="var(--mute)">{esc(x)}</text>')
    for i, p in enumerate(pts):
        c = COLORS[i % 5]
        if lines:
            d = " ".join(f'{"M" if k == 0 else "L"}{sx(a):.1f},{sy(b):.1f}' for k, (a, b) in enumerate(p))
            s.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="2"/>')
        if not lines or len(p) <= 60:
            s += [f'<circle cx="{sx(a):.1f}" cy="{sy(b):.1f}" r="{3 if lines else 3.5}" fill="{c}" fill-opacity="{1 if lines else .7}"><title>{a:g}, {b:g}</title></circle>' for a, b in p]
    s.append("</svg>")
    return "".join(s) + legend(ys)


def hist(rows, x, bins):
    v = [n for n in (num(r.get(x)) for r in rows) if n is not None]
    if not v:
        raise SystemExit(f"chart: column '{x}' has no numbers")
    lo, hi = min(v), max(v)
    w = (hi - lo) / bins or 1
    counts = [0] * bins
    for n in v:
        counts[min(int((n - lo) / w), bins - 1)] += 1
    s, sy = frame(0, max(counts), "count")
    bw = (W - L - R) / bins
    for i, c in enumerate(counts):
        s.append(f'<rect x="{L+i*bw:.1f}" y="{sy(c):.1f}" width="{bw-1:.1f}" height="{sy(0)-sy(c):.1f}" fill="var(--slate)"><title>{lo+i*w:g} – {lo+(i+1)*w:g}: {c}</title></rect>')
    for i in range(0, bins + 1, max(1, bins // 5)):
        s.append(f'<text x="{L+i*bw:.1f}" y="{H-B+18}" text-anchor="middle" fill="var(--mute)">{fmt(lo+i*w)}</text>')
    s.append(f'<text x="{L+(W-L-R)/2}" y="{H-12}" text-anchor="middle" fill="var(--mute)">{esc(x)} (n = {len(v)})</text></svg>')
    return "".join(s)


def heat(rows, x, y, value):
    xs, ys, cell = [], [], {}
    for r in rows:
        a, b = str(r.get(x)), str(r.get(y))
        if a not in xs: xs.append(a)
        if b not in ys: ys.append(b)
        cell[(a, b)] = cell.get((a, b), 0) + ((num(r.get(value)) or 0) if value else 1)
    hi = max(cell.values()) or 1
    cw, ch = min(60, (W - 140) / len(xs)), 26
    w, h = 140 + cw * len(xs), 30 + ch * len(ys) + 70
    s = [f'<svg viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" font-size="12" fill="var(--ink)">']
    for j, b in enumerate(ys):
        s.append(f'<text x="134" y="{30+j*ch+17}" text-anchor="end">{esc(b[:20])}</text>')
        for i, a in enumerate(xs):
            v = cell.get((a, b), 0)
            s.append(f'<rect x="{140+i*cw:.1f}" y="{30+j*ch}" width="{cw-2:.1f}" height="{ch-2}" fill="var(--slate)" fill-opacity="{0.06+0.94*v/hi:.2f}"><title>{esc(a)} × {esc(b)}: {v:g}</title></rect>')
    for i, a in enumerate(xs):
        X = 140 + i * cw + cw / 2
        s.append(f'<text x="{X:.1f}" y="{30+len(ys)*ch+14}" text-anchor="end" transform="rotate(-40 {X:.1f} {30+len(ys)*ch+14})">{esc(a[:14])}</text>')
    s.append("</svg>")
    return "".join(s) + f'<p class="note">Darker = more{(" " + esc(value)) if value else " rows"}; max {hi:g}.</p>'


def main(argv):
    setup_output()
    ap = argparse.ArgumentParser(prog="chart.py")
    ap.add_argument("data"); ap.add_argument("--kind", required=True, choices=["bar", "line", "scatter", "hist", "heat"])
    ap.add_argument("--x", required=True); ap.add_argument("--y", default="")
    ap.add_argument("--value", default=""); ap.add_argument("--bins", type=int, default=20)
    ap.add_argument("--title", default=""); ap.add_argument("--name", default="")
    ap.add_argument("--note", default=""); ap.add_argument("--keep", action="store_true")
    ap.add_argument("--group", default="", help="line/scatter: one series per value of this column")
    a = ap.parse_args(argv)
    root = project_root()
    data = Path(a.data)
    if not data.is_absolute():
        data = (Path.cwd() / data).resolve()
    if not data.exists():
        print(f"chart: no data file {a.data}"); return 1
    rows = load(data)
    if not rows:
        print("chart: the data file has no rows"); return 1
    column(rows, a.x)
    ys = [c for c in a.y.split(",") if c]
    for c in ys + ([a.value] if a.value else []):
        column(rows, c)
    if a.kind in ("bar", "line", "scatter") and not ys:
        print(f"chart: --kind {a.kind} needs --y"); return 1
    svg = {"bar": lambda: bar(rows, a.x, ys), "line": lambda: xy(rows, a.x, ys, True, a.group),
           "scatter": lambda: xy(rows, a.x, ys, False, a.group), "hist": lambda: hist(rows, a.x, a.bins),
           "heat": lambda: heat(rows, a.x, ys[0] if ys else a.x, a.value)}[a.kind]()
    if a.kind == "heat":
        default = f"{a.value or 'rows'} by {a.x} and {ys[0] if ys else a.x}"
    elif a.kind == "hist":
        default = f"distribution of {a.x}"
    else:
        default = f"{', '.join(ys)} by {a.x}" + (f", per {a.group}" if a.group else "")
    title = a.title or default
    name = a.name or "".join(ch if ch.isalnum() else "-" for ch in title.lower()).strip("-")[:60]
    try:
        rel = data.relative_to(root).as_posix()
    except ValueError:
        rel = data.name + " (outside the project)"
    sha = hashlib.sha1(data.read_bytes()).hexdigest()[:12]
    body = (f'<p class="note">{len(rows)} rows from <code>{esc(rel)}</code> (sha1 {sha}).</p>'
            + (f"<p>{esc(a.note)}</p>" if a.note else "") + f'<figure style="margin:0">{svg}</figure>')
    text = page(title, "chart · kept" if a.keep else "chart · scratch", body, root, [rel + f" sha1 {sha}"], "chart.py")
    out = root / "docs" / ("charts" if a.keep else "views/charts") / f"{name}.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(f"chart: wrote {out.relative_to(root).as_posix()}" + ("  (kept: commit it with its data)" if a.keep else "  (scratch, gitignored)"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
