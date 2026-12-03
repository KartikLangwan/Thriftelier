# Polish checklist (lead)

## A. Finish

Walk this against the screenshots first, code second. Fix what fails, in this order; earlier items matter more.

1. **Hierarchy.** In each viewport, the most important thing is the most prominent, and there is one primary action per view.
2. **One type scale.** Every text size, weight and line height is a token step. No near-duplicates (15 px and 16 px side by side).
3. **One spacing rhythm.** Section paddings repeat; inner gaps are smaller than outer gaps by at least two steps. Fix the worst-spaced section first.
4. **Alignment.** Elements share as few left edges as possible; nothing is 2–6 px off a neighbour's edge.
5. **Colour discipline.** The accent appears only on the primary action and a few deliberate highlights. No raw values.
6. **The signature move** from the brief appears, consistently, and nothing competes with it.
7. **States.** Hover, focus-visible, active and disabled feel like one family (same timing, same treatment logic).
8. **Motion.** One easing and duration set; nothing animates that does not explain change; reduced motion honoured.
9. **Copy.** Headings say something specific; buttons name outcomes; no filler adjectives; empty/error states written.
10. **Mobile.** At 375 px: comfortable tap targets, no cramped side padding, headline not breaking into one word per line, nothing hidden that matters.
11. **Details.** Optical alignment of icons with text, consistent icon size and stroke, nested radii, tabular numbers, no orphaned single words in headings where easy to fix (`text-wrap: balance` on headings).
12. **Machine-made tells** (design-principles §10): none left.

If items 1–4 fail across a whole section, rework that section's layout rather than patching it.

## B. What cheap builders get wrong

Check every builder draft for these. They are the usual difference between "assembled by a cheap model" and "designed".

- **Near-miss values:** 18px where the scale says 16 or 20; `#222` instead of the text token; 30px padding between 24 and 32. Snap to the token.
- **Drifting from the exemplar:** a new button style, different heading size for the same level, other class naming, a second card treatment.
- **Spacing:** inner gaps as large as outer gaps; sections with different vertical padding; elements touching the container edge on mobile.
- **Everything centred**, including paragraphs and lists; nothing on a shared left edge.
- **Hard-coded widths and heights** (`width: 600px`, `height: 400px`) that overflow at 375 px or clip text.
- **Missing states:** hover without focus-visible, no disabled style, no active state, no reduced-motion guard on new animation.
- **Semantics:** headings chosen for size not level, `div` where `button`/`a`/`ul`/`section` belongs, inputs without labels, images without meaningful alt.
- **Copy drift:** spec copy rewritten into generic marketing phrases, invented features, numbers or testimonials, inconsistent capitalisation.
- **Div soup and duplication:** extra wrappers, the same rule repeated in three files, unused classes left behind.
- **Over-decoration:** shadows, gradients, icons in coloured squares or animations the brief did not ask for.
- **Broken behaviour:** a toggle that changes the label but not the prices, a menu that does not close, a form that cannot be submitted with the keyboard.

