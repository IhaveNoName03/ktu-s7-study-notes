#!/usr/bin/env python3
"""Regenerate top-nav and pager links from site.json (no visual redesign)."""
import json, os, re, html

ROOT = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(ROOT, "site.json")))

def esc(s):
    return html.escape(s, quote=False)

def nav_html(subject, current):
    cfg = CFG["subjects"][subject]
    links = [("index.html", "Home"), ("../index.html", "All subjects")]
    for item in cfg["modules"] + cfg["resources"]:
        label = item["short"]
        if item["file"] == "exam-guide.html": label = "Exam Guide"
        links.append((item["file"], label))
    out = ['<nav class="topnav">']
    for href, label in links:
        cls = ' class="active"' if href == current else ""
        out.append(f'      <a href="{href}"{cls}>{esc(label)}</a>')
    out.append('    </nav>')
    return "\n".join(out)

def pager_html(subject, current):
    cfg = CFG["subjects"][subject]
    seq = [(m["file"], m["short"]) for m in cfg["modules"]]
    seq += [(r["file"], r["short"]) for r in cfg["resources"]]
    idx = next((i for i, (f, _) in enumerate(seq) if f == current), None)
    if idx is None:
        return None
    out = ['<nav class="pagenav">']
    if idx > 0:
        pf, pl = seq[idx - 1]
        out.append(f'    <a class="prev" href="{pf}">&larr; {esc(pl)}</a>')
    else:
        out.append('    <a class="prev" href="index.html">&larr; Home</a>')
    if idx + 1 < len(seq):
        nf, nl = seq[idx + 1]
        out.append(f'    <a class="next" href="{nf}">{esc(nl)} &rarr;</a>')
    out.append('  </nav>')
    return "\n".join(out)

def main():
    changed = []
    for subject, cfg in CFG["subjects"].items():
        folder = os.path.join(ROOT, subject)
        pages = [m["file"] for m in cfg["modules"]] + [r["file"] for r in cfg["resources"]] + ["index.html"]
        for page in pages:
            path = os.path.join(folder, page)
            if not os.path.exists(path):
                continue
            s = open(path).read()
            new_nav = nav_html(subject, page)
            s2, n1 = re.subn(r'<nav class="topnav">.*?</nav>', lambda m: new_nav, s, count=1, flags=re.S)
            if page != "index.html":
                pager = pager_html(subject, page)
                if pager:
                    s2, n2 = re.subn(r'<nav class="pagenav">.*?</nav>', lambda m: pager or "", s2, count=1, flags=re.S)
                else:
                    n2 = 0
            else:
                n2 = 0
            if s2 != s:
                open(path, "w").write(s2)
                changed.append((os.path.join(subject, page), n1, n2))
    for c in changed:
        print("updated", c)
    print("total", len(changed))

if __name__ == "__main__":
    main()
