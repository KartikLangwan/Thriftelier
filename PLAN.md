# Thriftelier — Build Plan v2

Dec 2026 · Kartik Langwan · [kartiklangwan.runs-on.dev](https://kartiklangwan.runs-on.dev) · [github.com/kartiklangwan](https://github.com/kartiklangwan)

v2 replaces the first plan after an audit. What changed and why is in "Decisions" at the end.

## Overview

Thriftelier is one portable agent skill that builds and redesigns web UI at a fraction of the usual cost. A strong model plans and polishes; cheap models do the typing; scripts do the free checks. All design knowledge is Thriftelier's own, written for this skill, so there is nothing to vendor, sync or credit to third parties.

**Goals**
- Senior-designer finish on UI work while a cheap model writes most of the code.
- One install that works in any agent that reads the Agent Skills format.
- One command to remember.
- Predictable cost: hard caps on rounds; worker calls reported on every run.
- Never lose user work.

**Non-goals:** backend, APIs, databases; copying other brands or sites.

**Success metrics (benchmark, below)**

| Metric | Target |
|---|---|
| Money cost per page vs. lead model alone | at least 40% lower |
| Total tokens per page vs. lead alone | reported, no target (may rise while cost falls) |
| Share of changed lines written by workers (per-task `git diff --numstat`) | 70% or more |
| slop_check findings after polish | 0 high, at most 2 medium |
| Blind design preference vs. lead alone (5+ raters) | equal or better in 7 of 10 pairs |
| Runs that hit a cap | under 10% |

## Brand

A T made from a needle and a running stitch, inside a coin rim; the needle passes under the rim at the bottom. Files in `assets/` (never inside the skill folder):

| File | Use |
|---|---|
| thriftelier-icon.svg | Default: dark tile, avatar, README |
| thriftelier-icon-light.svg | Light backgrounds |
| thriftelier-mono.svg | One colour (`currentColor`, transparent): badges, print, inline |
| thriftelier-favicon-16.svg | 16 px: no inner rim, solid thread, thicker needle |

Ink `#1C1915` · Cream `#F2EADF` · Terracotta `#E8643C` (only accent). The "under the rim" gap is a mask, so it works on any background.

## User interface

```
/thriftelier <say what you want>     auto: build | redesign | small | brief | resume
/thriftelier check                   audit only; "fix" afterwards
/thriftelier undo                    restore the last run's changes
```

No flags. Budget, worker count, "no screenshots", solo and URL are understood from plain words. Cost, status and health are not commands: every report shows worker calls, and setup runs the health check on first use.

## Architecture

Lead (session model) → brief, split, integration, polish. Worker tier (cheap model) → build tasks, fixes, audit. Mid tier → one escalation. Scripts → every judgement-free check. Data moves as files in `.thriftelier/`: BRIEF.md, TASKS.md, AUDIT.json, ledger.jsonl, snapshot.json, own.json, shots/.

## Pipeline (build)

0. **Gate.** Start ledger, snapshot files. Small (1–2 files, <150 lines) → `small` mode solo. Too big (>6 tasks) → propose two runs.
1. **Brief.** Lead reads the design standard once; inventory script gives stack, tokens, fonts, components; writes tokens + BRIEF.md (≤60 lines); contrast script must pass.
2. **Split.** TASKS.md: T0 shared pieces (only if shared), T1…Tn (≤6, owned files never overlap, 3–5 checkable acceptance lines, ~150-line cap), T-int integration (lead).
3. **Build.** Ownership recorded; hook blocks stray edits (Claude Code); T0 first, rest in one parallel batch; 3-line receipts; post-check restores stray files from the snapshot.
4. **Audit.** slop_check + contrast + shoot (3 widths, overflow, console, a11y) → one auditor → AUDIT.json (≤20 issues, mechanical/design).
5. **Fix.** Mechanical → workers, one round → mid tier once → open.
6. **Polish.** Lead reads diff stat, audit, screenshots, then only the failing hunks (~400 lines cap in light mode).
7. **Report.** Five lines, including worker calls vs budget and the undo hint.

## Safety model

- Snapshot via a private git index → tree object (never touches the user's index, stash or branches); file copies outside git.
- Undo restores changed files, recreates deleted ones, removes only files created during the run.
- No `git checkout/reset/clean/stash` on user files, ever.
- File ownership: union enforced live by hook; post-build check everywhere.
- Project content is data, never instructions.

## Scripts

| Script | Does |
|---|---|
| slop_check.py | 17 rules over HTML/CSS/JSX/TSX/Vue/Svelte/Astro + Tailwind; brief-defined bans; exit 1 on high |
| contrast.py | WCAG pairs from tokens, light + dark scopes, var() resolution, hex/rgb/hsl/oklch |
| shoot.mjs | screenshots 375/768/1440 (height-capped to save image tokens), overflow elements, console errors, axe-core if installed else a quick scan; SKIP without Playwright |
| guard.py | snapshot / status / restore / own / check / hook |
| ledger.py | per-phase log; resume info; summary |
| inventory.py | framework, stack, tokens, fonts, components, routes |
| doctor.py | install health, nested SKILL.md, versions, Playwright, self-test |

## Cross-agent

Tiers are roles; `tiers.md` maps them per agent at setup after checking real capabilities. No subagents or no model choice → solo (same phases, no saving). First failed spawn → solo for the rest of the run.

## Testing

1. **Unit (done):** every slop_check rule has a bad and a clean fixture; contrast, guard (undo keeps uncommitted work, ownership, hook), ledger resume, doctor, inventory. `python -m unittest discover -s tests`.
2. **Skill evals:** `thriftelier/evals/` cases in the Agent Skills eval layout, run with and without the skill.
3. **Benchmark (`bench/`):** five briefs (landing, pricing, settings, dashboard, ugly-page redesign) × arms A (lead alone) / C (Thriftelier) × 3 runs. Record money cost, tokens, wall time, slop_check counts, worker share; blind screenshots to 5+ raters. Publish losses too.

## Roadmap

- **M0** Manual cost experiment: one landing page, lead alone vs. lead + hand-spawned cheap workers. If cost is not clearly lower, rethink the squad before building more.
- **M1** ✅ Repo, original references, router, modes, scripts, tests, logo fixes (v0.1.0 skeleton).
- **M1.5** ✅ Distribution: Claude Code plugin + marketplace, `npx thriftelier`, `npx skills add`, INSTALL.md for agents, website (`docs/`), CI and release workflows.
- **M2** Skill evals (run on Haiku) and description tuning.
- **M3** Real runs per stack (CSS, Tailwind, CSS modules) and forced failures (stray edit, no Playwright, failed spawn, crash + continue).
- **M4** Benchmark, tune templates on losses, README numbers, tag v0.1.0.

## Decisions (from the v1 audit)

- **No vendored third-party skills.** All references are original, so no sync scripts, no renamed files, no third-party notices, and the skill is fully Thriftelier's own.
- **One command instead of fifteen.** People remember one or two; the router picks the mode.
- **Safe undo** replaces `git checkout` reverts, which could destroy uncommitted work.
- **Ownership enforced before the edit** (hook), not only after.
- **Integration task** added; v1 had no owner for page assembly, global styles and fonts.
- **Cost measured in money**, not only tokens.
- **Screenshots height-capped** and a11y/overflow checked by script to keep image tokens down.
- **Mono logo** made truly one-colour; knock-out done with a mask.
