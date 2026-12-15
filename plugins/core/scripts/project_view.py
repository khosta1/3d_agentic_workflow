#!/usr/bin/env python3
"""Build docs/views/project.html: the project on one page, from its own files.

    sh "$AGENTIC_CORE/scripts/py.sh" project_view.py

What the project is (name, modules, baseline version), what it can do (every
skill, agent, hook and MCP tool of the plugins it enables, and its own
skills), how its code is laid out (the layers and imports arch_check reads),
where it stands (ROADMAP.md, STATUS.md), which doc owns what, how a session
runs, and links to the other views. It summarises and links: the roadmap and
architecture views stay their own pages.

Sources: .ai-base.lock, .claude/settings.json, AGENTS.md (its doc table),
ROADMAP.md, docs/STATUS.md, docs/architecture.md, the code, .claude/skills/,
and the catalog core carries (catalog.json: what each plugin brings). A
legacy project (no .ai-base.lock) gets the same page with what it has.

Generated and gitignored: /core:handoff rebuilds it with the roadmap view.
Always exits 0 and prints the path.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from _common import git, project_root, setup_output  # noqa: E402
from _roadmap import parse_roadmap  # noqa: E402
from plan_view import md_inline, status_sections  # noqa: E402
from viewkit import esc, page, write  # noqa: E402

KNOWN_VIEWS = {
    "roadmap.html": ("Roadmap", "where the project stands: every item, what waits on you, the plans", "/core:plan-view"),
    "architecture.html": ("Architecture", "the declared layers and the real imports between them", "/core:arch-view"),
}
LISTMARK = re.compile(r"^(\d+\.|-)\s*")
CSS_EXTRA = """
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:8px 40px}
.missing{color:var(--mute)}.bad{color:var(--red);font-weight:600}
ol.steps{padding-left:1.2em}ol.steps li{margin:.35em 0}
td.n{white-space:nowrap}tr.grp td{padding-top:18px;border-top:2px solid var(--ink);font-weight:600}
"""


def load_json(p):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def identity(root, lock):
    """(name, one line): the lock's answers, else AGENTS.md's title and first paragraph."""
    agents = root / "AGENTS.md"
    text = agents.read_text(encoding="utf-8", errors="replace") if agents.exists() else ""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    lines = text.splitlines()
    h1 = next((i for i, l in enumerate(lines) if l.startswith("# ")), None)
    ans = lock.get("answers", {})
    name = ans.get("PROJECT_NAME") or (lines[h1][2:].strip() if h1 is not None else "") or root.name
    one = ans.get("ONE_LINE", "")
    if not one and h1 is not None:
        para = []
        for line in lines[h1 + 1:]:
            s = line.strip()
            if not s:
                if para:
                    break
                continue
            if s.startswith(("#", "|", "@", "```")):
                break
            para.append(s)
        one = " ".join(para)
    return name, one


def doc_table(root):
    """Rows of the `| doc | subject |` table in AGENTS.md: [(path, subject)]."""
    p = root / "AGENTS.md"
    if not p.exists():
        return []
    rows, inside = [], False
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        if re.match(r"^\|\s*doc\s*\|", line, re.I):
            inside = True
            continue
        if inside:
            if not line.startswith("|"):
                break
            cells = [c.strip() for c in line.strip("|").split("|")]
            m = re.search(r"`([^`]+)`", cells[0]) if cells else None
            if m and len(cells) > 1:
                rows.append((m.group(1), cells[1]))
    return rows


def last_change(root, rel):
    out = git(root, "log", "-1", "--format=%cs", "--", rel)
    return out.strip() if out and out.strip() else None


def section_docs(root):
    rows = doc_table(root)
    src = "the doc table in AGENTS.md"
    if not rows:
        rows = [(p.relative_to(root).as_posix(), "") for p in sorted((root / "docs").glob("*.md"))]
        src = "docs/*.md (AGENTS.md has no doc table)"
    if not rows:
        return "", None
    b = ["<h2>Docs: one owner per fact</h2>", f'<p class="note">From {esc(src)}. Size and the date of the last commit that touched it.</p>',
         "<table><tr><th>doc</th><th>subject</th><th>size</th><th>last change</th></tr>"]
    for rel, subj in rows:
        p = root / rel.rstrip("/")
        if p.is_dir():
            n = sum(1 for x in p.rglob('*') if x.is_file())
            size = f"{n} file{'s' if n != 1 else ''}"
        elif p.is_file():
            size = f"{len(p.read_text(encoding='utf-8', errors='replace').splitlines())} lines"
        else:
            size = '<span class="missing">missing</span>'
        when = last_change(root, rel) or ('<span class="missing">uncommitted</span>' if p.exists() else "")
        b.append(f"<tr><td class=n><code>{esc(rel)}</code></td><td>{md_inline(subj)}</td><td>{size}</td><td>{when}</td></tr>")
    b.append("</table>")
    return "\n".join(b), "AGENTS.md"


def section_plan(root):
    items = parse_roadmap(root / "ROADMAP.md")
    if not items:
        return "", None, {}
    open_ = [i for i in items if not i["done"]]
    ask = [i for i in open_ if "ask" in i["tags"]]
    bugs = [i for i in open_ if i["bug"]]
    nxt = [i for i in open_ if not i["bug"] and "ask" not in i["tags"]][:6]
    figs = {"done": sum(i["done"] for i in items), "open": len(open_), "ask": len(ask), "bugs": len(bugs)}
    b = ["<h2>Where it stands</h2>", '<div class="cols"><div>']
    b.append(f"<h3>Waits on you ({len(ask)})</h3>" + ("<ul>" + "".join(
        f"<li><b>{esc(i['id'])}</b> {md_inline(i['title'])}</li>" for i in ask) + "</ul>" if ask else "<p class=\"note\">Nothing.</p>"))
    b.append(f"<h3>Next on the roadmap</h3>" + ("<ul>" + "".join(
        f"<li><b>{esc(i['id'])}</b> {md_inline(i['title'])}</li>" for i in nxt) + "</ul>" if nxt else "<p class=\"note\">Nothing open.</p>"))
    b.append("</div><div>")
    st = status_sections(root)
    for key in ("next", "blockers"):
        lines = st.get(key)
        if lines:
            b.append(f"<h3>STATUS.md: {key}</h3><ul>" + "".join(
                f"<li>{md_inline(LISTMARK.sub('', l))}</li>" for l in lines[:8]) + "</ul>")
    if bugs:
        b.append(f"<h3>Open bugs ({len(bugs)})</h3><ul>" + "".join(
            f"<li><b>{esc(i['id'])}</b> {md_inline(i['title'])}</li>" for i in bugs[:8]) + "</ul>")
    b.append("</div></div>")
    return "\n".join(b), "ROADMAP.md, docs/STATUS.md", figs


def section_arch(root):
    try:
        from arch_check import graph
        g = graph(root)
    except Exception as e:  # a page must still come out of a project the reader chokes on
        return f'<h2>Code</h2><p class="note">Not read: {esc(e)}</p>', None
    if not g["files"]:
        return '<h2>Code</h2><p class="note">No source files found yet.</p>', None
    groups = {}
    for f in g["files"]:
        s = groups.setdefault(f["group"], [0, 0])
        s[0] += 1
        s[1] += f["lines"] or 0
    b = ["<h2>Code</h2>"]
    if g["declared"]:
        bad = len(g["violations"])
        b.append(f'<p>{len(g["layers"])} layers declared in <code>docs/architecture.md</code>; '
                 f'{len(g["edges"])} imports between {len(g["files"])} files; '
                 + (f'<span class="bad">{bad} break{"s" if bad == 1 else ""} the declaration</span>' if bad else "none breaks the declaration")
                 + (f'; {len(g["unassigned"])} files in no layer' if g["unassigned"] else "") + ".</p>")
        may = {l["name"]: l["may"] for l in g["layers"]}
        b.append("<table><tr><th>layer</th><th>files</th><th>lines</th><th>may import</th></tr>")
        for name in [l["name"] for l in g["layers"]] + [k for k in groups if k not in may]:
            n, lines = groups.get(name, [0, 0])
            b.append(f"<tr><td><b>{esc(name)}</b></td><td>{n}</td><td>{lines}</td><td>{esc(', '.join(may.get(name, [])) or '-')}</td></tr>")
        b.append("</table>")
        if bad:
            b.append("<ul>" + "".join(f'<li class="bad">{esc(v)}</li>' for v in g["violations"][:6]) + "</ul>")
    else:
        b.append(f'<p class="note">No layers declared ({esc(g["why"])}): grouped by top folder. '
                 "Declaring them in <code>docs/architecture.md</code> turns this into a check.</p>")
        b.append("<table><tr><th>folder</th><th>files</th><th>lines</th></tr>")
        for name, (n, lines) in sorted(groups.items(), key=lambda kv: -kv[1][1]):
            b.append(f"<tr><td class=n><code>{esc(name)}</code></td><td>{n}</td><td>{lines}</td></tr>")
        b.append("</table>")
    return "\n".join(b), "the code, docs/architecture.md"


def section_tools(root, settings, catalog):
    enabled = [k.split("@")[0] for k, on in settings.get("enabledPlugins", {}).items() if on]
    plugs = catalog.get("plugins", {})
    own = sorted((root / ".claude" / "skills").glob("*/SKILL.md"))
    b = ["<h2>What Claude can do here</h2>"]
    if not enabled and not own:
        b.append('<p class="note">No plugins enabled in <code>.claude/settings.json</code> and no skills of its own.</p>')
        return "\n".join(b), {"skills": 0}
    b.append('<p class="note">Plugins enabled in <code>.claude/settings.json</code>; a plugin is only there once installed '
             "(<code>setup_claude.py</code> of the baseline, or <code>/plugins</code>). Skills marked <i>you</i> run only when you type them.</p>")
    rows, n_skills = [], 0
    for name in enabled:
        p = plugs.get(name)
        if not p:
            rows.append(f'<tr><td class=n><b>{esc(name)}</b></td><td colspan="2" class="missing">not from this marketplace: not described here</td></tr>')
            continue
        rows.append(f'<tr class="grp"><td colspan="3">{esc(name)} plugin <span class="note">{esc(p["description"])}</span></td></tr>')
        for s in p["skills"]:
            n_skills += 1
            who = ' <span class="tag">you</span>' if s["user_only"] else ""
            rows.append(f"<tr><td class=n><code>{esc(s['name'])}</code>{who}</td><td>skill</td><td>{esc(s['description'])}</td></tr>")
        for a in p["agents"]:
            rows.append(f"<tr><td class=n><code>{esc(a['name'])}</code></td><td>agent</td><td>{esc(a['description'])}</td></tr>")
        for h in p["hooks"]:
            rows.append(f"<tr><td class=n><code>{esc(h['script'])}</code></td><td>hook · {esc(h['event'])}</td><td>{esc(h.get('description', ''))}</td></tr>")
        for t in p.get("app", {}).get("tools", []):
            rows.append(f"<tr><td class=n><code>{esc(t['name'])}</code></td><td>MCP tool</td><td>{esc(t['description'])}</td></tr>")
    if own:
        rows.append('<tr class="grp"><td colspan="3">this project\'s own skills <span class="note">.claude/skills/</span></td></tr>')
    for s in own:
        text = s.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"^description:\s*(.+)$", text, re.M)
        desc = " ".join((m.group(1) if m else "").split())
        desc = re.match(r"(.+?[.!?])(\s|$)", desc).group(1) if re.match(r"(.+?[.!?])(\s|$)", desc) else desc
        n_skills += 1
        rows.append(f"<tr><td class=n><code>/{esc(s.parent.name)}</code></td><td>skill · this project</td><td>{esc(desc)}</td></tr>")
    b.append("<table><tr><th>name</th><th>kind</th><th>what it does</th></tr>" + "".join(rows) + "</table>")
    apps = [(n, plugs[n]["app"]) for n in enabled if n in plugs and "app" in plugs[n]]
    if apps:
        b.append("<h3>Apps Claude can drive</h3><table><tr><th>app</th><th>connect</th><th>port</th></tr>")
        for n, a in apps:
            how = f"<code>/{esc(n)}:mcp-setup</code> once, then Claude &gt; Start MCP bridge in {esc(a['label'])}"
            if any(s["name"] == f"/{n}:hython" for s in plugs[n]["skills"]):
                how += f"; headless: <code>/{esc(n)}:hython</code>"
            b.append(f"<tr><td><b>{esc(a['label'])}</b></td><td>{how}</td><td>{a.get('port') or ''}</td></tr>")
        b.append("</table>")
    return "\n".join(b), {"skills": n_skills}


def section_views(root):
    views = root / "docs" / "views"
    have = sorted(p.name for p in views.glob("*.html") if p.name != "project.html") if views.is_dir() else []
    b = ["<h2>Views</h2><ul>"]
    for name, (title, what, skill) in KNOWN_VIEWS.items():
        if name in have:
            b.append(f'<li><a href="{name}"><b>{title}</b></a>: {what}.</li>')
        else:
            b.append(f'<li class="missing"><b>{title}</b>: not built yet (<code>{skill}</code>).</li>')
    for name in have:
        if name not in KNOWN_VIEWS:
            b.append(f'<li><a href="{esc(name)}">{esc(name)}</a></li>')
    b.append("</ul>")
    return "\n".join(b)


def section_session(catalog, settings):
    enabled = {k.split("@")[0] for k, on in settings.get("enabledPlugins", {}).items() if on}
    if "core" not in enabled:
        return ""
    return """<h2>How a session runs</h2><ol class="steps">
<li><b>Starts:</b> <code>orient.py</code> puts the last commits, git status, open bugs and what waits on you into Claude's context.</li>
<li><b>Work:</b> <code>/core:decide</code> and <code>/core:gotcha</code> the moment something is decided or bites; <code>explorer</code> answers "where is X".</li>
<li><b>Each answer ends:</b> <code>doc_drift.py</code> notes code that changed with no doc.</li>
<li><b>Compaction:</b> <code>precompact.py</code> warns first; afterwards <code>orient.py</code> brings STATUS.md and the last journal entry back.</li>
<li><b>Before done:</b> <code>/core:invariants</code> checks every invariant and the declared layers.</li>
<li><b>Ends:</b> <code>/core:handoff</code> writes the journal, STATUS.md and ROADMAP.md, then rebuilds this page and the roadmap.</li>
</ol>"""


def build(root):
    lock = load_json(root / ".ai-base.lock")
    settings = load_json(root / ".claude" / "settings.json")
    catalog = load_json(HERE.parent / "catalog.json")
    name, one = identity(root, lock)
    srcs = [".ai-base.lock" if lock else "", ".claude/settings.json" if settings else ""]

    plan_html, plan_src, figs = section_plan(root)
    tools_html, tfigs = section_tools(root, settings, catalog)
    arch_html, arch_src = section_arch(root)
    docs_html, docs_src = section_docs(root)
    srcs += [plan_src or "", arch_src or "", docs_src or "", "core catalog " + catalog.get("marketplace_version", "?")]

    b = []
    if one:
        b.append(f"<p>{md_inline(one)}</p>")
    if lock:
        mods = ", ".join(lock.get("modules", []))
        b.append(f'<p class="note">Baseline {esc(lock.get("baseline", ""))} {esc(lock.get("version", ""))} (as last laid down or updated); '
                 f"modules: <b>{esc(mods)}</b>.</p>")
    else:
        b.append('<p class="note">Legacy project: no <code>.ai-base.lock</code>, so no module list; '
                 "everything below is read from the files it has.</p>")
    b.append('<div class="figs">'
             + (f'<div><b>{len(lock.get("modules", []))}</b>modules</div>' if lock else "")
             + f'<div><b>{tfigs["skills"]}</b>skills</div>'
             + (f'<div><b>{figs["open"]}</b>open items</div><div><b>{figs["ask"]}</b>wait on you</div>'
                f'<div><b>{figs["done"]}</b>done</div>' if figs else "")
             + "</div>")
    b.append(section_views(root))
    b += [plan_html, tools_html, arch_html, docs_html, section_session(catalog, settings)]
    body = f"<style>{CSS_EXTRA}</style>\n" + "\n".join(x for x in b if x)
    return page(name, "project view", body, root, [s for s in srcs if s], "project_view.py")


def main():
    setup_output()
    root = project_root()
    try:
        text = build(root)
    except Exception as e:  # never fail the handoff or bootstrap over a page
        print(f"project_view: nothing written ({type(e).__name__}: {e}).")
        return 0
    out = write(root, "project.html", text)
    print(f"project_view: wrote {out.relative_to(root).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
