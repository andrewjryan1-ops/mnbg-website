#!/usr/bin/env python3
"""
Cuts the three image files each blog post needs from one source photo.

    python3 tools/make_photos.py <slug> <source.jpg> [focal_x focal_y]

Writes assets/img/blog/<slug>-card.webp (800x400, lazy-loaded on /blog),
<slug>-hero.webp (1520x760, top of the post) and <slug>-og.jpg (1200x630, the
social share image). All crops are centred on the focal point (fractions of the
source width/height, default 0.5 0.5). Needs Pillow (pip install pillow).

WebP quality steps down until the card is under 55 KB and the hero under 140 KB;
a very detailed photo (foliage, gravel) will not get there and should be swapped
for a simpler one rather than shipped heavy. The source photo is not committed.
Record the source and photographer in PHOTOS in tools/build_trades.py.
"""
import os, sys, pathlib
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img" / "blog"

def crop(im, aw, ah, fx, fy):
    w, h = im.size
    if w / h > aw / ah: th, tw = h, int(h * aw / ah)
    else: tw, th = w, int(w * ah / aw)
    cx, cy = int(fx * w), int(fy * h)
    x0 = min(max(cx - tw // 2, 0), w - tw); y0 = min(max(cy - th // 2, 0), h - th)
    return im.crop((x0, y0, x0 + tw, y0 + th))

def save_webp(im, path, limit_kb, q=78):
    while True:
        im.save(path, "WEBP", quality=q, method=6)
        if os.path.getsize(path) <= limit_kb * 1024 or q <= 50: return q, os.path.getsize(path) // 1024
        q -= 4

def main(slug, src, fx=0.5, fy=0.5):
    OUT.mkdir(parents=True, exist_ok=True)
    im = Image.open(src).convert("RGB")
    hero = crop(im, 2, 1, fx, fy).resize((1520, 760), Image.LANCZOS)
    card = hero.resize((800, 400), Image.LANCZOS)
    og = crop(im, 1200, 630, fx, fy).resize((1200, 630), Image.LANCZOS)
    qh, kh = save_webp(hero, OUT / f"{slug}-hero.webp", 140)
    qc, kc = save_webp(card, OUT / f"{slug}-card.webp", 55)
    og.save(OUT / f"{slug}-og.jpg", "JPEG", quality=82, optimize=True, progressive=True)
    ko = os.path.getsize(OUT / f"{slug}-og.jpg") // 1024
    print(f"{slug}: hero q{qh} {kh} KB, card q{qc} {kc} KB, og {ko} KB")

if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], *(float(x) for x in sys.argv[3:5]))
