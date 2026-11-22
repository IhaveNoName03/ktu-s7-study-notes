#!/usr/bin/env python3
"""Section 4: generate site counts and remove stale/leaked claims."""
import glob, json, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
SUBJECTS = ["ethical-hacking-site", "machine-learning-site",
            "renewable-energy-site", "industrial-safety-site"]
LABELS = {
    "ethical-hacking-site": "Ethical Hacking",
    "machine-learning-site": "Machine Learning",
    "renewable-energy-site": "Renewable Energy Systems",
    "industrial-safety-site": "Industrial Safety Engineering",
}

def files(sub):
    return [f for f in glob.glob(os.path.join(ROOT, sub, "*.html"))
            if "data-redirect" not in open(f, encoding="utf-8").read()]

def rep(path, old, new, count=1):
    p = os.path.join(ROOT, path)
    s = open(p, encoding="utf-8").read()
    if old not in s:
        print("  MISSING", path, repr(old[:60]))
        return 0
    open(p, "w", encoding="utf-8").write(s.replace(old, new, count))
    return 1

def main():
    stats = {}
    for sub in SUBJECTS:
        content = [f for f in files(sub) if os.path.basename(f) != "index.html"]
        modules = set()
        for f in content:
            m = re.match(r'(?:module-(\d+)|m(\d+)-)', os.path.basename(f))
            if m:
                modules.add(int(m.group(1) or m.group(2)))
        answers = 0
        for f in content:
            s = open(f, encoding="utf-8").read()
            answers += len(re.findall(r'class="ans(?:\s|")', s))
        stats[sub] = {"label": LABELS[sub], "pages": len(content),
                      "modules": len(modules), "answers": answers}
    stats["total_content_pages"] = sum(stats[s]["pages"] for s in SUBJECTS)
    stats["total_modules"] = sum(stats[s]["modules"] for s in SUBJECTS)
    _idx = json.load(open(os.path.join(ROOT, "search-index.json")))
    stats["search_records"] = len(_idx["r"]) if isinstance(_idx, dict) and "r" in _idx else len(_idx)
    with open(os.path.join(ROOT, "stats.json"), "w") as fh:
        json.dump(stats, fh, indent=2)
    print("stats", stats)

    total = stats["total_content_pages"]
    recs = stats["search_records"]
    home = "index.html"
    rep(home, "Forty-One Pages", f"{total} Content Pages")
    home_path = os.path.join(ROOT, home)
    s = open(home_path, encoding="utf-8").read()
    s = re.sub(r'\b\d+ Content Pages\b', f'{total} Content Pages', s)
    s = re.sub(r'data-count="\d+"(?=</div><div class="l">Content pages)',
               f'data-count="{total}"', s)
    s = re.sub(r'\(\d+ indexed sections and answers across \d+ content pages\)',
               f'({recs} indexed sections and answers across {total} content pages)', s)
    open(home_path, "w", encoding="utf-8").write(s)
    # subject card page counts
    for sub, n in [(s, stats[s]["pages"]) for s in SUBJECTS]:
        s = open(os.path.join(ROOT, home), encoding="utf-8").read()
        i = s.find(f'href="{sub}/index.html"')
        if i < 0:
            continue
        j = s.find('</a>', i)
        block = s[i:j]
        new = re.sub(r'<span class="pages">\d+ pages</span>',
                     f'<span class="pages">{n} pages</span>', block)
        if new != block:
            open(os.path.join(ROOT, home), "w", encoding="utf-8").write(s.replace(block, new, 1))

    # EH solved-answer count: 4 papers x 20 = 80, not 112
    for path in [home, "ethical-hacking-site/index.html"]:
        p = os.path.join(ROOT, path)
        s = open(p, encoding="utf-8").read()
        s2 = s.replace("112 answers", "80 answers")
        if s2 != s:
            open(p, "w", encoding="utf-8").write(s2)

    # subject index headers
    for sub in SUBJECTS:
        path = os.path.join(sub, "index.html")
        p = os.path.join(ROOT, path)
        s = open(p, encoding="utf-8").read()
        s2 = re.sub(r'<span>\d+ pages</span>',
                    f'<span>{stats[sub]["pages"]} pages</span>', s, count=1)
        if s2 != s:
            open(p, "w", encoding="utf-8").write(s2)

    # 4.4: home "How to use" only describes the v2 structure
    rep(home,
        "<p><strong>1 — Pick a subject, then a module.</strong> Each subject has five module pages that replaced the old one-screen topic pages. They contain the full explanation, worked examples, tables and exam tips.</p>",
        "<p><strong>1 — Pick a subject, then a module.</strong> Ethical Hacking and Machine Learning have five comprehensive module pages each; Renewable Energy and Industrial Safety still use the original one-screen topic pages.</p>")
    rep(home,
        "<p><strong>2 — Learn the answer structure.</strong> The Exam Guide page gives the mark scheme and a 3-mark / 14-mark template. Use it before writing practice answers.</p>",
        "<p><strong>2 — Learn the answer structure.</strong> In Ethical Hacking and Machine Learning, the Exam Guide gives the mark scheme and a 3-mark / 14-mark template.</p>")
    rep(home,
        "<p><strong>3 — Test yourself.</strong> The Question Bank pages keep answers collapsed. Attempt first, reveal second.</p>",
        "<p><strong>3 — Test yourself.</strong> Where a Question Bank exists, answers are collapsed. Attempt first, reveal second.</p>")
    rep(home,
        "<p><strong>4 — Check wording across years.</strong> Solved Papers contains the real KTU papers with every OR option answered, plus a cross-paper topic index so you can see what repeats.</p>",
        "<p><strong>4 — Check wording across years.</strong> Where Solved Papers exists, it contains the real KTU papers with every OR option answered and a cross-paper topic index.</p>")

    # 4.5 leaked authoring notes
    for n in range(1, 6):
        path = f"ethical-hacking-site/module-{n}.html"
        p = os.path.join(ROOT, path)
        s = open(p, encoding="utf-8").read()
        names = {1: "Foundations", 2: "Recon & Malware", 3: "Sniffing & MITM",
                 4: "Defence & Web", 5: "Tracks & PrivEsc"}
        s2 = re.sub(r'Complete Module \(\d+ topics? (?:merged|expanded)\)',
                    f'Module {n} · {names[n]}', s)
        if s2 != s:
            open(p, "w", encoding="utf-8").write(s2)
    rep("ethical-hacking-site/index.html",
        "Five course modules built directly from your PDFs (M1–M5), plus an exam-techniques index and a past-paper question bank with marks-scaled answers. Swiss-style, fully offline, no external dependencies.",
        "Five course modules covering the KTU CCT 401 syllabus (M1–M5), plus an exam guide, a question bank and solved papers with marks-scaled answers. Fully offline, no external dependencies.")
    for app in glob.glob(os.path.join(ROOT, "*/assets/app.js")):
        s = open(app, encoding="utf-8").read()
        if "DriftGuard notes" in s:
            open(app, "w", encoding="utf-8").write(
                s.replace("// DriftGuard notes — progressive enhancement, no external deps.",
                          "// Study notes — progressive enhancement, no external deps.", 1))
    # redirect stub titles
    for f in glob.glob(os.path.join(ROOT, "*/", "*.html")):
        s = open(f, encoding="utf-8").read()
        if "data-redirect" not in s:
            continue
        m = re.search(r'url=([^\'">]+)', s)
        target = m.group(1) if m else ""
        tm = re.match(r'module-(\d+)\.html', target)
        if tm:
            title = f"Moved: Module {tm.group(1)}"
        elif target == "exam-guide.html":
            title = "Moved: Exam Guide"
        elif target == "question-bank.html":
            title = "Moved: Question Bank"
        elif target == "solved-papers.html":
            title = "Moved: Solved Papers"
        else:
            title = "Moved: Subject home"
        s2 = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', s, count=1, flags=re.S)
        if s2 != s:
            open(f, "w", encoding="utf-8").write(s2)
    print("section 4 claims and leftovers updated")

if __name__ == "__main__":
    main()
