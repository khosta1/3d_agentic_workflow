---
name: chart
description: Draw an ad-hoc analysis chart (bar, line, scatter, histogram, heat grid) from a CSV or JSON file as a self-contained HTML page, and say what it shows. Use when the user asks to chart, plot, graph or visualize numbers - timings, counts, benchmark results, logs turned into a table - or when a pattern in data is easier to see than to read.
argument-hint: "<data file> [what to look at]"
allowed-tools: Read
---

For looking at data while working, not for the app's own UI.

1. **Get the data into one file.** CSV with a header row, or JSON as a list of
   objects. If it comes from a log or a command, write it to
   `docs/views/charts/<name>.csv` (scratch, gitignored) first.
2. **Pick the form from the question**, not from the data:

   | question | kind | flags |
   |---|---|---|
   | which category is biggest | `bar` | `--x CAT --y VAL[,VAL2]` (summed per category) |
   | how did it change | `line` | `--x DATE_OR_NUM --y VAL` (+ `--group COL` for one line per value) |
   | do two things move together | `scatter` | `--x A --y B` (+ `--group COL`) |
   | how is it spread, any outliers | `hist` | `--x VAL [--bins N]` |
   | where in a two-way grid | `heat` | `--x CAT --y CAT2 [--value VAL]` |

3. Run:
   ```
   sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" chart.py DATA --kind KIND --x … --y … --title "the question"
   ```
   Title it with the question the chart answers.
4. Open it for the user (`sh "${CLAUDE_SKILL_DIR}/../../scripts/py.sh" open_page.py <the path chart.py printed>`) and
   give the path as a relative markdown link, then **one or two sentences on what the chart shows**: the
   answer to the question, and anything surprising (an outlier, a step, a gap).
   A chart handed over without a reading is half the job.

**Scratch or kept.** By default the page goes to `docs/views/charts/`,
gitignored: looked at once, thrown away. Add `--keep` only when a doc will
argue from the chart (a decision, a History entry, a benchmark in
architecture.md); it then goes to `docs/charts/`, and its footer names the data
file and its SHA-1, so commit the data file with it.
