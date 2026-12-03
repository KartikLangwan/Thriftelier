# build <what>

New UI larger than a couple of files. Full pipeline, phases 0 to 7. Each phase writes its result to `.thriftelier/` and a ledger line before the next starts, so `resume` can continue from any phase.

Short names used below: `S = SKILL_DIR/scripts`, `R = SKILL_DIR/references`, `T = .thriftelier`.

## Continuing an earlier run

If `python S/ledger.py last` shows an unfinished run and the user said "continue", "go on" or repeated the request: re-read only BRIEF.md and TASKS.md, then start at the next phase. In phase 3 spawn only tasks with no `DONE` line. The budget carries over.

## Phase 0 — Gate (lead)

1. If `T/` does not exist, run `modes/setup.md` first.
2. Run `python S/ledger.py new --budget <n>` (default 8) and `python S/guard.py snapshot`. This records the current state of every tracked and untracked file so a bad edit can be undone without touching the user's other work.
3. Estimate the output: files touched and rough lines.
   - **Tiny** (a tweak to one file, under ~80 lines) → switch to `modes/small.md`.
   - **Too big** (more than 6 tasks' worth, or several unrelated screens) → tell the user and propose two runs. Stop.
   - Otherwise → **squad**.
   The reason: a subagent costs a fixed overhead (its own system prompt, tools, reading the brief). Below a certain size that overhead is larger than what it saves.
4. `ledger.py add --phase gate --tier lead --status ok --note "<solo|squad>, est <n> files"`.

## Phase 1 — Brief (lead)

Skip if `T/BRIEF.md` exists and the user did not ask for a new direction. Otherwise follow `modes/brief.md`. The brief is the only design document workers ever read, so it carries every decision they need.

## Phase 2 — Split (lead)

1. `python S/inventory.py --json > T/inventory.json` (free: lists components, token files, routes, styles). Read it instead of browsing the repo.
2. Write `T/TASKS.md` from `R/tasks-template.md`:
   - **T0 – shared pieces** (button, card, section wrapper, form field…) only if two or more later tasks need them. Built first, by one worker, so nobody invents a second button.
   - **T1…Tn – one section, screen or feature each**, at most 6 tasks in total. Each owns its files outright; no two tasks own the same file.
   - **Few big files (static page, one component file per page):** split by section with the *parts pattern*: each section task owns its own stylesheet (`css/sections/<name>.css` or the stack's equivalent) and writes its markup to `.thriftelier/parts/<task>.html` (or a new component file for JSX/Vue/Svelte). T-int then assembles the parts into the page file and links the stylesheets. No two tasks ever own the same file.
   - **T-int – integration**, always last: the page/route file that assembles the sections, global styles, font loading, metadata. Owned by the lead unless it is trivially small.
   - Each task: owned files, what it may reuse (paths from inventory or T0), 3–5 checkable acceptance lines, size cap ~150 lines.
3. If the user asked to see the plan first, show TASKS.md as a short table (id, owns, size) and wait for a go.

## Phase 3 — Build (worker tier)

1. Write the ownership map: `python S/guard.py own T0 <files...>` for each task. With Claude Code, the `agents/claude/` hook then blocks edits outside the owned list at the moment they happen.
2. Spawn T0 alone. When its receipt is `DONE`, spawn the remaining tasks **in one message**, up to `parallel_max` from tiers.md (default 4).
3. Spawn with the `worker` model from tiers.md set explicitly (never the session's own model). Each worker prompt is `R/worker-builder.md` with its placeholders filled, nothing else. Keep the fixed part identical across workers and the task last, so the prompt prefix caches.
4. Read each receipt (3 lines). If it contains code, ignore the code: the file on disk is the truth.
5. After the batch: `python S/guard.py check` compares every changed file with the ownership map. For each stray file it reports, run `guard.py restore <file>` and re-queue that task once with a sharper note.
6. `BLOCKED` receipts: decide — split the task, add the missing context, or do it yourself if it is under ~40 lines.
7. Stop at the worker budget (default 8 calls; the user can say "budget 12"). If reached, write the ledger, report, and leave the run for `resume`.
8. `python S/guard.py own --clear` (ownership checks off), then do T-int yourself, or spawn it if large.
9. Log every worker call: `ledger.py add --phase build --tier worker --task <id> --status <done|blocked>`.
10. When every task is done: `ledger.py add --phase build --tier lead --status ok`. (Each phase counts as finished only when the lead logs it `ok`; this is what `resume` reads.)

## Phase 4 — Audit (scripts, then auditor)

1. `python S/slop_check.py <changed files> --tokens <tokens file> --brief T/BRIEF.md --json > T/slop.json`
2. `python S/contrast.py <tokens file> --json > T/contrast.json`
3. Unless the user said no screenshots: `node S/shoot.mjs [--url <url if the user gave one>]` → screenshots at 375/768/1440 into `T/shots/`, console errors and an accessibility scan into `T/shots/report.json`. If it prints `SKIP`, note "script-only audit" for the report.
4. Spawn one auditor with `R/worker-auditor.md`. It returns `T/AUDIT.json`: at most 20 issues, each `{file, severity, kind: mechanical|design, rule, fix}`.

## Phase 5 — Fix (escalation ladder)

1. Group **mechanical** issues by owned file. One fixer per file group, using `R/worker-fixer.md`. One round only.
2. Re-run `slop_check.py` on those files.
3. Anything still open → one call to the **mid** tier with the same template. After that, it stays open.
4. **Design** issues skip the ladder and wait for phase 6.

## Phase 6 — Polish (lead)

Follow `modes/polish.md` with the audit as input. Light mode (audit clean) fixes only failing checklist items; full mode may restructure a section.

## Phase 7 — Report (lead)

1. `python S/ledger.py summary` for the counts.
2. Print the five-line report from SKILL.md.
3. Keep the snapshot: `/thriftelier undo` relies on it until the next run replaces it.
