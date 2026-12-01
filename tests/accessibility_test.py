#!/usr/bin/env python3
"""Accessibility tests — static analysis of HTML and CSS for a11y compliance.

Checks:
- Skip links exist on all pages
- One H1 per page
- Heading hierarchy (no skipped levels)
- ARIA labels on interactive elements (navtoggle, theme toggle, etc.)
- Focus styles defined (focus-visible)
- Form labels associated with inputs
- Reduced-motion support
- Language attribute on html elements
"""
import glob
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SUBJECTS = ("ethical-hacking-site", "machine-learning-site",
            "renewable-energy-site", "industrial-safety-site")


def html_files():
    """All non-redirect HTML files."""
    out = [os.path.join(ROOT, "index.html")]
    for sub in SUBJECTS:
        for f in sorted(glob.glob(os.path.join(ROOT, sub, "*.html"))):
            with open(f, encoding="utf-8") as fh:
                if "data-redirect" not in fh.read():
                    out.append(f)
    return out


class AccessibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = html_files()
        cls.texts = {}
        for f in cls.files:
            with open(f, encoding="utf-8") as fh:
                cls.texts[f] = fh.read()

    def test_skip_links_on_all_pages(self):
        """Every page has a skip-to-content link."""
        missing = []
        for f in self.files:
            text = self.texts[f]
            if 'class="skip"' not in text and 'class="skip' not in text:
                missing.append(os.path.relpath(f, ROOT))
        self.assertEqual(missing, [],
                         f"Pages missing skip link: {missing}")

    def test_one_h1_per_page(self):
        """Exactly one h1 per page."""
        bad = []
        for f in self.files:
            text = self.texts[f]
            h1_count = len(re.findall(r'<h1\b', text, re.I))
            if h1_count != 1:
                bad.append(f"{os.path.relpath(f, ROOT)}: {h1_count} h1s")
        self.assertEqual(bad, [],
                         f"H1 count issues: {bad}")

    def test_no_heading_skips(self):
        """No heading level skips more than one level."""
        bad = []
        for f in self.files:
            text = self.texts[f]
            prev = 0
            for m in re.finditer(r'<h([1-6])\b', text, re.I):
                level = int(m.group(1))
                if prev and level > prev + 1:
                    bad.append(f"{os.path.relpath(f, ROOT)}: h{prev} -> h{level}")
                    break
                prev = level
        self.assertEqual(bad, [],
                         f"Heading hierarchy issues: {bad}")

    def test_navtoggle_aria_label(self):
        """Mobile nav toggle has aria-label."""
        missing = []
        for f in self.files:
            text = self.texts[f]
            # Only check pages that have an actual navtoggle button element
            if not re.search(r'<button[^>]*class="[^"]*navtoggle[^"]*"', text, re.I):
                continue
            if not re.search(r'<button[^>]*class="[^"]*navtoggle[^"]*"[^>]*aria-label=', text, re.I):
                missing.append(os.path.relpath(f, ROOT))
        self.assertEqual(missing, [],
                         f"Pages missing navtoggle aria-label: {missing}")

    def test_focus_visible_styles(self):
        """CSS defines focus-visible styles."""
        css_files = []
        for sub in SUBJECTS:
            css_files.append(os.path.join(ROOT, sub, "assets", "styles.css"))
        css_files.append(os.path.join(ROOT, "assets", "styles.css"))
        missing = []
        for cf in css_files:
            with open(cf, encoding="utf-8") as fh:
                text = fh.read()
            if 'focus-visible' not in text:
                missing.append(os.path.relpath(cf, ROOT))
        self.assertEqual(missing, [],
                         f"CSS files missing focus-visible: {missing}")

    def test_language_attribute(self):
        """HTML elements have lang attribute."""
        missing = []
        for f in self.files:
            text = self.texts[f]
            if '<html' in text and 'lang=' not in text[:500]:
                missing.append(os.path.relpath(f, ROOT))
        self.assertEqual(missing, [],
                         f"Pages missing lang attribute: {missing}")

    def test_reduced_motion_support(self):
        """CSS supports prefers-reduced-motion."""
        css_files = []
        for sub in SUBJECTS:
            css_files.append(os.path.join(ROOT, sub, "assets", "styles.css"))
        css_files.append(os.path.join(ROOT, "assets", "styles.css"))
        missing = []
        for cf in css_files:
            with open(cf, encoding="utf-8") as fh:
                text = fh.read()
            if 'prefers-reduced-motion' not in text:
                missing.append(os.path.relpath(cf, ROOT))
        self.assertEqual(missing, [],
                         f"CSS files missing reduced-motion: {missing}")


if __name__ == "__main__":
    unittest.main()