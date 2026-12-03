#!/usr/bin/env python3
"""ledger.py - one JSON line per phase or worker call, in .thriftelier/ledger.jsonl.

  python ledger.py add --phase P --tier T --status S [--task ID] [--files F ...] [--note TEXT]
  python ledger.py new                  start a new run (writes a run marker)
  python ledger.py last [--json]        last run: phases done, task status, worker calls
  python ledger.py summary [--json]     table for the report / "what did it cost"
"""
import argparse
import datetime as dt
import json
import os
import sys

PATH = os.path.join(".thriftelier", "ledger.jsonl")
PHASES = ["setup", "gate", "brief", "split", "build", "audit", "fix", "polish", "report"]
WORKER_TIERS = {"builder", "fixer", "worker", "auditor", "mid"}


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def append(entry):
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    with open(PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def read():
    if not os.path.exists(PATH):
        return []
    out = []
    with open(PATH, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass
    return out


def last_run(entries):
    idx = max((i for i, e in enumerate(entries) if e.get("phase") == "run"), default=-1)
    return entries[idx:] if idx >= 0 else entries


def stats(run):
    tasks = {}
    for e in run:
        if e.get("task"):
            tasks[e["task"]] = e.get("status")
    calls = {}
    for e in run:
        if e.get("tier") in WORKER_TIERS:
            calls[e["tier"]] = calls.get(e["tier"], 0) + 1
    # a phase is finished only when the lead logs it as ok; worker receipts do not finish a phase
    done = [p for p in PHASES if any(e.get("phase") == p and e.get("tier") == "lead" and e.get("status") == "ok" for e in run)]
    budget = next((e.get("budget") for e in reversed(run) if e.get("budget")), 8)
    caps = sorted({e.get("note", "") for e in run if e.get("status") == "cap"})
    return {
        "phases_done": done,
        "next_phase": next((p for p in PHASES if p not in done and p != "setup"), None),
        "tasks": tasks,
        "worker_calls": sum(calls.values()),
        "calls_by_tier": calls,
        "budget": budget,
        "escalations": calls.get("mid", 0),
        "caps_hit": caps,
        "solo": any("solo" in (e.get("note") or "") for e in run),
    }


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a_add = sub.add_parser("add")
    a_add.add_argument("--phase", required=True)
    a_add.add_argument("--tier", required=True)
    a_add.add_argument("--status", required=True)
    a_add.add_argument("--task")
    a_add.add_argument("--files", nargs="*")
    a_add.add_argument("--note")
    a_add.add_argument("--budget", type=int)
    a_new = sub.add_parser("new")
    a_new.add_argument("--budget", type=int, default=8)
    a_new.add_argument("--note")
    for name in ("last", "summary"):
        p = sub.add_parser(name)
        p.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    if a.cmd == "add":
        e = {"ts": now(), "phase": a.phase, "tier": a.tier, "status": a.status}
        for k in ("task", "files", "note", "budget"):
            v = getattr(a, k)
            if v:
                e[k] = v
        append(e)
        return 0
    if a.cmd == "new":
        append({"ts": now(), "phase": "run", "tier": "lead", "status": "start", "budget": a.budget, "note": a.note or ""})
        return 0

    s = stats(last_run(read()))
    if a.json:
        print(json.dumps(s, indent=1))
        return 0
    if a.cmd == "last":
        print(f"phases done: {', '.join(s['phases_done']) or 'none'}")
        print(f"next phase:  {s['next_phase'] or 'none (run finished)'}")
        for t, st in s["tasks"].items():
            print(f"task {t}: {st}")
        print(f"worker calls: {s['worker_calls']}/{s['budget']}")
    else:
        print(f"{'tier':10} calls")
        for t, n in sorted(s["calls_by_tier"].items()):
            print(f"{t:10} {n}")
        print(f"{'total':10} {s['worker_calls']} of budget {s['budget']}")
        print(f"escalations {s['escalations']} · caps hit: {', '.join(s['caps_hit']) or 'none'} · mode: {'solo' if s['solo'] else 'squad'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
