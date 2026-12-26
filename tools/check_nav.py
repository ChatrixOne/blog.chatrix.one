#!/usr/bin/env python3
"""Check that readers can find their way in the built site.

    hugo --minify && python3 -I tools/check_nav.py [public]

Found once, checked always: tags that were no links, every tag page titled
"Blog", English dates on Bulgarian pages, pinned posts without the label on
the home page. Also: no link inside a link (browsers tear the card apart),
links in the contents lead to a section, no post recommends itself, every
page links to its RSS feed, and wrong addresses get our own 404 page.
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

VOID = {"img", "br", "hr", "input", "meta", "link", "source", "wbr", "col", "area", "embed", "track"}
EN_DATE = re.compile(r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) \d{1,2}, \d{4}\b")


class Page(HTMLParser):
    """Collects links with the classes around them, ids, h1, tags and dates."""

    def __init__(self):
        super().__init__()
        self.stack, self.links, self.ids = [], [], set()
        self.nested, self.h1, self.plain_tags, self.dates = 0, "", 0, []
        self.pinned = self.badges = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get("class") or "").split()
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "a":
            self.nested += any(t == "a" for t, _ in self.stack)
            around = {c for _, cs in self.stack for c in cs} | set(cls)
            self.links.append((a.get("href") or "", around))
        elif "post-tag" in cls:
            self.plain_tags += 1
        self.pinned += "is-pinned" in cls
        self.badges += "post-pinned-badge" in cls
        if tag not in VOID:
            self.stack.append((tag, cls))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if any(t == "h1" for t, _ in self.stack):
            self.h1 += data
        if any(t == "time" or "post-related-date" in c or "footer-bottom" in c for t, c in self.stack):
            self.dates.append(data)


def check(html, url, exists):
    """Problems of one page. url: its path; exists(path): is there such a page?"""
    p = Page()
    p.feed(html)
    out = []
    if p.nested:
        out.append(f"{p.nested} links inside a link")
    if p.plain_tags:
        out.append(f"{p.plain_tags} tags are not links")
    if p.pinned != p.badges:
        out.append(f"{p.pinned} pinned posts, {p.badges} labels")
    for href, around in p.links:
        link = urlsplit(href)
        path = unquote(link.path)
        if "post-tag" in around and not exists(path):
            out.append(f"tag leads nowhere: {path}")
        if "post-toc" in around and unquote(link.fragment) not in p.ids:
            out.append(f"contents lead nowhere: #{unquote(link.fragment)}")
        if "post-related-card" in around and path == url:
            out.append("recommends itself")
    feed = "/en/index.xml" if url.startswith("/en/") else "/index.xml"
    if not any(urlsplit(h).path == feed for h, _ in p.links):
        out.append("no link to the RSS feed")
    if url == "/404.html" and not {"/", "/en/"} <= {h for h, around in p.links if "not-found" in around}:
        out.append("does not lead to the blog in both languages")
    if re.match(r"/(en/)?tags/(?!page/)[^/]+/", url) and not p.h1.strip().startswith("#"):
        out.append(f"tag page without the tag's name: {p.h1.strip()!r}")
    if not url.startswith("/en/"):
        out += [f"English date: {m[0]}" for d in p.dates if (m := EN_DATE.search(d))]
    return out


def main(root):
    root = Path(root)
    pages = sorted(root.rglob("index.html"))
    if not pages:
        sys.exit(f"no pages in {root}: build the site first")
    pages.append(root / "404.html")  # missing: stops here with an error

    def exists(path):
        return (root / path.strip("/") / "index.html").is_file()

    bad = 0
    for f in pages:
        html = f.read_text(encoding="utf-8")
        if re.search(r'http-equiv="?refresh', html):  # redirect page made by Hugo
            continue
        rel = f.parent.relative_to(root).as_posix()
        url = "/404.html" if f.name == "404.html" else "/" if rel == "." else f"/{rel}/"
        for problem in check(html, url, exists):
            print(f"{url}: {problem}")
            bad += 1
    print(f"{len(pages)} pages checked, {bad} problems")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "public"))
