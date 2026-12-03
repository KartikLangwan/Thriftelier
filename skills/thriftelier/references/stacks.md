# Stacks: how tokens and components look per stack

Detect with `inventory.py`. Keep to the project's existing conventions when they exist; these are defaults for when they do not.

## Plain CSS
Tokens in `styles/tokens.css` (or the existing global stylesheet) as custom properties on `:root`, dark palette under `[data-theme="dark"]` and/or `@media (prefers-color-scheme: dark)`.
```css
:root{
  --color-bg:#FBF8F3; --color-surface:#FFFFFF; --color-text:#1C1915; --color-text-muted:#5E574E;
  --color-border:#E4DCCF; --color-accent:#C2492A; --color-accent-contrast:#FFFFFF; --color-focus:#C2492A;
  --font-display:"<display face>", Georgia, serif; --font-text:"<text face>", system-ui, sans-serif;
  --text-1:.875rem; --text-2:1rem; --text-3:1.25rem; --text-4:1.563rem; --text-5:1.953rem; --text-6:2.441rem; --text-7:3.052rem;
  --space-1:4px; --space-2:8px; --space-3:12px; --space-4:16px; --space-5:24px; --space-6:32px; --space-7:48px; --space-8:64px; --space-9:96px; --space-10:128px;
  --radius-1:6px; --radius-2:12px; --radius-full:999px;
  --shadow-1:0 1px 2px rgb(28 25 21 / .06), 0 1px 1px rgb(28 25 21 / .04);
  --dur-1:150ms; --dur-2:240ms; --ease-out:cubic-bezier(.2,.7,.2,1);
}
```
(The values above are an example of the format only; the brief decides real values.)
Components: one CSS file per component or BEM-ish classes in one sheet; follow the project.

## Tailwind
Tokens go in the theme, not in class strings. Tailwind v4: `@theme { --color-accent: …; --spacing: 4px; … }` in the main CSS file. v3: `theme.extend` in `tailwind.config.*`, values pointing at CSS variables (`accent: 'var(--color-accent)'`) so dark mode swaps variables.
Use theme classes only (`bg-accent`, `p-6`, `text-3`); arbitrary values like `p-[13px]` or `bg-[#123456]` count as raw values. Repeated long class lists → a component, not `@apply` everywhere. Order classes layout → box → type → colour → state for readability.

## CSS Modules
Tokens as custom properties in a global `tokens.css` imported once at the root; each `Component.module.css` uses `var(--…)` only. Class names by role (`.root`, `.title`, `.actions`), composed with `composes:` sparingly.

## CSS-in-JS
Tokens as a typed `theme` object that maps to CSS variables; components read `theme.*` or `var(--…)`, never literals.

## React / Next.js notes (load when the stack is React)
- Server components by default (Next app router); `"use client"` only on the smallest interactive leaf.
- Do not create components inside components; hoist static data and objects out of render.
- Images through the framework image component with sizes; fonts through the framework font loader (no layout shift).
- Avoid effects for derived state; compute during render. Memoise only measured hot paths.
- Lists have stable keys from data, never the index when items reorder.
- Code-split heavy, below-the-fold or rarely used widgets (dynamic import).
- Forms: native form actions/attributes first; controlled inputs only where needed.

## Vue / Svelte notes
- Scoped styles use token variables only. Props and emits typed. Prefer native elements and transitions that respect reduced motion.
