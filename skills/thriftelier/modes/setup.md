# setup (automatic, first run only)

Runs by itself the first time Thriftelier is used in a project (no `.thriftelier/` folder yet), then hands back to the mode that was asked for. Keep it quiet: one or two lines to the user at most. Writes no UI code.

1. **Squad models (ask once).** The lead is always the model this session is running on; never ask about it. First check what this session can do: is there a tool to spawn subagents, and can it set their model? If not, write `subagents: no` and skip the questions (every run is solo).
   Otherwise ask the user these three questions **in one go** (use the agent's multiple-choice question tool if it has one; else plain text listing the defaults). If nobody can answer (non-interactive run), use the defaults and say so.
   - **Builders** – write most of the code: `haiku` (cheapest, default) · `sonnet` (cleaner drafts, about 3× the cost) · `same as lead` (no saving).
   - **Fixers and auditor** – mechanical fixes and the `check` report: `haiku` (default) · `sonnet`.
   - **Escalation** – one retry for fixes the cheap tier could not land: `sonnet` (default) · `none` (the lead handles them in review).
   Write the answers into `tiers.md` using the format in `SKILL_DIR/tiers.example.md`. Save it in `SKILL_DIR/` so the choice holds for every project; if that folder is not writable, save it as `.thriftelier/tiers.md`. When the user later says "change models" (or similar), ask again and overwrite.
2. **Stack.** `python SKILL_DIR/scripts/inventory.py` → framework, styling stack, token files, component folders, routes. Keep the output for the brief.
3. **State folder.** Create `.thriftelier/` and add `.thriftelier/` to `.gitignore` (create it if missing; never remove lines).
4. **Health.** `python SKILL_DIR/scripts/doctor.py`. Mention only failures that block this run, each with the one-line fix it prints.
5. **Claude Code plugin install:** if the skill was installed as the Thriftelier plugin (the agent types `thriftelier:thriftelier-builder`, `-fixer`, `-auditor` are available, or `SKILL_DIR` sits two levels below a folder with `.claude-plugin/plugin.json`), the squad agents and the ownership hook are already installed. Skip step 6's copying and hook question; just set the models in tiers.md.
6. **Claude Code skill install: add the squad.** Copy `SKILL_DIR/agents/claude/thriftelier-*.md` into the project's `.claude/agents/` (create the folder), replacing `{{BUILDER_MODEL}}` and `{{FIXER_MODEL}}` with the chosen models. Files named `thriftelier-*.md` are Thriftelier's own and may be overwritten when models change; never touch other files there. Tell the user in one line. Then ask once whether to also add the file-ownership hook (merge `settings.hooks.json` into `.claude/settings.json`, with `{{SKILL_DIR}}` replaced by the real path): it changes their agent settings, so it needs a yes. Without the hook, ownership is still checked by script after each batch.
7. **Squad check.** If tiers.md says `subagents: yes`, the squad is on. Say so in one line, e.g. "Squad ready: lead = this session, builders = haiku, fixers = haiku, escalation = sonnet."

`ledger.py add --phase setup --tier lead --status ok`.
