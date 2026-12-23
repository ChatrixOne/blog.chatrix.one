#!/usr/bin/env python3
"""Tests for motion.py (needs Pillow). Run: python3 -I tools/screenshots/test_motion.py"""
import os
import sys
import unittest

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motion import HOLD, LEAD, CutOff, trim  # noqa: E402


def screen(x=10, cursor=False, clock=0):
    im = Image.new("RGB", (216, 480), "white")
    d = ImageDraw.Draw(im)
    d.rectangle((x, 300, x + 80, 330), fill="green")     # the message
    d.rectangle((150, 5, 150 + clock, 20), fill="black")  # status bar
    if cursor:
        d.rectangle((5, 450, 6, 462), fill="black")
    return im


SWIPE = [screen(x) for x in (30, 60, 90)] + [screen(10)]


class Trim(unittest.TestCase):
    def test_ends_during_the_swipe(self):
        # the published bug of 2026-12-22: a still screen, the swipe, loop
        with self.assertRaises(CutOff):
            trim([screen()] + SWIPE[:3], [3700, 83, 83, 83])

    def test_result_too_short(self):
        with self.assertRaises(CutOff):
            trim([screen()] + SWIPE, [1000, 83, 83, 83, 400])

    def test_nothing_moves(self):
        frames = [screen(cursor=i % 2 == 0, clock=i) for i in range(6)]
        with self.assertRaises(CutOff):
            trim(frames, [500] * 6)

    def test_long_start_and_end_are_cut(self):
        out = trim([screen()] + SWIPE, [3700, 83, 83, 83, 5000])
        self.assertEqual([ms for _, ms in out], [LEAD, 83, 83, 83, HOLD])

    def test_cursor_after_the_swipe_is_not_movement(self):
        frames = [screen()] + SWIPE + [screen(10, cursor=True), screen(10)]
        out = trim(frames, [1000, 83, 83, 83, 700, 700, 700])
        self.assertEqual(sum(ms for _, ms in out), LEAD + 3 * 83 + 2100)


if __name__ == "__main__":
    unittest.main()
