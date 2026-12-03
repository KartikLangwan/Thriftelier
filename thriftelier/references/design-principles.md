# Thriftelier design standard

Read by the lead only, in `brief`, `redesign` and `polish`. The brief condenses this into project-specific decisions for workers.

Contents: 1 What "good" means · 2 Choosing a direction · 3 Type · 4 Colour · 5 Space and layout · 6 Components and states · 7 Motion · 8 Imagery and icons · 9 Copy · 10 Machine-made tells to avoid · 11 Page patterns

## 1. What "good" means

A well-designed interface looks like one person with a point of view made every decision. The usual failure of generated UI is not ugliness but sameness: every choice is the statistical average, so the page looks like a thousand others. Aim for:

- **Clear hierarchy.** In two seconds a visitor knows what this is, what matters most, and what to do next. One primary action per view.
- **Rhythm.** Spacing, type sizes and widths come from small scales and repeat, so the page feels calm even when dense.
- **A point of view.** At least one decision a template would not make: an unexpected type pairing, a strong colour field, an asymmetric layout, a distinctive detail repeated with discipline.
- **Restraint.** Each extra colour, font, shadow or animation must earn its place. Remove before adding.
- **Content first.** Real, specific words and data shape the layout. Never design around lorem ipsum.

## 2. Choosing a direction

Decide these in the brief, in this order, before any code:

1. **Who and what.** One sentence: the product, the audience, the one action that matters.
2. **Three adjectives** that pull against the default, e.g. "editorial, warm, exact" or "loud, playful, chunky". Avoid "modern, clean, sleek": they describe every page and decide nothing.
3. **A reference feel** from outside software: a museum wall label, a train timetable, a field notebook, a hi-fi catalogue, a seed packet. It gives workers a shared image. Never a competitor's site and never a brand to copy.
4. **One signature move** used with discipline: big numerals, hairline rules, a bold colour field, monospace metadata, tight uppercase labels, oversized headlines, a grid made visible. One, not five.
5. **Then** type, colour, space, radius and motion follow from the above.

Fitting direction to product: tools people use daily want density, quiet colour and speed; marketing pages want contrast, scale and one memorable image; finance and health want calm, precise, high-contrast type; consumer and creative products can afford play.

## 3. Type

- **Pairing.** One family can carry a whole product if it has the weights. Two is common (display + text). Three is rare and needs a reason (e.g. monospace for data). Pair by contrast of structure (serif with grotesque, geometric with humanist), not two similar sans faces.
- **Avoid the defaults** when the brief wants character: the system UI stack and the most common geometric sans are fine for dense tools, but on a marketing page they read as "no decision made". Prefer a face with a visible personality for display sizes.
- **Scale.** Use a ratio scale with 6–8 steps (1.2 for dense UI, 1.25–1.333 for content, steeper for expressive marketing). Store steps as tokens. Display sizes may use `clamp()` for fluid scaling between mobile and desktop.
- **Body text** 16–18 px on the web, line height 1.5–1.7, measure 60–75 characters (`max-width: 65ch`). Never below 14 px for content, 12 px for metadata.
- **Headings** tighter line height (1.05–1.25) and slightly negative tracking at large sizes; uppercase labels need positive tracking (+0.04–0.1em).
- **Weight** creates hierarchy more cleanly than colour. Use two or three weights, not five.
- **Numbers.** Tabular figures (`font-variant-numeric: tabular-nums`) in tables, prices, counters and anything that updates.
- **Loading.** `font-display: swap`, subset where possible, preload only the one or two files above the fold, declare fallbacks with similar metrics to limit layout shift.

## 4. Colour

- **Roles, not names.** Tokens are `bg`, `surface`, `surface-2`, `text`, `text-muted`, `border`, `accent`, `accent-contrast`, `focus`, and `success/warning/danger` with their own text-on colours. Components use roles only.
- **Neutrals carry the page.** Most of the surface is neutral; tint neutrals slightly toward the accent's hue (warm or cool) instead of pure grey, so the palette feels related.
- **One accent**, used for the primary action and a few highlights. If everything is accented, nothing is. A second accent needs a distinct job (e.g. data series).
- **Contrast.** Body text ≥ 4.5:1 against its background, large text (≥ 24 px, or ≥ 18.66 px bold) and UI boundaries ≥ 3:1. `contrast.py` checks token pairs; fix failures in the tokens, not per component.
- **Dark mode** is its own palette, not an inversion: lift surfaces with lightness steps instead of shadows, desaturate the accent a little, avoid pure black backgrounds and pure white text on them.
- **Avoid** gradients as a default decoration, especially purple-to-blue or violet-to-pink washes, neon glows, and coloured text on coloured backgrounds. A gradient is allowed when it depicts something (light, depth, a brand mark) and the brief says so.
- **Colour is never the only signal**: errors also get an icon or text, links in text are underlined or otherwise distinct, chart series are labelled.

## 5. Space and layout

- **Spacing scale** on a 4 px base: 4, 8, 12, 16, 24, 32, 48, 64, 96, 128. Tokens like `--space-1`…`--space-10`. Every margin, padding and gap uses the scale.
- **Proximity is grouping.** Space inside a group is clearly smaller than space between groups (at least 2 steps apart). Most "this looks off" feedback is this rule broken.
- **Section rhythm.** Pick one vertical section padding for desktop and one for mobile and repeat it. Vary it only on purpose (a hero, a closing band).
- **Width.** A content max width (often 1120–1280 px) with side padding that shrinks on mobile; text columns narrower than the container.
- **Grid.** 12 columns on desktop, 4–6 on tablet, 4 or a single column on mobile. Break the grid deliberately (a full-bleed image, an offset heading) once or twice, not everywhere.
- **Alignment.** Fewer alignment lines = calmer page. Left-aligned text for anything over two lines; centre only short headings and hero blocks.
- **Density** follows the product: a dashboard can use 8–12 px gaps; a landing page needs room.
- **Layout primitives first.** Flexbox and grid with `gap`; avoid margins on reusable components (the parent spaces its children).
- **Responsive.** Design mobile and desktop on purpose; tablet should not be an accident. Avoid horizontal scroll at 320 px. Stack, then reorder only if meaning needs it.

## 6. Components and states

- **Buttons.** One primary style, one secondary, one quiet/ghost, one destructive. Same height per size; minimum target 44×44 px on touch (24×24 px absolute minimum for dense desktop UI). Label says the outcome ("Start free trial", not "Submit").
- **Every interactive element** has default, hover, focus-visible, active and disabled states; data views also need loading, empty and error. A focus ring is visible on every background (2 px outline with offset, using the `focus` token).
- **Cards** only when content is genuinely a set of comparable items. Not every section needs boxes. Prefer one container treatment: border *or* shadow *or* fill, not all three.
- **Forms.** Visible labels above fields (placeholders are not labels), helpful hint text, errors next to the field in words, inputs as wide as their expected content, one column.
- **Tables** for comparison data: right-align numbers, tabular figures, sticky header for long tables, row hover only if rows are actionable.
- **Navigation.** Current location is visible. On mobile, the menu is reachable by keyboard and closes with Escape.
- **Radius family.** One small (inputs, chips), one medium (cards, buttons), full for pills/avatars. Nested radius = outer radius − padding.
- **Shadows** sparse and consistent: two or three elevation tokens, soft and slightly tinted, never heavy black blurs.

## 7. Motion

- Motion explains change (where did this come from, what changed) or gives feedback. Decoration-only motion is usually cut.
- Durations: 120–200 ms for small UI feedback, 200–320 ms for panels and overlays, up to ~500 ms for page-level transitions. Exits faster than entrances.
- Ease-out for entering, ease-in for leaving, ease-in-out for moving; one personality across the product.
- Animate `transform` and `opacity`; never layout properties on large areas. List the properties in `transition`, never `all`.
- Respect `prefers-reduced-motion: reduce`: remove movement, keep opacity fades or instant changes.
- Avoid scroll-jacking, parallax on text, endless looping animations, and entrance animations that delay reading.

## 8. Imagery and icons

- Real product screenshots, real photos and real data beat abstract blobs and stock "people pointing at laptops".
- One icon set, one stroke width, one size grid (16/20/24). Icons support labels; icon-only buttons need an accessible name.
- Images: `alt` that says what the image means in context (empty `alt=""` for decorative ones), explicit `width`/`height` or `aspect-ratio` to prevent layout shift, `loading="lazy"` below the fold, modern formats where the stack supports them.
- No emoji as UI icons in buttons, headings or navigation.

## 9. Copy

- Specific beats impressive. "Invoices sent in 30 seconds" beats "Supercharge your workflow". Name the user's outcome, with a number if true.
- Headings say the point; body says the proof. Cut adjectives that any competitor could use ("seamless", "powerful", "next-generation", "unlock", "elevate", "revolutionize").
- Buttons are verbs with objects. Links describe their destination, never "click here".
- Empty states say what goes here and offer the first action. Errors say what happened and what to do, without blame.
- Sentence case for UI text unless the brief chooses otherwise. Consistent tense, person and terminology.

## 10. Machine-made tells to avoid

Patterns that instantly signal generated UI. `slop_check.py` catches the ones a script can; the lead catches the rest in polish.

- Gradient text on headings; purple/indigo/violet gradient backgrounds; glassmorphism on everything; neon glow shadows.
- Every section a centred heading + subheading + three identical cards with icons.
- Icons in coloured rounded squares above every feature title.
- A coloured left border on every card or callout.
- Emoji in buttons, headings, nav or feature lists.
- Bento grids and "trusted by" logo strips with no real content or logos.
- Uniform big radius on everything, uniform drop shadow on everything.
- Vague hero copy ("Build the future of X"), fake stats, fake testimonials.
- `transition: all`, bouncy springs on every hover, elements that fade up on every scroll.
- Grey text on coloured backgrounds; low-contrast placeholder-looking body text.
- Clickable `div`s; links styled as buttons that do nothing.
- Everything centred; nothing aligned to a shared edge.

## 11. Page patterns

- **Landing.** Hero states the outcome in one line, a supporting line, one primary action, and real proof (product image, a number, a logo the user supplied). Then: the problem → how it works (3–4 steps max) → proof (quotes with names, data) → pricing or next step → footer. Fewer sections, each doing one job, beats many thin ones.
- **Pricing.** 2–4 plans, recommended plan marked by more than colour, feature comparison grouped and scannable, billing toggle states the saving, FAQs answer objections.
- **Dashboard.** Most important number first, top-left. Charts labelled directly. Filters persistent and visible. Density high, decoration low. Empty and loading states designed.
- **Settings.** Grouped sections with headings, one column, save behaviour obvious (auto-save with confirmation, or a sticky save bar), destructive actions separated and confirmed.
- **Forms/onboarding.** One task per step, progress visible, back always possible, smart defaults, inline validation after the field is left.
