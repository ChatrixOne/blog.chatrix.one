#!/bin/bash
# Runs on chatrix.eu as root. Copies the shots of one post from NUC CT 140 into
# the blog: PNG -> 720x1600 WebP (q80), animated WebP re-encoded (q50). The full-size
# PNGs go to ../shots-pending/<post>/ (outside the repo) for later crops.
#   tools/screenshots/fetch-shots.sh <post-slug> [run-subdir, default: the slug]
#   FROM=<dir> tools/screenshots/fetch-shots.sh <post-slug>
#       convert a local folder instead (e.g. after patch-statusbar.py), no NUC
set -euo pipefail
POST=${1:?post slug}
SUB=${2:-$POST}
[[ $POST =~ ^[a-z0-9-]+$ && $SUB =~ ^[a-z0-9-]+$ ]] || { echo "bad name" >&2; exit 1; }
REPO=$(cd "$(dirname "$0")/../.." && pwd)
DST=$REPO/static/images/posts/$POST
RAW=${FROM:-$REPO/../shots-pending/$POST}
mkdir -p "$DST" "$RAW"
if [[ -z ${FROM:-} ]]; then
  ssh nuc "pct exec 140 -- tar -C /srv/blog-screens/runs/shots/$SUB --exclude='*.small.png' -cf - ." \
    | tar -C "$RAW" -xf -
fi
python3 - "$RAW" "$DST" <<'PY'
import os, sys
from PIL import Image
raw, dst = sys.argv[1:]
for f in sorted(os.listdir(raw)):
    src = os.path.join(raw, f)
    if f.endswith(".png"):
        out = os.path.join(dst, f[:-4] + ".webp")
        im = Image.open(src).convert("RGB")
        if im.size != (1080, 2400):
            sys.exit(f"{f}: unexpected size {im.size}")
        im.resize((720, 1600), Image.LANCZOS).save(out, quality=80, method=6)
    elif f.endswith(".webp"):
        # animated: Pillow's encoder stores only what changes between frames,
        # ~6x smaller than ffmpeg's libwebp output for these mostly still screens
        out = os.path.join(dst, f)
        im = Image.open(src)
        frames, durs = [], []
        for i in range(getattr(im, "n_frames", 1)):
            im.seek(i)
            frames.append(im.convert("RGB").copy())
            durs.append(im.info.get("duration", 83))
        frames[0].save(out, "WEBP", save_all=True, append_images=frames[1:], duration=durs,
                       loop=0, quality=50, method=6)
    else:
        continue
    print(f"{os.path.getsize(out) // 1024:5} KB  {f}")
PY
