#!/usr/bin/env python3
"""Acceptance tests for the regenerated search index (round 3, item 4)."""
import glob
import html
import os
import random
import re
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import build_search_index as bsi  # noqa: E402

QUESTION_PAGES = ("question-bank.html", "solved-papers.html", "papers.html")


def strip(markup):
    text = re.sub(r"<[^>]+>", " ", markup)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


class SearchIndexTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = bsi.build_index(ROOT)
        cls.records = bsi.flatten(cls.payload)

    def test_every_record_has_a_real_anchor(self):
        bad = [r["u"] for r in self.records if "#" not in r["u"]]
        self.assertEqual(bad, [], "no record may open at the top of a page")

    def test_no_boilerplate_at_record_tails(self):
        bad = [r["u"] for r in self.records if "Study Notes ·" in r["x"] or "Home · Exam Guide" in r["x"]]
        self.assertEqual(bad, [])

    def test_every_h2_has_a_stable_id(self):
        bad = []
        for folder in bsi.SUBJECTS:
            d = os.path.join(ROOT, folder)
            for fn in sorted(os.listdir(d)):
                if not fn.endswith(".html") or fn == "index.html":
                    continue
                src = open(os.path.join(d, fn), encoding="utf-8").read()
                if "data-redirect" in src:
                    continue
                doc = bsi.clean_markup(src)
                bad.extend(f"{folder}/{fn}" for m in re.finditer(r"<h2[^>]*>", doc)
                           if not bsi.id_of(m.group(0)))
        self.assertEqual(sorted(set(bad)), [], "h2 without id blocks the search index")

    def test_question_pages_index_questions_not_paper_sections(self):
        bad = [r["u"] for r in self.records
               if r["u"].split("/")[-1].split("#")[0] in QUESTION_PAGES
               and "#sec-" in r["u"]]
        self.assertEqual(bad, [])

    def test_intro_is_indexed(self):
        urls = [r["u"] for r in self.records]
        self.assertIn("ethical-hacking-site/module-1.html#main", urls)

    def test_tail_phrases_of_long_answers_are_searchable(self):
        src = open(os.path.join(ROOT, "machine-learning-site/solved-papers.html"), encoding="utf-8").read()
        blocks = re.findall(r'<section class="q" id="[^"]+">(.*?)</section>', src, re.S)
        long_blocks = [strip(s) for s in blocks if len(strip(s)) > 2500]
        self.assertGreaterEqual(len(long_blocks), 10)
        random.Random(7).shuffle(long_blocks)
        corpus = "\n".join(r["x"] for r in self.records)
        for text in long_blocks[:10]:
            phrase = " ".join(text.split()[-12:])
            self.assertIn(phrase[:60], corpus, "tail of a long answer is not searchable")

    def test_index_stays_under_1_5_mb(self):
        payload = bsi.build_index(ROOT)
        import json
        size = len(json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode())
        self.assertLess(size, 1_550_000, f"index is {size} bytes")

    def test_check_flag_passes_on_committed_index(self):
        result = subprocess.run([sys.executable, os.path.join(ROOT, "build_search_index.py"), "--check"],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_legacy_ise_questions_indexed(self):
        """Legacy Industrial Safety papers.html questions are indexed."""
        urls = [r["u"] for r in self.records]
        for qid in ("iq1", "iq2", "iq3", "iq4"):
            self.assertIn(f"industrial-safety-site/papers.html#{qid}", urls,
                          f"legacy ISE question {qid} not indexed")

    def test_legacy_res_questions_indexed(self):
        """Legacy Renewable Energy papers.html questions are indexed."""
        urls = [r["u"] for r in self.records]
        for qid in ("rq1", "rq2", "rq3", "rq4"):
            self.assertIn(f"renewable-energy-site/papers.html#{qid}", urls,
                          f"legacy RES question {qid} not indexed")

    def test_legacy_ise_question_text_searchable(self):
        """ISE legacy question text is searchable."""
        corpus = "\n".join(r["x"] for r in self.records)
        self.assertIn("Differentiate unsafe act", corpus,
                      "ISE iq1 question text not searchable")
        self.assertIn("safety committee", corpus,
                      "ISE iq2 question text not searchable")

    def test_legacy_res_question_text_searchable(self):
        """RES legacy question text is searchable."""
        corpus = "\n".join(r["x"] for r in self.records)
        self.assertIn("non-conventional energy sources", corpus,
                      "RES rq1 question text not searchable")
        self.assertIn("flat plate collectors", corpus,
                      "RES rq2 question text not searchable")

    def test_legacy_ise_answer_text_searchable(self):
        """ISE legacy answer text is searchable."""
        corpus = "\n".join(r["x"] for r in self.records)
        self.assertIn("Unsafe act", corpus,
                      "ISE iq1 answer text not searchable")
        self.assertIn("Unsafe condition", corpus,
                      "ISE iq2 answer text not searchable")

    def test_legacy_res_answer_text_searchable(self):
        """RES legacy answer text is searchable."""
        corpus = "\n".join(r["x"] for r in self.records)
        self.assertIn("Solar", corpus,
                      "RES rq1 answer text not searchable")
        self.assertIn("concentrator", corpus,
                      "RES rq2 answer text not searchable")


if __name__ == "__main__":
    unittest.main()
