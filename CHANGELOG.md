# Changelog

## 0.1.0 – unreleased
- Setup asks which model each squad role uses; lead is always the session model; "change models" re-asks.
- Quality: lead-written exemplar section, spec-complete tasks (layout sketch, type steps, spacing, exact copy), builders self-check with slop_check, mandatory lead review of every draft with a cheap-builder mistakes checklist.
- Efficiency: no model auditor in build (script findings go straight to fixers); fixer spawns skipped for 3 or fewer findings.
- Bare `/thriftelier` does the main job (redesign the main page with the squad, or continue an unfinished run).
- Squad is the default for build, redesign and check; parts pattern lets one-file pages be split across builders; setup installs the worker subagents.
- One command (`/thriftelier <ask>`) with automatic mode choice; helpers `check` and `undo`.
- Modes: setup, brief, build, redesign, small, check, polish, undo.
- Original design standard, UX/accessibility checklist, polish checklist and lean-code rules.
- Scripts: slop_check (17 rules), contrast (WCAG, light + dark, oklch), shoot (3 widths, overflow, console, a11y), guard (snapshot, safe undo, file ownership, hook), ledger, inventory, doctor.
- Claude Code extras: worker/fixer/auditor subagents, PreToolUse ownership hook.
- Logo fixes: mask-based "needle under the rim" cut, true one-colour mono mark, 16 px favicon cut.
