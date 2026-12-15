"""Write plugins/core/catalog.json: what every plugin of this marketplace brings.

    python tools/sync_catalog.py           write it
    python tools/sync_catalog.py --check   change nothing; exit 1 if it is out of date
    python tools/sync_catalog.py --root=DIR   for a release copy

A project's page (core's project_view.py) lists the skills, agents, hooks and
MCP tools the project has. The project's own files only name its plugins
(enabledPlugins), and where Claude Code keeps installed plugins is its own
business, so core carries this catalog instead: one entry per plugin, read
from the plugin folders here, each line from the file's own description.
release.py refuses a release whose catalog is out of date.
"""
import ast
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _baseline import REPO, setup_output  # noqa: E402

OUT = Path("plugins") / "core" / "catalog.json"


def frontmatter(path):
    """name/description/... of a SKILL.md or agent file (flat `key: value` lines)."""
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    out = {}
    for line in (m.group(1).splitlines() if m else []):
        k, sep, v = line.partition(":")
        if sep and not line.startswith(" "):
            out[k.strip()] = v.strip().strip('"')
    return out


def first_sentence(s):
    s = " ".join(s.split())
    m = re.match(r"(.+?[.!?])(\s|$)", s)
    return m.group(1) if m else s


def app_info(plug):
    """LABEL and TOOLS of an app plugin's scripts/app.py, read without running it."""
    app = plug / "scripts" / "app.py"
    if not app.exists():
        return None
    tree = ast.parse(app.read_text(encoding="utf-8"))
    vals = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name in ("LABEL", "TOOLS"):
                vals[name] = node.value
    tools = []
    for d in (vals["TOOLS"].elts if "TOOLS" in vals else []):
        if not isinstance(d, ast.Dict):
            continue
        entry = {}
        for k, v in zip(d.keys, d.values):
            if isinstance(k, ast.Constant) and k.value in ("name", "description"):
                try:
                    entry[k.value] = ast.literal_eval(v)
                except ValueError:
                    pass
        if "name" in entry:
            tools.append({"name": entry["name"], "description": first_sentence(entry.get("description", ""))})
    label = ast.literal_eval(vals["LABEL"]) if "LABEL" in vals else plug.name
    # run and status come from the shared mcp_server.py, the same for every app
    tools = [{"name": f"{plug.name}_run", "description": f"Run Python in the open {label} session; one undo step."},
             {"name": f"{plug.name}_status", "description": f"Is the {label} bridge running, which version and file are open."}] + tools
    port = None
    for f in (plug / "bridge").rglob("*.py"):
        m = re.search(r'Bridge\(\s*"[^"]+"\s*,\s*(\d+)', f.read_text(encoding="utf-8"))
        if m:
            port = int(m.group(1))
    return {"label": label, "port": port, "tools": tools}


def build(root):
    mp = json.loads((root / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    plugins = {}
    for entry in mp.get("plugins", []):
        plug = (root / entry["source"]).resolve()
        pj = json.loads((plug / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        name = pj["name"]
        skills = []
        for s in sorted(plug.glob("skills/*/SKILL.md")):
            fm = frontmatter(s)
            skills.append({"name": f"/{name}:{fm.get('name', s.parent.name)}",
                           "description": first_sentence(fm.get("description", "")),
                           "user_only": fm.get("disable-model-invocation") == "true"})
        agents = [{"name": frontmatter(a).get("name", a.stem),
                   "description": first_sentence(frontmatter(a).get("description", ""))}
                  for a in sorted(plug.glob("agents/*.md"))]
        hooks = []
        hj = plug / "hooks" / "hooks.json"
        if hj.exists():
            for event, groups in json.loads(hj.read_text(encoding="utf-8")).get("hooks", {}).items():
                for g in groups:
                    for h in g.get("hooks", []):
                        m = re.search(r"([\w-]+\.py)", h.get("command", ""))
                        script = m.group(1) if m else h.get("command", "")
                        desc = ""
                        f = plug / "scripts" / script
                        if m and f.exists():
                            doc = ast.get_docstring(ast.parse(f.read_text(encoding="utf-8"))) or ""
                            # "SessionStart hook: what … " -> the part after the event name
                            desc = first_sentence(doc.split("\n")[0].split(":", 1)[-1].strip())
                            desc = desc[:1].upper() + desc[1:]
                        hooks.append({"event": event, "script": script, "description": desc})
        item = {"description": first_sentence(pj.get("description", "")), "skills": skills,
                "agents": agents, "hooks": hooks}
        app = app_info(plug)
        if app:
            item["app"] = app
        plugins[name] = item
    return {"marketplace_version": mp.get("metadata", {}).get("version", ""), "plugins": plugins}


def main(argv):
    setup_output()
    root = REPO
    for a in argv:
        if a.startswith("--root="):
            root = Path(a.split("=", 1)[1]).resolve()
    text = json.dumps(build(root), indent=1, ensure_ascii=False) + "\n"
    out = root / OUT
    same = out.exists() and out.read_text(encoding="utf-8") == text
    if "--check" in argv:
        print("catalog: " + ("in sync with the plugins" if same else "OUT OF DATE, run tools/sync_catalog.py"))
        return 0 if same else 1
    if not same:
        out.write_text(text, encoding="utf-8")
    print("catalog: " + ("already in sync" if same else f"wrote {OUT.as_posix()}"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
