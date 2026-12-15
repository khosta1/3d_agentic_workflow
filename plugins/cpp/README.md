# cpp

The cpp module's plugin: what is the same in every C++ project made from the
baseline. The module itself (CMake, presets, rules, the build skill) is
`scaffold/cpp/`; the libraries are the `cpp-<lib>` modules.

| part | what |
|---|---|
| skill `stack` | choose the window library and add-ons from the context; ends with the `/add-module` line, never adds by itself |
| skill `perf` | the measured optimisation ritual: profile preset, runs before and after, median and p99, noise check, chart |
| `scripts/frametimes.py` | statistics of frame-time CSVs (`frame,ms`), before/after comparison; stdlib only |

`scripts/py.sh` is a generated copy (`tools/sync_shared.py`): edit it in `plugins/core/scripts/`.
