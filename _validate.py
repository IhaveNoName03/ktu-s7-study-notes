import os, re, glob, json, hashlib, collections, html
from html.parser import HTMLParser

VOID = {'area','base','br','col','embed','hr','img','input','link','meta',
        'param','source','track','wbr'}

class Stack(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.errors = []
    def handle_starttag(self, tag, attrs):
        if tag in VOID: return
        self.stack.append((tag, self.getpos()[0]))
    def handle_startendtag(self, tag, attrs):
        pass  # self-closing, ignored
    def handle_endtag(self, tag):
        if tag in VOID: return
        # pop matching
        for i in range(len(self.stack)-1, -1, -1):
            if self.stack[i][0] == tag:
                # anything above is implicitly closed
                if i != len(self.stack)-1:
                    for j in range(len(self.stack)-1, i, -1):
                        self.errors.append(f"implicitly closed <{self.stack[j][0]}> at line {self.stack[j][1]} before </{tag}>")
                    del self.stack[i+1:]
                else:
                    del self.stack[i:]
                return
        self.errors.append(f"stray </{tag}> at line {self.getpos()[0]} (no opener)")

def check_file(path):
    with open(path, encoding='utf-8') as f:
        data = f.read()
    p = Stack()
    p.feed(data)
    leftover = p.stack
    return p.errors, leftover

ROOT = os.path.dirname(os.path.abspath(__file__))
html_files = sorted(glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True))
# Exclude node_modules and other non-site directories
html_files = [f for f in html_files if "node_modules" not in f]

print("=== TAG-STACK / WELL-FORMEDNESS ===")
all_ok = True
for hf in html_files:
    errs, leftover = check_file(hf)
    rel = os.path.relpath(hf, ROOT)
    if errs or leftover:
        all_ok = False
        print(f"[ISSUE] {rel}")
        for e in errs: print("   ", e)
        if leftover:
            print("    unclosed at end:", [(t,l) for t,l in leftover])
    else:
        print(f"[ok] {rel}")
print("\nWELL-FORMED ALL OK:" , all_ok)

print("\n=== DEAD-LINK + COUNT CHECK ===")
# Scan every HTML file for all local asset references: href, src, and fragment IDs
dead_links = []
fragment_errors = []

for hf in html_files:
    d = os.path.dirname(hf)
    with open(hf, encoding='utf-8') as f:
        data = f.read()
    rel = os.path.relpath(hf, ROOT)

    def clean_url(u):
        """Strip query params and fragments for file-existence checks."""
        u = u.split("?", 1)[0]  # drop ?v=53 etc.
        u = u.split("#", 1)[0]  # drop #fragment for file check
        return u

    # 1. href attributes (links, stylesheets, manifests, icons, etc.)
    for href in re.findall(r'href="([^"#][^"]*)"', data):
        if href.startswith(('http', 'mailto', 'tel')) or "'+" in href or "${" in href:
            continue
        target = os.path.normpath(os.path.join(d, clean_url(href)))
        if not os.path.exists(target):
            dead_links.append(f"{rel}: {href}")

    # 2. src attributes (scripts, images, fonts, etc.)
    for src_attr in re.findall(r'src="([^"#][^"]*)"', data):
        if src_attr.startswith(('http', 'mailto', 'tel')) or "'+" in src_attr or "${" in src_attr:
            continue
        target = os.path.normpath(os.path.join(d, clean_url(src_attr)))
        if not os.path.exists(target):
            dead_links.append(f"{rel}: {src_attr}")

    # 3. Internal fragment IDs — check that #anchor targets exist in the target file
    for m in re.finditer(r'href="([^"]*#([A-Za-z0-9_-]+))"', data):
        full_href = m.group(1)
        anchor = m.group(2)
        # Skip theme query params and common pseudo-anchors
        if anchor not in ('top', 'main') and not anchor.startswith(('t=', 'm=')):
            base_file = full_href.split("#", 1)[0]
            base_file = base_file.split("?", 1)[0]
            if base_file:
                # Cross-file reference: check fragment exists in target
                target_path = os.path.normpath(os.path.join(d, base_file))
                if os.path.exists(target_path):
                    target_data = open(target_path, encoding='utf-8').read()
                    if f'id="{anchor}"' not in target_data and f"id='{anchor}'" not in target_data:
                        fragment_errors.append(f"{rel}: #{anchor} (in {base_file})")
                else:
                    dead_links.append(f"{rel}: {base_file} (fragment target missing)")
            else:
                # Same-file fragment
                if f'id="{anchor}"' not in data and f"id='{anchor}'" not in data:
                    fragment_errors.append(f"{rel}: #{anchor}")

# Report results
if dead_links:
    print(f"DEAD LINKS ({len(dead_links)}):")
    for dl in dead_links:
        print(f"  [DEAD] {dl}")
else:
    print("All local href/src targets resolve: OK")

if fragment_errors:
    print(f"MISSING FRAGMENT IDS ({len(fragment_errors)}):")
    for fe in fragment_errors:
        print(f"  [FRAGMENT] {fe}")
else:
    print("All internal fragment IDs resolve: OK")

# Also validate index page link counts (keep original behavior)
folders = {}
for hf in html_files:
    d = os.path.dirname(hf)
    folders.setdefault(d, []).append(hf)

for d, files in folders.items():
    idx = os.path.join(d, 'index.html')
    if not os.path.exists(idx):
        continue
    with open(idx, encoding='utf-8') as f:
        data = f.read()
    links = re.findall(r'href="([^"#][^"]*)"', data)
    links = [l for l in links if not l.startswith('http') and not l.startswith('mailto')
             and "'+" not in l and "${" not in l]
    dead = []
    for l in links:
        target = os.path.normpath(os.path.join(d, l))
        if not os.path.exists(target):
            dead.append(l)
    rel = os.path.relpath(d, ROOT)
    n = len([x for x in files if os.path.basename(x) != 'index.html']) + 1
    print(f"{rel}: {len(files)} html files | dead links: {dead if dead else 'none'}")

# ---------------------------------------------------------------------------
# AUDIT CHECKS (sections 1-7 of the site audit).  Every failure is printed
# and the script exits non-zero so CI can block the build.
# ---------------------------------------------------------------------------
print("\n=== AUDIT REGRESSION CHECKS ===")
fails = []
def audit_fail(msg):
    fails.append(msg)
    print("  [FAIL]", msg)

def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()

def real_pages():
    out = [os.path.join(ROOT, "index.html")]
    for sub in ("ethical-hacking-site", "machine-learning-site",
                "renewable-energy-site", "industrial-safety-site"):
        for f in sorted(glob.glob(os.path.join(ROOT, sub, "*.html"))):
            if "data-redirect" not in open(f, encoding="utf-8").read():
                out.append(f)
    return out

PAGES = real_pages()
src = {f: open(f, encoding="utf-8").read() for f in PAGES}
cfg = json.load(open(os.path.join(ROOT, "site.json")))

# 1. pager must not link to the current page
for f, s in src.items():
    cur = os.path.basename(f)
    for nav in re.findall(r'<nav class="pagenav">(.*?)</nav>', s, re.S):
        for href in re.findall(r'<a[^>]*href="([^"]+)"', nav):
            if href.split("#")[0] == cur:
                audit_fail(f"self pager link on {os.path.relpath(f, ROOT)} -> {href}")

# 2/3. nav and pager labels, and identical nav sets per subject
for sub, c in cfg["subjects"].items():
    short = {}
    for item in c["modules"] + c["resources"]:
        short[item["file"]] = item["short"]
    navsets = set()
    for name in [m["file"] for m in c["modules"]] + [r["file"] for r in c["resources"]] + ["index.html"]:
        f = os.path.join(ROOT, sub, name)
        if f not in src:
            continue
        s = src[f]
        nv = re.search(r'<nav class="topnav">(.*?)</nav>', s, re.S)
        if nv:
            links = re.findall(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', nv.group(1), re.S)
            navsets.add(tuple(h for h, _ in links))
            for href, label in links:
                if href in short and clean(label) != short[href]:
                    audit_fail(f"nav label {sub}/{name}: {href} labelled {clean(label)!r}, expected {short[href]!r}")
        pg = re.search(r'<nav class="pagenav">(.*?)</nav>', s, re.S)
        if pg:
            for href, label in re.findall(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', pg.group(1), re.S):
                txt = clean(label).replace("←", "").replace("→", "").strip()
                if href in short and txt != short[href]:
                    audit_fail(f"pager label {sub}/{name}: {href} labelled {txt!r}, expected {short[href]!r}")
    if len(navsets) > 1:
        audit_fail(f"top-nav link sets differ across {sub}: {len(navsets)} variants")
    if sub in ("machine-learning-site", "ethical-hacking-site"):
        app_js = os.path.join(ROOT, sub, "assets", "app.js")
        runtime = open(app_js, encoding="utf-8").read() if os.path.exists(app_js) else ""
        for item in c["modules"] + c["resources"]:
            if item["short"] not in runtime:
                audit_fail(f"{sub}/assets/app.js missing runtime nav label {item['short']!r}")
        if 'modPanel.addEventListener("mouseenter",openModdd)' not in runtime or "applyCloseModdd,400" not in runtime:
            audit_fail(f"{sub}/assets/app.js: dropdown hover bridge/delayed close missing")

# 4/5. document structure
for f, s in src.items():
    rel = os.path.relpath(f, ROOT)
    if len(re.findall(r"<h1\b", s)) != 1:
        audit_fail(f"{rel}: expected exactly one h1")
    prev = 0
    for m in re.finditer(r"<h([1-6])\b", s):
        level = int(m.group(1))
        if prev and level > prev + 1:
            audit_fail(f"{rel}: heading skip h{prev} -> h{level}")
        prev = level
    for token, label in (('<main id="main">', "main"), ('class="skip"', "skip link"),
                         ('name="description"', "meta description"), ('rel="canonical"', "canonical")):
        if token not in s:
            audit_fail(f"{rel}: missing {label}")

# 6. displayed counts vs generated stats
stats = json.load(open(os.path.join(ROOT, "stats.json")))
home = src[os.path.join(ROOT, "index.html")]
for token in (f"{stats['total_content_pages']} Content Pages",
              f'data-count="{stats["total_content_pages"]}"',
              f"{stats['search_records']} indexed sections"):
    if token not in home:
        audit_fail(f"home count missing/stale: {token}")
for sub, st in stats.items():
    if not isinstance(st, dict):
        continue
    s = src.get(os.path.join(ROOT, sub, "index.html"), "")
    if f"<span>{st['pages']} pages</span>" not in s:
        audit_fail(f"{sub}: index page count disagrees with stats.json")

# 6b. README counts must match stats.json
readme = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
readme_normalized = readme.replace(",", "").replace("/", " ")
if f"{stats['total_content_pages']} content pages" not in readme_normalized.lower():
    audit_fail(f"README count missing/stale: {stats['total_content_pages']} Content Pages")
if f"{stats['search_records']} indexed sections" not in readme_normalized.lower():
    audit_fail(f"README count missing/stale: {stats['search_records']} indexed sections")

# 7. service worker page list
sw = open(os.path.join(ROOT, "sw.js"), encoding="utf-8").read()
block = re.search(r"const PAGES = \{(.*?)\};", sw, re.S)
if not block:
    audit_fail("sw.js: PAGES map missing")
else:
    for sub in cfg["subjects"]:
        d = os.path.join(ROOT, sub)
        on_disk = {os.path.splitext(os.path.basename(f))[0]
                   for f in glob.glob(d + "/*.html")
                   if "data-redirect" not in open(f, encoding="utf-8").read()}
        m = re.search(r'"' + sub + r'"\s*:\s*\[(.*?)\]', block.group(1), re.S)
        cached = set(re.findall(r'"([\w-]+)"', m.group(1))) if m else set()
        for name in on_disk - cached:
            audit_fail(f"sw.js PAGES missing {sub}/{name}.html")
        for name in cached:
            if not os.path.exists(os.path.join(d, name + ".html")):
                audit_fail(f"sw.js PAGES lists non-existent {sub}/{name}.html")

# 7b. Root assets must be in sw.js precache list (buildList function)
sw_full = open(os.path.join(ROOT, "sw.js"), encoding="utf-8").read()
sw_cached = set()
for m in re.finditer(r'"([\w./?=-]+)"', sw_full):
    sw_cached.add(m.group(1))
for required in ["./assets/styles.css", "./assets/theme-config.js", "./assets/theme-handler.js", "./assets/theme-bridge.js"]:
    # Check with or without query params
    found = any(r == required or r.startswith(required + "?") for r in sw_cached)
    if not found:
        audit_fail(f"sw.js PAGES missing required root asset: {required}")

# 8. search index freshness and anchors
idx_path = os.path.join(ROOT, "search-index.json")
idx_mtime = os.path.getmtime(idx_path)
newer = [f for f in PAGES if os.path.getmtime(f) > idx_mtime]
if newer:
    audit_fail(f"search-index.json older than {len(newer)} content files")
records = json.load(open(idx_path, encoding="utf-8"))
if isinstance(records, dict) and records.get("v") == 2:
    import build_search_index as _bsi
    records = _bsi.flatten(records)
for r in records:
    path, _, anchor = r["u"].partition("#")
    target = os.path.join(ROOT, path)
    if not os.path.exists(target):
        audit_fail(f"search anchor target missing: {r['u']}")
    elif anchor and f'id="{anchor}"' not in open(target, encoding="utf-8").read():
        audit_fail(f"search anchor missing from target: {r['u']}")

# 9. leaked build notes
LEAKS = ["merged)", "topic expanded", "your PDF", "DriftGuard"]
for f, s in list(src.items()) + [(p, open(p, encoding="utf-8").read())
                                 for p in glob.glob(os.path.join(ROOT, "*", "assets", "*.js"))]:
    for note in LEAKS:
        if note.lower() in s.lower():
            audit_fail(f"leaked build note {note!r} in {os.path.relpath(f, ROOT)}")

# 10. duplicate headings within one page
for f, s in src.items():
    # Solved-paper and question-bank pages legitimately repeat topic titles
    # across papers/questions; duplicates there are not authoring leftovers.
    if os.path.basename(f) in ("solved-papers.html", "question-bank.html"):
        continue
    heads = [clean(m.group(1)) for m in re.finditer(r"<h[23][^>]*>(.*?)</h[23]>", s, re.S)]
    for text, n in collections.Counter(heads).items():
        if text and n > 1:
            audit_fail(f"{os.path.relpath(f, ROOT)}: duplicate heading {text!r} ×{n}")

# 11. shared asset copies
editorial = open(os.path.join(ROOT, "assets", "editorial.css"), encoding="utf-8").read()
if ".topbar { position: relative !important; z-index: 100 !important; }" not in editorial:
    audit_fail("editorial.css: topbar stacking-context fix missing (dropdown paints under hero)")
for name in ("theme-config.js", "theme-handler.js", "theme-bridge.js", "read-progress.js"):
    canonical = os.path.join(ROOT, "assets", name)
    if not os.path.exists(canonical):
        audit_fail(f"missing canonical asset {name}")
        continue
    digest = hashlib.sha256(open(canonical, "rb").read()).hexdigest()
    for sub in cfg["subjects"]:
        p = os.path.join(ROOT, sub, "assets", name)
        if not os.path.exists(p) or hashlib.sha256(open(p, "rb").read()).hexdigest() != digest:
            audit_fail(f"shared asset drift/missing: {sub}/{name}")

print(f"  audit checks: {len(fails)} failure(s)")
if fails:
    raise SystemExit(1)
