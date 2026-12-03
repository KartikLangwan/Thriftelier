# TASKS.md template

```markdown
# Tasks: <what>
Budget: <n> worker calls. Parallel: <n>.

## T0 – shared pieces            (omit if fewer than two tasks share anything)
Owns: <paths>
Reuse: <existing paths or "none">
Build: <one or two lines>
Done when:
- <checkable line>
- <checkable line>
- <checkable line>
Cap: ~150 lines

## T1 – <section/screen>
Owns: <paths>
Reuse: <T0 paths, existing components>
Build: <one or two lines: content, layout, states>
Content: <real copy or data source; never "placeholder">
Done when:
- <3–5 checkable lines>
Cap: ~150 lines
Notes: <constraints, e.g. keep props contract of X>

## T-int – integration (lead)
Owns: <page/route file, global styles, layout file>
Build: assemble T1…Tn in order; fonts; metadata.
```

Good acceptance lines are checkable by reading code or a screenshot: "Plans render from `plans.ts`, recommended plan has a 'Most popular' label and accent border", not "looks great".
