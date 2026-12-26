#!/usr/bin/env python3
"""Helper for by-eye work: python3 scripts93/zoom.py IMAGE.jpg X0 Y0 X1 Y1 OUT.png [maxdim]
Cuts a full-resolution box from a page image and writes it with a full-resolution coordinate grid
(lines every 50 px, labels every 100 px) so positions can be read back in page pixels."""
import sys
from PIL import Image, ImageDraw
import common93 as C


def grid_png(img, box, out, maxdim=1400):
    x0, y0, x1, y1 = box
    im = img.crop(box).convert("RGB")
    s = min(1.0, maxdim / max(im.size))
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))))
    d = ImageDraw.Draw(im)
    step = 50 if (x1 - x0) <= 1500 else (100 if (x1 - x0) <= 3500 else 200)
    for gx in range((x0 // step + 1) * step, x1, step):
        X = (gx - x0) * s
        major = gx % (2 * step) == 0
        d.line([(X, 0), (X, im.height)], fill=(255, 0, 0) if major else (255, 170, 170), width=1)
        if major:
            d.text((X + 2, 2), str(gx), fill=(200, 0, 0))
    for gy in range((y0 // step + 1) * step, y1, step):
        Y = (gy - y0) * s
        major = gy % (2 * step) == 0
        d.line([(0, Y), (im.width, Y)], fill=(0, 0, 255) if major else (170, 170, 255), width=1)
        if major:
            d.text((2, Y + 2), str(gy), fill=(0, 0, 200))
    im.save(out)
    return s


if __name__ == "__main__":
    a = sys.argv[1:]
    img = Image.open(C.IMG / a[0])
    box = tuple(int(v) for v in a[1:5])
    box = (max(0, box[0]), max(0, box[1]), min(img.width, box[2]), min(img.height, box[3]))
    print("scale", grid_png(img, box, a[5], int(a[6]) if len(a) > 6 else 1400), "box", box)
