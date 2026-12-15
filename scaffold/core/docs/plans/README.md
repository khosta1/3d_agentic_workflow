# Plans

A plan is written before non-trivial work (`/core:plan-feature`), reviewed by
{{USER}}, and only then coded. It has two readers and one source:

| for | file | what |
|---|---|---|
| the agent | `docs/plans/<name>.md` | the plan, complete and terse: the source |
| the agent | `docs/plans/<name>/*.svg` | its diagrams, referenced from the plan by image lines |
| {{USER}} | `docs/views/plans/<name>.html` | the page: built from the two above by `plan_page.py`, gitignored, never edited |

Each plan opens with this frontmatter — the roadmap view reads it:

```
---
status: draft          # draft | in-review | approved | done
date: YYYY-MM-DD
roadmap: [R4, R7]      # ROADMAP.md items this plan delivers
asks: 2                # open questions still waiting on {{USER}}
---
# Title of the plan
```

A change to a plan goes into the markdown or an SVG, then the page is rebuilt
(`/core:plan-view` rebuilds every plan page with the roadmap). A plan marked
`approved` with no roadmap item, or `in-review` with `asks: 0` for two weeks,
is a loose end the roadmap view will point at.
