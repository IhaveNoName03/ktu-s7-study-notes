# CHANGES — audit remediation

Repo: `IhaveNoName03/ktu-s7-study-notes`, audited at `d116527`.
All sections below were committed in order; `main` was pushed only after the final
validation run returned **0 failures**.

Status key: **fixed** · **needs-human-verification** (marked `verify` in the page) ·
**declined** (reason given).

---

## 1. Broken navigation — fixed

| Item | Status | What changed |
|---|---|---|
| 1.1 ML module pager self-links | fixed | All ML pagers regenerated from `site.json`; no page links to itself. |
| 1.2 EH stale pager labels | fixed | Canonical short names used everywhere (`M1 · Foundations` … `M5 · Tracks & PrivEsc`). |
| 1.3 Inconsistent top nav | fixed | One nav spec per subject in `site.json`; `fix_nav.py` writes identical link sets to every page of a subject (apart from `active`). All pages now have `Exam Guide`, `Question Bank`, `Solved Papers`. |

## 2. Wrong module descriptions (EH) — fixed

| Item | Status | What changed |
|---|---|---|
| EH index module cards | fixed | M1–M5 cards now match the real page contents. |
| Home EH chips/description | fixed | Replaced `M1 Basics … M5 Tracks` with the real names. |
| `module-2` / `module-3` title vs H1 | fixed | One wording per module, used in `<title>`, `<h1>`, nav and pager. |

## 3. Content corrections

### 3.1 Renewable Energy — fixed / needs-human-verification

| Item | Status | Exact sentence / change |
|---|---|---|
| `m1-1` Th-239 | fixed | "Heavy unstable atoms (U-235, Th-239) …" → fissile U-235/Pu-239; Th-232 → U-233 noted as fertile. |
| `m1-1` Jharia/Bokaro | fixed | "(Bihar)" → "(Jharkhand)". |
| `m1-1` U-235 coal equivalent | needs-human-verification | "1 kg U-235 ≈ heat of 4500 t coal (or 220 t oil). **verify** (textbook figure — check the prescribed edition)" |
| `m1-2` dish/tower temperature & concentration | needs-human-verification | "up to ~3000 °C **verify**" / "Up to ~3000× concentration **verify**" |
| `m2-2` tidal ratio | fixed | 2.33× → 2.2× in both places. |
| `m5-1` cathode reactions | fixed | `O₂ + 2H⁺ + 2e⁻ → H₂O` and `O₂ + H⁺ + e⁻ → H₂O` → `½O₂ + 2H⁺ + 2e⁻ → H₂O` (2 occurrences). |
| `m3-1` worked example | fixed | States A = 113 m² rounding; gives 14,635 W (14,657 W exact) and 5,122 W (5,130 W exact). |
| `m3-1` wind speed criterion | needs-human-verification | "Adequate mean wind speed (typically about 5–6 m/s or more, with cut-in and cut-out speeds within the turbine's design range). **verify**" |
| `m3-1` dated costs | fixed | "~₹2.25/kWh" and "~₹3.5 crore/MW" labelled "dated syllabus figure". |
| `m1-3` PV plant size | needs-human-verification | "MW-scale (up to ~6 MW in the textbook). **verify**" |

### 3.2 / 3.3 Industrial Safety — fixed / needs-human-verification

| Item | Status | Exact sentence / change |
|---|---|---|
| `m1-1` unsafe acts/conditions | fixed | Replaced unsourced 60/38 split with Heinrich 88 / 10 / 2 and named the theory. |
| `m2-1` garbled "0–40%" sentence | fixed | Deleted. |
| `m2-1` PPE percentages | needs-human-verification | "US (OSHA/BLS) figures often quoted in PPE training: foot injuries about 5% … hand/finger … 18% … **verify** (source and country — check against your textbook)" |
| `m2-1` BIS standards | needs-human-verification | "check the BIS standards named in your KTU syllabus **verify**" — no standard numbers invented. |
| `m3-2` NBC Part 9 | fixed | NBC Part 4 (Fire & life safety); Part 7 is construction safety and Part 9 is plumbing. Edition still flagged `verify`. |
| `m3-2` IS 4014 | fixed | Now "Code of practice for steel tubular scaffolding (not a ladder code)"; ladder pointer → IS 3696 (Part 2). |
| `m3-2` IS 11375 / 11592 | needs-human-verification | IS 11592 → belt conveyors. "IS 11375 is not a conveyor safety code **verify**." |
| `m3-2` IS 3766 | needs-human-verification | "Safety requirements in formwork/falsework **verify** (verify the title against the BIS catalogue)." |
| BOCW Act | fixed | Added to the Module 3 law list. |
| OSH Code 2020 | fixed | Boxed note on `m3-2`: subsumes Factories Act 1948 + BOCW Act 1996, in force 21 Nov 2025; know both for exams. Old-Act content kept. |
| Noise 85/90 dB | fixed | Both read "OSHA: 85 dB(A) is the 8-hour action level and 90 dB(A) is the permissible exposure limit". |

### 3.4 Ethical Hacking — fixed

- "The Hacking Kill Chain" → "Phases of Hacking (Ethical Hacking Cycle)" + explicit
  distinction from the 7-stage Lockheed Martin Cyber Kill Chain.
- OWASP Top 10 (2021): added note that a newer edition may exist and the syllabus edition
  governs (`verify` marker).
- Duplicate "Footprinting Techniques, Step by Step" heading → "Footprinting & Scanning — Exam Checklist".
- Duplicate "WHOIS / DNS" heading → "Defensive WHOIS / DNS review".

### 3.5 Machine Learning — fixed

- ML numerical answers were independently verified in the audit and were **not changed**.
- `solved-papers.html` b-q2: added a top-of-answer note that the printed pmf does not
  normalise; both readings remain covered.
- `module-5.html`: duplicate headings renamed with "— Quick Recap" suffixes.

## 4. Claims about the site

| Item | Status | What changed |
|---|---|---|
| 4.1 Search coverage | fixed | Full section text + one record per question, 668 records (1.4 MB), lazy-loaded. Verified "bypass diode", "AdaBoost", "dumpster diving", "Betz" all return the right page and a valid anchor. UI shows a short excerpt around the match. |
| 4.2 Counts | fixed | Generated from files by `build_stats.py`: 34 content pages, EH 8 / ML 8 / RES 10 / ISE 8, EH 80 solved answers, 20 modules. Home stats, hero and subject headers agree. |
| 4.3 README | fixed | Rewritten for the current layout, generated counts, scripts and stubs. |
| 4.4 Half-migrated site | fixed | Home "How to use" now says only EH/ML have five module pages, an Exam Guide and Solved Papers. RES/ISE retain the legacy layout. |
| 4.5 Leaked notes | fixed | EH kickers → "Module N · <short name>"; "your PDFs" / "Swiss-style" wording removed; "DriftGuard" comment renamed; stub titles → "Moved: …". |

## 5. HTML quality and accessibility — fixed

Skip link + `<main id="main">` on all 39 real pages; exactly one `<h1>` per page;
no heading-level skips; unique meta description, canonical and Open Graph tags;
focus-visible skip-link styling added.

## 6. Maintainability — fixed

`site.json` is the single source for nav/pager labels, SW version and CSS query.
`fix_nav.py` writes identical static nav/pager links from it. Browser testing found
that `app.js` rebuilds the nav at runtime, overriding the static markup: its per-subject
`NAVS` table now uses the same canonical labels, groups `Exam Guide` under Exam
resources (it had been under Topic notes), and marks the correct page active.
`sync_shared.py --check` fails on shared-asset drift. GitHub Actions workflow runs
the full rebuild + validation and fails on generated-file drift.

The Modules dropdown no longer fades while the pointer crosses the 10px gap:
a hover bridge covers the gap, the panel itself cancels the close on hover/focus,
and close is delayed 400ms (click-away and Escape still close immediately).
The persistent desktop case was a stacking bug: `editorial.css` forced
`.topbar` to `position:static`, removing its z-index context so the dropdown
painted *under* `.hero` (hit tests landed on the hero and triggered close).
It is now `position:relative; z-index:100`, keeping the header in flow while
putting the panel above page content. Verified at 1440px with real hit tests
and a coordinate click on a panel link.

## 7. Regression validation — fixed

`_validate.py` now checks all 11 listed regressions and exits non-zero on any failure.
Final run: **WELL-FORMED ALL OK: True · 0 audit failures · 0 dead links**.

## 8. Already verified — unchanged

All numerically verified ML answers, OTEC/Carnot/Betz results, OWASP 2021 list, CVSS
bands, fuel-cell temperature table and safety formulas were left untouched.

---

## Still needs a human with the textbook

These are the exact marked sentences; none was guessed:

1. "1 kg U-235 ≈ heat of 4500 t coal (or 220 t oil)." — RES `m1-1`
2. "up to ~3000 °C" / "Up to ~3000× concentration" — RES `m1-2`
3. "Adequate mean wind speed (typically about 5–6 m/s or more …)." — RES `m3-1`
4. "MW-scale (up to ~6 MW in the textbook)." — RES `m1-3`
5. US (OSHA/BLS) foot/hand PPE percentages and the applicable BIS PPE standards — ISE `m2-1`
6. "Safety requirements in formwork/falsework" (IS 3766) and "IS 11375 is not a conveyor safety code" — ISE `m3-2`
7. NBC edition used for "Part 4 (Fire & life safety)" — ISE `m3-2`
8. "A newer edition may exist; the edition named in your KTU syllabus governs the exam." — EH `module-1`
9. "the pmf as printed does not normalise over x = 1,2,3,…" — ML `solved-papers.html` b-q2

Also unreviewed line-by-line, per the audit: EH module prose outside the spot checks,
the question-bank and solved-paper answer prose, ML cheat sheet / ID3 / hierarchical
clustering / backprop / flu Naive Bayes, RES `m1-1` and `m4-1` beyond listed items, and
ISE `m5-1` (Dow F&EI, PHA, HAZOP) and `m4-1` beyond listed items.

---

## 9. Code fixes (round 3) — fixed

| Item | Status | What changed |
|---|---|---|
| 1. Theme bridge destroys deep-link anchors | fixed | `theme-bridge.js` now leaves links with real fragments (`#sec-3`) untouched; only links with no fragment get the theme handoff `#t=...&m=...`. `stripHash` preserves real anchors and scrolls to them. |
| 2. SW caches error pages / no timeout | fixed | HTML responses now validated with `usable()` (ok + basic type); write wrapped in `e.waitUntil()`. Network race with 3.5 s timeout via `Promise.race`. Added `offline.html` fallback for uncached navigations. |
| 3. Dropdown closes on hover+click | fixed | `app.js` tracks `openedBy` ("hover" \| "click" \| "focus"). Click on a hover-opened menu pins it open; second click closes. Touch devices still toggle on click. |
| 4. Search index truncates text, misses anchors, includes boilerplate | fixed | Rebuilt with chunking (1200 chars, no overlap) instead of truncation. Chrome elements stripped before indexing. Intro before first h2 indexed at `#main`. Every record guaranteed an anchor (fails build otherwise). Question pages indexed only as per-question records. Compact lookup table for repeated metadata keeps index at 1.4 MB. Added `--check` flag. |
| 5. Highlight corrupts HTML entities | fixed | `hl()` now matches on raw text, splits by matches, escapes each segment separately before wrapping in `<mark>`. |
| 6. `read-progress` subject key breaks on folder/pretty URLs | fixed | `subject()` scans path segments for known subject folders from `site.json`, works for `/folder/`, `/folder/page.html`, and `/folder/page`. Exported as `window.ReadProgress.subject`. |
| 7. Home page fade-out breaks Back button | fixed | Removed the 170 ms `page-out` click handler and `.motion body.page-out` CSS. |
| 8. Code hygiene | fixed | Brand rebuild uses DOM nodes instead of `innerHTML`. TOC id collisions avoided (`toc-N` vs `sec-N`). IIFE nesting fixed (brand closer before motion IIFE). Unused imports removed. `build_search_index.py` guarded with `if __name__ == "__main__"`. |
| 9. Tests added | fixed | `tests/` with jsdom: `anchors.test.js`, `dropdown.test.js`, `highlight.test.js`, `read-progress.test.js`, `navigation.test.js`, `sw.test.js`, `search_index.test.py`, `smoke.test.js`. GitHub Actions workflow runs `npm test` on every push. |

---

## 10. Already verified — unchanged
