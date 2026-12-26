#!/usr/bin/env python3
"""Tests of check_nav.py: python3 -I tools/test_check_nav.py"""
import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("check_nav", Path(__file__).with_name("check_nav.py"))
nav = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nav)


def run(html, url="/", exists=lambda path: path == "/tags/xmpp/"):
    feed = "/en/index.xml" if url.startswith("/en/") else "/index.xml"
    return nav.check(html + f'<a href={feed}>RSS</a>', url, exists)


class CheckNav(unittest.TestCase):
    def test_good(self):
        self.assertEqual(run('<article class="post-card is-pinned"><img src=x><div class=post-pinned-badge>P</div>'
                             '<time>25.12.2026 г.</time><a class=post-tag href=/tags/xmpp/>xmpp</a>'
                             '<h2><a href=/posts/a/>A</a></h2></article>'), [])

    def test_problems(self):
        for part, url, html in (
            ("inside a link", "/", '<a href=/x/><b><a href=/y/>y</a></b></a>'),
            ("not links", "/", '<span class="post-tag">xmpp</span>'),
            ("leads nowhere", "/", '<a class="post-tag" href="/tags/no/">no</a>'),
            ("1 pinned posts, 0 labels", "/", '<article class="post-card is-pinned"></article>'),
            ("contents lead", "/", '<details class=post-toc><a href="#a">a</a></details><h2 id=b>b</h2>'),
            ("itself", "/posts/a/", '<a class=post-related-card href=/posts/a/>A</a>'),
            ("tag's name", "/en/tags/xmpp/", '<h1>Blog</h1>'),
            ("English date", "/posts/a/", '<time>Dec 25, 2026</time>'),
        ):
            with self.subTest(part):
                found = run(html, url)
                self.assertEqual(len(found), 1, found)
                self.assertIn(part, found[0])

    def test_encoded_links(self):
        self.assertEqual(run('<details class=post-toc><a href="#%D0%B0">а</a></details><h2 id="а">а</h2>'), [])

    def test_feed_of_the_language(self):
        self.assertEqual(nav.check("<a href=/index.xml>RSS</a>", "/en/", bool), ["no link to the RSS feed"])

    def test_not_found_page(self):
        both = '<div class=not-found><a href=/>1</a><a href=/en/>2</a></div>'
        self.assertEqual(run(both, "/404.html"), [])
        self.assertEqual(len(run(both.replace("/en/", "/"), "/404.html")), 1)

    def test_page_2_of_all_tags(self):
        self.assertEqual(run('<h1>Tags</h1>', "/en/tags/page/2/"), [])

    def test_english_date_on_english_page(self):
        self.assertEqual(run('<time>Dec 25, 2026</time>', "/en/"), [])


if __name__ == "__main__":
    unittest.main()
