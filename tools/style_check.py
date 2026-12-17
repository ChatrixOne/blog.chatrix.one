#!/usr/bin/env python3
"""Flag typography and stock phrases that make a post read as machine-written.

Usage:
  tools/style_check.py FILE.md [...]     check these files
  tools/style_check.py --changed REV     check posts changed since git REV

Checked: prose and front matter. Skipped: fenced code blocks and `inline code`.
A line that really needs one of these (a post about emoji, say) can end with
<!-- style-ok --> to skip it.
Exit 0 = clean, 1 = findings, 2 = usage or read error.
"""
import re
import subprocess
import sys

MAX_BYTES = 2_000_000  # a post is a few dozen KB; refuse anything absurd

CHARS = {
    "\u2014": "em dash, use ' - ' or rewrite",
    "\u2013": "en dash, use '-'",
    "\u201c": "curly quote, use \"",
    "\u201d": "curly quote, use \"",
    "\u201e": "low curly quote, use \"",
    "\u2018": "curly apostrophe, use '",
    "\u2019": "curly apostrophe, use '",
    "\u2026": "ellipsis character, use ...",
    "\u2192": "arrow character, use words or ->",
    "\u00a0": "non-breaking space",
    "\u200b": "zero-width space",
    "\u200c": "zero-width non-joiner",
    "\u200d": "zero-width joiner",
    "\u2060": "word joiner",
    "\ufeff": "byte order mark",
}

# Phrases that almost only appear in generated text. Lower case.
PHRASES = [
    "dive into", "dive in", "deep dive", "delve", "in today's", "in the ever",
    "in conclusion", "it's worth noting", "it is worth noting", "game-changer",
    "game changer", "seamless", "look no further", "embark on", "tapestry",
    "unlock the", "whether you're a", "navigating the", "the world of",
    "rest assured", "without further ado", "elevate your",
    # Bulgarian
    "в заключение", "нека се потопим", "струва си да се отбележи",
    "в днешния дигитален", "в днешно време",
]

EMOJI = re.compile("[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F2FF]")
INLINE_CODE = re.compile(r"`[^`\n]*`")
OPT_OUT = "<!-- style-ok -->"


def check_text(text):
    """Return a list of (line number, message) for one document."""
    found = []
    in_code = False
    for no, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith(("```", "~~~")):
            in_code = not in_code
            continue
        if in_code or line.rstrip().endswith(OPT_OUT):
            continue
        prose = INLINE_CODE.sub("", line)
        for ch, why in CHARS.items():
            if ch in prose:
                found.append((no, why))
        if EMOJI.search(prose):
            found.append((no, "emoji"))
        low = prose.lower()
        hits = [p for p in PHRASES if p in low]
        # "dive into" also contains "dive in": report only the longest match
        for p in hits:
            if not any(p != q and p in q for q in hits):
                found.append((no, f'stock phrase "{p}"'))
    return found


def changed_posts(rev):
    out = subprocess.run(
        ["git", "diff", "--name-only", "--diff-filter=AM", rev, "HEAD", "--", "content"],
        capture_output=True, text=True, timeout=60, check=True).stdout
    return [f for f in out.split() if f.endswith(".md")]


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    files = changed_posts(argv[1]) if argv[0] == "--changed" and len(argv) == 2 else argv
    bad = 0
    for path in files:
        try:
            with open(path, "rb") as f:
                raw = f.read(MAX_BYTES + 1)
            if len(raw) > MAX_BYTES:
                print(f"{path}: over {MAX_BYTES} bytes, not checked")
                return 2
            text = raw.decode("utf-8")
        except (OSError, UnicodeDecodeError) as e:
            print(f"{path}: {e}")
            return 2
        for no, why in check_text(text):
            print(f"{path}:{no}: {why}")
            bad += 1
    print(f"{len(files)} file(s), {bad} finding(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
