#!/usr/bin/env python3
"""Make the site's icons from the logo, assets/img/tab.png (a big square PNG with a
transparent background). Run from the repo root after replacing the logo:

    python3 tools/make_icons.py

The GitHub Action in .github/workflows/shrink-photos.yml runs this for you when
tab.png changes. Writes, in assets/img/:
  favicon-32.png          browser tab
  icon-192.png, icon-512.png       home-screen / install icons
  apple-touch-icon.png    iPhone home screen (white background: iOS shows
                          transparent corners as black)
  icon-maskable-512.png   Android adaptive icon (logo inside the safe zone)
"""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "assets", "img")

src = Image.open(os.path.join(IMG, "tab.png")).convert("RGBA")
logo = src.crop(src.getbbox())  # trim the transparent margin


def canvas(size, bg, scale):
    c = Image.new("RGBA", (size, size), bg)
    w = int(size * scale)
    l = logo.copy()
    l.thumbnail((w, w), Image.LANCZOS)
    c.alpha_composite(l, ((size - l.width) // 2, (size - l.height) // 2))
    return c


CLEAR, WHITE = (0, 0, 0, 0), (255, 255, 255, 255)
for name, img, rgb in [
    ("favicon-32.png", canvas(32, CLEAR, 1.0), False),
    ("icon-192.png", canvas(192, CLEAR, 0.94), False),
    ("icon-512.png", canvas(512, CLEAR, 0.94), False),
    ("apple-touch-icon.png", canvas(180, WHITE, 0.84), True),
    ("icon-maskable-512.png", canvas(512, WHITE, 0.72), True),
]:
    (img.convert("RGB") if rgb else img).save(os.path.join(IMG, name), "PNG", optimize=True)
    print("wrote", name)
