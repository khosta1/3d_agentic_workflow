<!-- covers: {{CODE_DIR}}/** -->

# Roadmap

What we build, in order. One checkbox line per item, a stable id that is never
reused, optional tags:

```
- [ ] R4 Short title of the item          @ask          waits on {{USER}}
- [ ] R5 Another item                     @plan:name    has docs/plans/name.md
- [x] R3 An item that landed              @done:YYYY-MM-DD
```

Phases are `##` headings. Never delete an item: tick it, with its date. Lines
that do not match the format are ignored by the tools, never an error.
The session-start hook prints the open bugs and every unchecked `@ask` item.

## Open bugs
- (none)

## Now
- [ ] R1 Fill the TEMPLATE blocks in AGENTS.md, docs/architecture.md, docs/machine.md; write the first real item as R2

## Next

## Later
