# update (get the latest Thriftelier)

1. `python SKILL_DIR/scripts/update_check.py --force`. If it says up to date, tell the user in one line and stop.
2. `python SKILL_DIR/scripts/update_check.py --how` gives the command for this kind of install:
   - Claude Code plugin: the user runs `/plugin marketplace update thriftelier` (you cannot run slash commands for them; show it).
   - Plain skill folder: run Method B of https://raw.githubusercontent.com/KartikLangwan/Thriftelier/main/INSTALL.md with `TARGET` = the folder that holds `SKILL_DIR`. It replaces the skill and keeps the user's `tiers.md`.
   - git clone: run the printed `git pull`.
3. Ask once before running a command that changes files outside the project (a global install). Then run it.
4. Confirm in one line with the new version, and that the next `/thriftelier` uses it. Model choices in `tiers.md` are kept.
