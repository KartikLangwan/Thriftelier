# TASKS.md template

Every task is a complete spec. A builder should never have to choose a size, a spacing, a layout or a word: those choices are where cheap models produce generic UI. If you notice yourself writing "nice", "modern" or "appropriate", replace it with the actual value.

```markdown
# Tasks: <what>
Budget: <n> squad calls. Parallel: <n>. Exemplar: <paths of T0, written by the lead>

## T0 – exemplar (lead, already done)
Files: <paths>
Patterns to copy: <class naming, section wrapper, heading treatment, button usage, state styles>

## T1 – <section/screen name>
Owns: <paths; for the parts pattern: css/sections/<name>.css and .thriftelier/parts/T1.html>
Reuse: <exemplar paths + existing components>
Layout (desktop):
  [ eyebrow label                       ]
  [ H2 heading (2 lines max)            ]
  [ card ][ card ][ card ]   ← 3 cols, gap --space-5
Layout (mobile): single column, cards stacked, gap --space-4
Type: eyebrow --text-1 uppercase tracking .08em · heading --text-5 display · body --text-2 muted
Spacing: section padding as exemplar (--space-9 / --space-7 mobile); heading→cards --space-6
Copy (exact):
  eyebrow: "<text>"
  heading: "<text>"
  card 1: "<title>" / "<body>"
States: <hover/focus/active/disabled for each control; loading/empty/error if data>
Done when:
- <3–5 checkable lines, e.g. "3 cards from plans data, recommended card has the 'Most popular' label">
Cap: ~150 lines

## T-int – integration (lead)
Owns: <page/route file, global styles, layout file>
Build: assemble exemplar + T1…Tn in order; link section styles; fonts; metadata.
```
