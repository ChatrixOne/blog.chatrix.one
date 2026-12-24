#!/usr/bin/env python3
"""Fail when a page of the built site loads something from another server.

    hugo --minify && python3 -I tools/check_external.py [public]

Every such file tells another company the visitor's IP address. Found once,
checked always: MathJax came from cdn.jsdelivr.net on every page, and a post
with formulas but without "math: true" shows them as raw text.
Links the reader has to click are fine and are not checked.
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

OWN = "blog.chatrix.one"
# Decided exceptions: host -> why
ALLOWED = {
    "www.youtube-nocookie.com": "videos in the degoogle post",
    "data.xmpp.net": "live rating badge of XMPP Providers",
}
ATTRS = {"script": ["src"], "img": ["src", "srcset"], "iframe": ["src"],
         "video": ["src", "poster"], "audio": ["src"], "embed": ["src"],
         "source": ["src", "srcset"], "object": ["data"], "link": ["href"]}
LOADING_RELS = {"stylesheet", "icon", "preload", "modulepreload", "prefetch",
                "preconnect", "dns-prefetch", "apple-touch-icon", "manifest"}
URL = re.compile(r"(?:https?:)?//[^\s,\"')]+", re.I)
CSS = re.compile(r"(?:url\(|@import)\s*[\"']?((?:https?:)?//[^\"')\s]+)", re.I)
FORMULA = re.compile(r"\$\$[^$]+\$\$|\$[^$\n]*\\[a-z]+[^$\n]*\$")


class Page(HTMLParser):
    """Collects loaded addresses and the text outside code blocks."""

    def __init__(self):
        super().__init__()
        self.urls, self.text, self.skip, self.mathjax = [], [], 0, False

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if tag in ("code", "pre", "script", "style"):
            self.skip += 1
        if tag == "script" and "/js/mathjax" in a.get("src", ""):
            self.mathjax = True
        if tag == "link" and not LOADING_RELS & set(a.get("rel", "").lower().split()):
            return
        for name in ATTRS.get(tag, []):
            self.urls += URL.findall(a.get(name, ""))
        self.urls += CSS.findall(a.get("style", ""))

    def handle_endtag(self, tag):
        if tag in ("code", "pre", "script", "style") and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.text.append(data)


def outside(urls):
    hosts = {(urlsplit(u).hostname or "?", u) for u in urls}
    return sorted(u for h, u in hosts if h != OWN and h not in ALLOWED)


def check_html(html):
    page = Page()
    page.feed(html)
    page.close()
    found = [f"loads {u}" for u in outside(page.urls)]
    if FORMULA.search("".join(page.text)) and not page.mathjax:
        found.append('has a formula but no "math: true" in the front matter')
    return found


def check_css(css):
    return [f"loads {u}" for u in outside(CSS.findall(css))]


def main(argv):
    root = Path(argv[0] if argv else "public")
    pages = sorted(root.rglob("*.html"))
    if not pages:
        print(f"{root}: no built pages, run hugo first")
        return 2
    bad = 0
    for path in pages + sorted(root.rglob("*.css")):
        check = check_css if path.suffix == ".css" else check_html
        for problem in check(path.read_text(encoding="utf-8")):
            print(f"{path.relative_to(root)}: {problem}")
            bad += 1
    print(f"{len(pages)} pages checked, {bad} problems")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
