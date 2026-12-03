# build <what>

New UI with the squad. Phases 0 to 7. Each phase writes its result to `.thriftelier/` and a ledger line before the next starts, so a later run can continue from any phase.

Short names: `S = SKILL_DIR/scripts`, `R = SKILL_DIR/references`, `T = .thriftelier`. Tier models come from `tiers.md` (builder, fixer, mid).

**The principle behind every phase.** Cheap models are good typists and poor designers. They fail when they have to decide something: a spacing value, a heading size, a layout, a word. So the lead removes every decision before a builder starts (phase 2), shows them one finished example to copy (the exemplar), and afterwards reads everything they wrote and fixes it (phase 6). Reading and correcting a draft costs the lead far fewer tokens than writing it, and that gap is the whole saving.

## Continuing an earlier run

If `python S/ledger.py last` shows an unfinished run and the user said "continue", "go on", repeated the request, or typed a bare `/thriftelier`: re-read only BRIEF.md and TASKS.md, then start at the next phase. In phase 3 spawn only tasks with no `done` line. The budget carries over.

## Phase 0 — Gate (lead)

1. If `T/` does not exist, run `modes/setup.md` first.
2. `python S/ledger.py new --budget <n>` (default 8 squad calls) and `python S/guard.py snapshot`.
3. Size the job:
   - **Tiny** (a tweak to one file, under ~80 lines) → `modes/small.md`.
   - **Too big** (more than 6 tasks, or unrelated screens) → propose two runs and stop.
   - Otherwise → **squad**. (`subagents: no` in tiers.md → same phases, solo: you play every role.)
4. `ledger.py add --phase gate --tier lead --status ok --note "<squad|solo>, est <n> files"`.

## Phase 1 — Brief (lead)

Skip if `T/BRIEF.md` exists and the user did not ask for a new direction. Otherwise follow `modes/brief.md`.

## Phase 2 — Split and spec (lead)

1. `python S/inventory.py --json > T/inventory.json`. Read it instead of browsing the repo.
2. **Exemplar.** Write the shared pieces (buttons, section wrapper, card, field) and **one complete section yourself**, usually the hero or the first section of the page, to the brief's standard. This is T0 and it is never delegated: it fixes the visual language (type steps, spacing rhythm, radius, states, class naming, file structure) that builders copy. Keep it lean, around 100–200 lines.
3. Write `T/TASKS.md` from `R/tasks-template.md`, one task per remaining section, screen or feature, at most 6:
   - Each task owns its files outright; no two tasks share a file.
   - **One page in one or two files** (static HTML, single component file): use the *parts pattern*. Each task owns its own stylesheet (`css/sections/<name>.css` or the stack's equivalent) and writes its markup to `T/parts/<task>.html` (or a new component file for JSX/Vue/Svelte). T-int assembles them.
   - **Every task is a complete spec, not a wish.** Layout as a small ASCII sketch for desktop and a line for mobile; the exact type step for each text element; the spacing tokens; the exact copy, word for word; the states; what to reuse from the exemplar. If a builder would have to choose something, choose it now.
   - **T-int (integration, lead)**: assembles the page, global styles, fonts, metadata.
4. If the user asked to see the plan first, show TASKS.md as a short table (id, owns, size) and wait.
5. `ledger.py add --phase split --tier lead --status ok`.

## Phase 3 — Build (builders, parallel)

1. Ownership: `python S/guard.py own <task> <files...>` for each task (parts files included). In Claude Code with the hook installed, edits outside the owned files are blocked as they happen.
2. Spawn **all builder tasks in one message**, up to `parallel_max`, with `model` set to `builder` from tiers.md (never left to default: an unset model inherits the lead's price). Use the `thriftelier-builder` agent type if installed, else general-purpose. The prompt is `R/worker-builder.md` filled in, nothing else.
3. Read each 3-line receipt. Code in a receipt is ignored: the file on disk is the truth. Log each: `ledger.py add --phase build --tier builder --task <id> --status <done|blocked>` (and `--tier fixer` / `--tier mid` in phase 5).
4. `python S/guard.py check`. Restore any stray file with `guard.py restore <file>` and note it for the review.
5. `BLOCKED`: add the missing spec and re-spawn once, or take the task into phase 6 yourself.
6. Budget reached → log, report, leave the run for later.
7. `python S/guard.py own --clear`, then do T-int yourself. (If you need to edit a file while ownership is on, add it first with `guard.py own lead <file>`; the hook blocks everyone, you included.)
8. `ledger.py add --phase build --tier lead --status ok`.

## Phase 4 — Check (scripts only, free)

1. `python S/slop_check.py <changed files> --tokens <tokens file> --brief T/BRIEF.md --json > T/slop.json`
2. `python S/contrast.py <tokens file> --json > T/contrast.json`
3. Unless the user said no screenshots: `node S/shoot.mjs [--url <url>]` → shots at 375/768/1440, console errors, overflow, accessibility into `T/shots/report.json`. `SKIP` → note "no screenshots" for the report.

4. `ledger.py add --phase audit --tier lead --status ok`.

No model runs in this phase. Script findings already carry file, line and rule, so they go straight to the fixers. A cheap model judging design from screenshots adds cost and little signal; design is judged by the lead in phase 6.

## Phase 5 — Mechanical fixes (fixers)

1. Take high and med findings from `slop.json` and `report.json` (overflow, missing labels/alt, console errors). Group by file.
2. Skip the spawns if there are 3 or fewer findings: the lead fixes them in phase 6 for less than a spawn costs. Still log the phase as ok.
3. Otherwise one fixer per file group, spawned in one message with `model` = `fixer` from tiers.md, prompt `R/worker-fixer.md`.
4. Re-run `slop_check.py` on those files. Still open → one call to the `mid` model with the same template (if tiers.md has `mid: none`, leave them for phase 6).
5. `ledger.py add --phase fix --tier lead --status ok`.

## Phase 6 — Lead review and polish (lead, never skipped)

Follow `modes/polish.md` in **review** mode. Every line a builder or fixer wrote is a draft until the lead has read it.

## Phase 7 — Report (lead)

1. `python S/ledger.py summary`.
2. Print the report from SKILL.md.
3. `ledger.py add --phase report --tier lead --status ok`. Keep the snapshot: `/thriftelier undo` relies on it until the next run.
