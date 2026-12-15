"""Install what a project's .claude/settings.json asks for: its plugin
marketplace and the plugins it enables.

    python tools/setup_claude.py                     plan for this repo (the baseline itself)
    python tools/setup_claude.py --project=DIR       plan for a project made from it
    python tools/setup_claude.py [--project=DIR] --apply   do it
    add --update to also bring installed plugins to the latest release

Why it exists: the settings file only declares the marketplace
(extraKnownMarketplaces) and the plugins (enabledPlugins). The VS Code panel
never acts on that, and the command line only offers it at the first trust of
the folder, so a new user often ends up with nothing installed and no message.

It runs the `claude` command line: `plugin marketplace add` for a marketplace
not yet known, then `plugin install <plugin>@<marketplace> --scope project`
for each enabled plugin not yet installed for this project. A marketplace
already known is refreshed first, so an install takes the latest release. It never replaces
a marketplace already known under the same name with another source: it
reports the clash and stops, and the user decides
(`claude plugin marketplace remove <name>`, then run this again).

Installed plugins are left at their version unless --update is given: then
each enabled plugin already installed is updated (`plugin update`, same scope)
after the marketplace refresh. Without it, the plan says when the marketplace
(as last refreshed) has a newer version.

After --apply, run /reload-plugins in an open Claude Code session (or start a
new one).
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _baseline import REPO, setup_output  # noqa: E402


def find_claude():
    """The claude command line: on PATH, else the copy inside the VS Code extension."""
    found = shutil.which("claude")
    if found:
        return found
    exe = "claude.exe" if os.name == "nt" else "claude"
    roots = [Path.home() / ".vscode" / "extensions", Path.home() / ".vscode-server" / "extensions",
             Path.home() / ".cursor" / "extensions"]
    hits = []
    for r in roots:
        hits += r.glob(f"anthropic.claude-code-*/resources/native-binary/{exe}")
    return str(sorted(hits)[-1]) if hits else None


def run(claude, args, cwd):
    p = subprocess.run([claude, *args], cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout + p.stderr).strip()


def source_text(src):
    """A marketplace source as `claude plugin marketplace add` takes it."""
    kind = src.get("source")
    if kind == "github":
        return src["repo"]
    if kind in ("git", "url"):
        return src["url"]
    if kind in ("directory", "file"):
        return src["path"]
    return None


def same_source(known, src):
    want = source_text(src) or ""
    return want and want in (known.get("repo"), known.get("url"), known.get("path"))


def same_path(a, b):
    try:
        return bool(a) and Path(a).resolve() == Path(b).resolve()
    except OSError:
        return False


def main(argv):
    setup_output()
    apply = "--apply" in argv
    update = "--update" in argv
    proj = REPO
    for a in argv:
        if a.startswith("--project="):
            proj = Path(a.split("=", 1)[1]).expanduser().resolve()
        elif a not in ("--apply", "--update"):
            print(__doc__)
            return 2
    settings_file = proj / ".claude" / "settings.json"
    if not settings_file.exists():
        print(f"no .claude/settings.json in {proj}: nothing to install")
        return 1
    settings = json.loads(settings_file.read_text(encoding="utf-8"))
    markets = settings.get("extraKnownMarketplaces", {})
    plugins = [p for p, on in settings.get("enabledPlugins", {}).items() if on]

    claude = find_claude()
    if not claude:
        print("claude command line not found (not on PATH, not in a VS Code extension).")
        print("Install Claude Code, or in its panel type /plugins and add by hand:")
        for name, m in markets.items():
            print(f"  marketplace {source_text(m.get('source', {}))}")
        for p in plugins:
            print(f"  plugin      {p}   (scope: this project)")
        return 1

    code, out = run(claude, ["plugin", "marketplace", "list", "--json"], proj)
    known = {m["name"]: m for m in (json.loads(out) if code == 0 and out.startswith("[") else [])}
    code, out = run(claude, ["plugin", "list", "--json"], proj)
    # The list also shows plugins installed for other projects: count only the
    # ones installed for everyone (user scope) or for this folder.
    installed = {p["id"]: p for p in (json.loads(out) if code == 0 and out.startswith("[") else [])
                 if p.get("scope") == "user" or same_path(p.get("projectPath"), proj)}
    available = {}  # plugin@marketplace -> version in the marketplace's cached copy
    for name, k in known.items():
        try:
            mj = json.loads((Path(k["installLocation"]) / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
            available.update({f"{e['name']}@{name}": e.get("version") for e in mj.get("plugins", [])})
        except (KeyError, OSError, ValueError):
            pass

    steps, refresh, clash = [], [], False
    for name, m in markets.items():
        src = m.get("source", {})
        text = source_text(src)
        if name in known:
            if same_source(known[name], src):
                print(f"marketplace {name}: known ({text})")
                refresh.append((f"refresh marketplace {name} (its cached copy may be an older release)",
                                ["plugin", "marketplace", "update", name]))
            else:
                k = known[name]
                print(f"marketplace {name}: CLASH - already known with another source "
                      f"({k.get('repo') or k.get('url') or k.get('path')}); this project wants {text}.")
                print(f"  To switch: claude plugin marketplace remove {name}  - then run this again.")
                clash = True
        elif text:
            steps.append((f"add marketplace {name} from {text}", ["plugin", "marketplace", "add", text]))
        else:
            print(f"marketplace {name}: source type {src.get('source')!r} not handled; add it with /plugins")
    if clash:
        return 1
    updates = []
    for p in plugins:
        if p in installed:
            have, scope = installed[p].get("version"), installed[p].get("scope", "project")
            newer = available.get(p)
            note = f", {newer} in the marketplace" if newer and newer != have else ""
            print(f"plugin {p}: installed {have} ({scope}){note}")
            if update:
                updates.append((f"update plugin {p} (installed {have})", ["plugin", "update", p, "--scope", scope]))
            elif note:
                print("  newer release: run again with --update")
        else:
            steps.append((f"install plugin {p} for this project", ["plugin", "install", p, "--scope", "project"]))

    if not steps and not updates:
        print("nothing to install: everything the settings ask for is in place."
              + ("" if update else " (--update also brings them to the latest release)"))
        return 0
    steps = refresh + steps + updates
    for what, _ in steps:
        print(("doing:  " if apply else "would:  ") + what)
    if not apply:
        print("(plan only: run again with --apply)")
        return 0
    for what, args in steps:
        code, out = run(claude, args, proj)
        print(f"{'ok    ' if code == 0 else 'FAILED'} {what}")
        if code:
            print("  " + out.replace("\n", "\n  "))
            return 1
    print("done. Start a new Claude Code session" + (" (an update needs one)" if updates else
          ", or run /reload-plugins in the open one") + ".")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
