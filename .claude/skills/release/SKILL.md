---
name: release
description: Cut a clean release of this baseline - sync the manifests and shared copies, check portability, copy only the product into a separate folder, validate the plugins - and prepare (never push) the release repo. Use when the user says release, publish, ship the baseline, or asks whether the baseline is ready to share.
disable-model-invocation: true
---

1. **Version.** Ask for the new version if `baseline.toml` still says `-dev`.
   Set it there; add the CHANGELOG entry with its argument.
2. **Sync**: `sh tools/py.sh sync_manifests.py`, `sh tools/py.sh sync_shared.py` and
   `sh tools/py.sh sync_catalog.py` (the plugin catalog core's project page reads).
3. **Check**: `sh tools/py.sh check_portable.py` must report 0 problems. A hit
   is fixed at the source (a path → generic; a name → `baseline.toml` or
   removed), never by adding `portable: ok` to get through.
4. **Cut**: `sh tools/py.sh release.py --out=<empty folder outside the repo>`.
   It must end with `RELEASE READY`.
5. **Show** the user what is in it (file count, the plugins, the version) and,
   if the release repo in `baseline.toml` is set and cloned somewhere, the diff
   against its last release.
6. **Push only when the user says so**, in the release repo, never here. Then
   commit the version bump here.
