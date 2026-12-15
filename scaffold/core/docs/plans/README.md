# Plans

A plan is written before non-trivial work (`/core:plan-feature`), reviewed by
{{USER}}, and only then coded. One file per plan, `docs/plans/<name>.md`,
opening with this frontmatter — the roadmap view reads it:

```
---
status: draft          # draft | in-review | approved | done
date: YYYY-MM-DD
roadmap: [R4, R7]      # ROADMAP.md items this plan delivers
asks: 2                # open questions still waiting on {{USER}}
---
# Title of the plan
```

A plan marked `approved` with no roadmap item, or `in-review` with `asks: 0`
for two weeks, is a loose end the roadmap view will point at.
