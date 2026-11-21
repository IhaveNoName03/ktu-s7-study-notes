#!/usr/bin/env python3
"""Keep the service-worker version and editorial.css query in sync with site.json.

After any content edit:  python3 sync_meta.py && python3 build_search_index.py && python3 _validate.py
"""
import json, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
meta = json.load(open(os.path.join(ROOT, "site.json")))
version = meta["version"]
css_q = meta["css_query"]

# sw.js: one VERSION constant, CSS cache entry uses the same query as the pages
sw_path = os.path.join(ROOT, "sw.js")
sw = open(sw_path).read()
sw = re.sub(r'const VERSION = "[^"]+";', f'const VERSION = "{version}";', sw, count=1)
sw = re.sub(r'editorial\.css\?v=\d+', f'editorial.css?v={css_q}', sw)
open(sw_path, "w").write(sw)

# every page that loads the editorial skin
n = 0
for folder in os.listdir(ROOT):
    path = os.path.join(ROOT, folder)
    if not os.path.isdir(path) or not folder.endswith("-site"):
        continue
    for name in os.listdir(path):
        if not name.endswith(".html"):
            continue
        p = os.path.join(path, name)
        s = open(p).read()
        s2 = re.sub(r'editorial\.css\?v=\d+', f'editorial.css?v={css_q}', s)
        if s2 != s:
            open(p, "w").write(s2)
            n += 1
print(f"site.json: version={version} css_query={css_q}; sw.js updated, {n} pages updated")
