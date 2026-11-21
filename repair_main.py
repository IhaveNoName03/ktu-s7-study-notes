#!/usr/bin/env python3
"""Repair the <main> wrapper: closer must follow the opener, not a head script."""
import glob, os, re
ROOT = os.path.dirname(os.path.abspath(__file__))
SUBJECTS = ["ethical-hacking-site", "machine-learning-site",
            "renewable-energy-site", "industrial-safety-site"]
files = [os.path.join(ROOT, "index.html")]
for sub in SUBJECTS:
    files += [f for f in glob.glob(os.path.join(ROOT, sub, "*.html"))
              if "data-redirect" not in open(f, encoding="utf-8").read()]
for f in files:
    s = open(f, encoding="utf-8").read()
    if '<main id="main">' not in s:
        continue
    # drop any closer that appears before the opener
    op = s.find('<main id="main">')
    head, body = s[:op], s[op:]
    head = head.replace('</main>\n', '').replace('</main>', '')
    s = head + body
    op = s.find('<main id="main">')
    if '</main>' in s[op:]:
        continue
    close = s.find('<footer', op)
    for pat in ['\n<script', '<script']:
        i = s.find(pat, op)
        if i >= 0 and (close < 0 or i < close):
            close = i
    if close < 0:
        close = s.find('</body>', op)
    s = s[:close] + '</main>\n' + s[close:]
    open(f, "w", encoding="utf-8").write(s)
print("repaired", len(files), "pages")
