# Polish checklist (lead)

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

Light mode: fix only failing items, smallest change first. Full mode: if items 1–4 fail across a section, rework that section's layout rather than patching.
