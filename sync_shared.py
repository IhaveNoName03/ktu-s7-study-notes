#!/usr/bin/env python3
"""Copy canonical shared JS into every subject, or check that copies match.

Usage:  python3 sync_shared.py [--check]
"""
import filecmp, glob, os, shutil, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SHARED = ["theme-config.js", "theme-handler.js", "theme-bridge.js", "read-progress.js"]
SUBJECTS = ["ethical-hacking-site", "machine-learning-site",
            "renewable-energy-site", "industrial-safety-site"]
check_only = "--check" in sys.argv
problems = []
for name in SHARED:
    src = os.path.join(ROOT, "assets", name)
    if not os.path.exists(src):
        problems.append(f"missing canonical asset: {name}")
        continue
    for sub in SUBJECTS:
        dst = os.path.join(ROOT, sub, "assets", name)
        if not os.path.exists(dst):
            if check_only:
                problems.append(f"missing copy: {sub}/{name}")
            else:
                shutil.copy2(src, dst)
        elif not filecmp.cmp(src, dst, shallow=False):
            if check_only:
                problems.append(f"drift: {sub}/{name}")
            else:
                shutil.copy2(src, dst)
if problems:
    for p in problems:
        print("[SHARED FAIL]", p)
    sys.exit(1)
print("shared assets in sync:", len(SHARED), "files ×", len(SUBJECTS), "subjects")
