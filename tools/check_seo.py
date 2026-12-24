#!/usr/bin/env python3
"""Check what search engines and link previews read in the built site.

    hugo --minify && python3 -I tools/check_seo.py [public]

Found once, checked always: Bulgarian pages marked en-us in the sitemap,
an English description on the Bulgarian home page, posts without preview tags,
tags written both XMPP and xmpp (the tag page then changes address at random).
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

BASE = "https://blog.chatrix.one/"
CONTENT = Path(__file__).resolve().parent.parent / "content"
LANGS = {"bg": "", "en": "en/"}  # language -> folder of its pages
SM = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
XHTML = "{http://www.w3.org/1999/xhtml}"


class Head(HTMLParser):
    """Collects title, meta, link and JSON-LD of one page."""

    def __init__(self):
        super().__init__()
        self.titles, self.meta, self.links, self.ld = [], {}, [], []
        self._in = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta" and (key := a.get("name") or a.get("property")):
            self.meta.setdefault(key, []).append(a.get("content") or "")
        elif tag == "link":
            self.links.append(a)
        elif tag == "title":
            self._in = "title"
            self.titles.append("")
        elif tag == "script" and a.get("type") == "application/ld+json":
            self._in = "ld"
            self.ld.append("")

    def handle_endtag(self, tag):
        if tag in ("title", "script"):
            self._in = None

    def handle_data(self, data):
        if self._in == "title":
            self.titles[-1] += data
        elif self._in == "ld":
            self.ld[-1] += data


def parse(html):
    head = Head()
    head.feed(html)
    return head


def lang_of(url):
    return "en" if url.startswith(BASE + "en/") else "bg"


def check_page(html, url, root):
    """Problems of one page; url is its public address."""
    h, bad = parse(html), []
    for key in ("description", "og:title", "og:description", "og:image", "og:url"):
        values = h.meta.get(key, [])
        if len(values) != 1 or not values[0].strip():
            bad.append(f"{key}: expected one non-empty value, got {values}")
    if len([t for t in h.titles if t.strip()]) < 1:
        bad.append("no title")
    if lang_of(url) == "bg" and not re.search("[а-я]", "".join(h.meta.get("description", []))):
        bad.append("Bulgarian page with a description in another language")
    for image in h.meta.get("og:image", []):
        if image.lower().endswith(".svg"):
            bad.append(f"og:image is an SVG, previews do not show it: {image}")
        elif image.startswith(BASE) and not (root / image[len(BASE):]).is_file():
            bad.append(f"og:image does not exist: {image}")
    if "/posts/" not in url or url.endswith("/posts/"):
        return bad

    canonical = [a.get("href") for a in h.links if a.get("rel") == "canonical"]
    if canonical != [url]:
        bad.append(f"canonical is {canonical}, expected {url}")
    for a in h.links:
        code, href = a.get("hreflang"), a.get("href") or ""
        if code in LANGS and lang_of(href) != code:
            bad.append(f"hreflang {code} points to {href}")
    try:
        data = json.loads(h.ld[0]) if len(h.ld) == 1 else None
        if not isinstance(data, dict) or data.get("url") != url or not data.get("headline"):
            bad.append("JSON-LD missing or not about this page")
    except ValueError as e:
        bad.append(f"JSON-LD is not valid JSON: {e}")
    return bad


def check_sitemap(xml):
    bad = []
    for entry in ET.fromstring(xml).iter(SM + "url"):
        for link in entry.iter(XHTML + "link"):
            code, href = link.get("hreflang"), link.get("href", "")
            if code != lang_of(href):
                bad.append(f"sitemap marks {href} as {code}")
    return bad


def check_terms(posts):
    """Tags and categories of one language that differ only in letter case."""
    spellings = {}
    for text in posts:
        front = text.split("---", 2)[1] if text.startswith("---") else ""
        for key, block in re.findall(r"^(tags|categories):(.*(?:\n\s*-.*)*)", front, re.M):
            for quoted, plain in re.findall(r'"([^"]+)"|-[ \t]+([^"\n]+)', block):
                term = (quoted or plain).strip()
                spellings.setdefault((key, term.lower()), set()).add(term)
    return [f"{key} written in several ways: {', '.join(sorted(terms))}"
            for (key, _), terms in spellings.items() if len(terms) > 1]


def main(root):
    problems, posts = [], 0
    for lang, folder in LANGS.items():
        sources = sorted((CONTENT / lang / "posts").glob("*.md"))
        problems += [(f"content/{lang}", b)
                     for b in check_terms(p.read_text("utf-8") for p in sources)]
        sitemap = root / lang / "sitemap.xml"
        problems += [(str(sitemap), b) for b in check_sitemap(sitemap.read_text("utf-8"))]
        home = root / folder / "index.html"
        pages = [home] + sorted((root / folder / "posts").glob("*/index.html"))
        for page in pages:
            html = page.read_text("utf-8")
            if re.search(r"http-equiv=\"?refresh", html, re.I):
                continue  # alias page that only redirects
            url = BASE + page.parent.relative_to(root).as_posix().removeprefix(".") + "/"
            url = BASE if page.parent == root else url
            posts += page is not home
            problems += [(str(page), b) for b in check_page(html, url, root)]
    if "Sitemap: " + BASE + "sitemap.xml" not in (root / "robots.txt").read_text("utf-8"):
        problems.append(("robots.txt", "does not name the sitemap"))
    if posts < 10:
        problems.append((str(root), f"only {posts} posts found, is this a full build?"))
    for where, what in problems:
        print(f"{where}: {what}")
    print(f"{posts} posts checked, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else "public")))
