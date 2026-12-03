# check [path]

Finds problems and lists them. Changes nothing unless the user then says "fix".

Target: the path the user names, else files changed since the last snapshot, else the main page/route from `inventory.py`.

1. Scripts (free): `slop_check.py`, `contrast.py`, and `shoot.mjs` unless the user said no screenshots (arguments as in `modes/build.md` phase 4).
2. One auditor with `references/worker-auditor.md`, spawned with `model` = `fixer` from tiers.md → `.thriftelier/AUDIT.json`. It turns the script findings into a short, merged issue list. Solo: you are the auditor; same template.
3. Lead pass: look at the screenshots once and add up to 5 design issues the scripts cannot see (hierarchy, rhythm, unity, copy), marked `kind: design`.
4. Show: counts by severity, the top 5 issues one line each, and one line: "Say **fix** and I'll fix these."
5. If the user says fix: `guard.py snapshot`, then `modes/build.md` phase 5 (fixers on the mechanical issues) and phase 6 (lead review fixes the design issues and checks the fixers' work), then report.
