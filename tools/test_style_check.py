#!/usr/bin/env python3
"""Tests for style_check.py. Run: python3 -I tools/test_style_check.py"""
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from style_check import check_text  # noqa: E402


def msgs(text):
    return [m for _, m in check_text(text)]


class StyleCheck(unittest.TestCase):
    def test_clean_text_passes(self):
        self.assertEqual(check_text('Plain text - with "quotes" and it\'s fine...'), [])

    def test_em_dash_found_with_line_number(self):
        self.assertEqual(check_text("ok\nbad \u2014 here"), [(2, "em dash, use ' - ' or rewrite")])

    def test_curly_quotes_and_ellipsis(self):
        self.assertEqual(len(msgs("\u201cHi\u201d \u2026")), 3)

    def test_hidden_characters(self):
        self.assertEqual(msgs("a\u200bb"), ["zero-width space"])
        self.assertEqual(msgs("a\u00a0b"), ["non-breaking space"])

    def test_emoji(self):
        self.assertEqual(msgs("Done \U0001F680"), ["emoji"])

    def test_phrase_any_case_both_languages(self):
        self.assertEqual(msgs("Let's Dive Into it"), ['stock phrase "dive into"'])
        self.assertEqual(msgs("В заключение, това е"), ['stock phrase "в заключение"'])

    def test_code_is_skipped(self):
        text = "```bash\necho \u2014 \U0001F680\n```\nuse `a\u2014b` here"
        self.assertEqual(check_text(text), [])

    def test_unclosed_code_block_skips_rest(self):
        self.assertEqual(check_text("```\n\u2014"), [])

    def test_opt_out(self):
        self.assertEqual(check_text("React with \U0001F600 <!-- style-ok -->"), [])

    def test_random_input_never_crashes(self):
        rnd = random.Random(7)
        pool = "ab `\n-\u2014\U0001F600~\u200b\u201cdelve"
        for _ in range(3000):
            check_text("".join(rnd.choice(pool) for _ in range(rnd.randint(0, 200))))


if __name__ == "__main__":
    unittest.main()
