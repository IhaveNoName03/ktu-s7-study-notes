# KTU S7 Study Notes — Offline Textbook

> ### 🤖 This entire project is AI-generated. Vibecoded, start to finish.
>
> Every line of code and every page of study content was written by an AI agent from the
> student's own source material. **No human wrote this code. No human proofread every
> equation.**
>
> - Treat it as a **revision aid**, never as an authority.
> - Anything exam-critical — a formula, a numeric answer, a statutory clause, a date —
>   **check it against the official KTU syllabus, your textbook, or your lecturer.**
> - Claims that could not be verified are marked inline with a `verify` tag.
> - Not an official KTU publication. The student who gathered the sources is not the
>   author and is not responsible for errors.

A **self-contained, offline study textbook** for the four Semester 7 subjects of the
Kerala Technological University (KTU) B.Tech programme. Static HTML/CSS/JS only —
no backend, no build step, no network calls, no dependencies. Works from a USB stick,
a phone bookmark, or GitHub Pages, online or offline.

**Live:** https://ihavenoname03.github.io/ktu-s7-study-notes/

---

## Subjects

| # | Subject | KTU Code | Folder | Content pages | Structure |
|---|---------|----------|--------|---------------|-----------|
| 1 | Ethical Hacking | **CCT 401** | `ethical-hacking-site/` | 8 | v2 (modules + exam guide + question bank + solved papers) |
| 2 | Machine Learning | **CST 413** | `machine-learning-site/` | 8 | v2 (modules + exam guide + question bank + solved papers) |
| 3 | Renewable Energy Systems | **EET 435** | `renewable-energy-site/` | 10 | legacy (`m1-1` … `m5-1`, `papers.html`) |
| 4 | Industrial Safety Engineering | **MCN 401** | `industrial-safety-site/` | 8 | legacy (`m1-1` … `m5-1`, `papers.html`) |

"Content page" means a real subject page excluding the subject index and redirect
stubs. There are **34 content pages**, **4 subject indexes**, **1 home page** and
**36 redirect stubs** (75 HTML files total). The v2 subjects use `module-1.html` …
`module-5.html`, `exam-guide.html`, `question-bank.html` and `solved-papers.html`;
the old short URLs still redirect so saved links keep working. All four subjects
now have Exam Guide / Exam Techniques and Question Bank pages (Solved Papers exists
for Ethical Hacking and Machine Learning).

**4 subjects · 20 modules · 34 content pages · 1,518 indexed sections/answers ·
0 external dependencies.**

---

## Features

| | |
|---|---|
| **Offline** | Service worker precaches 71 HTML pages plus assets — works with no signal, not just from a local server |
| **Themes** | 8 palettes × light / dark / AMOLED, animated radial switch, persists across every page |
| **Search** | One box over 1,518 generated records (full section text + one record per question), deep-linked and highlighted |
| **Maths** | 58 equation blocks in true KaTeX display style |
| **Mobile** | Verified 375–768 px, zero overflow; installable to the home screen |
| **Print** | Dedicated stylesheet — chrome stripped, answers expanded, no mid-equation breaks |
| **Revision** | Mark pages as revised; per-subject tick and count (per-device, no sync) |
| **Accessibility** | Skip link, one `h1` per page, ordered headings, `<main>`, meta description and canonical URL on every real page |

**No dependencies, no network calls.** No CDN, no remote fonts, no analytics, no
telemetry. KaTeX is vendored locally. Double-click `index.html` and it runs off the disk.

**Themes.** Swiss Red, Catppuccin, Gruvbox, Tokyo Night, Nord, Solarized, Slate Blue, Graphite Teal — each in
light / dark / AMOLED, from one dropdown. The choice follows you across pages *and*
subjects, persisted through a three-tier store (`localStorage` + cookie + a URL-fragment
bridge) because Chrome isolates storage per file on `file://`. Applied before first
paint, so there is no flash of the wrong colour. The radial switch animation uses the
View Transitions API: Chromium-only, and it falls back to an instant switch elsewhere
and for `prefers-reduced-motion`.

**Navigation.** Each subject has one generated nav spec in `site.json`. `fix_nav.py`
writes identical top-nav links to every page of a subject (apart from the `active`
class) and valid Prev/Next pagers. RES and ISE keep their original top nav.

**Cross-subject search** needs to be *served* (GitHub Pages, or `python3 -m
http.server`). Opened by double-clicking a file, the browser blocks the index fetch and
only the four subject cards are filtered.

---

## How to use

**Laptop** — double-click `index.html`, pick a subject.
**Phone** — open the GitHub Pages link and bookmark it; tap **Menu** for full navigation.
**Revision** — open a subject's `question-bank.html` or `papers.html`, search, then tap **Show answer**.
**Themes** — use the dropdown at the top right; your pick sticks until you change it.

---

## Repository structure

```
.
├── index.html                  # hub: links to all four subjects, with search
├── README.md / CHANGES.md
├── sw.js                       # service worker: full offline caching
├── manifest.json               # installable web app (icons, name, shortcuts)
├── favicon.svg, icon-192.png, icon-512.png
├── site.json                   # single source of truth: version, CSS query, nav labels
├── stats.json                  # generated: page/module/answer/search counts
├── search-index.json           # generated: 1,518 records, full section text + questions
├── build_search_index.py       # regenerates search-index.json
├── build_stats.py              # regenerates stats.json and injects counts into pages
├── sync_meta.py                # pushes site.json version/CSS query into sw.js + pages
├── sync_shared.py              # copies/checks canonical theme scripts into subjects
├── _validate.py                # HTML well-formedness + audit regression checks
├── scripts/                    # one-off maintenance scripts (moved out of root)
│   └── fix_nav.py, fix_*.py, add_heading_ids.py, repair_main.py
├── .github/workflows/validate.yml
├── assets/                     # canonical theme + read-progress scripts
│
├── ethical-hacking-site/       # CCT 401
├── machine-learning-site/      # CST 413
├── renewable-energy-site/      # EET 435
└── industrial-safety-site/     # MCN 401
```

Each subject folder is **fully self-contained** — its own `assets/styles.css`,
`layout.css`, `app.js`, theme scripts and vendored KaTeX. Shared code is duplicated per
folder on purpose, so a single subject can be copied onto a USB stick and still work;
`python3 sync_shared.py --check` fails if a copy drifts from `assets/`.

**Redirect stubs** are tiny HTML files with a `data-redirect` attribute and a meta
refresh plus a script fallback. They exist because the original site used `m1-1.html`
… `m5-2.html`, `m-t1.html` and `papers.html`; consolidating EH/ML into 18 deep pages
would otherwise break every saved link and every offline bookmark.

---

## Where the content came from

The student supplied everything: KTU syllabus PDFs, clean and handwritten class notes,
past papers (one arrived as a WhatsApp photo), and owned textbooks. Clean PDFs were read
with PyMuPDF; handwritten scans were rendered to PNG and read with a vision model. The
AI then wrote every page from that material, mapped to the official KTU module list.

---

## Content trust & limitations

**Read this before relying on any page.** See `CHANGES.md` for the exact sentences that
still need a textbook check.

- **Handwritten-scan transcriptions are the weakest link.** Vision OCR misreads symbols
  and digits. Re-derive any numeric result before trusting it.
- **Fluent, confident errors are the characteristic AI failure.** The Ethical Hacking
  index previously advertised a "Module 5 — Cryptography & Tracking" that did not exist
  in the source PDF. Assume more such errors remain.
- **Unverifiable figures are marked `verify`**, not silently corrected. Examples: the
  coal-equivalence figure for U-235, concentrator temperature ranges, wind-speed site
  criteria, dated cost figures, PPE percentages, and several BIS standard titles.
- **"Mark as revised" is per-device.** There is no backend, so progress does not sync.
- **Syllabus drift.** Matches the S7 version supplied; a KTU revision could date a page.
- **Fonts** are local-only with system fallbacks, so the exact typeface varies by device.
- **The animated theme reveal is Chromium-only.** Firefox and Safari switch instantly.

---

## Dev / maintenance

```bash
python3 _validate.py            # well-formedness + all 11 audit regressions
python3 sync_shared.py --check  # shared theme scripts have not drifted

# After any content edit, in this order:
python3 sync_meta.py            # version + CSS query from site.json
python3 build_search_index.py
python3 build_stats.py
python3 build_search_index.py   # stats.json reads the fresh index
python3 _validate.py

python3 -m http.server 8000     # preview at http://localhost:8000/
```

Nothing to install, nothing to compile. Edit the HTML and reload. The GitHub Actions
workflow runs the same checks on every push and fails on generated-file drift.

**Remember when deploying:**
- Change `version` / `css_query` in `site.json`, then run `python3 sync_meta.py` — do not
  hand-edit `sw.js` or the `editorial.css?v=` query string.
- Re-run the build chain above after content edits, or search and counts go stale.
- If you add a page, add it to the `PAGES` map in `sw.js` and to `site.json` when it is
  part of the v2 navigation.

---

## License & disclaimer

Personal study aid, provided **as-is, without warranty of any kind**. Content derives
from third-party syllabi, notes and textbooks; respective copyrights remain with their
owners. Generated by an AI agent — the student who compiled the sources is **not** the
author of these pages and is not liable for their accuracy.
