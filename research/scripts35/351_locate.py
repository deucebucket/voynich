#!/usr/bin/env python3
"""Round 35 step 1: locate each odd-glyph occurrence on its page image (boxed by eye).

The round-30 method: find the ZL line on the page image, read along it against the ZL text, and box
the glyph by eye.  This tool only renders views and stores the boxes; the boxes are human/agent
readings, recorded with a confidence and a note in results35/locations.json.

  python3 scripts35/351_locate.py todo                      # occurrences without a box
  python3 scripts35/351_locate.py page f35r [IMG]           # page overview with a coordinate grid -> OUT/ov_<page>.png
  python3 scripts35/351_locate.py zoom IMG x0 y0 x1 y1      # full-resolution view with a fine grid -> OUT/zoom.png
  python3 scripts35/351_locate.py set ID IMG x0 y0 x1 y1 CONF "note"   # CONF: high / medium / low / none
  python3 scripts35/351_locate.py check [ID-prefix ...]     # sheet of boxed contexts -> OUT/check_*.png
OUT is $LOC_OUT or results35/work/.
"""
import json
import os
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import common35 as C

Image.MAX_IMAGE_PIXELS = None
OUT = pathlib.Path(os.environ.get("LOC_OUT", C.R35 / "work"))
OUT.mkdir(parents=True, exist_ok=True)


def font(sz):
    for p in ("/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/usr/share/fonts/google-noto/NotoSans-Regular.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def occs():
    return json.loads((C.R35 / "occurrences.json").read_text())["occurrences"]


def locs():
    return json.loads(C.LOC.read_text()) if C.LOC.exists() else {}


def cmd_todo(args):
    L = locs()
    for o in occs():
        if o["id"] not in L:
            print(o["id"], o["code"], o["kind"], o["unit"], "|", o["zl_word"], "| pos", o["pos_frac"], "|", o["images"])


def cmd_page(args):
    page = args[0]
    O = [o for o in occs() if o["page"] == page]
    img = args[1] if len(args) > 1 else (O[0]["images"][0] if O else C.images_for(page)[0])
    im = Image.open(C.IMG / img).convert("RGB")
    W, H = im.size
    s = 1600 / W
    sm = im.resize((1600, int(H * s)), Image.LANCZOS)
    canvas = Image.new("RGB", (1600 + 70, sm.size[1]), "white")
    canvas.paste(sm, (70, 0))
    d = ImageDraw.Draw(canvas)
    f = font(16)
    for y in range(0, H, 50):
        yy = int(y * s)
        major = y % 100 == 0
        d.line([(70, yy), (1670, yy)], fill=(255, 0, 0) if major else (255, 170, 170), width=1)
        if major:
            d.text((2, yy - 8), str(y), fill=(200, 0, 0), font=f)
    for x in range(0, W, 200):
        xx = 70 + int(x * s)
        d.line([(xx, 0), (xx, 12)], fill=(0, 0, 255), width=2)
        d.text((xx + 2, 12), str(x), fill=(0, 0, 255), font=f)
    p = OUT / f"ov_{page}_{img.split('-')[0]}.png"
    canvas.save(p)
    print(p, "full size", W, H, "scale", round(s, 3))
    zl = C.raw_lines(C.ZL)
    for loc, (lt, raw) in zl.items():
        if loc.split(".")[0] == page:
            mark = " <==" if any(o["locus"] == loc for o in O) else ""
            print(f"  {loc:12s} {lt:5s} {raw[:110]}{mark}")


def cmd_zoom(args):
    img, x0, y0, x1, y1 = args[0], *map(int, args[1:5])
    im = Image.open(C.IMG / img).convert("RGB").crop((x0, y0, x1, y1))
    w, h = im.size
    s = min(1600 / w, 900 / h, 4.0)
    im = im.resize((int(w * s), int(h * s)), Image.LANCZOS)
    canvas = Image.new("RGB", (im.size[0] + 60, im.size[1] + 30), "white")
    canvas.paste(im, (60, 30))
    d = ImageDraw.Draw(canvas)
    f = font(14)
    step = 10 if max(w, h) < 300 else 25 if max(w, h) < 900 else 50
    for x in range((x0 // step + 1) * step, x1, step):
        xx = 60 + int((x - x0) * s)
        major = x % (step * 2) == 0
        d.line([(xx, 30), (xx, canvas.size[1])], fill=(0, 0, 255) if major else (150, 150, 255), width=1)
        if major:
            d.text((xx - 12, 2 + (14 if (x // (step * 2)) % 2 else 0)), str(x), fill=(0, 0, 200), font=f)
    for y in range((y0 // step + 1) * step, y1, step):
        yy = 30 + int((y - y0) * s)
        major = y % (step * 2) == 0
        d.line([(60, yy), (canvas.size[0], yy)], fill=(255, 0, 0) if major else (255, 160, 160), width=1)
        if major:
            d.text((2, yy - 7), str(y), fill=(200, 0, 0), font=f)
    p = OUT / (os.environ.get("ZOOM_NAME", "zoom") + ".png")
    canvas.save(p)
    print(p, "scale", round(s, 2))


def cmd_set(args):
    oid, img = args[0], args[1]
    x0, y0, x1, y1 = map(int, args[2:6])
    conf = args[6] if len(args) > 6 else "medium"
    note = args[7] if len(args) > 7 else ""
    ids = {o["id"] for o in occs()}
    if oid not in ids and not oid.startswith("ref:"):
        sys.exit(f"unknown id {oid}")
    L = locs()
    L[oid] = dict(img=img, box=[x0, y0, x1, y1], conf=conf, note=note)
    C.dump(C.LOC, dict(sorted(L.items())))
    print("set", oid, L[oid])


def cmd_check(args):
    L = locs()
    O = {o["id"]: o for o in occs()}
    ids = [k for k in L if (not args or any(k.startswith(a) for a in args)) and L[k]["conf"] != "none"]
    f = font(15)
    tiles = []
    for k in ids:
        r = L[k]
        x0, y0, x1, y1 = r["box"]
        bw, bh = x1 - x0, y1 - y0
        m = max(60, int(1.5 * max(bw, bh)))
        im = Image.open(C.IMG / r["img"]).convert("RGB")
        X0, Y0 = max(0, x0 - 2 * m), max(0, y0 - m)
        ctx = im.crop((X0, Y0, min(im.size[0], x1 + 2 * m), min(im.size[1], y1 + m)))
        d = ImageDraw.Draw(ctx)
        d.rectangle([x0 - X0, y0 - Y0, x1 - X0, y1 - Y0], outline=(255, 0, 0), width=2)
        s = 380 / max(ctx.size)
        ctx = ctx.resize((int(ctx.size[0] * s), int(ctx.size[1] * s)), Image.LANCZOS)
        t = Image.new("RGB", (400, 440), "white")
        t.paste(ctx, (10, 50))
        d = ImageDraw.Draw(t)
        o = O.get(k, {})
        d.text((6, 4), f"{k}  {o.get('code', '')} [{r['conf']}]", fill="black", font=f)
        d.text((6, 24), f"{o.get('zl_word') or o.get('unit') or ''}"[:44], fill=(80, 80, 80), font=f)
        tiles.append(t)
    per = 12
    for si in range(0, len(tiles), per):
        chunk = tiles[si:si + per]
        cols = 3
        rows = (len(chunk) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 400, rows * 440), "white")
        for i, t in enumerate(chunk):
            sheet.paste(t, ((i % cols) * 400, (i // cols) * 440))
        p = OUT / f"check_{si // per:02d}.png"
        sheet.save(p)
        print(p, len(chunk))


if __name__ == "__main__":
    cmd = sys.argv[1]
    globals()["cmd_" + cmd](sys.argv[2:])
