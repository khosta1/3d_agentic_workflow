#!/usr/bin/env python3
"""Build docs/views/plans/<name>.html: the user's page of a plan.

    sh "$AGENTIC_CORE/scripts/py.sh" plan_page.py            every plan
    sh "$AGENTIC_CORE/scripts/py.sh" plan_page.py cpp-3d     one plan

A plan has two readers. The agent reads docs/plans/<name>.md: complete, terse,
the one source. The user reviews a page: the same plan with its frontmatter as
figures, its sections linked, its open questions as cards and its diagrams
drawn. The page is built from the markdown, never written by hand, so the two
cannot disagree: a page typed by the agent goes stale the session after.

Diagrams are SVG files beside the plan, referenced by an image line:
    ![what the picture shows](<name>/shape.svg)
The agent reads the caption; the page inlines the drawing, so the SVG can use
the page's colours (currentColor, var(--red), var(--slate), var(--mute)). An
SVG holding a script is refused and named.

Markdown understood: # to ####, paragraphs, - and 1. lists (one nested
level), | tables |, ``` fences, > quotes (shown as a callout), `code`,
**bold**, *em*, [links](url), image lines. A section whose heading names
questions shows its numbered list as cards.

Generated and gitignored, like every view; plan_view.py rebuilds all of them.
Always exits 0 and prints each path, or why nothing was written.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import project_root, setup_output  # noqa: E402
from _roadmap import parse_frontmatter  # noqa: E402
from viewkit import esc, page, write  # noqa: E402

CSS = """
nav.toc{display:flex;flex-wrap:wrap;gap:4px 16px;border-bottom:1px solid var(--rule);padding:8px 0;margin:8px 0 4px}
nav.toc a{text-decoration:none;font-weight:600;font-size:15px;min-height:32px;display:inline-flex;align-items:center}
.callout{border-left:4px solid var(--red);background:var(--panel);padding:12px 16px;margin:16px 0}
.callout p{margin:.3em 0}
figure{margin:20px 0}figcaption{font-size:14px;color:var(--mute);margin-top:6px}
.wide{overflow-x:auto}
.qs{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:14px;list-style:none;padding:0;counter-reset:q}
.qs li{border-top:3px solid var(--ink);background:var(--panel);padding:12px 16px;counter-increment:q;max-width:none}
.qs li::before{content:counter(q);display:block;font:600 26px/1 Georgia,serif;color:var(--red);margin-bottom:4px}
pre{background:var(--panel);padding:12px 14px;overflow-x:auto}
"""

FENCE = re.compile(r"^\s*```")
HEAD = re.compile(r"^(#{1,4})\s+(.*)$")
ITEM = re.compile(r"^(\s*)([-*]|\d+\.)\s+(.*)$")
IMAGE = re.compile(r"^!\[([^\]]*)\]\(([^)\s]+)\)\s*$")
SEP = re.compile(r"^\|?\s*:?-{2,}")


def inline(s):
    keep = []

    def stash(m):
        keep.append(f"<code>{esc(m.group(1))}</code>")
        return f"\x00{len(keep) - 1}\x00"
    s = re.sub(r"`([^`]+)`", stash, s)
    s = esc(s)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)",
               lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>'
               if re.match(r"(https?:|#|[\w./-]+$)", m.group(2)) else m.group(0), s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*([^*\s][^*]*)\*(?![\w*])", r"<em>\1</em>", s)
    s = re.sub(r"(?<![\w])_([^_\s][^_]*)_(?![\w])", r"<em>\1</em>", s)
    return re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], s)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "s"


def figure(cap, ref, plan_dir, notes):
    p = (plan_dir / ref).resolve()
    if p.suffix.lower() != ".svg" or not p.is_file():
        notes.append(f"{ref}: not an SVG file beside the plan, shown as a link")
        return f'<p><a href="{esc(ref)}">{esc(cap or ref)}</a></p>'
    svg = p.read_text(encoding="utf-8", errors="replace")
    if re.search(r"<script|\son\w+\s*=", svg, re.I):
        notes.append(f"{ref}: holds a script or an event handler, not inlined")
        return f'<p class="note">Diagram {esc(ref)} refused: it holds a script.</p>'
    svg = re.sub(r"^\s*<\?xml[^>]*>\s*", "", svg)
    if "role=" not in svg[:300]:
        svg = svg.replace("<svg", f'<svg role="img" aria-label="{esc(cap)}"', 1)
    return f'<figure><div class="wide">{svg}</div><figcaption>{inline(cap)}</figcaption></figure>'


def table(rows):
    cells = [[c.strip() for c in re.split(r"(?<!\\)\|", r.strip().strip("|"))] for r in rows]
    head, body = cells[0], [c for i, c in enumerate(cells[1:]) if not (i == 0 and SEP.match(rows[1]))]
    out = ['<div class="wide"><table><tr>' + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr>"]
    out += ["<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body]
    return "".join(out) + "</table></div>"


def listing(items, cards):
    base = min(i[0] for i in items)
    ordered = items[0][1][0].isdigit()
    tag = "ol" if ordered else "ul"
    cls = ' class="qs"' if cards and ordered else ""
    out, sub = [f"<{tag}{cls}>"], []

    def flush():
        if sub:
            out[-1] = out[-1][:-5] + "<ul>" + "".join(f"<li>{inline(t)}</li>" for _, _, t in sub) + "</ul></li>"
            sub.clear()
    for ind, mark, text in items:
        if ind > base:
            sub.append((ind, mark, text))
            continue
        flush()
        out.append(f"<li>{inline(text)}</li>")
    flush()
    return "".join(out) + f"</{tag}>"


def render(body, plan_dir, notes):
    lines = body.splitlines()
    out, toc, i, section = [], [], 0, ""
    para = []

    def end_para():
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
            para.clear()
    while i < len(lines):
        line = lines[i]
        if FENCE.match(line):
            end_para()
            j = i + 1
            while j < len(lines) and not FENCE.match(lines[j]):
                j += 1
            out.append("<pre><code>" + esc("\n".join(lines[i + 1:j])) + "</code></pre>")
            i = j + 1
            continue
        m = HEAD.match(line)
        if m:
            end_para()
            level, text = len(m.group(1)), m.group(2).strip()
            if level == 1:
                i += 1
                continue                     # the page title already shows it
            if level == 2:
                section = text
                toc.append((slug(text), text))
            out.append(f'<h{level} id="{slug(text)}">{inline(text)}</h{level}>')
            i += 1
            continue
        m = IMAGE.match(line.strip())
        if m:
            end_para()
            out.append(figure(m.group(1), m.group(2), plan_dir, notes))
            i += 1
            continue
        if line.lstrip().startswith("|"):
            end_para()
            j = i
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                j += 1
            out.append(table(lines[i:j]))
            i = j
            continue
        if line.lstrip().startswith(">"):
            end_para()
            j, q = i, []
            while j < len(lines) and lines[j].lstrip().startswith(">"):
                q.append(lines[j].lstrip()[1:].strip())
                j += 1
            paras = [" ".join(g.split("\n")) for g in "\n".join(q).split("\n\n")]
            out.append('<div class="callout">' + "".join(f"<p>{inline(p)}</p>" for p in paras if p) + "</div>")
            i = j
            continue
        m = ITEM.match(line)
        if m:
            end_para()
            items = []
            while i < len(lines):
                m = ITEM.match(lines[i])
                if m:
                    items.append((len(m.group(1)), m.group(2), m.group(3).strip()))
                elif lines[i].strip() and lines[i].startswith((" ", "\t")) and items:
                    ind, mark, text = items[-1]
                    items[-1] = (ind, mark, text + " " + lines[i].strip())
                else:
                    break
                i += 1
            out.append(listing(items, "question" in section.lower()))
            continue
        if not line.strip():
            end_para()
        else:
            para.append(line.strip())
        i += 1
    end_para()
    return "\n".join(out), toc


def build(root, plan):
    meta, body = parse_frontmatter(plan)
    title = next((l[2:].strip() for l in body.splitlines() if l.startswith("# ")), plan.stem)
    notes = []
    html_body, toc = render(body, plan.parent, notes)
    rm = meta.get("roadmap") or []
    rm = rm if isinstance(rm, list) else [rm]
    asks = meta.get("asks", "")
    status = meta.get("status", "?")
    figs = ('<div class="figs">'
            f'<div><b>{esc(status)}</b>status</div>'
            f'<div><b style="color:var(--red)">{esc(asks or "0")}</b>open questions</div>'
            f'<div><b>{esc(", ".join(rm) or "-")}</b>roadmap</div>'
            f'<div><b>{esc(meta.get("date", "-"))}</b>written</div></div>')
    nav = ('<nav class="toc">' + "".join(f'<a href="#{s}">{esc(t)}</a>' for s, t in toc) + "</nav>") if toc else ""
    src = plan.relative_to(root).as_posix()
    foot = f'<p class="note">The plan is <code>{esc(src)}</code>: change it there and rebuild, never here.</p>'
    text = page(title, f"plan · {status}", figs + nav + html_body + foot, root, [src], "plan_page.py", CSS)
    return text, notes


def build_all(root, names=None):
    """[(path written, notes)] for the named plans, or every plan."""
    d = Path(root) / "docs" / "plans"
    plans = [p for p in sorted(d.glob("*.md")) if p.name.lower() != "readme.md"]
    if names:
        plans = [p for p in plans if p.stem in names]
    done = []
    for p in plans:
        text, notes = build(Path(root), p)
        done.append((write(root, f"plans/{p.stem}.html", text), notes))
    return done


def main(argv):
    setup_output()
    root = project_root()
    names = [a for a in argv if not a.startswith("-")]
    done = build_all(root, names)
    if not done:
        print("plan_page: nothing written (" + (f"no plan named {', '.join(names)}" if names else "no docs/plans/*.md") + ").")
        return 0
    for out, notes in done:
        print(f"plan_page: wrote {out.relative_to(root).as_posix()}")
        for n in notes:
            print(f"  note: {n}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
