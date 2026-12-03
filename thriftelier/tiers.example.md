# tiers.md examples

`setup` copies the matching block into `tiers.md` (same folder). Tiers name roles; this file maps them to models for one agent. Check what the current session can really do before choosing a block: these capabilities change between versions.

## Claude Code
```
agent: claude-code
subagents: yes
lead: session model (use the strongest available, e.g. opus or sonnet)
worker: haiku
auditor: haiku
mid: sonnet
parallel_max: 4
spawn_hint: Agent/Task tool with model set per call; named agents thriftelier-builder / -auditor / -fixer if installed
```

## Codex CLI
```
agent: codex
subagents: check at setup
lead: strongest model in session
worker: fast/mini model if selectable, else session model
auditor: same as worker
mid: session default
parallel_max: 4
```

## Any agent without subagents or model choice (Cursor, Copilot, Gemini CLI and others, unless verified)
```
agent: <name>
subagents: no
lead: session model
worker: session model (solo)
auditor: session model (solo)
mid: none
parallel_max: 1
```
