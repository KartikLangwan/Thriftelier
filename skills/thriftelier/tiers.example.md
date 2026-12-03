# tiers.md format

`setup` writes `tiers.md` (in the skill folder, or `.thriftelier/tiers.md` if that is read-only) after asking the user. Tiers are roles; this file maps them to models. The lead is always the session's own model.

## With subagents (Claude Code, or any agent that can spawn subagents and set their model)
```
agent: claude-code
subagents: yes
lead: session model
builder: haiku          # haiku | sonnet | lead
fixer: haiku            # haiku | sonnet   (also runs the check-mode auditor)
mid: sonnet             # sonnet | none
parallel_max: 4
```
In Claude Code, spawn with the Agent tool and set `model` to these values. Other agents: use their names for a fast/small, a middle and the strongest model.

## Without subagents or model choice
```
agent: <name>
subagents: no
lead: session model
builder: lead
fixer: lead
mid: none
parallel_max: 1
```
Every run is solo: same phases and quality, no saving.
