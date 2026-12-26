#!/usr/bin/env python3
"""Grey text must stay readable in both themes: python3 -I tools/test_contrast.py

WCAG AA asks for a contrast of 4.5 for normal text. Descriptions and dates
(--ink-mute) once had 2.5 in the dark theme and 3.0 in the light one.
"""
import re
import unittest
from pathlib import Path

CSS = (Path(__file__).resolve().parent.parent / "static/css/styles.css").read_text(encoding="utf-8")


def luminance(color):
    parts = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in parts)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def values(name):
    """All values of a colour variable, in the order light, dark, dark by system setting."""
    return re.findall(rf"--{name}:\s*(#[0-9a-fA-F]{{6}});", CSS)


class Contrast(unittest.TestCase):
    def test_known_value(self):
        self.assertAlmostEqual(contrast("#000000", "#ffffff"), 21, places=3)

    def test_both_themes(self):
        for text in ("ink", "ink-soft", "ink-mute"):
            self.assertEqual(len(values(text)), 3, text)
            for back in ("bg", "bg-elev", "bg-card"):
                for t, b in zip(values(text), values(back), strict=True):
                    with self.subTest(f"{text} on {back}"):
                        self.assertGreaterEqual(contrast(t, b), 4.5)


if __name__ == "__main__":
    unittest.main()
