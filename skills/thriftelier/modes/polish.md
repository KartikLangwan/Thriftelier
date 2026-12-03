# polish – lead review and finish

The lead's pass. Two uses:

- **Review mode** (phase 6 of `build`/`redesign`, and `check` → "fix"): everything builders and fixers wrote is a draft. Read all of it, fix all of it. This is where the squad's output becomes the lead's quality.
- **Finish mode** (`small.md`, or the user says "polish", "refine", "make it feel premium"): the same steps, limited to the named area.

## 1. Look first (cheap)

1. Screenshots in `.thriftelier/shots/` at 1440, 768 and 375. Look at each once.
2. `slop.json`, `contrast.json`, `shots/report.json`: what is still open after the fixers.
3. `git diff --stat` (or `guard.py status`) for the list of changed files.

Write down, before opening any code, what is visibly wrong: the section that looks off, the cramped mobile header, the button that does not match. Screens reveal in seconds what code takes minutes to show.

## 2. Read every draft

Read the full diff of every file a builder or fixer touched (`git diff -- <file>`, or the whole new file; parts files in `.thriftelier/parts/`). Builders are capped at about 150 lines each, so this is bounded. Do not skip a file because its screenshot looked fine: cheap-model mistakes are often invisible at one width (missing focus state, hard-coded width, wrong heading level, off-token value).

Check each draft against `references/polish-checklist.md` §B, "What cheap builders get wrong", and against the exemplar: same type steps, same spacing tokens, same class naming, same state treatment.

## 3. Fix, in this order

1. **Broken:** overflow, overlap, console errors, anything that does not work (toggles, menus, forms). Click through every interactive element once (reason through the code, or a quick Playwright script if behaviour is unclear).
2. **Off-system:** values that are not tokens, type sizes that are not scale steps, a second button style, spacing that breaks the rhythm. Replace with the exemplar's choices.
3. **Unity:** the page must read as one design. Align section paddings, heading treatments, widths and the signature move across sections. This is the step that makes squad output look designed instead of assembled.
4. **Polish:** `references/polish-checklist.md` §A in order (hierarchy, rhythm, alignment, colour, states, motion, copy, mobile, details).

Edit directly; it is faster and cheaper than writing instructions for another worker. Rewrite a section outright when patching it would take longer. Rewrite copy that drifted from the brief's voice or from the spec.

## 4. Verify

Re-run `slop_check.py` (0 high), `contrast.py` (0 fails) and `shoot.mjs`. Look at the new 375 px and 1440 px shots once more. If something is still wrong, fix it now; there is no second review round, so this one has to finish the job.

`ledger.py add --phase polish --tier lead --status ok --files ...`.
