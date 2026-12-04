# lean (make the code smaller, same look, same behaviour)

For "lean", "slim it down", "clean up the code", "too much code", "remove bloat". The code side of Thriftelier: the page must look and work exactly as before, with less code behind it.

1. `python SKILL_DIR/scripts/guard.py snapshot`. If screenshots work (`shoot.mjs --probe`), take before-shots now.
2. Scope: the files the user named, else the files the last run changed (`guard.py status`), else the main page from `inventory.py`. Never the whole repo.
3. Read `references/lean-code.md`. In the scoped files, remove in this order:
   - dead code: unused components, styles, imports, props, commented-out blocks, console logging;
   - near-duplicates: two components or rule sets that differ by a value → one, with the value as a token or prop;
   - hand-rolled things the platform already does (`<details>`, `<dialog>`, form validation, CSS grid, `clamp()`, `:has()`);
   - wrapper components that only pass props through, config or variants nothing uses;
   - raw values that repeat → the existing token.
4. Never change copy, layout, colours or behaviour, never add a dependency, never touch files outside the scope. If a removal is not clearly safe, leave it and list it under Open.
5. Check: `slop_check.py` and `contrast.py` on the changed files, the project's own build/lint/tests if they exist, and after-shots compared with the before-shots. Anything that looks different is a bug: put it back.
6. Report. Use the Built line for the saving: `Built: lean pass, <n> lines removed across <n> files, no visual change`.

Large scopes (more than ~6 files) may use fixers for the mechanical removals (one file group each, `references/worker-fixer.md`, findings = the list from step 3); the lead still reviews every diff.
