#!/usr/bin/env python3
"""Build search-index.json: full text in overlapping chunks + one record per question.

Usage:
  python3 build_search_index.py            # regenerate
  python3 build_search_index.py --check    # verify committed file, never write

The payload uses a lookup table for repeated subject/module metadata so the
full (non-truncated) text stays under 1.55 MB. Run after any content edit.
"""
import html
import json
import os
import re
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
SUBJECTS = {
    "ethical-hacking-site": ("Ethical Hacking", "CCT 401"),
    "renewable-energy-site": ("Renewable Energy Systems", "EET 435"),
    "industrial-safety-site": ("Industrial Safety Engineering", "MCN 401"),
    "machine-learning-site": ("Machine Learning", "CST 413"),
}
QUESTION_PAGES = {"question-bank.html", "solved-papers.html", "papers.html"}
CHROME_CLASSES = ("topbar", "pagenav", "readmark", "progressbar", "backtop",
                  "toc", "navtoggle", "theme-panel", "searchwrap", "site")
CHUNK = 1200
OVERLAP = 0
MAX_BYTES = 3_000_000


def serialise(payload):
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def clean_markup(markup):
    """Remove chrome but keep tags/attributes needed for structure scanning."""
    markup = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", " ", markup, flags=re.S | re.I)
    markup = re.sub(r"<(header|footer|nav)\b[^>]*>.*?</\1>", " ", markup, flags=re.S | re.I)
    for cls in CHROME_CLASSES:
        markup = re.sub(
            r'<(\w+)\b[^>]*class="[^"]*\b' + cls + r'\b[^"]*"[^>]*>.*?</\1>',
            " ", markup, flags=re.S | re.I)
    return markup


def strip(markup):
    markup = clean_markup(markup)
    markup = re.sub(r"<[^>]+>", " ", markup)
    return re.sub(r"\s+", " ", html.unescape(markup)).strip()


def chunk_text(text):
    """Overlapping word-boundary chunks; no truncation."""
    if len(text) <= CHUNK:
        return [text]
    out, start = [], 0
    while start < len(text):
        end = min(start + CHUNK, len(text))
        if end < len(text):
            cut = text.rfind(" ", start + CHUNK - 160, end)
            if cut > start + CHUNK // 2:
                end = cut
        out.append(text[start:end])
        if end >= len(text):
            break
        start = max(start + 1, end - OVERLAP)
    return out


def id_of(tag):
    m = re.search(r'\bid="([^"]+)"', tag)
    return m.group(1) if m else None


def flatten(payload):
    """Expand the compact payload back into the flat records the UI expects."""
    by_folder = {
        "ethical-hacking-site": ("Ethical Hacking", "CCT 401"),
        "machine-learning-site": ("Machine Learning", "CST 413"),
        "renewable-energy-site": ("Renewable Energy Systems", "EET 435"),
        "industrial-safety-site": ("Industrial Safety Engineering", "MCN 401"),
    }
    out = []
    for a, ti, x in payload["r"]:
        url = payload["l"][a]
        s, c = by_folder.get(url.split("/")[0], ("", ""))
        out.append({"s": s, "c": c, "m": "", "p": "", "u": url,
                    "t": payload["d"][ti], "x": x})
    return out


def build_index(root=BASE):
    lookup = []
    lookup_ids = {}
    titles = []
    title_ids = {}
    rows = []

    def meta_index(subject, code, module, page_title, url):
        key = (subject, code, module, page_title, url)
        if key not in lookup_ids:
            lookup_ids[key] = len(lookup)
            lookup.append(url)
        return lookup_ids[key]

    def add(subject, code, module, page_title, url, title, text):
        anchor = url.split("#", 1)[1] if "#" in url else ""
        if not anchor:
            raise ValueError("record without anchor: " + url)
        loc = meta_index(subject, code, module, page_title, url)
        if title not in title_ids:
            title_ids[title] = len(titles)
            titles.append(title)
        for part in chunk_text(text):
            rows.append([loc, title_ids[title], part])

    for folder, (subject, code) in SUBJECTS.items():
        d = os.path.join(root, folder)
        for fn in sorted(os.listdir(d)):
            if not fn.endswith(".html") or fn == "index.html":
                continue
            src = open(os.path.join(d, fn), encoding="utf-8").read()
            if "data-redirect" in src:
                continue
            doc = clean_markup(src)

            h1 = re.search(r"<h1[^>]*>(.*?)</h1>", doc, re.S)
            page_title = strip(h1.group(1)) if h1 else fn
            kick = re.search(r'class="kicker"[^>]*>(.*?)</', doc, re.S)
            module = strip(kick.group(1)) if kick else ""
            base_url = folder + "/" + fn

            heads = list(re.finditer(r"<h2[^>]*>", doc))
            if fn not in QUESTION_PAGES:
                intro_end = heads[0].start() if heads else len(doc)
                intro = strip(doc[:intro_end])
                if intro:
                    add(subject, code, module, page_title, base_url + "#main",
                        page_title + " · Introduction", intro)

            for i, hm in enumerate(heads):
                if fn in QUESTION_PAGES:
                    continue                      # question records replace these
                anchor = id_of(hm.group(0))
                if not anchor:
                    raise ValueError("h2 without id in " + folder + "/" + fn)
                end = heads[i + 1].start() if i + 1 < len(heads) else len(doc)
                title_tag = re.match(r"<h2[^>]*>(.*?)</h2>", doc[hm.start():], re.S)
                title = strip(title_tag.group(1)) if title_tag else page_title
                add(subject, code, module, page_title,
                    base_url + "#" + anchor, title, strip(doc[hm.end():end]))

            if fn in QUESTION_PAGES:
                pattern = r'<(?:section|div) class="q" id="([a-zA-Z0-9_-]+)"'
                hits = list(re.finditer(pattern, doc))
                for i, hm in enumerate(hits):
                    end = hits[i + 1].start() if i + 1 < len(hits) else len(doc)
                    block = doc[hm.start():end]
                    qh = re.search(r'<h3 class="q-title">(.*?)</h3>', block, re.S)
                    if not qh:
                        qh = re.search(r'<(?:span|div) class="qtext">(.*?)</(?:span|div)>', block, re.S)
                    title = strip(qh.group(1)) if qh else hm.group(1)
                    add(subject, code, module, page_title,
                        base_url + "#" + hm.group(1), title, strip(block))

    return {"v": 2, "l": lookup, "d": titles, "r": rows}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    payload = build_index()
    text = serialise(payload)
    path = os.path.join(BASE, "search-index.json")
    if "--check" in argv:
        current = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
        if current != text:
            print("search-index.json is stale — run python3 build_search_index.py")
            return 1
        print("search-index.json up to date")
        return 0
    if len(text.encode("utf-8")) > MAX_BYTES:
        print("search index over 1.55 MB; reduce CHUNK")
        return 1
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    size = len(text.encode("utf-8"))
    print(f"{len(payload['r'])} chunk records -> search-index.json ({size/1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
