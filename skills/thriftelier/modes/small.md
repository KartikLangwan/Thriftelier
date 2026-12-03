# small (one component, a tweak, or a finishing pass)

For a tweak to one file, under ~80 lines: a single component, "tidy the hero", "make the cards feel premium", "fix the spacing in the footer". The lead does it alone, because a subagent's fixed overhead would cost more than it saves.

1. `python SKILL_DIR/scripts/guard.py snapshot`.
2. If `.thriftelier/BRIEF.md` exists, follow it. If not, read the tokens file and one or two neighbouring components so the work matches; do not write a full brief for a small job.
3. New component: check `inventory.py` for one that already does this; extending beats a near-duplicate. Include every state from `references/ux-checklist.md` § States, token values only.
4. Refining existing UI: follow `modes/polish.md` in finish mode, limited to the named area.
5. `slop_check.py` and `contrast.py` on the changed files; fix what they find.
6. Report.
