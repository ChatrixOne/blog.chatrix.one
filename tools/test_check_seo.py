#!/usr/bin/env python3
"""Tests for check_seo.py: a good page passes, each old bug is caught."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_seo as c  # noqa: E402

URL = c.BASE + "posts/x/"
GOOD = f"""<html lang=bg><head><title>Чат | Chatrix.One</title>
<meta name=description content="Български текст"><meta property="og:title" content="Чат">
<meta property="og:description" content="Български текст"><meta property="og:url" content="{URL}">
<meta property="og:image" content="{c.BASE}a.jpg"><link rel=canonical href={URL}>
<link rel=alternate hreflang=bg href={URL}><link rel=alternate hreflang=en href={c.BASE}en/posts/x/>
<script type=application/ld+json>{{"url":"{URL}","headline":"Чат"}}</script></head></html>"""


def sitemap(code):
    return (f'<urlset xmlns="{c.SM[1:-1]}" xmlns:xhtml="{c.XHTML[1:-1]}"><url><loc>{URL}</loc>'
            f'<xhtml:link rel="alternate" hreflang="{code}" href="{URL}"/></url></urlset>')


class CheckSeo(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "a.jpg").write_bytes(b"x")

    def problems(self, old="", new=""):
        self.assertIn(old, GOOD)
        return c.check_page(GOOD.replace(old, new) if old else GOOD, URL, self.root)

    def test_good_page(self):
        self.assertEqual(self.problems(), [])

    def test_bad_pages(self):
        for old, new in [
            ("Български текст", "English text"),
            ("a.jpg", "logo.svg"),
            ("a.jpg", "missing.jpg"),
            (f"canonical href={URL}", f"canonical href={c.BASE}"),
            (f"hreflang=en href={c.BASE}en/posts/x/", f"hreflang=en href={URL}"),
            ('"headline":"Чат"}', '"headline":"Чат"'),
            ('property="og:title"', 'property="x"'),
        ]:
            with self.subTest(new):
                self.assertTrue(self.problems(old, new))

    def test_sitemap_language(self):
        self.assertEqual(c.check_sitemap(sitemap("bg")), [])
        self.assertTrue(c.check_sitemap(sitemap("en-us")))

    def test_one_spelling_per_tag(self):
        inline = '---\ntags: ["xmpp", "chat"]\n---\n'
        block = '---\ntags:\n  - {}\n---\n'
        self.assertEqual(c.check_terms([inline, block.format("xmpp")]), [])
        self.assertEqual(len(c.check_terms([inline, block.format("XMPP")])), 1)
        self.assertEqual(len(c.check_terms([inline, inline.replace("chat", "Chat")])), 1)


if __name__ == "__main__":
    unittest.main()
