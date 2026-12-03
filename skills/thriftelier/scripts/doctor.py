#!/usr/bin/env python3
"""doctor.py - checks that Thriftelier is installed correctly and can run here.

  python doctor.py [--json]

Exit 1 if any check fails (warnings do not fail).
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQUIRED = [
    "SKILL.md", "NOTICE", "tiers.example.md",
    "modes/setup.md", "modes/brief.md", "modes/build.md", "modes/redesign.md", "modes/small.md",
    "modes/check.md", "modes/polish.md", "modes/undo.md",
    "references/design-principles.md", "references/ux-checklist.md", "references/polish-checklist.md",
    "references/lean-code.md", "references/stacks.md", "references/brief-template.md",
    "references/tasks-template.md", "references/worker-builder.md", "references/worker-auditor.md",
    "references/worker-fixer.md",
    "scripts/slop_check.py", "scripts/contrast.py", "scripts/guard.py", "scripts/ledger.py",
    "scripts/inventory.py", "scripts/shoot.mjs",
]


def run():
    res = []

    def add(name, ok, fix="", warn=False):
        res.append({"check": name, "ok": ok, "level": "warn" if warn else "fail", "fix": fix})

    missing = [f for f in REQUIRED if not os.path.exists(os.path.join(SKILL_DIR, f))]
    add("skill files present", not missing, "missing: " + ", ".join(missing) if missing else "")

    stray = []
    for base, dirs, files in os.walk(SKILL_DIR):
        if base != SKILL_DIR and "SKILL.md" in files:
            stray.append(os.path.relpath(os.path.join(base, "SKILL.md"), SKILL_DIR))
    add("no nested SKILL.md", not stray, "rename or remove: " + ", ".join(stray) if stray else "")

    tiers_ok = os.path.exists(os.path.join(SKILL_DIR, "tiers.md")) or os.path.exists(os.path.join(".thriftelier", "tiers.md"))
    add("tiers.md filled", tiers_ok, "run any Thriftelier request once; setup writes it", warn=True)

    add("python >= 3.9", sys.version_info >= (3, 9), "install Python 3.9+")

    node = shutil.which("node")
    node_ok = False
    if node:
        try:
            v = subprocess.run([node, "--version"], capture_output=True, text=True, timeout=10).stdout.strip()
            node_ok = int(v.lstrip("v").split(".")[0]) >= 18
        except (OSError, ValueError, subprocess.TimeoutExpired):
            pass
    add("node >= 18 (screenshots)", node_ok, "install Node 18+ for screenshots; audits still run without it", warn=True)

    pw = False
    if node_ok:
        try:
            pw = subprocess.run([node, os.path.join(SKILL_DIR, "scripts", "shoot.mjs"), "--probe"],
                                capture_output=True, text=True, timeout=30).stdout.strip() == "OK"
        except (OSError, subprocess.TimeoutExpired):
            pass
    add("playwright available", pw, "npm i -D playwright && npx playwright install chromium (optional)", warn=True)

    git = shutil.which("git") is not None
    add("git available (safe undo)", git, "without git, snapshots copy files instead", warn=True)

    if os.path.isdir(".thriftelier"):
        gi = open(".gitignore", encoding="utf-8").read() if os.path.exists(".gitignore") else ""
        add(".thriftelier/ gitignored", ".thriftelier" in gi, "add .thriftelier/ to .gitignore")

    # self-test: slop_check must flag a known-bad snippet and pass a clean one
    sys.path.insert(0, os.path.join(SKILL_DIR, "scripts"))
    try:
        import slop_check
        with tempfile.TemporaryDirectory() as d:
            bad = os.path.join(d, "bad.html")
            with open(bad, "w") as f:
                f.write('<div onClick="go()">x</div><img src="a.png">')
            good = os.path.join(d, "good.html")
            with open(good, "w") as f:
                f.write('<button type="button">Go</button><img src="a.png" alt="Chart of sales">')
            rules_bad = {i["rule"] for i in slop_check.scan([bad])}
            ok = {"div-button", "img-alt"} <= rules_bad and not slop_check.scan([good])
        add("slop_check self-test", ok, "scripts/slop_check.py is broken; reinstall the skill")
    except Exception as e:  # noqa: BLE001
        add("slop_check self-test", False, f"import failed: {e}")
    return res


def main(argv):
    res = run()
    if "--json" in argv:
        print(json.dumps(res, indent=1))
    else:
        for r in res:
            mark = "ok  " if r["ok"] else ("warn" if r["level"] == "warn" else "FAIL")
            print(f"{mark} {r['check']}" + (f"  -> {r['fix']}" if not r["ok"] and r["fix"] else ""))
    return 1 if any(not r["ok"] and r["level"] == "fail" for r in res) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
