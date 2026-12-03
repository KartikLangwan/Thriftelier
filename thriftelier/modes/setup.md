# setup (automatic, first run only)

Runs by itself the first time Thriftelier is used in a project (no `.thriftelier/` folder yet), then hands back to the mode that was asked for. Keep it quiet: one or two lines to the user at most. Writes no UI code.

1. **Tiers.** Check what this session can actually do: is there a tool to spawn subagents, and can it pick their model? Write `SKILL_DIR/tiers.md` from the matching block in `SKILL_DIR/tiers.example.md`. No spawning or no model choice → `subagents: no`, and every run is solo.
2. **Stack.** `python SKILL_DIR/scripts/inventory.py` → framework, styling stack, token files, component folders, routes. Keep the output for the brief.
3. **State folder.** Create `.thriftelier/` and add `.thriftelier/` to `.gitignore` (create it if missing; never remove lines).
4. **Health.** `python SKILL_DIR/scripts/doctor.py`. Mention only failures that block this run, each with the one-line fix it prints.
5. **Claude Code, optional, ask once.** Offer to install the worker subagents and the file-ownership hook (`SKILL_DIR/agents/claude/`): copy the `.md` files to `.claude/agents/` and merge `settings.hooks.json` into `.claude/settings.json`. Ask first: it changes the user's agent config. If they decline, everything still works.

`ledger.py add --phase setup --tier lead --status ok`.
