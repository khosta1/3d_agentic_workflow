# Changelog

Every release, with its argument: what broke, where it was found, why the fix
is the fix. Newest first. A release says whether it changed **plugins** (reach
every project on their next plugin update) or **scaffold** (reach a project
only through /update-project).

---

## 7.5.0 — 2026-12-29

- **Agent teams, as an opt-in module** (scaffold `teams`, plugin `teams`).
  Claude Code's agent teams put a lead and its teammates each in their own
  session, which the user can talk to one by one, the orchestrator the
  one-shot subagents could not be. They are experimental in Claude Code (one
  team per session, no nesting, in-process teammates gone after an exit) and
  cost one session per teammate, so they are a module and not core. It turns them on with
  `env.CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` in the project's settings, writes the
  team rules into AGENTS.md (at most `TEAM_MAX` teammates, one owner per file,
  docs stay with the lead, reports through `SendMessage`), and `/teams:team`
  decides team or subagents, staffs from core's agent types, runs and closes it.
- **A module can set values in `.claude/settings.json`** (`bootstrap.py`,
  `[settings]` in `module.toml`). Until now a module could only enable its
  plugin there, and teams needs an env var. The values as laid down are kept in
  `.ai-base/base/settings.<module>.json`, so the settings get the same rule as
  files: update replaces a value the project left alone and keeps one it
  changed; remove deletes only what is still as laid down, and the tables it
  empties. `lint` refuses a `[settings]` that sets plugins or marketplaces.
- **Four more agents in core**: `implementer` (one decided change in the files
  it is given, every tool, builds before reporting), `tester` (proves a change,
  writes tests only), `reviewer` (read only, against the project's decisions,
  invariants and gotchas, worst first), `researcher` (outside facts from
  current sources, never edits). Each works as a subagent anywhere and as a
  teammate with the teams module. **Plugins**: core (agents), teams (new).
  **Scaffold**: teams (new); bootstrap's settings merge reaches every project
  on its next `/update-project`.

## 7.4.0 — 2026-12-15

- **C++ projects build on the first try, with their libraries chosen from the
  context** (scaffold `cpp`, six `cpp-<lib>` modules, plugin `cpp`). Until now
  `cpp` was a build skill, four rules and four gitignore lines: no CMakeLists,
  no presets, no way to add a library, nothing about speed. It now lays down
  CMake with five presets (`debug`, `asan`, `release` with LTO, `profile`,
  `release-native`), warnings per target, and a `cmake/deps/` contract: one
  file per library, pinned by **release tarball + SHA-256** (a tag can move, a
  hash cannot), an installed copy found first, linked as `dep::<lib>`. The
  libraries are modules: one window library (`cpp-sfml` SFML 3.0.2,
  `cpp-sdl3` SDL 3.4.22, `cpp-glfw` GLFW 3.5.1 + generated glad,
  `cpp-raylib` raylib 6.2; bootstrap refuses a second), plus `cpp-imgui`
  (backend picked from the window module) and `cpp-tracy` (zones collected in
  `profile` only). Each proves itself: `<lib>_hello --frames 60` exits 0. All
  of it built and ran on Linux GCC 11 in every preset with 0 warnings in our
  code; written ahead of a project under the rule "proved by a build"
  (decisions, Reversed). Found on the way and fixed where a project would have
  hit it: Tracy under LTO never reached the link (gotcha 15); imgui-sfml
  shutting down before the window closes exits 1 on X11 (16); GCC's UBSan
  spent over 30 minutes on one SFML file, so UBSan now covers our targets and
  ASan everything (17); LeakSanitizer failed GLFW on Wayland for fontconfig's
  never-freed cache, now suppressed by name in the build itself (18); imgui-sfml caps ImGui at 1.91 while rlImGui needs
  1.92, so the ImGui pin follows the backend; and with three library sections a
  project's AGENTS.md went over its 150 lines, so each library keeps four
  lines there and its details in `docs/libs/<lib>.md`. The `cpp` plugin carries what is
  the same in every C++ project: `/cpp:stack` (choose the libraries, propose
  the `/add-module` line) and `/cpp:perf` (measure before and after, median and
  p99, `frametimes.py`; "faster" never without two numbers). **Plugins**: cpp
  (new). **Scaffold**: cpp rewritten, cpp-sfml, cpp-sdl3, cpp-glfw,
  cpp-raylib, cpp-imgui, cpp-tracy new. A project made with the old `cpp`
  gets the CMake files and the plugin through `/update-project`, and keeps
  its `BUILD_CMD` (`cmake --build build`) unless updated with `--set
  BUILD_CMD="cmake --build --preset debug"`. Published before the
  Windows check: the MSVC flags are written but **unproved**; R10 proves them,
  and a fix there is a patch release.

## 7.3.1 — 2026-12-15

- **The view skills open their page instead of handing over a `file://`
  link** (core `open_page.py`; `/core:plan-feature`, `plan-view`,
  `project-view`, `arch-view`, `chart`, `map`). Found reviewing a plan page in
  VS Code: the chat does not open a `file://` link, and a relative link opens
  the HTML source in the editor, so the page 7.3.0 built for the user could
  not be reached from the message that announced it. The agent now opens it
  with the standard library's `webbrowser` (xdg-open, the default app on
  Windows and macOS, `$BROWSER` in remote sessions) and gives the path as a
  relative link beside it. One script rather than a flag on each view script:
  six skills, one place to fix the next client that behaves differently. No
  browser (SSH, CI) prints the path and exits 0; `AGENTIC_NO_OPEN=1` skips
  opening. `map` opens only when the user asked to see the map, not after a
  routine regeneration. **Plugins**: core. **Scaffold**: none.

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
