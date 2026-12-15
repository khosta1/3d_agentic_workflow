#!/usr/bin/env python3
"""Build docs/views/roadmap.html: where the project stands, from its own files.

    sh "$AGENTIC_CORE/scripts/py.sh" plan_view.py

Reads ROADMAP.md (items, skipping code fences), docs/plans/*.md (frontmatter:
status, date, roadmap, asks) and the Next / Blockers sections of
docs/STATUS.md. Writes one self-contained page: counts, what waits on the user
(@ask), what is next, each section as a progress bar and a list, every plan
with the items it delivers, linked to its page (plan_page.py, rebuilt here
too, so every plan page is as fresh as the roadmap).

The page is generated and gitignored: /core:handoff rebuilds it every session,
so it is never older than the last handoff. Nothing is typed into it by hand —
a roadmap page that has to be "re-checked against STATUS.md" is the failure
this replaces.

Always exits 0 and prints the path, or why nothing was written.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import project_root, setup_output  # noqa: E402
from _roadmap import parse_roadmap, plans  # noqa: E402
from viewkit import esc, page, write  # noqa: E402
from plan_page import build_all as build_plan_pages  # noqa: E402


LISTMARK = re.compile(r"^(\d+\.|-)\s*")


def status_sections(root):
    p = root / "docs" / "STATUS.md"
    if not p.exists():
        return {}
    out, cur = {}, None
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("## "):
            cur = line[3:].strip().lower()
            out[cur] = []
        elif cur and line.strip():
            out[cur].append(line.strip())
    return out


def md_inline(s):
    s = esc(s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)


def tag_html(item):
    out = []
    if item["done"]:
        d = (item["tags"].get("done") or [""])[0]
        out.append(f'<span class="tag t-done">done{(" " + esc(d)) if d else ""}</span>')
    if "ask" in item["tags"]:
        out.append('<span class="tag t-ask">waits on you</span>')
    for pl in item["tags"].get("plan", []):
        out.append(f'<span class="tag t-plan">plan: {esc(pl)}</span>')
    if item["bug"] and not item["done"]:
        out.append('<span class="tag t-bug">bug</span>')
    for k, vs in item["tags"].items():
        if k not in ("done", "ask", "plan"):
            out.extend(f'<span class="tag">{esc(k)}{(":" + esc(v)) if v else ""}</span>' for v in vs)
    return "".join(out)


def bar(done, total):
    w = 300
    f = 0 if total == 0 else round(w * done / total)
    return (f'<svg width="{w}" height="12" role="img" aria-label="{done} of {total} done">'
            f'<rect width="{w}" height="12" fill="var(--panel)"/>'
            f'<rect width="{f}" height="12" fill="var(--ok)"/></svg>')


def build(root):
    items = parse_roadmap(root / "ROADMAP.md")
    if not items:
        return None, "no ROADMAP.md items found"
    pls = plans(root)
    st = status_sections(root)
    open_ = [i for i in items if not i["done"]]
    asks = [i for i in open_ if "ask" in i["tags"]]
    bugs = [i for i in open_ if i["bug"]]
    b = ['<div class="figs">',
         f'<div><b>{len(items) - len(open_)}</b>done</div>',
         f'<div><b>{len(open_)}</b>open</div>',
         f'<div><b style="color:var(--red)">{len(asks)}</b>wait on you</div>',
         f'<div><b>{len(bugs)}</b>open bugs</div>',
         f'<div><b>{len(pls)}</b>plans</div></div>']
    if asks:
        b.append('<h2>Waiting on you</h2><table><tr><th>id</th><th>item</th><th>note</th></tr>')
        b += [f'<tr><td>{esc(i["id"])}</td><td>{md_inline(i["title"])}</td><td>{md_inline(i["note"])}</td></tr>' for i in asks]
        b.append('</table>')
    nxt = st.get("next") or []
    if nxt:
        b.append('<h2>Next, from STATUS.md</h2><div class="panel"><ol>')
        b += [f'<li>{md_inline(LISTMARK.sub("", l))}</li>' for l in nxt]
        b.append('</ol></div>')
    blk = [l for l in st.get("blockers", []) if "none" not in l.lower()]
    if blk:
        b.append('<h2>Blockers</h2><ul>' + "".join(f'<li>{md_inline(l.lstrip("- "))}</li>' for l in blk) + '</ul>')
    sections = []
    for i in items:
        if i["section"] not in sections:
            sections.append(i["section"])
    for s in sections:
        si = [i for i in items if i["section"] == s]
        d = sum(1 for i in si if i["done"])
        b.append(f'<h2>{esc(s or "Items")}</h2><p class="note">{d} of {len(si)} done</p>{bar(d, len(si))}')
        b.append('<table><tr><th style="width:5em">id</th><th>item</th><th style="width:16em">state</th></tr>')
        for i in si:
            style = ' style="color:var(--mute)"' if i["done"] else ""
            note = f'<br><small>{md_inline(i["note"])}</small>' if i["note"] else ""
            b.append(f'<tr{style}><td>{esc(i["id"])}</td><td>{md_inline(i["title"])}{note}</td><td>{tag_html(i)}</td></tr>')
        b.append('</table>')
    if pls:
        ids = {i["id"]: i for i in items}
        b.append('<h2>Plans</h2><table><tr><th>plan</th><th>status</th><th>date</th><th>delivers</th><th>open asks</th></tr>')
        for p in pls:
            m = p["meta"]
            rm = m.get("roadmap") or []
            rm = rm if isinstance(rm, list) else [rm]
            dl = ", ".join(f'{esc(r)}{" ✓" if r in ids and ids[r]["done"] else ""}' for r in rm)
            asks_ = m.get("asks") or []
            asks_ = asks_ if isinstance(asks_, list) else [asks_]
            b.append(f'<tr><td><a href="plans/{esc(p["name"])}.html">{md_inline(p["title"])}</a><br><code>docs/plans/{esc(p["name"])}.md</code></td>'
                     f'<td>{esc(m.get("status", "?"))}</td><td>{esc(m.get("date", ""))}</td>'
                     f'<td>{dl}</td><td>{esc("; ".join(asks_))}</td></tr>')
        b.append('</table>')
    name = root.name
    srcs = ["ROADMAP.md", "docs/STATUS.md"] + (["docs/plans/"] if pls else [])
    return page(f"Roadmap of {name}", "roadmap view", "\n".join(b), root, srcs, "plan_view.py"), None


def main():
    setup_output()
    root = project_root()
    text, why = build(root)
    if text is None:
        print(f"plan_view: nothing written ({why}).")
        return 0
    out = write(root, "roadmap.html", text)
    print(f"plan_view: wrote {out.relative_to(root).as_posix()}")
    for page_out, notes in build_plan_pages(root):     # every plan's page, kept as fresh as the roadmap
        print(f"plan_view: wrote {page_out.relative_to(root).as_posix()}")
        for n in notes:
            print(f"  note: {n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
