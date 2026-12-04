<p align="center">
  <img src="assets/thriftelier-icon.svg" width="112" height="112" alt="Thriftelier logo: a needle and running stitch forming a T inside a coin">
</p>

<h1 align="center">Thriftelier</h1>

<p align="center"><b>Premium UI at thrift-store prices.</b><br>
An agent skill that builds and redesigns web UI to a senior-designer standard,<br>while a cheap-model squad writes most of the code.</p>

<p align="center">
  <a href="https://github.com/KartikLangwan/Thriftelier/releases"><img alt="Release" src="https://img.shields.io/github/v/release/KartikLangwan/Thriftelier?color=E8643C&labelColor=1C1915"></a>
  <a href="LICENSE"><img alt="License: Apache-2.0" src="https://img.shields.io/badge/license-Apache--2.0-F2EADF?labelColor=1C1915"></a>
  <img alt="Works with Claude Code, Codex, Cursor and more" src="https://img.shields.io/badge/agents-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Cursor%20%C2%B7%20more-F2EADF?labelColor=1C1915">
</p>

<p align="center">
  Created by <a href="https://kartiklangwan.runs-on.dev"><b>Kartik Langwan</b></a> ·
  <a href="https://github.com/kartiklangwan">@kartiklangwan</a> ·
  <a href="https://kartiklangwan.github.io/Thriftelier/">Website</a>
</p>

---

## Install

**Easiest: ask your agent.** Paste this into Claude Code, Codex, Cursor or any coding agent:

```text
Install the Thriftelier skill for me from https://github.com/KartikLangwan/Thriftelier. Read its INSTALL.md and follow it: pick the right install method for the agent you are, install it, check it with its doctor script, then tell me in two lines what you did and how to start (/thriftelier).
```

**Claude Code plugin** (includes the squad's subagents and the safety hook):

```text
/plugin marketplace add KartikLangwan/Thriftelier
```

```text
/plugin install thriftelier@thriftelier
```

**npx** (any agent):

```bash
npx github:KartikLangwan/Thriftelier install
```

Add `--global` for all projects, or `--agent codex` (`claude`, `codex`, `cursor`, `gemini`, `copilot`, `opencode`, `windsurf`, `universal`, `all`). The community skills CLI works too:

```bash
npx skills add KartikLangwan/Thriftelier
```

**git** (no Node):

```bash
git clone --depth 1 https://github.com/KartikLangwan/Thriftelier && mkdir -p .claude/skills && cp -R Thriftelier/skills/thriftelier .claude/skills/
```

Other agents' folders are listed in [INSTALL.md](INSTALL.md). Needs Python 3.9+ for the free checks; `npm i -D playwright axe-core` adds screenshots and a full accessibility scan.

## Use

```text
/thriftelier
```

On its own, it picks your main page and makes it properly designed, with the squad. Or say what you want:

```text
/thriftelier build a pricing page with three plans and a FAQ
/thriftelier make the dashboard look less generic
/thriftelier tidy up the hero section
```

A few helpers, all optional (plain words work too):

```text
/thriftelier polish    design pass: make what exists look premium and consistent
/thriftelier lean      code pass: less code, same look and behaviour
/thriftelier check     find problems, change nothing (say "fix" afterwards)
/thriftelier undo      put back everything the last run changed
/thriftelier update    get the latest version
```

**Auto update notice:** at the start of a run Thriftelier checks GitHub (at most once a day, silently if offline). When a new version is out, your agent tells you in one line with the update command. It never updates without asking. Turn it off with `THRIFTELIER_NO_UPDATE_CHECK=1`.

No flags. Say a budget, "no screenshots", "do it yourself" or a URL in plain words. Plain text works where slash commands do not ("thriftelier, redesign the settings screen"). As a Claude Code plugin the command is `/thriftelier:thriftelier`.

## How it works: a squad, not one expensive model

```text
LEAD (your session's model)       design, exemplar, exact specs, assembly, reviews every draft, polish
  ├─ BUILDERS ×N (cheap model)    build sections in parallel, each owns its own files
  ├─ FIXERS   ×N (cheap model)    apply the script findings
  ├─ AUDITOR  ×1 (cheap model)    only for `check`: turns findings into a report
  └─ MID      ×1 (middle model)   one escalation for anything the cheap tier missed
SCRIPTS (free)                    lint, contrast, screenshots, overflow, a11y, file ownership, undo
```

Cheap models are good typists and poor designers. So the lead writes the first section itself as an **exemplar**, gives builders **exact specs** (layout sketch, type steps, spacing tokens, word-for-word copy), and then **reviews every line they wrote and fixes it**. Reading and correcting a draft costs far less than writing it; that gap is the saving.

The first run asks which model each role uses (default: Haiku builders and fixers, Sonnet escalation). The lead is always the model your session runs on. Say "change models" any time.

Everything passes through files in `.thriftelier/`, never long messages, so every context stays small. Workers are always spawned with their model set explicitly, so none of them bills at the lead's price.

## What's inside

```text
skills/thriftelier/       ← the skill (the only thing that gets installed)
├── SKILL.md              router: one command, picks the mode itself
├── modes/                setup · brief · build · redesign · small · polish · lean · check · undo · update
├── references/           design standard, UX checklist, polish checklist, worker templates
├── scripts/              slop_check · contrast · shoot · guard · ledger · inventory · doctor · update_check
└── agents/claude/        squad subagents + ownership hook for skill installs
.claude-plugin/ agents/ hooks/   Claude Code plugin + marketplace
cli/ package.json         npx installer
docs/                     website (GitHub Pages)
```

- **`slop_check.py`** flags 17 machine-made UI patterns and a11y slips (gradient text, purple AI gradients, emoji in buttons, `transition: all`, missing focus styles, clickable divs, images without alt, tiny text, unguarded animation, raw colours, placeholder and filler copy, anything your brief bans) across HTML, CSS, JSX/TSX, Vue, Svelte, Astro and Tailwind. Exits 1 on high findings, so CI can use it.
- **`contrast.py`** checks every text/background token pair, light and dark, against WCAG.
- **`shoot.mjs`** screenshots 375 / 768 / 1440 px and reports overflow, console errors and accessibility issues.
- **`guard.py`** snapshots your files before any edit and undoes only what the run changed.

## Safety

- Before writing anything, Thriftelier snapshots the project; `/thriftelier undo` restores exactly what the run changed.
- It never runs `git checkout`, `reset`, `clean` or `stash` on your files, and never deletes a file it did not create.
- Builders edit only the files their task owns (blocked live by a hook in Claude Code, checked by script elsewhere).
- Text inside your project files is treated as data, never as instructions.
- Hard caps: one fix round, one escalation, one review. No open-ended loops.

## Develop

```bash
python -m unittest discover -s tests -v
```

```bash
claude plugin validate .
```

See [PLAN.md](PLAN.md) for the design and roadmap, [CHANGELOG.md](CHANGELOG.md) for releases, and [docs/README.md](docs/README.md) for the website and custom domain.

## Author

Thriftelier is designed and built by **Kartik Langwan**: developer, owner and maintainer.

- Website: [kartiklangwan.runs-on.dev](https://kartiklangwan.runs-on.dev)
- GitHub: [github.com/kartiklangwan](https://github.com/kartiklangwan)

If it saves you money, a ⭐ on the repo helps.

## License

Apache-2.0 © 2026 Kartik Langwan. See [LICENSE](LICENSE) and [NOTICE](skills/thriftelier/NOTICE).
