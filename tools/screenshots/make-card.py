#!/usr/bin/env python3
"""Blog card image (front matter `image:`): a photo with two phone screenshots.

  make-card.py <photo> <out.jpg> <screen1> <screen2> [--left] [--blur N] [--shift Y]

1200x630 JPEG. The blog shows cards in a 16:9 box with object-fit: cover and,
on the post page, a 33 px rounded corner: about 40 px are cut on each side.
So the phones always stay inside x 80..1110 (checked, the script stops if
not). Phones on the right by default, --left puts them on the left (when the
photo's subject is on the right). --blur softens the photo behind the phones,
--shift moves the photo crop up (negative) or down (positive), in px.
"""
import argparse
import sys

from PIL import Image, ImageDraw, ImageFilter

W, H = 1200, 630
SAFE = (80, 1110)
PHONE_H = 460


def phone(src):
    sc = Image.open(src)
    if getattr(sc, "n_frames", 1) > 1:  # animated: the last frame shows the result
        sc.seek(sc.n_frames - 1)
    sc = sc.convert("RGB")
    w = int(PHONE_H * sc.width / sc.height)
    sc = sc.resize((w, PHONE_H), Image.LANCZOS)
    pad = 7
    frame = Image.new("RGBA", (w + 2 * pad, PHONE_H + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(frame).rounded_rectangle((0, 0, frame.width - 1, frame.height - 1), radius=28,
                                            fill=(13, 17, 23, 255), outline=(40, 48, 64, 255),
                                            width=2)
    mask = Image.new("L", (w, PHONE_H), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, PHONE_H - 1), radius=21, fill=255)
    frame.paste(sc, (pad, pad), mask)
    return frame


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("photo")
    ap.add_argument("out")
    ap.add_argument("screens", nargs=2)
    ap.add_argument("--left", action="store_true")
    ap.add_argument("--blur", type=float, default=0)
    ap.add_argument("--shift", type=int, default=0)
    a = ap.parse_args()

    photo = Image.open(a.photo).convert("RGB")
    scale = max(W / photo.width, H / photo.height)
    photo = photo.resize((round(photo.width * scale), round(photo.height * scale)), Image.LANCZOS)
    top = max(0, min(photo.height - H, (photo.height - H) // 2 + a.shift))
    left = (photo.width - W) // 2
    card = photo.crop((left, top, left + W, top + H))
    if a.blur:
        card = card.filter(ImageFilter.GaussianBlur(a.blur))
    card = card.convert("RGBA")

    phones = [phone(s) for s in a.screens]
    gap = 22
    total = phones[0].width + gap + phones[1].width
    x0 = SAFE[0] + 40 if a.left else SAFE[1] - 5 - total
    xs = [x0, x0 + phones[0].width + gap]
    ys = [86, 60]
    if xs[0] < SAFE[0] or xs[1] + phones[1].width > SAFE[1]:
        sys.exit("phones outside the safe area")
    for ph, x, y in zip(phones, xs, ys):
        shadow = Image.new("RGBA", card.size, (0, 0, 0, 0))
        ImageDraw.Draw(shadow).rounded_rectangle((x + 6, y + 14, x + ph.width + 6, y + ph.height + 14),
                                                 radius=28, fill=(0, 0, 0, 120))
        card = Image.alpha_composite(card, shadow.filter(ImageFilter.GaussianBlur(14)))
        card.alpha_composite(ph, (x, y))
    card.convert("RGB").save(a.out, quality=86, optimize=True, progressive=True)
    print(a.out)


if __name__ == "__main__":
    main()
