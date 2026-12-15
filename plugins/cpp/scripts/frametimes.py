#!/usr/bin/env python3
"""Frame-time statistics from CSV files, and before/after comparisons.

    sh "${CLAUDE_PLUGIN_ROOT}/scripts/py.sh" frametimes.py RUN.csv [RUN2.csv ...]
    sh "${CLAUDE_PLUGIN_ROOT}/scripts/py.sh" frametimes.py --before B1.csv B2.csv --after A1.csv A2.csv
    options: --budget-ms=16.67  --skip=30  --column=ms

A CSV has a header and one row per frame; the frame time in milliseconds is
the column named `ms` (or --column). Any other column is ignored. The first
--skip frames (default 30) are dropped: startup, shader compiles and first
allocations are not the steady state being measured.

Per file: frames, mean, median, p95, p99, max, frames over budget. With several
files the runs are also pooled, and the spread of the per-run medians is shown:
a change smaller than that spread is noise, not a result. --before/--after
prints both sides and the change of the median and the p99, in ms and percent.

The two numbers the perf ritual reports are the median (the typical frame) and
the p99 (the hitch the player feels). A mean hides both.
Stdlib only; exits 1 when a file cannot be read, else 0.
"""
import csv
import statistics
import sys
from pathlib import Path


def setup_output():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def read(path, column, skip):
    with open(path, newline="", encoding="utf-8") as f:
        rows = csv.DictReader(f)
        if not rows.fieldnames or column not in rows.fieldnames:
            raise ValueError(f"no column '{column}' (has: {', '.join(rows.fieldnames or [])})")
        values = [float(r[column]) for r in rows if r.get(column, "").strip()]
    return values[skip:]


def pct(sorted_values, p):
    """Nearest-rank percentile: a value that really occurred."""
    if not sorted_values:
        return float("nan")
    k = max(0, min(len(sorted_values) - 1, round(p / 100 * len(sorted_values) + 0.5) - 1))
    return sorted_values[k]


def stats(values, budget):
    s = sorted(values)
    return {
        "frames": len(s),
        "mean": statistics.fmean(s) if s else float("nan"),
        "median": statistics.median(s) if s else float("nan"),
        "p95": pct(s, 95), "p99": pct(s, 99), "max": s[-1] if s else float("nan"),
        "over": sum(1 for v in s if v > budget),
    }


HEAD = f"{'':28} {'frames':>7} {'mean':>7} {'median':>7} {'p95':>7} {'p99':>7} {'max':>7} {'>budget':>8}"


def line(name, st):
    return (f"{name[:28]:28} {st['frames']:>7} {st['mean']:>7.2f} {st['median']:>7.2f} "
            f"{st['p95']:>7.2f} {st['p99']:>7.2f} {st['max']:>7.2f} {st['over']:>8}")


def side(label, paths, column, skip, budget):
    """Print one table; return the pooled stats and the per-run medians."""
    runs, pooled = [], []
    print(f"{label}" if label else "", end="\n" if label else "")
    print(HEAD)
    for p in paths:
        values = read(p, column, skip)
        st = stats(values, budget)
        runs.append(st["median"])
        pooled += values
        print(line(Path(p).name, st))
    total = stats(pooled, budget)
    if len(paths) > 1:
        print(line(f"all {len(paths)} runs", total))
        print(f"{'':28} run medians spread {max(runs) - min(runs):.2f} ms "
              f"(a change below this is noise)")
    return total, runs


def change(name, before, after):
    d = after - before
    rel = (d / before * 100) if before else float("nan")
    word = "faster" if d < 0 else "slower" if d > 0 else "same"
    return f"{name:>7}: {before:.2f} -> {after:.2f} ms ({d:+.2f} ms, {rel:+.1f}%, {word})"


def main(argv):
    setup_output()
    column, skip, budget = "ms", 30, 1000 / 60
    files, before, after, target = [], [], [], None
    for a in argv:
        if a.startswith("--column="):
            column = a.split("=", 1)[1]
        elif a.startswith("--skip="):
            skip = int(a.split("=", 1)[1])
        elif a.startswith("--budget-ms="):
            budget = float(a.split("=", 1)[1])
        elif a == "--before":
            target = before
        elif a == "--after":
            target = after
        elif a.startswith("-"):
            print(f"frametimes: unknown option {a}")
            return 1
        else:
            (target if target is not None else files).append(a)
    if not (files or before or after):
        print(__doc__.split("\n\n")[1])
        return 0
    print(f"frame times in ms; first {skip} frames skipped; budget {budget:.2f} ms")
    try:
        if before or after:
            if not (before and after):
                print("frametimes: --before and --after both need files")
                return 1
            b, b_runs = side("BEFORE", before, column, skip, budget)
            a, a_runs = side("AFTER", after, column, skip, budget)
            print(change("median", b["median"], a["median"]))
            print(change("p99", b["p99"], a["p99"]))
            spread = max(max(b_runs) - min(b_runs), max(a_runs) - min(a_runs))
            if len(b_runs) > 1 and abs(a["median"] - b["median"]) <= spread:
                print(f"  the median moved less than the run-to-run spread ({spread:.2f} ms): not a result")
        else:
            side("", files, column, skip, budget)
    except (OSError, ValueError) as e:
        print(f"frametimes: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
