#!/usr/bin/env python3
"""Remove the doubled Wi-Fi icon from blog phone screenshots.

  patch-statusbar.py <raw dir> <out dir>

On the Android 17 emulator, demo mode shows its own Wi-Fi icon next to the
real one, so the status bar has two identical Wi-Fi icons. This finds the
icon groups at the right end of the status bar, and when the two left of the
battery are the same picture, paints over the left one with the background:
the bar then reads Wi-Fi + battery, right-aligned as on a phone.

Only when it is safe: the area around the icon must be one plain colour, or
the image is reported and copied unchanged. Originals in <raw dir> are never
written; <out dir> gets every .png and (animated) .webp, patched or not.
"""
import os
import shutil
import sys

from PIL import Image

BAR = (20, 100)      # status bar rows that hold the icons (1080x2400 screens)
X0 = 640             # the right-hand icon cluster starts after this column
PAD = 6              # margin painted around the icon
TOL = 8              # max colour difference allowed in the "plain" background


def diff(a, b):
    return max(abs(x - y) for x, y in zip(a, b))


def runs(px, w, bg):
    """Column runs (x1, x2) right of X0 that differ from the background."""
    cols = [x for x in range(X0, w) if any(diff(px[x, y], bg) > 60 for y in range(*BAR))]
    out = []
    for c in cols:
        if out and c == out[-1][1] + 1:
            out[-1][1] = c
        else:
            out.append([c, c])
    return [tuple(r) for r in out if r[1] - r[0] >= 20]  # icons, not specks


def find(im, loose=False):
    """loose: video frames, where compression blurs edges by a pixel or two."""
    """(box, colour) to paint over the doubled icon, or (None, reason)."""
    im = im.convert("RGB")
    w, h = im.size
    if (w, h) != (1080, 2400):
        return None, f"size {w}x{h}"
    px = im.load()
    bg = px[w - 8, BAR[0] + 30]
    r = runs(px, w, bg)
    if len(r) < 3:
        return None, f"{len(r)} icons"
    (a1, a2), (b1, b2) = r[-3], r[-2]  # the two left of the battery
    if abs((a2 - a1) - (b2 - b1)) > (6 if loose else 0):
        return None, "icons differ in width"
    width = min(a2 - a1, b2 - b1) + 1
    bad = 0 if loose else sum(diff(px[a1 + dx, y], px[b1 + dx, y]) > 24
                              for dx in range(width) for y in range(*BAR))
    # video frames: compression blurs the icons too much for a pixel check;
    # the width check above and the plain background below must do
    if not loose and bad > 0:
        return None, "icons differ"
    x1, x2, y1, y2 = a1 - PAD, a2 + PAD, BAR[0], BAR[1]
    ring = [px[x, y] for x in (x1 - 1, x2 + 1) for y in range(y1, y2)] + \
           [px[x, y] for y in (y1 - 1, y2) for x in range(x1, x2 + 1)]
    ref = ring[0]
    if any(diff(c, ref) > (TOL * 3 if loose else TOL) for c in ring):
        return None, "background not plain"
    return ((x1, y1, x2 + 1, y2), ref), None


def patch(im):
    """Patched copy of a 1080x2400 frame, or (None, reason)."""
    found, why = find(im)
    if found is None:
        return None, why
    out = im.convert("RGB")
    out.paste(found[1], found[0])
    return out, None


def patch_small(frame):
    """Same for a smaller animation frame: find on a 1080x2400 copy, paint the
    scaled box on the frame itself, so the rest stays untouched (no blur)."""
    frame = frame.convert("RGB")
    found, why = find(frame.resize((1080, 2400), Image.NEAREST), loose=True)
    if found is None:
        return None, why
    (x1, y1, x2, y2), _ = found
    sx, sy = frame.size[0] / 1080, frame.size[1] / 2400
    box = (int(x1 * sx) - 1, int(y1 * sy), int(x2 * sx) + 2, int(y2 * sy))
    colour = frame.getpixel((box[0] - 1, (box[1] + box[3]) // 2))
    out = frame.copy()
    out.paste(colour, box)
    return out, None


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    raw, dst = sys.argv[1:]
    if os.path.abspath(raw) == os.path.abspath(dst):
        sys.exit("out dir must differ from raw dir")
    os.makedirs(dst, exist_ok=True)
    problems = 0
    for f in sorted(os.listdir(raw)):
        src, out = os.path.join(raw, f), os.path.join(dst, f)
        if f.endswith(".png"):
            new, why = patch(Image.open(src))
            if new is None:
                shutil.copyfile(src, out)
                print(f"NOT PATCHED  {f}: {why}")
                problems += 1
            else:
                new.save(out)
                print(f"patched      {f}")
        elif f.endswith(".webp"):
            im = Image.open(src)
            frames, durs, bad = [], [], set()
            for i in range(getattr(im, "n_frames", 1)):
                im.seek(i)
                frame = im.convert("RGB")
                durs.append(im.info.get("duration", 83))
                new, why = patch_small(frame)
                if new is None:
                    bad.add(why)
                    frames.append(frame.copy())
                else:
                    frames.append(new)
            frames[0].save(out, "WEBP", save_all=True, append_images=frames[1:], duration=durs,
                           loop=0, lossless=True)
            if bad:
                print(f"NOT PATCHED  {f}: some frames: {', '.join(sorted(bad))}")
                problems += 1
            else:
                print(f"patched      {f} ({len(frames)} frames)")
    print(f"{problems} file(s) need a look")


if __name__ == "__main__":
    main()
