#!/usr/bin/env python3
"""Give every h2 a stable id so search results can deep-link to it."""
import os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
n_pages = n_ids = 0
for folder in os.listdir(ROOT):
    d = os.path.join(ROOT, folder)
    if not os.path.isdir(d) or not folder.endswith("-site"):
        continue
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".html"):
            continue
        p = os.path.join(d, fn)
        s = open(p, newline="").read()
        if "data-redirect" in s:
            continue
        ids = set(re.findall(r'\bid="([^"]+)"', s))
        counter = [0]

        def add(m):
            tag = m.group(0)
            if re.search(r'\bid="', tag):
                return tag
            while True:
                candidate = f"sec-{counter[0]}"
                counter[0] += 1
                if candidate not in ids:
                    break
            ids.add(candidate)
            return tag[:-1] + f' id="{candidate}">'

        s2 = re.sub(r'<h2[^>]*>', add, s)
        if s2 != s:
            added = len(re.findall(r'<h2[^>]*\bid="sec-', s2)) - len(re.findall(r'<h2[^>]*\bid="sec-', s))
            open(p, "w", newline="").write(s2)
            n_pages += 1
            n_ids += added
print(f"added {n_ids} heading ids across {n_pages} pages")
