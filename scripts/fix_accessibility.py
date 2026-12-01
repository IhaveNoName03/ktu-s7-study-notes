#!/usr/bin/env python3
"""Section 5: accessibility and document metadata across all 39 real pages."""
import glob, html, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
BASE_URL = "https://ihavenoname03.github.io/ktu-s7-study-notes/"
SUBJECTS = ["ethical-hacking-site", "machine-learning-site",
            "renewable-energy-site", "industrial-safety-site"]

def strip(markup):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', markup))).strip()

def real_pages():
    yield os.path.join(ROOT, "index.html")
    for sub in SUBJECTS:
        for f in sorted(glob.glob(os.path.join(ROOT, sub, "*.html"))):
            if "data-redirect" not in open(f, encoding="utf-8").read():
                yield f

def fix_headings(s):
    heads = list(re.finditer(r'<h([1-6])([^>]*)>(.*?)</h\1>', s, re.S | re.I))
    prev = 0
    seen_h1 = False
    out = []
    pos = 0
    for m in heads:
        lvl = int(m.group(1))
        if lvl == 1:
            if seen_h1:
                lvl = 2
            else:
                seen_h1 = True
        if prev and lvl > prev + 1:
            lvl = prev + 1
        prev = lvl
        out.append(s[pos:m.start()])
        out.append(f'<h{lvl}{m.group(2)}>{m.group(3)}</h{lvl}>')
        pos = m.end()
    out.append(s[pos:])
    return "".join(out)

def main():
    for f in real_pages():
        rel = os.path.relpath(f, ROOT).replace(os.sep, "/")
        canonical = BASE_URL + rel
        s = open(f, encoding="utf-8").read()

        # 1. single h1 + no level skips
        s = fix_headings(s)
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
        title_m = re.search(r'<title>(.*?)</title>', s, re.S)
        page_title = strip(title_m.group(1)) if title_m else rel
        lede = ""
        for m in re.finditer(r'<(?:p|div)[^>]*class="[^"]*(?:lede|dcap)[^"]*"[^>]*>(.*?)</(?:p|div)>', s, re.S):
            lede = strip(m.group(1))
            if len(lede) > 40:
                break
        if not lede and h1:
            nxt = re.search(r'<p[^>]*>(.*?)</p>', s[h1.end():], re.S)
            lede = strip(nxt.group(1)) if nxt else ""
        desc = (lede or page_title).replace('"', "&quot;")
        desc = (desc[:150].rsplit(" ", 1)[0] + "…") if len(desc) > 150 else desc

        # 2. metadata
        if 'name="description"' not in s:
            meta = (f'  <meta name="description" content="{desc}">\n'
                    f'  <link rel="canonical" href="{canonical}">\n'
                    f'  <meta property="og:type" content="website">\n'
                    f'  <meta property="og:title" content="{html.escape(page_title, quote=True)}">\n'
                    f'  <meta property="og:description" content="{desc}">\n'
                    f'  <meta property="og:url" content="{canonical}">\n')
            s = s.replace("</head>", meta + "</head>", 1)

        # 3. skip link + <main>
        if 'class="skip"' not in s:
            s = re.sub(r'(<body[^>]*>)', r'\1\n<a class="skip" href="#main">Skip to content</a>', s, count=1)
        if '<main id="main">' not in s:
            m = re.search(r'</header>', s)
            if m:
                insert = m.end()
                s = s[:insert] + '\n<main id="main">' + s[insert:]
                op = s.find('<main id="main">')
                close = s.find('<footer', op)
                for pat in ['\n<script', '<script']:
                    i = s.find(pat, op)
                    if i >= 0 and (close < 0 or i < close):
                        close = i
                if close < 0:
                    close = s.find('</body>', op)
                s = s[:close] + '</main>\n' + s[close:]

        open(f, "w", encoding="utf-8").write(s)

    # 4. skip-link styling (visible on focus only)
    css = ('\n/* Keyboard skip link */\n'
           '.skip{position:absolute;left:-9999px;top:0;z-index:9999;padding:10px 14px;'
           'background:var(--ink);color:var(--paper);font:700 13px var(--sans);text-decoration:none}\n'
           '.skip:focus{left:12px;top:12px}\n')
    for f in glob.glob(os.path.join(ROOT, "*", "assets", "styles.css")):
        s = open(f).read()
        if "Keyboard skip link" not in s:
            open(f, "w").write(s.rstrip() + "\n" + css)
    root_index = os.path.join(ROOT, "index.html")
    s = open(root_index).read()
    if "Keyboard skip link" not in s:
        s = s.replace("</style>", css + "</style>", 1)
        open(root_index, "w").write(s)
    print("accessibility pass applied to", len(list(real_pages())), "pages")

if __name__ == "__main__":
    main()
