# check [path]

Finds problems and lists them. Changes nothing unless the user then says "fix".

Target: the path the user names, else files changed since the last snapshot, else the main page/route from `inventory.py`.

1. Scripts (free): `slop_check.py`, `contrast.py`, and `shoot.mjs` unless the user said no screenshots (arguments as in `modes/build.md` phase 4).
2. One auditor (worker tier) with `references/worker-auditor.md` → `.thriftelier/AUDIT.json`. Solo: you are the auditor; same template, same output.
3. Show: counts by severity, the top 5 issues one line each, and one line: "Say **fix** and I'll fix these."
4. If the user says fix: run `modes/build.md` phase 5 (mechanical issues) and then phase 6 (design issues), then report.
