# UX and accessibility checklist

Used by the auditor and the lead. Each line is checkable. Severity in brackets is the default for a failure.

## Keyboard and focus
- [high] Every interactive element is reachable with Tab in a sensible order, and operable with Enter/Space.
- [high] Focus is visible on every element and every background (`:focus-visible`, ≥ 3:1 against neighbours).
- [high] Dialogs and menus trap focus while open, close on Escape, and return focus to the trigger.
- [med] A "skip to content" link exists on pages with long navigation.

## Semantics
- [high] Buttons are `<button>`, links are `<a href>`; no click handlers on `div`/`span`.
- [high] Every image has `alt` (empty for decorative); every icon-only control has an accessible name.
- [high] Every form field has a programmatic label; errors are tied with `aria-describedby`.
- [med] One `h1` per page; heading levels do not skip.
- [med] Landmarks: `header`, `nav`, `main`, `footer`.
- [low] `lang` set on `<html>`.

## Visual
- [high] Text contrast ≥ 4.5:1 (≥ 3:1 for large text); UI component boundaries ≥ 3:1.
- [high] Nothing overflows or overlaps at 320, 375, 768 or 1440 px wide; no horizontal scroll.
- [med] Content readable at 200% zoom without loss.
- [med] Colour is never the only signal for state, error or selection.
- [med] Body text ≥ 16 px; nothing under 12 px.

## Touch and pointer
- [med] Touch targets ≥ 44×44 px (or ≥ 24×24 px with spacing on dense desktop UI).
- [med] Hover-only content is also reachable by focus and tap.

## States
- [high] Interactive elements: default, hover, focus-visible, active, disabled.
- [med] Data views: loading (skeleton or spinner with label), empty (explains + first action), error (what happened + what to do).
- [med] Forms: inline validation after blur, a clear success state, submit disabled or busy while sending.

## Motion
- [med] `prefers-reduced-motion` reduces or removes movement.
- [med] Nothing flashes more than three times per second; no autoplaying motion longer than 5 s without a pause control.

## Performance and stability
- [med] Images have dimensions or `aspect-ratio`; below-the-fold images lazy-load.
- [med] No layout shift when fonts or data load (reserved space, fallback metrics).
- [low] No console errors on load.

## Content
- [med] No placeholder text, lorem ipsum, fake names or fake numbers left in.
- [low] Link text describes its destination; button text names its outcome.
