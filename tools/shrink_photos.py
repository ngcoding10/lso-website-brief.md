#!/usr/bin/env python3
"""Shrink the site's photos so pages load fast, keeping every file name.

Run from the repo root:  python3 tools/shrink_photos.py
Needs Pillow (pip install pillow). Safe to run again: photos that are already
small enough are left alone. A GitHub Action runs this automatically whenever
photos are uploaded to assets/img (see .github/workflows/shrink-photos.yml).

What it does to each photo in assets/img/:
- Fits it inside a size that matches where the page shows it (read from the
  HTML): banner photos 1920 px, people photos 600 px, everything else 1200 px.
- Turns photos into real, compressed JPEGs (some uploads were PNG files with a
  .jpg name, which made them 5 to 10 times bigger).
- Rotates the pixels the way the camera meant, then removes the camera data
  (EXIF), including GPS location, so it isn't published. The colour profile is
  kept so colours look the same.
Icons (tab.png and anything with "icon" in its name) are never touched.
"""
import io
import os
import re
import sys

from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(ROOT, "assets", "img")
BOX = {"banner": 1920, "person": 600, "default": 1200}
QUALITY = 80
SKIP = re.compile(r"(^tab\.png$|icon|favicon|apple-touch)", re.I)


def slot_sizes():
    """Map each image file name to the kind of slot the pages show it in."""
    kinds = {}
    for name in os.listdir(ROOT):
        if not name.endswith(".html"):
            continue
        html = open(os.path.join(ROOT, name), encoding="utf-8").read()
        # Every photo sits inside a <div class="placeholder ..."> slot.
        for chunk in re.split(r'<div\s+class="placeholder(?=[\s"])', html)[1:]:
            cls = chunk.split('"', 1)[0]
            m = re.search(r'src="assets/img/([^"]+)"', chunk)
            if not m:
                continue
            kind = "banner" if "hero-banner" in cls else "person" if "person__photo" in cls else "default"
            # If one file is used in two kinds of slot, keep the bigger size.
            if BOX[kind] > BOX[kinds.get(m.group(1), "person")]:
                kinds[m.group(1)] = kind
            else:
                kinds.setdefault(m.group(1), kind)
    return kinds


def has_alpha(im):
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        return im.convert("RGBA").getchannel("A").getextrema()[0] < 255
    return False


def shrink(path, box):
    with open(path, "rb") as f:
        original = f.read()
    im = Image.open(io.BytesIO(original))
    fmt = im.format
    exif = im.getexif()
    needs = (
        max(im.size) > box
        or len(exif) > 0
        or (path.lower().endswith((".jpg", ".jpeg")) and fmt != "JPEG")
        or getattr(im, "n_frames", 1) > 1
    )
    if not needs:
        return None
    icc = im.info.get("icc_profile")
    im = ImageOps.exif_transpose(im)
    im.thumbnail((box, box), Image.LANCZOS)
    out = io.BytesIO()
    if path.lower().endswith(".png"):
        if not has_alpha(im) and im.mode not in ("RGB", "L"):
            im = im.convert("RGB")
        im.save(out, "PNG", optimize=True, icc_profile=icc)
    else:
        if has_alpha(im):
            bg = Image.new("RGB", im.size, (255, 255, 255))
            bg.paste(im, mask=im.convert("RGBA").getchannel("A"))
            im = bg
        elif im.mode != "RGB":
            im = im.convert("RGB")
        im.save(out, "JPEG", quality=QUALITY, optimize=True, progressive=True, icc_profile=icc)
    data = out.getvalue()
    # Keep the original only if it was already small, upright and data-free.
    if len(data) >= len(original) and max(Image.open(io.BytesIO(original)).size) <= box and not len(exif):
        return None
    with open(path, "wb") as f:
        f.write(data)
    return len(original), len(data), im.size


def main():
    kinds = slot_sizes()
    before = after = changed = 0
    for name in sorted(os.listdir(IMG_DIR)):
        path = os.path.join(IMG_DIR, name)
        if not name.lower().endswith((".jpg", ".jpeg", ".png")) or SKIP.search(name):
            continue
        box = BOX[kinds.get(name, "default")]
        try:
            res = shrink(path, box)
        except Exception as e:  # a broken upload shouldn't stop the others
            print(f"skipped {name}: {e}", file=sys.stderr)
            continue
        if res:
            a, b, size = res
            before += a
            after += b
            changed += 1
            print(f"{name}: {a // 1024} KB -> {b // 1024} KB ({size[0]}x{size[1]})")
    if changed:
        print(f"{changed} photos: {before / 1e6:.1f} MB -> {after / 1e6:.1f} MB")
    else:
        print("All photos are already small.")


if __name__ == "__main__":
    main()
