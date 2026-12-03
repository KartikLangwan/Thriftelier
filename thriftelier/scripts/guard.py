#!/usr/bin/env python3
"""guard.py - protects the user's files during a Thriftelier run.

  python guard.py snapshot            record the state of every non-ignored file
  python guard.py status [--json]     files changed / created / deleted since the snapshot
  python guard.py restore FILE...     put files back as they were at the snapshot
  python guard.py restore --all       undo the whole run (created files are removed)
  python guard.py own TASK FILE...    record that TASK owns FILEs (turns ownership checks on)
  python guard.py own --clear         turn ownership checks off
  python guard.py check [--json]      changed files that no task owns (exit 1 if any)
  python guard.py hook                PreToolUse hook: blocks edits outside owned files

In a git repo the snapshot is a tree object written through a private index,
so it never touches the user's index, stash, branches or working tree. Outside
git, files are copied into .thriftelier/snapshot/. Standard library only.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys

STATE = ".thriftelier"
SNAP = os.path.join(STATE, "snapshot.json")
OWN = os.path.join(STATE, "own.json")
SKIP_DIRS = {".git", "node_modules", STATE, "dist", "build", ".next", ".nuxt", ".svelte-kit", "out",
             ".turbo", ".vercel", "coverage", "__pycache__", ".venv", "venv"}
MAX_COPY = 5 * 1024 * 1024


def root():
    """Project root: git top level if inside a repo, else the current directory."""
    try:
        out = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True)
        return out.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return os.getcwd()


def in_git(r):
    return os.path.isdir(os.path.join(r, ".git")) or os.path.isfile(os.path.join(r, ".git"))


def git(r, *args, env=None, check=True):
    e = dict(os.environ)
    if env:
        e.update(env)
    return subprocess.run(["git", "-C", r, *args], capture_output=True, text=True, check=check, env=e)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def walk_files(r):
    for base, dirs, files in os.walk(r):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            p = os.path.join(base, f)
            if os.path.islink(p):
                continue
            yield os.path.relpath(p, r).replace(os.sep, "/")


def list_files(r):
    if in_git(r):
        out = git(r, "ls-files", "-co", "--exclude-standard", "-z").stdout
        return [p for p in out.split("\0") if p and not p.startswith(STATE + "/") and os.path.isfile(os.path.join(r, p))]
    return list(walk_files(r))


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def save(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    os.replace(tmp, path)


# ---------------------------------------------------------------- snapshot

def cmd_snapshot(r):
    files = list_files(r)
    snap = {"mode": "git" if in_git(r) else "copy", "files": {}}
    if snap["mode"] == "git":
        idx = os.path.join(r, STATE, "guard.index")
        os.makedirs(os.path.dirname(idx), exist_ok=True)
        if os.path.exists(idx):
            os.remove(idx)
        env = {"GIT_INDEX_FILE": idx}
        # add in chunks to stay under command-line limits
        for i in range(0, len(files), 500):
            git(r, "add", "-f", "--", *files[i:i + 500], env=env)
        snap["tree"] = git(r, "write-tree", env=env).stdout.strip()
        os.remove(idx)
    else:
        dest = os.path.join(r, STATE, "snapshot")
        if os.path.isdir(dest):
            shutil.rmtree(dest)
    for p in files:
        full = os.path.join(r, p)
        snap["files"][p] = sha(full)
        if snap["mode"] == "copy" and os.path.getsize(full) <= MAX_COPY:
            d = os.path.join(r, STATE, "snapshot", p)
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copy2(full, d)
    save(os.path.join(r, SNAP), snap)
    print(f"snapshot: {len(files)} files ({snap['mode']})")
    return 0


def diff(r):
    snap = load(os.path.join(r, SNAP), None)
    if not snap:
        return None
    now = {p: sha(os.path.join(r, p)) for p in list_files(r)}
    changed = sorted(p for p in now if p in snap["files"] and now[p] != snap["files"][p])
    created = sorted(p for p in now if p not in snap["files"])
    deleted = sorted(p for p in snap["files"] if p not in now)
    return {"changed": changed, "created": created, "deleted": deleted}


def cmd_status(r, as_json):
    d = diff(r)
    if d is None:
        print("no snapshot")
        return 1
    if as_json:
        print(json.dumps(d, indent=1))
    else:
        for k in ("changed", "created", "deleted"):
            for p in d[k]:
                print(f"{k:8} {p}")
        print(f"{len(d['changed'])} changed, {len(d['created'])} created, {len(d['deleted'])} deleted")
    return 0


def restore_one(r, snap, p):
    full = os.path.join(r, p)
    if p not in snap["files"]:
        if os.path.isfile(full):
            os.remove(full)  # created during this run: safe to remove
            return "removed"
        return "absent"
    os.makedirs(os.path.dirname(full) or ".", exist_ok=True)
    if snap["mode"] == "git":
        blob = git(r, "rev-parse", f"{snap['tree']}:{p}").stdout.strip()
        data = subprocess.run(["git", "-C", r, "cat-file", "blob", blob], capture_output=True, check=True).stdout
        with open(full, "wb") as f:
            f.write(data)
    else:
        src = os.path.join(r, STATE, "snapshot", p)
        if not os.path.exists(src):
            return "too-large-to-restore"
        shutil.copy2(src, full)
    return "restored"


def cmd_restore(r, args):
    snap = load(os.path.join(r, SNAP), None)
    if not snap:
        print("no snapshot: nothing to restore from")
        return 1
    if args == ["--all"]:
        d = diff(r)
        targets = d["changed"] + d["created"] + d["deleted"]
    else:
        targets = [os.path.relpath(os.path.abspath(a), r).replace(os.sep, "/") for a in args]
    if not targets:
        print("nothing to restore")
        return 0
    for p in targets:
        print(f"{restore_one(r, snap, p):9} {p}")
    return 0


# ---------------------------------------------------------------- ownership

def cmd_own(r, args):
    path = os.path.join(r, OWN)
    if args == ["--clear"]:
        if os.path.exists(path):
            os.remove(path)
        print("ownership checks off")
        return 0
    if len(args) < 2:
        print("usage: guard.py own TASK FILE...")
        return 2
    data = load(path, {"active": True, "tasks": {}})
    task, files = args[0], [os.path.relpath(os.path.abspath(f), r).replace(os.sep, "/") for f in args[1:]]
    for t, owned in data["tasks"].items():
        clash = set(owned) & set(files)
        if t != task and clash:
            print(f"conflict: {', '.join(sorted(clash))} already owned by {t}")
            return 1
    data["active"] = True
    data["tasks"][task] = sorted(set(data["tasks"].get(task, [])) | set(files))
    save(path, data)
    print(f"{task} owns {len(data['tasks'][task])} file(s)")
    return 0


def owned_union(r):
    data = load(os.path.join(r, OWN), None)
    if not data or not data.get("active"):
        return None
    return {p for files in data["tasks"].values() for p in files}


def cmd_check(r, as_json):
    owned = owned_union(r)
    d = diff(r)
    if owned is None or d is None:
        print("ownership or snapshot missing: nothing to check")
        return 0
    stray = [p for p in d["changed"] + d["created"] + d["deleted"] if p not in owned]
    if as_json:
        print(json.dumps({"stray": stray}, indent=1))
    else:
        for p in stray:
            print(f"stray {p}")
        print(f"{len(stray)} stray file(s)")
    return 1 if stray else 0


def cmd_hook(r):
    """Claude Code PreToolUse hook. Exit 2 + stderr blocks the tool call."""
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        return 0
    owned = owned_union(r)
    if owned is None:
        return 0
    ti = payload.get("tool_input") or {}
    target = ti.get("file_path") or ti.get("notebook_path") or ti.get("path")
    if not target:
        return 0
    rel = os.path.relpath(os.path.abspath(target), r).replace(os.sep, "/")
    if rel.startswith(STATE + "/") or rel in owned:
        return 0
    print(f"Thriftelier: {rel} is not in any task's owned files. Edit only the files your task owns; "
          f"if you need this file, reply BLOCKED with the reason.", file=sys.stderr)
    return 2


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    r = root()
    cmd, rest = argv[0], argv[1:]
    if cmd == "snapshot":
        return cmd_snapshot(r)
    if cmd == "status":
        return cmd_status(r, "--json" in rest)
    if cmd == "restore":
        return cmd_restore(r, rest)
    if cmd == "own":
        return cmd_own(r, rest)
    if cmd == "check":
        return cmd_check(r, "--json" in rest)
    if cmd == "hook":
        return cmd_hook(r)
    print(f"unknown command {cmd}")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
