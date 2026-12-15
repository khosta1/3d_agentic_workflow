# Changelog

Every release, with its argument: what broke, where it was found, why the fix
is the fix. Newest first. A release says whether it changed **plugins** (reach
every project on their next plugin update) or **scaffold** (reach a project
only through /update-project).

---

## 7.3.0 — 2026-12-15

- **A plan has two readers, so two forms from one source** (core
  `plan_page.py`, `/core:plan-feature`). The agent reads
  `docs/plans/<name>.md`; the user reviews `docs/views/plans/<name>.html`,
  built from it: frontmatter as figures, linked sections, `>` quotes as
  callouts, open questions as cards, and diagrams — SVG files in
  `docs/plans/<name>/`, referenced by image lines, inlined into the page.
  Found reviewing the first C++ plan: the user reads a plan visually, and the
  first page was written by hand beside the markdown, a second copy of every
  fact that drifts at the first edit (the rejected "data typed into HTML
  views"). Generated, it cannot disagree with the file. `plan-feature` now
  draws at least one diagram and builds the page, a local file only (never
  published to an artifact server); `plan_view.py` rebuilds every plan page
  and links it from the roadmap. **Plugins**: core. **Scaffold**: `docs/plans/README.md` and the
  AGENTS.md doc table say where each form lives (`/update-project`).

## 7.2.0 — 2026-12-15

- **A page per project: `docs/views/project.html`** (core `project_view.py`,
  `/core:project-view`). What the project is, every skill, agent, hook and MCP
  tool its plugins bring (and its own skills), the apps Claude can drive, its
  code by declared layer (breaks in red), where it stands, which doc owns
  what, how a session runs; links to the roadmap and architecture views.
  Generated and gitignored; the handoff rebuilds it, `bootstrap.py new` and
  `add` build it once. Legacy projects get it too, with what they have.
- **`plugins/core/catalog.json`** (`tools/sync_catalog.py`): what each plugin
  brings, read from the plugin folders, so the page needs nothing from where
  Claude Code installs plugins. `release.py` refuses a stale catalog.

- `setup_claude.py --update`: brings plugins already installed to the latest
  release (`plugin update`, same scope, after the marketplace refresh).
  Without it, the plan says when the marketplace has a newer version. Found
  when 7.1.0 came out: "nothing to install" left every project on 7.0.3.

## 7.1.0 — 2026-12-15

- **houdini: `/houdini:hython`**, headless Houdini. `scripts/hython_run.py`
  finds hython (`$HYTHON`, PATH, `$HFS`, the install folders; `--version`
  prefers a build), runs a script against a .hip (`run`), or loads a .hip and
  lists every node error and warning, optionally after cooking (`check`). A
  timeout stops a hung run; nothing is saved unless the script saves. The MCP
  bridge stays the way into the open session; hython is for batch, checks and
  tests. The houdini AGENTS section says when to use which.

## 7.0.3 — 2026-12-15

- The development repo's marketplace has its own name (`[marketplace]
  dev_name`), so it and the release can both be registered in one Claude
  Code. `release.py` drops `dev_name` from the copy, which publishes under
  `[marketplace] name` as before; projects are unchanged.

## 7.0.2 — 2026-12-15

- `setup_claude.py` refreshes a marketplace that is already known before
  installing from it: Claude Code keeps a cached copy, so an install would
  otherwise take an older release.
- `setup_claude.py` counted a plugin installed for another project as
  installed for this one: it now counts only user-scope installs and those for
  this folder.

## 7.0.1 — 2026-12-15

- **`tools/setup_claude.py`**: installs the marketplace and plugins a
  project's `.claude/settings.json` declares. Found by trying the release as a
  new user in VS Code: the panel never installs them by itself, so nothing
  loaded and nothing said why. Plan unless `--apply`; a marketplace already
  known under the same name from another source is reported, never replaced.
- README and the release's AGENTS.md make it the first step; `bootstrap.py`
  prints it after `new` and `add`; /new-project and /add-module offer it.

## 7.0.0 — 2026-12-15

First release. Projects install the plugins from the release repo named in `baseline.toml`.


The baseline stops being a folder copied into each project and becomes a repo:
plugins for behaviour, scaffold for owned files, a registry for projects. Nothing is
released yet; see `ROADMAP.md`.

**Plugins — core (R2).** The v6 commands are skills; the hooks are Python
scripts run by `py.sh`, which requires Python 3.11+. Three behaviours change
on purpose:

- every script finds the project from `CLAUDE_PROJECT_DIR` or git, never from
  its own path, which inside a plugin is the plugin;
- after a compaction, the orientation hook puts STATUS.md and the newest
  journal entry back in context and asks for the handoff — v6 could only print
  a reminder before it, to a channel nobody saw;
- the doc-drift note is a message to the user, said once per new set of files,
  instead of plain text after every answer (Stop fires after every response).

stale.py also reads `docs/**/*.html`: a committed page argues like a doc and
goes stale like one, so its covers line is now checked.

**Scaffold — core (R3).** The 16 files a new project starts with, and
`module.toml`. Plugins: `plan-feature` skill; budget.py counts the files
CLAUDE.md imports (STATUS.md ≤ 40 lines), because they are paid every session;
orient.py ignores code fences in ROADMAP.md (a format example in a fence was
reported as a real item).

Left core: /pack and pack.py (packs module), run-and-shot and shot.py
(realtime-gfx), build-and-report (cpp/python modules).

**Plugins — core, views (R4–R6).** `viewkit.py` gives every generated page
one shell and a provenance footer (sources, commit, uncommitted changes),
because a view that cannot say where it came from cannot be caught going
stale. `plan_view.py` (+ `/core:plan-view`, and step 5 of the handoff),
`chart.py` (+ `/core:chart`: bar, line, scatter, hist, heat; `--keep` records
the data file's SHA-1), `arch_check.py` and `arch_view.py` (+ `/core:arch-view`;
`/core:invariants` now runs the layer check). codemap's page moved to
`docs/views/`, with `--json`. Found on the way: an f-string with a backslash
inside `{}` runs on 3.12 and fails on 3.11, the floor (gotcha 12).

**Plugins — houdini, nuke, blender (R7).** One bridge design, generalised from
a Nuke bridge already in daily use: the MCP server is declared in the plugin,
the app's side is installed by `/<app>:mcp-setup` (plan first, `--apply`,
`--remove` undoes it exactly), localhost and a per-start token, one call = one
undo step. The Blender add-on was run in a real Blender, headless.

**Scaffold — cpp, python, houdini, nuke, blender (R7).** Basic on purpose:
cpp's build skill and rules, python's `tools/check.py`, check skill and rules,
and an AGENTS.md section per app module.

**Tools (R8, R9, R13).** `bootstrap.py` (new, add, remove, update as a real
three-way merge against `.ai-base/base/`, status, lint), `registry.py` (per
user, state computed live), `release.py` with `check_portable.py`,
`sync_manifests.py` and `sync_shared.py`. The identity moved into
`baseline.toml`; plugin and scaffold text no longer name a person, a machine,
a private project or a step of this repo's roadmap. The registry left the
repo for a per-user folder.

---

## History of the copied tools (v2–v6)

Kept from `tools/_version.txt` of the old copied baseline.

**v6 (2026-11-02)** budget.py counts AGENTS.md plus the CLAUDE.md adapter
against one 150-line cap; keeps support for existing CLAUDE-only projects.
Router and pack migration is separate from updating tools (old
`guides/shared-context.md`).

**v5 (2026-09-14)** recall.py printed transcript text straight to a cp1252
Windows console and died with UnicodeEncodeError on the first character outside
that codepage — mid-report, after the search had already worked. Found on the
first retrofit of an older project (U+2212 in a session from August). stdout is now
reconfigured to utf-8 with errors="replace". Same shape as the v2 stale.py bug:
a tool that fails at the exact moment it has something to say is worse than one
that was never run.

**v4** The product folder convention: `ship/` holds what goes to production,
everything beside it is development. codemap.py looks for `ship` before `src`.
It was briefly called `build/`, which codemap.py has always skipped as
toolchain output — the codemap of a project following the convention came out
empty — so the folder was renamed the same day rather than the skip list bent
around it. budget.py stopped counting the `<!-- TEMPLATE -->` blocks against
CLAUDE.md's 150-line cap: a fresh copy failed /budget on day one, which teaches
the reader to ignore the tool.

**v3** codemap.py: "where the weight is" was only the accordion's sort order,
and every row was collapsed and grey, so nobody read it as an answer. It is now
a bar chart at the top of the page, grouped by directory, click-to-filter.

**v2** stale.py: `--since` is inclusive, so a doc committed in the same commit
as its subject counted that commit as drift. Every project reported false drift
on its first commit, which is the first time anyone runs the tool. Fixed with
ts + 1.
