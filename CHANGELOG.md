# Changelog

## 0.2.1 – 2026-12-12

- Commands now say `python` means Python 3 and to use `python3` where `python` is missing (macOS, many Linux systems), so the scripts no longer fail on those machines.
- The update check's network use is now documented in SKILL.md itself: one daily GET for the version line, nothing sent about the user, opt out with `THRIFTELIER_NO_UPDATE_CHECK=1`.

## 0.2.0 – 2026-12-04

- New `/thriftelier polish`: a design pass that makes existing UI look premium and consistent.
- New `/thriftelier lean`: a code pass that removes dead code, duplicates and bloat with no visual change.
- New `/thriftelier update`, plus an update notice: once a day a run checks GitHub and your agent tells you in one line when a new version is out. Never updates without asking. Opt out with `THRIFTELIER_NO_UPDATE_CHECK=1`.
- Simpler install: ask your agent (it reads INSTALL.md from a URL and installs itself), the Claude Code plugin, or git. INSTALL.md now has exact copy-paste steps for macOS, Linux and Windows, and they also update an install while keeping your model choices.

## 0.1.0 – 2026-12-03

First public release by Kartik Langwan.

- Install four ways: ask your agent (INSTALL.md), Claude Code plugin marketplace, `npx thriftelier`, `npx skills add`, or git.
- Claude Code plugin ships the squad subagents and the file-ownership hook.
- Website in `docs/` for GitHub Pages, with `llms.txt`.
- Linter fixes found by testing on the website: global `:focus-visible` rules now count, CSS words in page text are no longer flagged, `--on-X` colours pair with their own backgrounds.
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
