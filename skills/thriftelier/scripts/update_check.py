#!/usr/bin/env python3
"""Thriftelier update check · by Kartik Langwan (kartiklangwan.runs-on.dev)

Compares this install's version with the latest on GitHub, at most once a day.
Prints one line only when a newer version exists, otherwise nothing.
Never fails a run: no network, offline or rate-limited means silence.

  python update_check.py            check (cached for 24 h)
  python update_check.py --force    check now, ignore the cache
  python update_check.py --how      print the update command for this install

Opt out: set THRIFTELIER_NO_UPDATE_CHECK=1.
"""
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
REMOTE = "https://raw.githubusercontent.com/KartikLangwan/Thriftelier/main/skills/thriftelier/SKILL.md"
CACHE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "thriftelier" / "update.json"
DAY = 24 * 3600


def version_of(text):
    m = re.search(r"^\s*version:\s*([0-9]+\.[0-9]+\.[0-9]+)", text, re.M)
    return m.group(1) if m else None


def parse(v):
    return tuple(int(x) for x in v.split("."))


def local_version():
    return version_of((SKILL_DIR / "SKILL.md").read_text(encoding="utf-8"))


def how_to_update():
    p = str(SKILL_DIR).replace("\\", "/")
    if "/plugins/" in p:
        return "in Claude Code run: /plugin marketplace update thriftelier"
    if (SKILL_DIR.parent.parent / ".git").exists() and (SKILL_DIR.parent.parent / ".claude-plugin").exists():
        return f"git -C {SKILL_DIR.parent.parent} pull"
    scope = " --global" if p.startswith(str(Path.home()).replace("\\", "/") + "/.") else ""
    return f"npx github:KartikLangwan/Thriftelier update{scope}  (or say: /thriftelier update)"


def remote_version(timeout=3):
    req = urllib.request.Request(REMOTE, headers={"User-Agent": "thriftelier-update-check"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return version_of(r.read(200_000).decode("utf-8", "replace"))


def main(argv):
    if "--how" in argv:
        print(how_to_update())
        return 0
    if os.environ.get("THRIFTELIER_NO_UPDATE_CHECK"):
        return 0
    try:
        mine = local_version()
        latest, cached = None, {}
        if CACHE.exists() and "--force" not in argv:
            cached = json.loads(CACHE.read_text(encoding="utf-8"))
            if time.time() - cached.get("checked", 0) < DAY:
                latest = cached.get("latest")
        if latest is None:
            latest = remote_version()
            CACHE.parent.mkdir(parents=True, exist_ok=True)
            CACHE.write_text(json.dumps({"checked": time.time(), "latest": latest}), encoding="utf-8")
        if mine and latest and parse(latest) > parse(mine):
            print(f"UPDATE Thriftelier {latest} is out (you have {mine}). Update: {how_to_update()}")
        elif "--force" in argv:
            print(f"Thriftelier {mine} is up to date.")
    except Exception:
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
