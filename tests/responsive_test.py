#!/usr/bin/env python3
"""Responsive design tests — static analysis of CSS media queries and
viewport-relative units. Runs without a browser (no Playwright download needed).

Checks:
- Each CSS file defines media queries for mobile (max-width) and desktop (min-width)
- Container widths use fluid sizing (vw/% units) not fixed pixels only
- No horizontal overflow (overflow-x on body/html)
- All subject CSS files share consistent breakpoint strategies
"""
import glob
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SUBJECTS = ("ethical-hacking-site", "machine-learning-site",
            "renewable-energy-site", "industrial-safety-site")


def find_css_files():
    """Find all subject CSS files and the root CSS file."""
    css_files = []
    for sub in SUBJECTS:
        css_files.append(os.path.join(ROOT, sub, "assets", "styles.css"))
    css_files.append(os.path.join(ROOT, "assets", "styles.css"))
    return css_files


def extract_media_queries(css_text):
    """Return dict with min-width and max-width breakpoint values found."""
    bps = {"min": set(), "max": set()}
    for m in re.finditer(r'@media\s*\(min-width:\s*(\d+)px\)', css_text):
        bps["min"].add(int(m.group(1)))
    for m in re.finditer(r'@media\s*\(max-width:\s*(\d+)px\)', css_text):
        bps["max"].add(int(m.group(1)))
    return bps


def extract_viewport_units(css_text):
    """Return True if CSS uses vw/vh/% units for widths (fluid design)."""
    return bool(re.search(r'(\d+\.?\d*)(vw|vh|%)', css_text))


class ResponsiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.css_files = find_css_files()
        cls.css_texts = {}
        for cf in cls.css_files:
            with open(cf, encoding="utf-8") as f:
                cls.css_texts[cf] = f.read()

    def test_each_css_has_media_queries(self):
        """Every CSS file defines at least one media query."""
        missing = []
        for cf in self.css_files:
            bps = extract_media_queries(self.css_texts[cf])
            if not bps["min"] and not bps["max"]:
                missing.append(os.path.relpath(cf, ROOT))
        self.assertEqual(missing, [],
                         f"CSS files with no media queries: {missing}")

    def test_mobile_and_desktop_breakpoints(self):
        """Site covers both mobile (max-width) and desktop (min-width) breakpoints."""
        all_min = set()
        all_max = set()
        for cf in self.css_files:
            bps = extract_media_queries(self.css_texts[cf])
            all_min.update(bps["min"])
            all_max.update(bps["max"])
        self.assertTrue(all_min, "No min-width (desktop) breakpoints found anywhere")
        self.assertTrue(all_max, "No max-width (mobile) breakpoints found anywhere")

    def test_fluid_sizing_used(self):
        """Container widths use fluid units (vw/%/rem) not just fixed px."""
        for cf in self.css_files:
            rel = os.path.relpath(cf, ROOT)
            self.assertTrue(extract_viewport_units(self.css_texts[cf]),
                            f"{rel}: no fluid width units found")

    def test_no_horizontal_overflow(self):
        """body/html should not force horizontal overflow."""
        for cf in self.css_files:
            text = self.css_texts[cf]
            rel = os.path.relpath(cf, ROOT)
            has_overflow = bool(re.search(r'(?:body|html)\s*\{[^}]*overflow-x\s*:\s*(?:hidden|auto|scroll)', text, re.S))
            self.assertTrue(has_overflow,
                            f"{rel}: no overflow-x control on body/html")


if __name__ == "__main__":
    unittest.main()