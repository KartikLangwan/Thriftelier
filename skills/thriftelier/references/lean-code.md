# Lean code rules (workers)

- Write the least code that fully meets the task's acceptance lines. Then stop.
- Reuse what the task lists before writing anything new; extend an existing component before creating a near-copy.
- Native HTML and CSS first: `<details>`, `<dialog>`, `<button>`, form validation attributes, CSS grid, `:has()`, `clamp()`, container queries where supported.
- No new dependencies, no new utility layers, no wrapper components that only pass props through.
- No speculative props, variants, options or config "for later". One use = no abstraction.
- No commented-out code, no TODOs, no console logging left behind.
- Styles live where the stack puts them (see the brief); no inline styles except dynamic values.
- Name things by what they are in this product, not generic names (`PlanCard`, not `Card2`).
- Delete what your change makes unused inside files you own.
- If the task seems to need more than its size cap, reply BLOCKED with why instead of writing it.
