#!/usr/bin/env python3
"""The books: every project this baseline knows, for this user.

    registry.py list                      every project, with its state computed live
    registry.py show ID                   one project in full
    registry.py add PATH [--id=ID] [--remote=R] [--state=S] [--note=TEXT]   [--apply]
    registry.py set ID key=value ...                                        [--apply]
    registry.py scan [--owner=GH_OWNER]   repos on GitHub not in the books (gh) [--apply: add as legacy]
    registry.py where                     the registry file in use

The file is projects.toml in the per-user folder (see _baseline.config_dir;
format: registry/projects.example.toml). It stores only what cannot be
computed: id, remote, path on this machine, modules, version applied, state,
language, note. Branch, uncommitted files, lock version, STATUS phase and
open @ask items are read live from the project each time — stored, they
would drift, which is the failure this whole baseline exists to remove.

Writes only with --apply, and only to the registry file.
"""
import json
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _baseline import config_dir, load_baseline, setup_output  # noqa: E402

FIELDS = ["id", "remote", "path", "state", "modules", "version", "scaffold", "language", "note"]
STATES = {"active", "paused", "archived", "legacy"}
HEADER = """# projects.toml — the books: every project this baseline knows, for this user.
# Per user, outside the baseline repo. Written by tools/registry.py; the format
# is in registry/projects.example.toml of the baseline. Stores only what cannot
# be computed; everything else is read live from the project.
"""


def reg_file():
    return config_dir() / "projects.toml"


def load():
    p = reg_file()
    if not p.exists():
        return [], ""
    text = p.read_text(encoding="utf-8")
    header = text[: text.find("[[project]]")] if "[[project]]" in text else text
    return tomllib.loads(text).get("project", []), header


def q(v):
    if isinstance(v, list):
        return "[" + ", ".join(q(x) for x in v) + "]"
    return json.dumps(str(v), ensure_ascii=False)


def dump(projects, header):
    out = [(header or HEADER).rstrip("\n") + "\n"]
    for pr in projects:
        out.append("\n[[project]]")
        keys = [k for k in FIELDS if k in pr] + [k for k in pr if k not in FIELDS]
        w = max(len(k) for k in keys)
        out += [f"{k:<{w}} = {q(pr[k])}" for k in keys]
    return "\n".join(out) + "\n"


def save(projects, header):
    p = reg_file()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(dump(projects, header), encoding="utf-8")


def git(path, *a):
    try:
        r = subprocess.run(["git", *a], cwd=path, capture_output=True, text=True, timeout=15,
                           encoding="utf-8", errors="replace")
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def live(pr):
    """Everything computed: never stored."""
    path = Path(pr["path"]).expanduser() if pr.get("path") else None
    info = {"here": bool(path and path.is_dir())}
    if not info["here"]:
        return info
    info["branch"] = git(path, "rev-parse", "--abbrev-ref", "HEAD") or "no commits"
    st = git(path, "status", "--porcelain")
    info["dirty"] = len(st.splitlines()) if st else 0
    info["last"] = git(path, "log", "-1", "--format=%cs %s")
    lock = path / ".ai-base.lock"
    if lock.exists():
        lk = json.loads(lock.read_text(encoding="utf-8"))
        info["lock"] = lk.get("version")
        info["modules"] = lk.get("modules")
    s = path / "docs" / "STATUS.md"
    if s.exists():
        m = re.search(r"^\*\*Phase:\*\*\s*(.+)$", s.read_text(encoding="utf-8", errors="replace"), re.M)
        info["phase"] = m.group(1).strip() if m else None
    r = path / "ROADMAP.md"
    if r.exists():
        fence, asks = False, 0
        for line in r.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.lstrip().startswith("```"):
                fence = not fence
            elif not fence and re.match(r"^\s*-\s\[ \]", line) and "@ask" in line:
                asks += 1
        info["asks"] = asks
    return info


def find(projects, pid):
    for pr in projects:
        if pr["id"] == pid:
            return pr
    raise SystemExit(f"registry: no project '{pid}'")


def norm_remote(url):
    url = re.sub(r"\.git$", "", url.strip())
    if url.startswith("git@"):
        url = url[4:].replace(":", "/", 1)
    return re.sub(r"^https?://", "", url)


def upsert(path, modules=None, version=None, state=None, **extra):
    """Called by bootstrap.py after it writes a project."""
    path = Path(path).expanduser().resolve()
    projects, header = load()
    pid = extra.pop("id", None) or path.name
    pr = next((p for p in projects if p["id"] == pid or p.get("path") == str(path)), None)
    if pr is None:
        pr = {"id": pid}
        projects.append(pr)
    pr["path"] = str(path)
    remote = git(path, "remote", "get-url", "origin")
    if remote and "remote" not in pr:
        pr["remote"] = norm_remote(remote)
    for k, v in (("modules", modules), ("version", version), ("state", state)):
        if v is not None:
            pr[k] = v
    pr.update({k: v for k, v in extra.items() if v is not None})
    save(projects, header)
    return pr


def cmd_list(argv):
    projects, _ = load()
    if not projects:
        print(f"registry: empty ({reg_file()})")
        return 0
    cfg = load_baseline()
    order = {"active": 0, "paused": 1, "legacy": 2, "archived": 3}
    for pr in sorted(projects, key=lambda p: (order.get(p.get("state"), 9), p["id"])):
        lv = live(pr)
        bits = [pr.get("state", "?")]
        if lv["here"]:
            bits.append(f"{lv.get('branch')}{'+' + str(lv['dirty']) if lv.get('dirty') else ''}")
            if lv.get("lock"):
                bits.append("v" + lv["lock"] + ("" if lv["lock"] == cfg["baseline"]["version"] else " (update available)"))
            if lv.get("asks"):
                bits.append(f"{lv['asks']} @ask")
        else:
            bits.append("not on this machine")
        print(f"{pr['id']:<28} " + " · ".join(bits))
        if lv.get("phase"):
            print(f"{'':<28} {lv['phase'][:90]}")
    print(f"\n{len(projects)} projects  ({reg_file()})")
    return 0


def cmd_show(argv):
    projects, _ = load()
    pr = find(projects, argv[0])
    for k, v in pr.items():
        print(f"{k:<9} {v}")
    for k, v in live(pr).items():
        print(f"{'live.' + k:<9} {v}")
    return 0


def cmd_add(argv):
    apply = "--apply" in argv
    opts = dict(a[2:].split("=", 1) for a in argv if a.startswith("--") and "=" in a)
    pos = [a for a in argv if not a.startswith("--")]
    if not pos:
        raise SystemExit("registry add PATH [--id=..] [--state=..]")
    path = Path(pos[0]).expanduser().resolve()
    state = opts.get("state", "legacy" if not (path / ".ai-base.lock").exists() else "active")
    if state not in STATES:
        raise SystemExit(f"registry: state must be one of {', '.join(sorted(STATES))}")
    print(f"registry add: {opts.get('id', path.name)} at {path}, state {state}"
          + ("" if apply else "  (plan; add --apply)"))
    if apply:
        upsert(path, state=state, id=opts.get("id"), remote=opts.get("remote"), note=opts.get("note"))
    return 0


def cmd_set(argv):
    apply = "--apply" in argv
    projects, header = load()
    pr = find(projects, argv[0])
    for kv in argv[1:]:
        if kv.startswith("--"):
            continue
        k, _, v = kv.partition("=")
        if k == "state" and v not in STATES:
            raise SystemExit(f"registry: state must be one of {', '.join(sorted(STATES))}")
        if k == "modules":
            v = [x.strip() for x in v.split(",") if x.strip()]
        print(f"set {pr['id']}.{k} = {v!r}" + ("" if apply else "  (plan; add --apply)"))
        pr[k] = v
    if apply:
        save(projects, header)
    return 0


def cmd_scan(argv):
    apply = "--apply" in argv
    gh = shutil.which("gh")
    if not gh:
        print("registry scan: needs the GitHub CLI (gh), logged in.")
        return 0
    owner = next((a.split("=", 1)[1] for a in argv if a.startswith("--owner=")), None)
    cmd = [gh, "repo", "list"] + ([owner] if owner else []) + ["--limit", "200", "--json", "name,url,primaryLanguage,description"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print("registry scan: gh failed: " + r.stderr.strip())
        return 0
    projects, header = load()
    known = {p["id"] for p in projects} | {p.get("remote", "").split("/")[-1] for p in projects}
    new = [x for x in json.loads(r.stdout) if x["name"] not in known]
    for x in new:
        print(f"new: {x['name']:<30} {(x.get('primaryLanguage') or {}).get('name', '')}")
    if apply and new:
        for x in new:
            projects.append({"id": x["name"], "remote": re.sub(r"^https://", "", x["url"]), "state": "legacy",
                             "language": (x.get("primaryLanguage") or {}).get("name", ""),
                             "note": x.get("description") or ""})
        save(projects, header)
    print(f"{len(new)} repo(s) not in the books" + ("" if apply or not new else "  (add them as legacy with --apply)"))
    return 0


def main(argv):
    setup_output()
    cmds = {"list": cmd_list, "show": cmd_show, "add": cmd_add, "set": cmd_set, "scan": cmd_scan,
            "where": lambda a: print(reg_file()) or 0}
    if not argv or argv[0] not in cmds:
        print(__doc__)
        return 0
    return cmds[argv[0]](argv[1:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
