#!/usr/bin/env python3
"""Grey and green text must stay readable in both themes: python3 -I tools/test_contrast.py

WCAG AA asks for a contrast of 4.5 for normal text. Descriptions and dates
(--ink-mute) once had 2.5 in the dark theme and 3.0 in the light one, green text
(--accent-text) 2.4 on the tags of the light theme.
"""
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CSS = (REPO / "static/css/styles.css").read_text(encoding="utf-8")
DIAGRAMS = (REPO / "static/js/diagrams.js").read_text(encoding="utf-8")
BASE = (REPO / "layouts/_default/baseof.html").read_text(encoding="utf-8")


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
        for text in ("ink", "ink-soft", "ink-mute", "accent-text"):
            self.assertEqual(len(values(text)), 3, text)
            for back in ("bg", "bg-elev", "bg-card"):
                for t, b in zip(values(text), values(back), strict=True):
                    with self.subTest(f"{text} on {back}"):
                        self.assertGreaterEqual(contrast(t, b), 4.5)

    def test_tags(self):
        """Green on a thin layer of green (--accent-soft)."""
        soft = re.findall(r"--accent-soft:\s*rgba\((\d+),(\d+),(\d+),([\d.]+)\)", CSS)
        for back in ("bg", "bg-card"):
            for text, layer, b in zip(values("accent-text"), soft, values(back), strict=True):
                part = float(layer[3])
                mixed = "#" + "".join(f"{round(int(c) * part + int(b[i:i + 2], 16) * (1 - part)):02x}"
                                      for c, i in zip(layer, (1, 3, 5)))
                with self.subTest(f"tag on {back} {b}"):
                    self.assertGreaterEqual(contrast(text, mixed), 4.5)

    def test_diagrams(self):
        """Mermaid diagrams once had dark grey text on the dark page: always the light colours."""
        self.assertIn("/js/diagrams.js", BASE)
        self.assertNotIn("mermaid.initialize", BASE)
        slices = re.findall(r"#[0-9a-fA-F]{6}", re.search(r"PIE_DARK = \[(.*?)\]", DIAGRAMS)[1])
        self.assertGreaterEqual(len(slices), 3)
        for color in slices:
            with self.subTest(f"pie slice {color}"):
                self.assertGreaterEqual(contrast(values("ink")[1], color), 4.5)


if __name__ == "__main__":
    unittest.main()
