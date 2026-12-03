# redesign <path or page>

Improves UI that already exists, inside the constraints it already has (framework, routes, data, content, brand).

0. `python SKILL_DIR/scripts/guard.py snapshot`.
1. **Look before touching.** Run the phase 4 scripts from `modes/build.md` on the target first (slop_check, contrast, shoot). Save screenshots as `.thriftelier/shots/before-*`. These are the baseline, and the user will want a before/after.
2. **Diagnose.** Read the target files and the scripts' output. Using `references/design-principles.md`, write the 5–10 biggest problems in order of visual impact (hierarchy, spacing rhythm, type, colour, density, states, copy). Most weak pages fail on hierarchy and spacing, not colour.
3. **Brief.** If no BRIEF.md exists, follow `modes/brief.md` with the existing look as the starting point: keep what works, name what changes. Record "keep" and "change" lists in the brief's Direction block.
4. **Constraints the workers must respect:** do not change data fetching, props contracts, routes, form field names, test ids, analytics attributes or copy meaning unless asked. Put these in every task's notes.
5. Continue with `modes/build.md` from phase 2 with the squad. Your exemplar is the most important section rebuilt to the new standard (usually the hero): it shows builders exactly what "redesigned" means for this page (use the parts pattern when the page lives in one or two files; `modes/small.md` only for a one-file tweak), with the diagnosis as the task source.
6. In the report, add one line pointing to before/after screenshots.
