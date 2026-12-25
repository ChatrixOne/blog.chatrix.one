#!/usr/bin/env python3
"""Blog card image (front matter `image:`): a photo, with or without screenshots.

  make-card.py <photo> <out.jpg> [screens] [--left] [--blur N] [--shift Y]

screens: none = only the cropped photo, one = a computer window (landscape),
two = two phones.

1200x630 JPEG. The blog shows cards in a 16:9 box with object-fit: cover and,
on the post page, a 33 px rounded corner: about 40 px are cut on each side.
So the screenshots always stay inside x 80..1110 (checked, the script stops if
not). Screenshots on the right by default, --left puts them on the left (when the
photo's subject is on the right). --blur softens the photo behind the phones,
--shift moves the photo crop up (negative) or down (positive), in px.
"""
import argparse
import sys

from PIL import Image, ImageDraw, ImageFilter

W, H = 1200, 630
SAFE = (80, 1110)
PHONE_H = 460
WINDOW_W = 520


def framed(src, height=None, width=None):
    """The screenshot in a dark rounded frame, scaled to the given height or width."""
    sc = Image.open(src)
    if getattr(sc, "n_frames", 1) > 1:  # animated: the last frame shows the result
        sc.seek(sc.n_frames - 1)
    sc = sc.convert("RGB")
    w = width or int(height * sc.width / sc.height)
    h = height or int(width * sc.height / sc.width)
    sc = sc.resize((w, h), Image.LANCZOS)
    pad, r = (7, 21) if h > w else (4, 10)
    frame = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(frame).rounded_rectangle((0, 0, frame.width - 1, frame.height - 1), radius=r + pad,
                                            fill=(13, 17, 23, 255), outline=(40, 48, 64, 255),
                                            width=2)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=255)
    frame.paste(sc, (pad, pad), mask)
    return frame


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("photo")
    ap.add_argument("out")
    ap.add_argument("screens", nargs="*")
    ap.add_argument("--left", action="store_true")
    ap.add_argument("--blur", type=float, default=0)
    ap.add_argument("--shift", type=int, default=0)
    a = ap.parse_args()
    if len(a.screens) > 2:
        ap.error("at most two screenshots")

    photo = Image.open(a.photo).convert("RGB")
    scale = max(W / photo.width, H / photo.height)
    photo = photo.resize((round(photo.width * scale), round(photo.height * scale)), Image.LANCZOS)
    top = max(0, min(photo.height - H, (photo.height - H) // 2 + a.shift))
    left = (photo.width - W) // 2
    card = photo.crop((left, top, left + W, top + H))
    if a.blur:
        card = card.filter(ImageFilter.GaussianBlur(a.blur))
    card = card.convert("RGBA")

    if len(a.screens) == 1:
        shots = [framed(a.screens[0], width=WINDOW_W)]
        ys = [(H - shots[0].height) // 2]
    else:
        shots = [framed(s, height=PHONE_H) for s in a.screens]
        ys = [86, 60]
    gap = 22
    total = sum(sh.width for sh in shots) + gap * (len(shots) - 1)
    x = SAFE[0] + 40 if a.left else SAFE[1] - 5 - total
    if shots and (x < SAFE[0] or x + total > SAFE[1]):
        sys.exit("screenshots outside the safe area")
    for ph, y in zip(shots, ys):
        shadow = Image.new("RGBA", card.size, (0, 0, 0, 0))
        ImageDraw.Draw(shadow).rounded_rectangle((x + 6, y + 14, x + ph.width + 6, y + ph.height + 14),
                                                 radius=28, fill=(0, 0, 0, 120))
        card = Image.alpha_composite(card, shadow.filter(ImageFilter.GaussianBlur(14)))
        card.alpha_composite(ph, (x, y))
        x += ph.width + gap
    card.convert("RGB").save(a.out, quality=86, optimize=True, progressive=True)
    print(a.out)


if __name__ == "__main__":
    main()
