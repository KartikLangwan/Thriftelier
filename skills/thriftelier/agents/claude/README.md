# Claude Code extras (optional)

`setup` offers to install these. Everything works without them; they make the squad cheaper and safer.

- `thriftelier-builder.md`, `-fixer.md`, `-auditor.md` → copy to `.claude/agents/`. Named subagents; setup fills in the models the user chose, with only the tools they need.
- `settings.hooks.json` → merge into `.claude/settings.json`, replacing `{{SKILL_DIR}}` with the absolute path of the installed skill. During the build phase it blocks any edit to a file that no task owns. Outside a run (no `.thriftelier/own.json`) it does nothing.
  On Windows use `python` instead of `python3` if that is how Python is installed.
