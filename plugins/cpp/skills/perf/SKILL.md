---
name: perf
description: Make C++ code faster the measured way - a reproducible scene, the profile preset, frame times before and after over several runs, median and p99 compared with frametimes.py, the change kept only if it beats the noise, charted with /core:chart. Use when the user asks to optimise, speed up or profile, when a frame is slow or hitches, before claiming a change is faster, or when choosing between two implementations for speed.
argument-hint: "[what is slow, or the change to measure]"
---

**"Faster" is never said without two numbers**: the median and the p99 frame
time, before and after, from the same scene, preset and machine. A claim
without them is a guess, and guesses about speed are wrong often enough to
cost more than measuring.

## The ritual

1. **The question and the scene.** What is slow, in one sentence, and a run
   that reproduces it: `--frames N --seed S` on a fixed scene, or a test the
   project already has. A scene that changes between runs measures luck.
2. **The `profile` preset**: optimised, symbols, frame pointers, Tracy zones
   on. Never measure `debug` (its costs are not the shipping costs), nor a
   build with the sanitizers.
   `cmake --preset profile && cmake --build --preset profile`
3. **Before**: at least 3 runs (5 when the spread is wide), each writing one
   row per frame, `frame,ms`, into `profiles/` (gitignored):
   `build/profile/bin/<app> --frames 600 --seed 1 --frametimes profiles/before-1.csv`
4. **Where the time goes**: Tracy (run the profiler of the same version, the
   app connects; zones and `FrameMark` show the frame), or `perf record -g` on
   Linux. Find the biggest zone before reading any code for tricks.
5. **One change.** Data layout and doing less work before micro-tweaks. Two
   changes at once cannot tell which one paid.
6. **After**: the same runs into `profiles/after-<n>.csv`, then
   ```
   sh "${CLAUDE_PLUGIN_ROOT}/scripts/py.sh" frametimes.py --before profiles/before-*.csv --after profiles/after-*.csv
   ```
   It prints median, p95, p99 and max per run and pooled, the change, and says
   when the change is below the run-to-run spread: then it is **not a result**.
7. **Chart** before against after (`/core:chart`, histogram or line of `ms`)
   when the shape matters: a p99 that moved is a story a median hides.
8. **Report**: the two numbers before and after, runs, preset, machine, and
   whether the change is kept. A change that did not beat the noise is
   reverted, and the attempt goes in `docs/History/` or the journal, so it is
   not tried again blind.

## Without frame times yet

A project that cannot write `--frametimes` yet gets it first: one
`std::chrono::steady_clock` reading per frame, written at exit. It is ten lines
and every later optimisation depends on it.
