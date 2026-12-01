#!/usr/bin/env python3
"""Section 3: content corrections. Confident fixes applied; unverifiable claims marked."""
import os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
V = '<span class="verify">verify</span>'

def rep(path, old, new, count=1):
    p = os.path.join(ROOT, path)
    s = open(p).read()
    if old not in s:
        print("  MISSING", path, repr(old[:70]))
        return False
    s = s.replace(old, new, count)
    open(p, "w").write(s)
    return True

def repn(path, old, new):
    """replace every occurrence"""
    p = os.path.join(ROOT, path)
    s = open(p).read()
    n = s.count(old)
    if not n:
        print("  MISSING(all)", path, repr(old[:70]))
        return 0
    open(p, "w").write(s.replace(old, new))
    return n

def nth_heading(path, text, nth, new):
    """rename the nth (1-based) h2 whose text equals text"""
    p = os.path.join(ROOT, path)
    s = open(p).read()
    hits = [m for m in re.finditer(r'<h2[^>]*>(.*?)</h2>', s, re.S)
            if re.sub(r'\s+', ' ', re.sub('<[^>]+>', '', m.group(1))).strip() == text]
    if len(hits) < nth:
        print("  heading not found", path, text, len(hits))
        return False
    m = hits[nth - 1]
    s = s[:m.start(1)] + new + s[m.end(1):]
    open(p, "w").write(s)
    return True

def main():
    ok = 0
    # ---------- 3.1 Renewable Energy ----------
    ok += rep("renewable-energy-site/m1-1.html",
        "Heavy unstable atoms (U-235, Th-239) release heat by fission.",
        "Fissile U-235 (and Pu-239) release heat by fission; Th-232 is fertile and converts to U-233.")
    ok += rep("renewable-energy-site/m1-1.html",
        "Major mines: Jharia, Bokaro (Bihar), Raniganj (WB).",
        "Major mines: Jharia, Bokaro (Jharkhand), Raniganj (West Bengal).")
    ok += rep("renewable-energy-site/m1-1.html",
        "1 kg U-235 ≈ heat of 4500 t coal (or 220 t oil).",
        "1 kg U-235 ≈ heat of 4500 t coal (or 220 t oil). " + V + " (textbook figure — check the prescribed edition)")
    ok += rep("renewable-energy-site/m1-2.html", "up to ~3000 °C", "up to ~3000 °C " + V)
    ok += rep("renewable-energy-site/m1-2.html", "Up to ~3000× concentration", "Up to ~3000× concentration " + V)
    ok += rep("renewable-energy-site/m2-2.html",
        "its pull is ~ 2.33× stronger than the Sun's", "its tidal pull is ~2.2× stronger than the Sun's")
    ok += rep("renewable-energy-site/m5-1.html",
        "O₂ + 2H⁺ + 2e⁻ → H₂O", "½O₂ + 2H⁺ + 2e⁻ → H₂O")
    n = repn("renewable-energy-site/m5-1.html", "O₂ + H⁺ + e⁻ → H₂O", "½O₂ + 2H⁺ + 2e⁻ → H₂O")
    print("  cathode equations balanced:", n)
    ok += rep("renewable-energy-site/m3-1.html",
        "Area A = π(6)² ≈ 113 m². Ideal power P = ½·ρ·A·V³ = ½·1.2·113·216 ≈ 14,635 W. With Cₚ=0.35 → usable ≈ 5,122 W (~5.1 kW).",
        "Area A = π(6)² = 113.10 m², rounded to 113 m² in the syllabus working. Ideal power P = ½·ρ·A·V³ = ½·1.2·113·216 ≈ 14,635 W (14,657 W using 113.10 m²). With Cₚ = 0.35 → usable ≈ 5,122 W (5,130 W with the exact area).")
    ok += rep("renewable-energy-site/m3-1.html",
        "High average wind velocity: 6–30 m/s year-round.",
        "A site with an adequate mean wind speed (typically about 5–6 m/s or more, with cut-in and cut-out speeds inside the turbine's design range). " + V)
    ok += rep("renewable-energy-site/m3-1.html",
        "Low generation cost (~₹2.25/kWh)", "Low generation cost (~₹2.25/kWh — dated syllabus figure)")
    ok += rep("renewable-energy-site/m3-1.html",
        "High capital cost (~₹3.5 crore/MW)", "High capital cost (~₹3.5 crore/MW — dated syllabus figure)")
    ok += rep("renewable-energy-site/m1-3.html",
        "MW-scale (up to ~6 MW).", "MW-scale (up to ~6 MW in the textbook). " + V)

    # ---------- 3.2 Industrial Safety ----------
    ok += rep("industrial-safety-site/m1-1.html",
        "Where accidents come from: accident data shows the large majority arise from unsafe acts (~60%) and a further large share from unsafe working conditions (~38%), with the small remainder from environmental and personal factors.",
        "Where accidents come from: the Heinrich theory attributes 88% of accidents to unsafe acts, 10% to unsafe conditions and 2% to unavoidable causes. Cite the theory explicitly rather than presenting these as measured site data. " + V)
    ok += rep("industrial-safety-site/m2-1.html",
        "About <b>0–40% of total accidents</b> can be prevented or controlled by proper PPE use. ", "")
    ok += rep("industrial-safety-site/m2-1.html",
        "<b>Foot</b> injuries are 5% of disabling workplace injuries; workers not wearing safety shoes account for 75% of occupational foot injuries. <b>Hand/finger</b> injuries are 18% of disabling injuries and ~25% of industrial accidents.",
        "US (OSHA/BLS) figures often quoted in PPE training: foot injuries about 5% of disabling injuries, 75% of foot injuries involving footwear not worn; hand/finger injuries about 18% of disabling injuries. " + V + " (source and country — check against your textbook)")
    ok += rep("industrial-safety-site/m2-1.html",
        "noise over 85 dB causes loss; protection required at 90 dB",
        "OSHA: 85 dB(A) is the 8-hour action level and 90 dB(A) is the permissible exposure limit — both figures describe the same standard")
    ok += rep("industrial-safety-site/m2-1.html",
        "1910.132 general requirements: adequate protection, safe design, reasonably com",
        "1910.132 general requirements: adequate protection, safe design, reasonably com")  # no-op marker
    ok += rep("industrial-safety-site/m2-1.html",
        "OSHA 29 CFR 1910",
        "OSHA 29 CFR 1910 (US figures; check the BIS standards specified in your KTU syllabus " + V + ")")

    # m3-2 standards table
    ok += rep("industrial-safety-site/m3-2.html",
        "<b>IS 4014 (Parts 1 &amp; 2)</b></td><td>Code of practice for laying and safe use of ladders — wood and aluminium alloy.",
        "<b>IS 4014</b></td><td>Code of practice for steel tubular scaffolding (not a ladder code).")
    ok += rep("industrial-safety-site/m3-2.html",
        "<b>IS 11375 / IS 11592</b></td><td>Safety code for conveyors and material-handling plant used on site.",
        "<b>IS 11592</b></td><td>Selection and design of belt conveyors — code of practice. IS 11375 is not a conveyor safety code " + V + ".")
    ok += rep("industrial-safety-site/m3-2.html",
        "<b>IS 3766</b></td><td>Specification for safety requirements in the erection of concrete structures (formwork, falsework, loads).",
        "<b>IS 3766</b></td><td>Safety requirements in formwork/falsework " + V + " (verify the title against the BIS catalogue).")
    ok += rep("industrial-safety-site/m3-2.html",
        "<b>National Building Code (NBC) Part 9</b></td><td>Fire &amp; life safety, and the construction-site safety / temporary works provisions referenced across the code.",
        "<b>NBC Part 4 (Fire &amp; life safety)</b></td><td>Fire and life safety. Construction management, practices and safety is Part 7; Part 9 is plumbing services. " + V + " (confirm the NBC edition in your syllabus)")
    ok += rep("industrial-safety-site/m3-2.html",
        "ladders <b>IS 4014</b>", "ladders <b>IS 3696 (Part 2)</b>")
    ok += rep("industrial-safety-site/m3-2.html",
        "<tr><td><b>Factories Act 1948 (relevant sections)</b></td><td>General duties and site-safety obligations the IS codes implement.</td></tr>",
        "<tr><td><b>Factories Act 1948 (relevant sections)</b></td><td>General duties and site-safety obligations the IS codes implement.</td></tr>\n            <tr><td><b>Building and Other Construction Workers (BOCW) Act 1996</b></td><td>The main construction-safety law; know it alongside the Act for exams.</td></tr>")
    ok += rep("industrial-safety-site/m3-2.html",
        "      </div>\n      <div class=\"def\"><b>How to use this in the exam:</b>",
        "      </div>\n      <div class=\"def\"><b>Current law:</b> the Factories Act 1948 and the BOCW Act 1996 are now subsumed into the Occupational Safety, Health and Working Conditions (OSH) Code, 2020 (in force 21 November 2025). KTU syllabi and past papers may still refer to the Acts, so know both. Existing licences and state rules continue during the transition.</div>\n      <div class=\"def\"><b>How to use this in the exam:</b>")

    # ---------- 3.4 Ethical Hacking ----------
    ok += rep("ethical-hacking-site/module-1.html",
        "<h2>The Hacking Kill Chain</h2>", "<h2>Phases of Hacking (Ethical Hacking Cycle)</h2>")
    ok += rep("ethical-hacking-site/module-1.html",
        "<h2>OWASP Top 10 (2021)</h2>",
        "<h2>OWASP Top 10 (2021)</h2>\n      <p class=\"dcap\">A newer edition may exist; the edition named in your KTU syllabus governs the exam. " + V + "</p>")
    ok += nth_heading("ethical-hacking-site/module-2.html",
                      "Footprinting Techniques, Step by Step", 2,
                      "Footprinting &amp; Scanning — Exam Checklist")

    # ---------- 3.5 Machine Learning ----------
    ok += nth_heading("machine-learning-site/module-5.html", "Bias–Variance Decomposition", 2,
                      "Bias–Variance — Quick Recap")
    ok += nth_heading("machine-learning-site/module-5.html", "Cross-Validation", 2,
                      "Cross-Validation — Quick Recap")
    ok += nth_heading("machine-learning-site/module-5.html", "Ensemble Methods", 2,
                      "Ensemble Methods — Quick Recap")
    ok += rep("machine-learning-site/solved-papers.html",
        '<details class="ans"><summary>Answer</summary><div class="ans-body">\n<p>The given pmf counts the number of <strong>failures before the first success</strong>',
        '<details class="ans"><summary>Answer</summary><div class="ans-body">\n<p><b>Note:</b> the pmf as printed does not normalise over x = 1,2,3,…; both readings are covered below. ' + V + '</p>\n<p>The given pmf counts the number of <strong>failures before the first success</strong>')

    print("section 3 replacements applied:", ok)

if __name__ == "__main__":
    main()
