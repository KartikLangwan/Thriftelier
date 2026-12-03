<p align="center">
  <img src="assets/thriftelier-icon.svg" width="120" height="120" alt="Thriftelier logo: a needle and running stitch forming a T inside a coin">
</p>

<h1 align="center">Thriftelier</h1>

<p align="center"><b>Premium UI at thrift-store prices.</b><br>
One agent skill that builds and redesigns web UI to a senior-designer standard, while cheap models write most of the code.</p>

<p align="center">
  Created by <a href="https://kartiklangwan.runs-on.dev"><b>Kartik Langwan</b></a> ·
  <a href="https://github.com/kartiklangwan">github.com/kartiklangwan</a>
</p>

---

## Why: a squad, not one expensive model

Asking your strongest model to write every line of a landing page is expensive. Asking a cheap model to design one gives you the same purple-gradient page everyone else has. Thriftelier runs a **squad**:

```
LEAD (your session's model)       design, exemplar, exact specs, assembly, reviews every draft, polish
  ├─ BUILDERS ×N (cheap model)    build sections in parallel, each owns its own files
  ├─ FIXERS   ×N (cheap model)    apply the script findings
  ├─ AUDITOR  ×1 (cheap model)    only for `check`: turns findings into a report
  └─ MID      ×1 (middle model)   one escalation for anything the cheap tier missed
SCRIPTS (free)                    lint, contrast, screenshots, overflow, a11y, file ownership, undo
```

The expensive model only thinks, specifies and finishes; the cheap ones type; scripts check for free. Cheap models are good typists and poor designers, so the lead writes the first section itself as an exemplar, gives builders exact specs (layout, type steps, spacing, word-for-word copy), and then **reviews every line they wrote and fixes it**. Reading and correcting a draft costs far less than writing it. Everything passes through files in `.thriftelier/`, never long messages, so every context stays small. Workers are always spawned with the cheap model set explicitly, so they never quietly bill at the lead's price.

The first time you use it, Thriftelier asks which model each squad role should use (default: Haiku builders and fixers, Sonnet escalation). The lead is always the model your session is running on. Say "change models" any time to pick again. In agents that cannot spawn subagents or choose their model, the same steps run solo: same quality, just without the saving.

## Use it

Just type:

```
/thriftelier
```

On its own it does the main job: picks your main page and makes it properly designed, with the squad. Or say what you want:

```
/thriftelier build a pricing page with three plans and a FAQ
/thriftelier make the dashboard look less generic
/thriftelier tidy up the hero section
```

Plus two helpers:

```
/thriftelier check     find problems, change nothing (say "fix" afterwards to fix them)
/thriftelier undo      put back everything the last run changed
```

No flags to learn. Mention a budget, "no screenshots", "do it yourself" or a URL in plain words and it adapts. Plain text works where slash commands do not: "thriftelier, redesign the settings screen".

## Install

Copy the `thriftelier/` folder (only that folder) into your agent's skills directory:

| Agent | Path |
|---|---|
| Claude Code | `.claude/skills/thriftelier/` (project) or `~/.claude/skills/thriftelier/` (user) |
| Codex CLI | `.codex/skills/thriftelier/` |
| Others that read Agent Skills | that agent's skills folder |

```bash
git clone https://github.com/kartiklangwan/thriftelier
```

```bash
cp -r thriftelier/thriftelier ~/.claude/skills/
```

The first run sets itself up: detects your agent, stack and framework, creates `.thriftelier/` (gitignored), and checks its own health. In Claude Code it installs the squad's worker subagents into `.claude/agents/` and asks once before adding a hook that stops workers from editing files they do not own.

**Optional:** `npm i -D playwright` (screenshots) and `npm i -D axe-core` (full accessibility scan). Without them the audit runs script-only.

## What's inside

```
thriftelier/
├── SKILL.md          router: one command, picks the mode itself
├── modes/            setup · brief · build · redesign · small · check · polish · undo
├── references/       the design standard, UX checklist, polish checklist, worker templates
├── scripts/          slop_check · contrast · shoot · guard · ledger · inventory · doctor
└── agents/claude/    optional worker subagents + file-ownership hook
```

- **`slop_check.py`** flags 17 patterns: gradient text, purple AI gradients, emoji in buttons, `transition: all`, missing focus styles, clickable divs, images without alt, tiny text, unguarded animations, raw colours outside tokens, placeholder and filler copy, and anything your brief bans. Works on HTML, CSS, JSX/TSX, Vue, Svelte, Astro and Tailwind classes. Exits 1 on high findings, so CI can use it too.
- **`contrast.py`** checks every text/background token pair, light and dark, against WCAG.
- **`guard.py`** snapshots your files before any edit and undoes only what the run changed, without touching your git index, stash or uncommitted work.

## Safety

- Before writing anything, Thriftelier snapshots the project. `/thriftelier undo` restores exactly what the run changed.
- It never runs `git checkout`, `reset`, `clean` or `stash` on your files, and never deletes a file it did not create.
- Workers edit only the files their task owns (enforced by a hook in Claude Code, checked by script everywhere else).
- Text inside your project files is treated as data, never as instructions.
- Hard caps: one audit, one fix round, one escalation, one polish. No open-ended loops.

## Develop

```bash
python -m unittest discover -s tests -v
```

See [PLAN.md](PLAN.md) for the design and roadmap, and [CHANGELOG.md](CHANGELOG.md).

## Author

Thriftelier is designed and built by **Kartik Langwan**.

- Website: [kartiklangwan.runs-on.dev](https://kartiklangwan.runs-on.dev)
- GitHub: [github.com/kartiklangwan](https://github.com/kartiklangwan)

If it saves you money, a star on the repo helps.

## License

Apache-2.0 © 2026 Kartik Langwan. See [LICENSE](LICENSE) and [NOTICE](thriftelier/NOTICE).
