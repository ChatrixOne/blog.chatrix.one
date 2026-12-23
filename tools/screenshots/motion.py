#!/usr/bin/env python3
"""Trim and check short screen animations (a gesture and its result).

  motion.py check FILE.webp ...   exit 1 if one ends before its result can be seen
  motion.py trim IN.webp OUT.webp

The emulator can take 1 to 3 s to carry out a gesture, so a recording of fixed
length may end in the middle of it. A good one is: a short still start, the
movement, and the result on screen for HOLD_MIN or longer. trim() cuts the
still start and a long end, and raises CutOff when the result is missing.
Small changes (blinking cursor, the clock in the status bar) are not movement.
"""
import sys

from PIL import Image, ImageChops

LEAD = 800        # ms of stillness kept before the movement
HOLD_MIN = 1500   # ms the result must stay on screen
HOLD = 2200       # ms of result kept
STATUS_BAR = 0.06  # top part of the screen that is ignored
LEVEL = 24        # grey levels; less is compression noise
AREA = 0.003      # share of the screen that must change to count as movement
MAX_FRAMES = 600


class CutOff(Exception):
    pass


def moved(a, b):
    w, h = a.size
    box = (0, int(h * STATUS_BAR), w, h)
    d = ImageChops.difference(a.convert("L").crop(box), b.convert("L").crop(box))
    return sum(d.histogram()[LEVEL + 1:]) > AREA * d.size[0] * d.size[1]


def trim(frames, durs):
    """[(frame, ms), ...] from just before the movement to HOLD after it."""
    starts, t = [], 0
    for d in durs:
        starts.append(t)
        t += d
    steps = [starts[i] for i in range(1, len(frames)) if moved(frames[i - 1], frames[i])]
    if not steps:
        raise CutOff("nothing moves")
    if t - steps[-1] < HOLD_MIN:
        raise CutOff(f"result visible for {t - steps[-1]} ms, need {HOLD_MIN}")
    begin, end = max(0, steps[0] - LEAD), min(t, steps[-1] + HOLD)
    out = []
    for frame, s, d in zip(frames, starts, durs):
        ms = min(s + d, end) - max(s, begin)
        if ms > 0:
            out.append((frame, ms))
    return out


def load(path):
    im = Image.open(path)
    n = getattr(im, "n_frames", 1)
    if n > MAX_FRAMES:
        raise CutOff(f"{n} frames, more than {MAX_FRAMES}")
    frames, durs = [], []
    for i in range(n):
        im.seek(i)
        frames.append(im.convert("RGB"))
        durs.append(im.info.get("duration", 83))
    return frames, durs


def main():
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "check":
        bad = 0
        for path in a[1:]:
            try:
                trim(*load(path))
                print(f"ok       {path}")
            except CutOff as e:
                bad += 1
                print(f"CUT OFF  {path}: {e}")
        return 1 if bad else 0
    if len(a) == 3 and a[0] == "trim":
        try:
            frames, durs = zip(*trim(*load(a[1])))
        except CutOff as e:
            sys.exit(f"{a[1]}: {e}")
        frames[0].save(a[2], "WEBP", save_all=True, append_images=frames[1:],
                       duration=list(durs), loop=0, quality=80, method=4)
        return 0
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main())
