#!/usr/bin/env python3
"""Lay down, extend, shrink and update projects from the scaffold.

    bootstrap.py new    DIR --modules=core,python[,...] [--set KEY=VALUE ...]  [--apply]
    bootstrap.py add    DIR --modules=houdini                [--set ...]          [--apply]
    bootstrap.py remove DIR --modules=houdini                                     [--apply]
    bootstrap.py update DIR                                                       [--apply]
    bootstrap.py status DIR
    bootstrap.py lint                       check every scaffold module: placeholders, groups, no file laid down twice
    bootstrap.py modules                    list the modules and what they ask

Without --apply nothing is written: the plan is printed (every file, every
answer, every conflict) — the project is someone's repo, and the baseline's
first rule is a dry run and a yes before writing into it. It never commits.

What a project gets from a module (scaffold/<module>/):
- its files, with {{PLACEHOLDERS}} filled from --set, the module.toml default,
  or [auto] (DATE, BASELINE_*, MARKETPLACE_*, MODULES);
- its AGENTS.md section, between `<!-- module:x -->` / `<!-- /module:x -->`
  after the `<!-- modules: -->` marker;
- its .gitignore lines, in a marked block;
- its plugin, enabled in .claude/settings.json as <plugin>@<marketplace>;
- its [settings] table (e.g. env vars), merged into .claude/settings.json.
  The values as laid down are kept in .ai-base/base/settings.<module>.json:
  update replaces a value the project left alone and keeps one it changed;
  remove deletes only the values still as laid down.
A module may name a `group` in [module] (e.g. "window"): a project holds at
most one module of each group, and `new` / `add` refuse a second.

The record of what was laid down is `.ai-base.lock` (JSON) plus a copy of
each file *as laid down* in `.ai-base/base/` — both committed. That copy is
the common ancestor for `update`, a real three-way merge:
- project file unchanged since bootstrap  -> replaced by the new version;
- baseline unchanged, project edited      -> the project's edit is kept;
- both changed                            -> `git merge-file` merges them; a
  conflict is left in the file with markers and reported, never resolved
  silently (without git: the new version is written next to it as .baseline-new).
"""
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _baseline import REPO, install_repo, load_baseline, setup_output  # noqa: E402

SCAFFOLD = REPO / "scaffold"
LOCK = ".ai-base.lock"
BASE = Path(".ai-base") / "base"
PH = re.compile(r"\{\{([A-Z][A-Z0-9_]*)\}\}")
MARK = "<!-- modules:"
GI_BEGIN, GI_END = "# >>> module: {m}", "# <<< module: {m}"


# ---------------------------------------------------------------- modules
def module_names():
    return sorted(p.name for p in SCAFFOLD.iterdir() if (p / "module.toml").exists())


def load_module(name):
    p = SCAFFOLD / name / "module.toml"
    if not p.exists():
        raise SystemExit(f"bootstrap: no module '{name}'. Modules: {', '.join(module_names())}")
    with open(p, "rb") as f:
        m = tomllib.load(f)
    m.setdefault("ask", {}); m.setdefault("auto", {}); m.setdefault("sections", {})
    m.setdefault("gitignore", {}); m.setdefault("skip", {}); m.setdefault("settings", {})
    m["dir"] = p.parent
    return m


def resolve(names):
    """Requested modules plus what they require, core first, order kept."""
    out = []

    def visit(n):
        if n in out:
            return
        for r in load_module(n)["module"].get("requires", []):
            visit(r)
        out.append(n)
    for n in ["core"] + names:
        visit(n)
    return out


def check_groups(modules, had=()):
    """At most one module per [module] group (two window libraries would both
    own the main loop). `had` = modules already in the project, named first."""
    by = {}
    for n in modules:
        g = load_module(n)["module"].get("group")
        if g:
            by.setdefault(g, []).append(n)
    for g, ns in by.items():
        if len(ns) > 1:
            old = [n for n in ns if n in had]
            if old:
                new = [n for n in ns if n not in had]
                raise SystemExit(f"bootstrap: the project already has {old[0]} (group '{g}'); "
                                 f"remove it first to use {', '.join(new)}.")
            raise SystemExit(f"bootstrap: {', '.join(ns)} are all in group '{g}': choose one.")


def module_files(m, vals=None):
    """(path in the project, source file). A path may hold placeholders
    (`{{CODE_DIR}}/main.cpp`): filled from vals, left as is when vals is None."""
    skip = set(m["skip"].get("files", [])) | {"module.toml"} | set(m["sections"].values())
    for p in sorted(m["dir"].rglob("*")):
        rel = p.relative_to(m["dir"]).as_posix()
        if p.is_file() and rel not in skip and "__pycache__" not in p.parts:
            yield (render(rel, vals) if vals else rel), p


# ---------------------------------------------------------------- values
FROZEN = ("DATE", "BASELINE_VERSION", "MODULES")


def auto_values(cfg, modules, lock=None):
    """[auto] blanks. DATE, BASELINE_VERSION and MODULES describe the day the
    project was made (its first journal entry, its STATUS): once laid down they
    are history, so add and update reuse the values in the lock instead of
    rewriting that history. The marketplace values follow baseline.toml."""
    b, mk = cfg["baseline"], cfg["marketplace"]
    vals = {"DATE": datetime.date.today().isoformat(), "BASELINE_VERSION": b["version"],
            "BASELINE_NAME": b["name"], "MARKETPLACE_NAME": mk["name"],
            "MARKETPLACE_REPO": install_repo(cfg), "MODULES": ", ".join(modules)}
    if lock:
        vals.update({k: v for k, v in lock.get("auto", {}).items() if k in FROZEN})
    return vals


def answers_for(modules, given, old, project):
    vals, missing = {}, []
    for n in modules:
        for k, spec in load_module(n)["ask"].items():
            if k in given:
                vals[k] = given[k]
            elif k in old:
                vals[k] = old[k]
            elif "default" in spec:
                vals[k] = str(spec["default"]).replace("{dir}", project.name)
            else:
                missing.append(f"{k} ({n}): {spec.get('prompt', '')}")
    return vals, missing


def render(text, vals):
    return PH.sub(lambda m: vals.get(m.group(1), m.group(0)), text)


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


# ---------------------------------------------------------------- plan
class Plan:
    def __init__(self, project, apply):
        self.project, self.apply = project, apply
        self.lines, self.conflicts, self.writes = [], [], {}

    def note(self, s):
        self.lines.append(s)

    def write(self, rel, text, why):
        self.writes[rel] = text
        self.lines.append(f"{why:<9} {rel}")

    def delete(self, rel, why="delete"):
        self.writes[rel] = None
        self.lines.append(f"{why:<9} {rel}")

    def commit(self):
        if not self.apply:
            return
        for rel, text in self.writes.items():
            p = self.project / rel
            if text is None:
                if p.exists():
                    p.unlink()
                continue
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8", newline="\n")

    def report(self, title):
        print(f"{title}: {'DONE' if self.apply else 'PLAN, nothing written (add --apply)'}")
        for l in self.lines:
            print("  " + l)
        for c in self.conflicts:
            print("  CONFLICT " + c)


def read(project, rel):
    p = project / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def load_lock(project):
    p = project / LOCK
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- sections
def section_block(m, text):
    n = m["module"]["name"]
    return f"<!-- module:{n} -->\n{text.rstrip()}\n<!-- /module:{n} -->\n"


def set_section(agents, name, block):
    pat = re.compile(rf"<!-- module:{re.escape(name)} -->.*?<!-- /module:{re.escape(name)} -->\n?", re.S)
    if pat.search(agents):
        return pat.sub(lambda _: block if block else "", agents)
    if not block:
        return agents
    if MARK in agents:
        # after the marker and after every module section already there, so
        # sections keep the order they were added in
        end = agents.find("-->", agents.find(MARK)) + 3
        last = [m.end() for m in re.finditer(r"<!-- /module:[\w-]+ -->", agents) if m.start() > end]
        end = last[-1] if last else end
        return agents[:end].rstrip("\n") + "\n\n" + block + ("\n" + agents[end:].lstrip("\n") if agents[end:].strip() else "")
    return agents.rstrip("\n") + "\n\n" + block


def get_section(agents, name):
    m = re.search(rf"<!-- module:{re.escape(name)} -->.*?<!-- /module:{re.escape(name)} -->\n?", agents or "", re.S)
    return m.group(0) if m else None


def set_gitignore(text, name, lines):
    b, e = GI_BEGIN.format(m=name), GI_END.format(m=name)
    text = text or ""
    block = (b + "\n" + "\n".join(lines) + "\n" + e) if lines else ""
    i = text.find(b)
    if i >= 0:  # replace in place, so blocks keep their order
        j = text.find(e, i)
        j = len(text) if j < 0 else j + len(e)
        if block:
            return text[:i] + block + text[j:]
        return (text[:i].rstrip("\n") + "\n" + text[j:].lstrip("\n")) if text[:i].strip() else text[j:].lstrip("\n")
    if block:
        text = text.rstrip("\n") + ("\n\n" if text.strip() else "") + block + "\n"
    return text


def set_plugin(settings_text, plugin, marketplace, on):
    data = json.loads(settings_text) if settings_text else {}
    ep = data.setdefault("enabledPlugins", {})
    key = f"{plugin}@{marketplace}"
    if on:
        ep[key] = True
    else:
        ep.pop(key, None)
    return json.dumps(data, indent=2) + "\n"


# ---------------------------------------------------------------- settings
MISSING = object()


def render_tree(v, vals):
    if isinstance(v, dict):
        return {k: render_tree(x, vals) for k, x in v.items()}
    if isinstance(v, list):
        return [render_tree(x, vals) for x in v]
    return render(v, vals) if isinstance(v, str) else v


def leaves(tree, path=()):
    """(key path, value) of every non-table value of a [settings] tree."""
    for k, v in tree.items():
        if isinstance(v, dict) and v:
            yield from leaves(v, path + (k,))
        else:
            yield path + (k,), v


def get_path(data, path):
    for k in path:
        if not isinstance(data, dict) or k not in data:
            return MISSING
        data = data[k]
    return data


def set_path(data, path, value):
    for k in path[:-1]:
        if not isinstance(data.get(k), dict):
            data[k] = {}
        data = data[k]
    data[path[-1]] = value


def del_path(data, path):
    """Delete the value, then every table it leaves empty."""
    chain = [data]
    for k in path[:-1]:
        chain.append(chain[-1][k])
    chain[-1].pop(path[-1], None)
    for i in range(len(path) - 1, 0, -1):
        if chain[i] == {}:
            chain[i - 1].pop(path[i - 1], None)


def merge_settings(settings_text, new, base, name):
    """(settings text, notes). new = the module's [settings] now (None: removed),
    base = as laid down (None: never). A value the project changed is kept."""
    data = json.loads(settings_text) if settings_text else {}
    new_l, base_l, notes = dict(leaves(new or {})), dict(leaves(base or {})), []
    for path in sorted(set(new_l) | set(base_l)):
        cur, key = get_path(data, path), ".".join(path)
        old = base_l.get(path, MISSING)
        if cur is not MISSING and old is not MISSING and cur != old:
            notes.append(f"settings {key} ({name}) was changed in the project: kept")
            continue
        if cur is not MISSING and old is MISSING and path in new_l and cur != new_l[path]:
            notes.append(f"settings {key} ({name}) already set in the project: kept")
            continue
        if path in new_l:
            set_path(data, path, new_l[path])
        elif cur is not MISSING:
            del_path(data, path)
    return json.dumps(data, indent=2) + "\n", notes


def apply_settings(plan, m, vals, remove=False):
    """The module's [settings] into .claude/settings.json, through its base copy."""
    n, project = m["module"]["name"], plan.project
    base_rel = (BASE / f"settings.{n}.json").as_posix()
    base_text = plan.writes.get(base_rel, read(project, base_rel))
    base = json.loads(base_text) if base_text else None
    new = None if remove else (render_tree(m["settings"], vals) or None)
    if new is None and base is None:
        return
    st = plan.writes.get(".claude/settings.json", read(project, ".claude/settings.json"))
    text, notes = merge_settings(st, new, base, n)
    for x in notes:
        plan.note("kept      " + x)
    if json.loads(text) != json.loads(st or "{}"):
        plan.write(".claude/settings.json", text, "settings-" if remove else "settings")
    if new is None:
        plan.delete(base_rel)
    elif new != base:
        plan.write(base_rel, json.dumps(new, indent=2) + "\n", "base")


# ---------------------------------------------------------------- merge
def three_way(ours, base, theirs):
    """(text, conflicted). git merge-file when available, else theirs to a side file."""
    if ours == theirs:
        return ours, False
    if base == ours:
        return theirs, False
    if base == theirs:
        return ours, False
    git = shutil.which("git")
    if not git:
        return None, True
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        paths = []
        for name, t in (("ours", ours), ("base", base), ("theirs", theirs)):
            p = Path(td) / name
            p.write_text(t, encoding="utf-8", newline="\n")
            paths.append(str(p))
        r = subprocess.run([git, "merge-file", "-p", "-L", "project", "-L", "as laid down", "-L", "baseline now", *paths],
                           capture_output=True, text=True, encoding="utf-8")
        return r.stdout, r.returncode != 0


# ---------------------------------------------------------------- commands
def lay_down(plan, cfg, modules, new_mods, vals, lock, existing_ok):
    """Files, sections, gitignore and plugins of new_mods. Returns the lock file map additions."""
    files, project = {}, plan.project
    for n in new_mods:
        m = load_module(n)
        for rel, src in module_files(m, vals):
            text = render(src.read_text(encoding="utf-8"), vals)
            left = PH.findall(text) + PH.findall(rel)
            if left:
                raise SystemExit(f"bootstrap: {n}/{rel} uses undeclared placeholder(s): {', '.join(sorted(set(left)))}")
            cur = plan.writes.get(rel, read(project, rel))
            if rel == ".gitignore" and cur is not None:
                text = cur if text in cur else cur.rstrip("\n") + "\n\n" + text
            elif cur is not None and cur != text and not existing_ok:
                plan.conflicts.append(f"{rel} exists and differs: kept as is; the module's version is in {BASE.as_posix()}/{rel}")
                plan.write((BASE / rel).as_posix(), text, "base")
                files[rel] = sha(text)
                continue
            plan.write(rel, text, "create" if cur is None else "replace")
            plan.write((BASE / rel).as_posix(), text, "base")
            files[rel] = sha(text)
        sec = m["sections"].get("agents")
        if sec:
            block = section_block(m, render((m["dir"] / sec).read_text(encoding="utf-8"), vals))
            agents = plan.writes.get("AGENTS.md", read(project, "AGENTS.md")) or ""
            plan.write("AGENTS.md", set_section(agents, n, block), "section")
            plan.write((BASE / f"AGENTS.section.{n}.md").as_posix(), block, "base")
        gl = m["gitignore"].get("lines")
        if gl:
            gi = plan.writes.get(".gitignore", read(project, ".gitignore"))
            plan.write(".gitignore", set_gitignore(gi, n, gl), "gitignore")
        plug = m["module"].get("plugin")
        if plug:
            st = plan.writes.get(".claude/settings.json", read(project, ".claude/settings.json"))
            plan.write(".claude/settings.json", set_plugin(st, plug, cfg["marketplace"]["name"], True), "plugin")
        apply_settings(plan, m, vals)
    return files


def write_lock(plan, cfg, modules, vals, files, ask_keys, version=None):
    # the hash of what this run leaves in the file, sections and plugin lines
    # included, so `status` reports the user's edits and not bootstrap's own
    for rel in list(files):
        if plan.writes.get(rel) is not None:
            files[rel] = sha(plan.writes[rel])
    # version = the baseline version the project was last updated to; add and
    # remove keep it (they lay down a module, they do not update the rest)
    lock = {"baseline": cfg["baseline"]["name"], "version": version or cfg["baseline"]["version"],
            "marketplace": cfg["marketplace"]["name"], "modules": modules,
            "answers": {k: v for k, v in vals.items() if k in ask_keys},
            "auto": {k: vals[k] for k in FROZEN if k in vals},
            "files": dict(sorted(files.items())),
            "updated": datetime.date.today().isoformat()}
    plan.write(LOCK, json.dumps(lock, indent=2) + "\n", "lock")


def ask_keys(modules):
    return {k for n in modules for k in load_module(n)["ask"]}


def parse_common(argv):
    given, mods, apply = {}, [], "--apply" in argv
    i = 0
    while i < len(argv):
        a = argv[i]
        if a.startswith("--modules="):
            mods = [x.strip() for x in a.split("=", 1)[1].split(",") if x.strip()]
        elif a == "--set" and i + 1 < len(argv):
            k, _, v = argv[i + 1].partition("="); given[k.strip()] = v; i += 1
        elif a.startswith("--set="):
            k, _, v = a[6:].partition("="); given[k.strip()] = v
        i += 1
    pos = [a for a in argv if not a.startswith("--") and "=" not in a]
    return pos, mods, given, apply


def register(project, cfg, modules, state="active"):
    try:
        import registry
        registry.upsert(project, modules=modules, version=cfg["baseline"]["version"], state=state)
        print(f"registry: {project.name} recorded")
    except Exception as e:  # the project is laid down; the books are secondary
        print(f"registry: not updated ({e})")


def cmd_new(argv):
    pos, mods, given, apply = parse_common(argv)
    if not pos:
        raise SystemExit("bootstrap new DIR --modules=core,...")
    project = Path(pos[0]).expanduser().resolve()
    if project.exists() and any(p for p in project.iterdir() if p.name != ".git"):
        raise SystemExit(f"bootstrap: {project} is not empty. Use `add` for an existing project.")
    cfg = load_baseline()
    modules = resolve([m for m in mods if m != "core"])
    check_groups(modules)
    vals, missing = answers_for(modules, given, {}, project)
    if missing:
        print("bootstrap: answers needed (pass --set KEY=VALUE):")
        for m in missing:
            print("  " + m)
        return 2
    vals.update(auto_values(cfg, modules))
    plan = Plan(project, apply)
    plan.note(f"project   {project}")
    plan.note(f"modules   {', '.join(modules)}")
    for k in sorted(ask_keys(modules)):
        plan.note(f"answer    {k} = {vals[k]}")
    files = lay_down(plan, cfg, modules, modules, vals, None, existing_ok=False)
    write_lock(plan, cfg, modules, vals, files, ask_keys(modules))
    plan.commit()
    plan.report("new project")
    if apply:
        if not (project / ".git").exists() and shutil.which("git"):
            subprocess.run(["git", "init", "-q", str(project)])
            print("git: initialised (nothing committed)")
        register(project, cfg, modules)
        build_page(project)
        plugins_hint(project)
    return 0


def build_page(project):
    """docs/views/project.html, so a project starts with its page (core's
    project_view.py, run from this baseline: the plugin may not be installed yet)."""
    script = REPO / "plugins" / "core" / "scripts" / "project_view.py"
    if not script.exists():
        return
    env = dict(os.environ, CLAUDE_PROJECT_DIR=str(project))
    p = subprocess.run([sys.executable, str(script)], cwd=str(project), env=env,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    print((p.stdout.strip().splitlines() or ["project_view: no output"])[-1])


def plugins_hint(project):
    """Settings only declare the plugins; tools/setup_claude.py installs them."""
    print("Next: install the project's Claude Code plugins (the settings file only declares them):")
    print(f"  python {(REPO / 'tools' / 'setup_claude.py').as_posix()} --project={project.as_posix()} --apply")


def need_lock(project):
    lock = load_lock(project)
    if lock is None:
        raise SystemExit(f"bootstrap: {project} has no {LOCK}: not made by this baseline "
                         "(a legacy project stays read only).")
    return lock


def cmd_add(argv):
    pos, mods, given, apply = parse_common(argv)
    project = Path(pos[0]).expanduser().resolve()
    lock = need_lock(project)
    cfg = load_baseline()
    modules = resolve(lock["modules"] + mods)
    check_groups(modules, lock["modules"])
    new = [m for m in modules if m not in lock["modules"]]
    if not new:
        print("bootstrap: nothing to add; modules already: " + ", ".join(lock["modules"]))
        return 0
    vals, missing = answers_for(modules, given, lock.get("answers", {}), project)
    if missing:
        print("bootstrap: answers needed (pass --set KEY=VALUE):")
        for m in missing:
            print("  " + m)
        return 2
    vals.update(auto_values(cfg, modules, lock))
    plan = Plan(project, apply)
    plan.note(f"add       {', '.join(new)}")
    files = dict(lock["files"])
    files.update(lay_down(plan, cfg, modules, new, vals, lock, existing_ok=False))
    write_lock(plan, cfg, modules, {**lock.get("answers", {}), **vals}, files, ask_keys(modules), lock["version"])
    plan.commit()
    plan.report("add modules")
    if apply:
        register(project, cfg, modules)
        build_page(project)
        plugins_hint(project)
    return 0


def cmd_remove(argv):
    pos, mods, _, apply = parse_common(argv)
    project = Path(pos[0]).expanduser().resolve()
    lock = need_lock(project)
    cfg = load_baseline()
    if "core" in mods:
        raise SystemExit("bootstrap: core cannot be removed.")
    keep = [m for m in lock["modules"] if m not in mods]
    for m in keep:  # a kept module may require a removed one
        bad = [r for r in load_module(m)["module"].get("requires", []) if r in mods]
        if bad:
            raise SystemExit(f"bootstrap: {m} requires {', '.join(bad)}; remove it too or keep them.")
    plan = Plan(project, apply)
    files = dict(lock["files"])
    for n in mods:
        if n not in lock["modules"]:
            plan.note(f"skip      {n} (not in this project)")
            continue
        m = load_module(n)
        for rel, _ in module_files(m, lock.get("answers", {})):
            cur = read(project, rel)
            if cur is None:
                files.pop(rel, None)
                continue
            if sha(cur) == lock["files"].get(rel):
                plan.delete(rel)
                plan.delete((BASE / rel).as_posix(), "delete")
                files.pop(rel, None)
            else:
                plan.conflicts.append(f"{rel} was edited since it was laid down: kept (delete it by hand if unwanted)")
        agents = read(project, "AGENTS.md") or ""
        cur_sec = get_section(agents, n)
        base_sec = read(project, (BASE / f"AGENTS.section.{n}.md").as_posix())
        if cur_sec is not None:
            if base_sec is not None and cur_sec.rstrip() != base_sec.rstrip():
                plan.conflicts.append(f"AGENTS.md section {n} was edited: removed anyway, its text is in git history")
            plan.write("AGENTS.md", set_section(plan.writes.get("AGENTS.md", agents), n, ""), "section-")
            plan.delete((BASE / f"AGENTS.section.{n}.md").as_posix())
        gi = plan.writes.get(".gitignore", read(project, ".gitignore"))
        if gi and GI_BEGIN.format(m=n) in gi:
            plan.write(".gitignore", set_gitignore(gi, n, []), "gitignore-")
        plug = m["module"].get("plugin")
        if plug:
            st = plan.writes.get(".claude/settings.json", read(project, ".claude/settings.json"))
            plan.write(".claude/settings.json", set_plugin(st, plug, lock.get("marketplace", cfg["marketplace"]["name"]), False), "plugin-")
        apply_settings(plan, m, {}, remove=True)
    write_lock(plan, cfg, keep, {**lock.get("answers", {}), **lock.get("auto", {})}, files, ask_keys(keep), lock["version"])
    plan.commit()
    plan.report("remove modules")
    if apply:
        register(project, cfg, keep)
    return 0


def cmd_update(argv):
    pos, _, given, apply = parse_common(argv)
    project = Path(pos[0]).expanduser().resolve()
    lock = need_lock(project)
    cfg = load_baseline()
    modules = resolve(lock["modules"])
    vals, missing = answers_for(modules, given, lock.get("answers", {}), project)
    if missing:
        print("bootstrap: the new version asks for (pass --set KEY=VALUE):")
        for m in missing:
            print("  " + m)
        return 2
    vals.update(auto_values(cfg, modules, lock))
    plan = Plan(project, apply)
    plan.note(f"from      {lock['version']}  to  {cfg['baseline']['version']}")
    files = dict(lock["files"])
    for n in modules:
        m = load_module(n)
        for rel, src in module_files(m, vals):
            base = read(project, (BASE / rel).as_posix())
            theirs = render(src.read_text(encoding="utf-8"), vals)
            ours = read(project, rel)
            if ours is None and base is None:
                plan.write(rel, theirs, "create")
            elif ours is None:
                plan.note(f"kept-gone {rel} (deleted in the project)")
                continue
            elif base is None:
                if ours != theirs:
                    plan.conflicts.append(f"{rel}: no base copy; new version written to {rel}.baseline-new")
                    plan.write(rel + ".baseline-new", theirs, "side")
                continue
            elif theirs == base:
                continue  # baseline did not change this file
            else:
                merged, conflicted = three_way(ours, base, theirs)
                if merged is None:
                    plan.conflicts.append(f"{rel}: both changed, no git to merge; new version in {rel}.baseline-new")
                    plan.write(rel + ".baseline-new", theirs, "side")
                    continue
                if merged != ours:
                    plan.write(rel, merged, "merge!" if conflicted else ("update" if ours == base else "merge"))
                if conflicted:
                    plan.conflicts.append(f"{rel}: both changed the same lines; markers left in the file")
            plan.write((BASE / rel).as_posix(), theirs, "base")
            files[rel] = sha(theirs)
        sec = m["sections"].get("agents")
        if sec:
            new_block = section_block(m, render((m["dir"] / sec).read_text(encoding="utf-8"), vals))
            base_block = read(project, (BASE / f"AGENTS.section.{n}.md").as_posix())
            agents = plan.writes.get("AGENTS.md", read(project, "AGENTS.md")) or ""
            cur = get_section(agents, n)
            if base_block != new_block:
                if cur is None or (base_block is not None and cur.rstrip() == base_block.rstrip()):
                    plan.write("AGENTS.md", set_section(agents, n, new_block), "section")
                else:
                    merged, conflicted = three_way(cur, base_block or "", new_block)
                    plan.write("AGENTS.md", set_section(agents, n, merged or new_block), "section!" if conflicted else "section")
                    if conflicted:
                        plan.conflicts.append(f"AGENTS.md section {n}: both changed; markers left in it")
                plan.write((BASE / f"AGENTS.section.{n}.md").as_posix(), new_block, "base")
        gl = m["gitignore"].get("lines")
        if gl:
            gi = plan.writes.get(".gitignore", read(project, ".gitignore"))
            new_gi = set_gitignore(gi, n, gl)
            if new_gi != gi:
                plan.write(".gitignore", new_gi, "gitignore")
        plug = m["module"].get("plugin")
        if plug:
            st = plan.writes.get(".claude/settings.json", read(project, ".claude/settings.json"))
            new_st = set_plugin(st, plug, cfg["marketplace"]["name"], True)
            if json.loads(new_st) != json.loads(st or "{}"):
                plan.write(".claude/settings.json", new_st, "plugin")
        apply_settings(plan, m, vals)
    write_lock(plan, cfg, modules, {**lock.get("answers", {}), **{k: v for k, v in vals.items()}}, files, ask_keys(modules))
    plan.commit()
    plan.report("update")
    if apply:
        register(project, cfg, modules)
    return 1 if plan.conflicts and apply else 0


def cmd_status(argv):
    project = Path(argv[0]).expanduser().resolve()
    lock = load_lock(project)
    if lock is None:
        print(f"{project.name}: no {LOCK} (legacy or not a baseline project)")
        return 0
    cfg = load_baseline()
    edited = [r for r, h in lock["files"].items() if read(project, r) is not None and sha(read(project, r)) != h]
    gone = [r for r in lock["files"] if read(project, r) is None]
    print(f"{project.name}: {lock['baseline']} {lock['version']} (baseline now {cfg['baseline']['version']}), "
          f"modules {', '.join(lock['modules'])}")
    print(f"  edited since laid down: {len(edited)}" + (": " + ", ".join(edited[:10]) if edited else ""))
    if gone:
        print(f"  deleted in the project: {', '.join(gone)}")
    if lock["version"] != cfg["baseline"]["version"]:
        print("  update available: bootstrap.py update " + str(project))
    return 0


def cmd_lint(argv):
    bad = 0
    auto = set(auto_values(load_baseline(), []).keys())
    for n in module_names():
        m = load_module(n)
        declared = set(m["ask"]) | set(m["auto"]) | auto
        for r in m["module"].get("requires", []):
            declared |= set(load_module(r)["ask"])
        used = set()
        for rel, p in module_files(m):
            used |= set(PH.findall(p.read_text(encoding="utf-8"))) | set(PH.findall(rel))
        for sec in m["sections"].values():
            used |= set(PH.findall((m["dir"] / sec).read_text(encoding="utf-8")))
        for _, v in leaves(m["settings"]):
            used |= set(PH.findall(json.dumps(v)))
        if any(p[0] in ("enabledPlugins", "extraKnownMarketplaces") for p, _ in leaves(m["settings"])):
            print(f"{n}: [settings] may not set plugins or marketplaces ([module] plugin does)"); bad += 1
        undeclared, unused = used - declared, set(m["ask"]) - used
        for u in sorted(undeclared):
            print(f"{n}: {{{{{u}}}}} used but not declared"); bad += 1
        for u in sorted(unused):
            print(f"{n}: [ask] {u} declared but never used"); bad += 1
    owner = {}
    for n in module_names():
        g = load_module(n)["module"].get("group")
        if g is not None and not (isinstance(g, str) and re.fullmatch(r"[a-z][a-z0-9-]*", g)):
            print(f"{n}: group must be a lowercase name, got {g!r}"); bad += 1
        for rel, _ in module_files(load_module(n)):
            if rel != ".gitignore" and rel in owner:
                print(f"{n}: {rel} is also laid down by {owner[rel]}"); bad += 1
            owner.setdefault(rel, n)
    print(f"lint: {len(module_names())} modules, {bad} problem(s)")
    return 1 if bad else 0


def cmd_modules(argv):
    for n in module_names():
        m = load_module(n)
        mod = m["module"]
        print(f"{n:<9} {mod.get('description', '')}")
        grp = f"; group: {mod['group']} (one per project)" if mod.get("group") else ""
        print(f"{'':<9} plugin: {mod.get('plugin') or '(none)'}; requires: {', '.join(mod.get('requires', [])) or '-'}{grp}")
        for k, spec in m["ask"].items():
            print(f"{'':<9} ask {k}: {spec.get('prompt', '')} [default: {spec.get('default', '(none)')}]")
    return 0


def main(argv):
    setup_output()
    cmds = {"new": cmd_new, "add": cmd_add, "remove": cmd_remove, "update": cmd_update,
            "status": cmd_status, "lint": cmd_lint, "modules": cmd_modules}
    if not argv or argv[0] not in cmds:
        print(__doc__)
        return 0
    return cmds[argv[0]](argv[1:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
