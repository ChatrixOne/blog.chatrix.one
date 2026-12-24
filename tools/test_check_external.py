#!/usr/bin/env python3
"""Tests for check_external.py: python3 -I tools/test_check_external.py"""
import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "check_external", Path(__file__).with_name("check_external.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class External(unittest.TestCase):
    def test_finds_loaded_files(self):
        for html in (
            '<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/x.js"></script>',
            '<script src=//cdn.example/x.js></script>',
            '<link rel="stylesheet" href="https://fonts.example/a.css">',
            '<img srcset="/a.png 1x, https://img.example/b.png 2x">',
            '<p style="background:url(https://img.example/b.png)">',
            '<iframe src="https://blog.chatrix.one.evil.example/"></iframe>',
        ):
            self.assertEqual(len(m.check_html(html)), 1, html)
        self.assertEqual(len(m.check_css("@import '//x.example/a.css';")), 1)

    def test_leaves_the_rest(self):
        for html in (
            '<a href="https://example.org/">link</a>',
            '<link rel="canonical" href="https://example.org/">',
            '<script src="/js/blog.js"></script>',
            '<img src="https://blog.chatrix.one/a.svg">',
            '<iframe src="https://www.youtube-nocookie.com/embed/x"></iframe>',
        ):
            self.assertEqual(m.check_html(html), [], html)

    def test_formula_needs_mathjax(self):
        formula = r"<p>$x = \sqrt{2}$</p>"
        self.assertEqual(len(m.check_html(formula)), 1)
        self.assertEqual(len(m.check_html("<p>$$ x = 2 $$</p>")), 1)
        self.assertEqual(m.check_html(
            formula + '<script src="/js/mathjax-3.2.2/a.js"></script>'), [])
        self.assertEqual(m.check_html(r"<code>awk '$7 \n $1'</code>"), [])
        self.assertEqual(m.check_html("<p>It costs $5, not $10.</p>"), [])


if __name__ == "__main__":
    unittest.main()
