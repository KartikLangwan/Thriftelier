# BRIEF.md template (max 60 lines)

Fill every block. Be concrete: name tokens and values, not moods. Workers see only this and the tokens file.

```markdown
# Brief: <project / page>
Stack: <framework> + <css | tailwind | modules | css-in-js>. Tokens: <path>

## Product
<one line: what it is, who it is for, the one action that matters>

## Direction
Adjectives: <three>. Feels like: <reference feel, never a brand>.
Signature move: <one, with where it appears>.
Keep: <existing things to keep, redesign only>. Change: <what changes, redesign only>.

## Tokens (most used)
<6–10 variable names with one-word roles, e.g. --color-accent (primary action only)>

## Type
Display: <family, weights>. Text: <family, weights>. Mono: <if any>.
Scale: <token names with px at desktop>. Body <size>/<line height>, measure <ch>.

## Layout
Max width <px>, side padding <token> desktop / <token> mobile. Grid <cols>.
Section padding <token> desktop / <token> mobile. Breakpoints <px list>.

## Components
<shared pieces with paths and variants, e.g. Button (src/ui/Button.tsx): primary | secondary | ghost; sizes sm/md>

## Motion
Durations <tokens>. Easing <token>. What animates: <list>. Reduced motion: <rule>.

## Voice
Headings: <tone + example>. Buttons: <pattern + example>. Empty/error: <pattern + example>.

## Banned
<5–8 patterns: project-specific plus the defaults most likely here; one per line, starting with "- ">
```
