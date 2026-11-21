#!/usr/bin/env python3
"""Section 3 follow-up: exact-string replacements missed on the first pass."""
import os
ROOT = os.path.dirname(os.path.abspath(__file__))
V = '<span class="verify">verify</span>'

def rep(path, old, new):
    p = os.path.join(ROOT, path)
    s = open(p).read()
    if old not in s:
        print("  MISSING", path, repr(old[:60]))
        return 0
    open(p, "w").write(s.replace(old, new, 1))
    return 1

ok = 0
ok += rep("renewable-energy-site/m2-2.html",
 "its pull is ~<b>2.33× stronger</b> than the Sun's",
 "its tidal pull is ~<b>2.2× stronger</b> than the Sun's")
ok += rep("renewable-energy-site/m3-1.html",
 "Area A = π(6)² ≈ 113 m². Ideal power P = ½·ρ·A·V³ = ½·1.2·113·216 ≈ 14,635 W. With Cₚ=0.35 → usable ≈ <b>5,122 W (~5.1 kW)</b>.",
 "Area A = π(6)² = 113.10 m², rounded to 113 m² in the syllabus working. Ideal power P = ½·ρ·A·V³ = ½·1.2·113·216 ≈ 14,635 W (14,657 W using 113.10 m²). With Cₚ = 0.35 → usable ≈ <b>5,122 W (5,130 W with the exact area)</b>.")
ok += rep("renewable-energy-site/m3-1.html",
 "High average wind velocity: <b>6–30 m/s</b> year-round.",
 "Adequate mean wind speed (typically about 5–6 m/s or more, with cut-in and cut-out speeds within the turbine's design range) " + V + ".")
ok += rep("industrial-safety-site/m1-1.html",
 "accident data shows the large majority arise from <b>unsafe acts</b> (~60%) and a further large share from <b>unsafe working conditions</b> (~38%), with the small remainder from environmental and personal factors.",
 "the Heinrich theory attributes 88% of accidents to unsafe acts, 10% to unsafe conditions and 2% to unavoidable causes. Cite the theory explicitly rather than presenting these as measured site data. " + V)
ok += rep("industrial-safety-site/m2-1.html",
 "About <b>0–40% of total accidents</b>\n      can be prevented or controlled by proper PPE use. ", "")
ok += rep("industrial-safety-site/m2-1.html",
 "<b>Foot</b> injuries are 5% of disabling workplace injuries; workers not wearing safety shoes account for 75% of occupational foot\n        injuries. <b>Hand/finger</b> injuries are 18% of disabling injuries and ~25% of industrial accidents.",
 "US (OSHA/BLS) figures often quoted in PPE training: foot injuries about 5% of disabling injuries, 75% of foot injuries involving footwear not worn; hand/finger injuries about 18% of disabling injuries. " + V + " (source and country — check against your textbook)")
ok += rep("industrial-safety-site/m2-1.html",
 "<b>Standards (from source — OSHA 29 CFR):</b>",
 "<b>Standards (from source — OSHA 29 CFR, US):</b> check the BIS standards named in your KTU syllabus " + V + ". ")
ok += rep("machine-learning-site/module-5.html", "<h2>Cross-Validation</h2>", "<h2>Cross-Validation — Quick Recap</h2>")
ok += rep("machine-learning-site/module-5.html", "<h2>Ensemble Methods</h2>", "<h2>Ensemble Methods — Quick Recap</h2>")
print("additional replacements", ok)
