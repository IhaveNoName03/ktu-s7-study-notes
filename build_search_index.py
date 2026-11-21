#!/usr/bin/env python3
"""Build search-index.json: full section text + one record per question.

Run after editing content:  python3 build_search_index.py
The index is fetched lazily by index.html only when the user types.
"""
import os, re, json, html

BASE = os.path.dirname(os.path.abspath(__file__))
SUBJECTS = {
    "ethical-hacking-site":     ("Ethical Hacking",              "CCT 401"),
    "renewable-energy-site":    ("Renewable Energy Systems",     "EET 435"),
    "industrial-safety-site":   ("Industrial Safety Engineering","MCN 401"),
    "machine-learning-site":    ("Machine Learning",             "CST 413"),
}
QUESTION_PAGES = {"question-bank.html", "solved-papers.html"}
MAX_SECTION = 5000
MAX_QUESTION = 2500

def strip(markup: str) -> str:
    markup = re.sub(r'<(script|style)\b[^>]*>.*?</\1>', ' ', markup, flags=re.S | re.I)
    markup = re.sub(r'<[^>]+>', ' ', markup)
    return re.sub(r'\s+', ' ', html.unescape(markup)).strip()

def heading_id(tag: str) -> str:
    m = re.search(r'\bid="([^"]+)"', tag)
    return m.group(1) if m else ""

records = []
for folder, (subject, code) in SUBJECTS.items():
    d = os.path.join(BASE, folder)
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".html") or fn == "index.html":
            continue
        src = open(os.path.join(d, fn), encoding="utf-8").read()
        if "data-redirect" in src:
            continue

        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', src, re.S)
        page_title = strip(h1.group(1)) if h1 else fn
        kicker = re.search(r'class="kicker"[^>]*>(.*?)</', src, re.S)
        module = strip(kicker.group(1)) if kicker else ""
        base = {"s": subject, "c": code, "u": f"{folder}/{fn}",
                "p": page_title, "m": module}

        heads = list(re.finditer(r'<h2[^>]*>', src))
        for i, hm in enumerate(heads):
            end = heads[i + 1].start() if i + 1 < len(heads) else len(src)
            title_tag = re.match(r'<h2[^>]*>(.*?)</h2>', src[hm.start():], re.S)
            title = strip(title_tag.group(1)) if title_tag else page_title
            anchor = heading_id(hm.group(0))
            text = strip(src[hm.end():end])[:MAX_SECTION]
            rec = dict(base)
            rec.update({"t": title, "x": text,
                        "u": base["u"] + ("#" + anchor if anchor else "")})
            records.append(rec)

        if fn in QUESTION_PAGES:
            # solved papers: <section class="q" id="...">; bank: <div class="q" id="...">
            pat = r'<(?:section|div) class="q" id="([a-zA-Z0-9_-]+)"'
            hits = list(re.finditer(pat, src))
            for i, hm in enumerate(hits):
                end = hits[i + 1].start() if i + 1 < len(hits) else len(src)
                block = src[hm.start():end]
                qh = re.search(r'<h3 class="q-title">(.*?)</h3>', block, re.S)
                if not qh:
                    qh = re.search(r'<span class="qtext">(.*?)</span>', block, re.S)
                title = strip(qh.group(1)) if qh else hm.group(1)
                rec = dict(base)
                rec.update({"t": title, "x": strip(block)[:MAX_QUESTION],
                            "u": base["u"] + "#" + hm.group(1)})
                records.append(rec)

# guard: every anchor must exist in its target page
missing = []
for r in records:
    if "#" not in r["u"]:
        continue
    path, anchor = r["u"].split("#", 1)
    src = open(os.path.join(BASE, path), encoding="utf-8").read()
    if f'id="{anchor}"' not in src:
        missing.append(r["u"])
if missing:
    raise SystemExit("missing anchors: " + ", ".join(missing[:10]))

out = os.path.join(BASE, "search-index.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(records, fh, ensure_ascii=False, separators=(",", ":"))
size = os.path.getsize(out)
print(f"{len(records)} records -> search-index.json ({size/1024:.0f} KB)")
if size > 1_500_000:
    raise SystemExit("search index over 1.5 MB")
by = {}
for r in records:
    by[r["s"]] = by.get(r["s"], 0) + 1
for k, v in by.items():
    print(f"   {k}: {v}")
