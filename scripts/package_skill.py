#!/usr/bin/env python3
"""Build dist/thriftelier.skill (a zip of skills/thriftelier/, without evals and caches)."""
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "skills", "thriftelier")
OUT = os.path.join(ROOT, "dist", "thriftelier.skill")
SKIP_DIRS = {"evals", "__pycache__"}
SKIP_FILES = {"tiers.md", ".DS_Store"}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for base, dirs, files in os.walk(SRC):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for f in sorted(files):
            if f in SKIP_FILES or f.endswith(".pyc"):
                continue
            full = os.path.join(base, f)
            z.write(full, os.path.join("thriftelier", os.path.relpath(full, SRC)))
print(OUT)
