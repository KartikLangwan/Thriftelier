# polish [path]

The lead's finishing pass. This is where the result stops looking assembled and starts looking designed.

1. Inputs, cheapest first: `git diff --stat` (or the named path), `.thriftelier/AUDIT.json`, screenshots in `.thriftelier/shots/`. Then read `references/polish-checklist.md`.
2. Walk the checklist against the screenshots. For each item that fails, open only the hunks or files responsible (cap: about 400 lines read in light mode).
3. **Light** (default when the audit has no high issues): fix failing checklist items only. **Full** (the user asked for a bigger rework, or the audit has design-kind highs): you may restructure a section, change layout or rewrite copy.
4. What you are making consistent: one type scale, one spacing rhythm, one radius family, one motion personality, consistent states, specific copy. Unity is the job; individual sections are usually fine on their own.
5. Finish by re-running `slop_check.py`, `contrast.py` and `shoot.mjs`. Look at the new 375 px and 1440 px shots once.
6. `ledger.py add --phase polish --tier lead --status ok --files ...`.
