# brief [what]

Writes `.thriftelier/BRIEF.md` and the project's tokens file. This is the one place where design decisions are made; every worker builds from it.

1. Read `SKILL_DIR/references/design-principles.md` (once per run).
2. Gather facts, cheaply:
   - `python SKILL_DIR/scripts/inventory.py --json` for stack, existing tokens, fonts and components.
   - If a tokens/theme file exists, read it. If the project already has a visual identity (logo colours, existing CSS variables, a design doc such as `DESIGN.md`), keep it: a redesign refines a brand, it does not replace it, unless the user asks.
   - If the user gave a direction, references, or a product description, use it. If nothing tells you who the product is for, ask **one** question covering audience and tone, then proceed with sensible defaults.
3. Decide the direction using the "Choosing a direction" section of design-principles.md: three adjectives, one reference *feel* (a kind of object or place, never a competitor's site), a type pairing, a colour system with one accent, a spacing scale, radius and motion personality.
4. Write the tokens file in the stack's format (`references/stacks.md` shows each): colours with roles (`--color-bg`, `--color-surface`, `--color-text`, `--color-text-muted`, `--color-accent`, `--color-accent-contrast`, `--color-border`, state colours), type scale, spacing scale, radii, shadows, durations and easings. Reuse existing variable names where they exist.
5. Run `python SKILL_DIR/scripts/contrast.py <tokens file>`. Fix every failing text pair before going on.
6. Fill `SKILL_DIR/references/brief-template.md` into `.thriftelier/BRIEF.md`, at most 60 lines. Workers see nothing else, so be specific: "section padding `--space-9` desktop, `--space-7` mobile", not "generous spacing".
7. `ledger.py add --phase brief --tier lead --status ok --files <tokens file> .thriftelier/BRIEF.md`.
