#!/usr/bin/env python3
"""Round 93 step 1b: full-resolution opener crops with an x-height ruler, and blind label sheets.

Reads results93/work/locate_out/agent*.json (by-eye starts: x, y = baseline, pitch).
Crop box: x-2p .. x+14p, y-5.5p .. y+1.2p (p = pitch), cut from the original page image.
x-height: median height of small glyph components standing on the baseline right of the opener;
fallback 0.31p.  The ruler starts at the located opener x, one tick per x-height.

Primary sheets: crops in a seeded random order (seed 93) under neutral IDs (Cnnn), 4 per sheet, first-line
transcription shown, no page, section, hand or order.  Second-labeller sheets: a 20% random sample
(seed 93) under new IDs (Bnnn), same content, separate key.
-> results93/work/crops/<par>.png, results93/work/sheets/{A,B}_nn.png, results93/work/sheet_key.json,
   results93/located.json"""
import json, glob, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import common93 as C

Image.MAX_IMAGE_PIXELS = None
W_OUT = 1100
ZOOM_W = 900
PER = 2


def font(sz):
    for f in ("/usr/share/fonts/google-noto/NotoSans-Regular.ttf", "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf", "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, sz)
        except OSError:
            pass
    return ImageFont.load_default()


def located():
    rows = {r["par"]: r for r in C.load("paragraphs.json")["rows"]}
    out = {}
    for f in sorted(glob.glob(str(C.WORK / "locate_out" / "agent*.json"))):
        for e in json.load(open(f)):
            if e.get("par") in rows:
                out[e["par"]] = e
    for f in sorted(glob.glob(str(C.WORK / "locate_fix" / "*.json"))):     # re-locations after a 'wrong place' flag
        for e in json.load(open(f)):
            out[e["par"]] = dict(out.get(e["par"], {}), **e, relocated=True)
    return rows, out


def xheight(gray, x, y, p, box):
    """median height of small glyph components (o, a, e, ...) whose bottom sits on the located baseline,
    in the band right of the opener; fallback 0.31 p (book-wide median of this measure)."""
    from scipy import ndimage
    X0, Y0 = box[0], box[1]
    a = np.asarray(gray, dtype=np.float32)
    y0, y1 = int(y - 1.0 * p - Y0), int(y + 0.3 * p - Y0)
    x0, x1 = int(x + 0.5 * p - X0), int(x + 12 * p - X0)
    band = a[max(y0, 0):max(y1, 1), max(x0, 0):max(x1, 1)]
    if band.size == 0:
        return 0.31 * p, False
    lab, n = ndimage.label(ndimage.binary_closing(band < np.median(band) - 35, iterations=1))
    hs = []
    for sl in ndimage.find_objects(lab):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        bot = max(y0, 0) + sl[0].stop + Y0
        if 0.2 * p <= h <= 0.8 * p and w <= 0.9 * p and abs(bot - y) < 0.3 * p:
            hs.append(h)
    if len(hs) < 3:
        return 0.31 * p, False
    return float(np.median(hs)), True


def crop_one(r, e):
    img = Image.open(C.IMG / e["image"]).convert("RGB")
    x, y, p = float(e["x"]), float(e["y"]), float(e.get("pitch") or 75)
    p = min(max(p, 40), 200)
    box = [int(x - 2 * p), int(y - 5.5 * p), int(x + 14 * p), int(y + 1.2 * p)]
    box = [max(0, box[0]), max(0, box[1]), min(img.width, box[2]), min(img.height, box[3])]
    im = img.crop(box)
    xh, ok = xheight(im.convert("L"), x, y, p, box)
    s = W_OUT / im.width
    im = im.resize((W_OUT, int(im.height * s)))
    canvas = Image.new("RGB", (W_OUT, im.height + 46), "white")
    canvas.paste(im, (0, 0))
    d = ImageDraw.Draw(canvas)
    ox = (x - box[0]) * s
    oy = (y - box[1]) * s
    d.polygon([(ox, oy + 10), (ox - 7, oy + 22), (ox + 7, oy + 22)], fill=(220, 0, 0))       # opener marker
    ry = im.height + 8
    d.line([(ox, ry), (W_OUT, ry)], fill="black", width=2)
    k, f = 0, font(13)
    while ox + k * xh * s < W_OUT:
        X = ox + k * xh * s
        d.line([(X, ry), (X, ry + (12 if k % 2 == 0 else 7))], fill="black", width=2 if k % 2 == 0 else 1)
        if k % 2 == 0:
            d.text((X + 2, ry + 12), str(k), fill="black", font=f)
        k += 1
    # v2: magnified opener panel (x-2.5p .. x+5.5p) above the strip, with its own x-height ruler
    zb = [int(max(box[0], x - 2.5 * p)), box[1], int(min(box[2], x + 5.5 * p)), box[3]]
    z = img.crop(zb)
    zs = ZOOM_W / z.width
    z = z.resize((ZOOM_W, int(z.height * zs)))
    zc = Image.new("RGB", (W_OUT, z.height + 40), "white")
    zc.paste(z, (0, 0))
    dz = ImageDraw.Draw(zc)
    zx = (x - zb[0]) * zs
    zy = (y - zb[1]) * zs
    dz.polygon([(zx, zy + 10), (zx - 9, zy + 26), (zx + 9, zy + 26)], fill=(220, 0, 0))
    ry2 = z.height + 6
    dz.line([(zx, ry2), (ZOOM_W, ry2)], fill="black", width=2)
    k = 0
    while zx + k * xh * zs < ZOOM_W:
        X = zx + k * xh * zs
        dz.line([(X, ry2), (X, ry2 + (12 if k % 2 == 0 else 7))], fill="black", width=2 if k % 2 == 0 else 1)
        if k % 2 == 0:
            dz.text((X + 2, ry2 + 12), str(k), fill="black", font=f)
        k += 1
    dz.text((ZOOM_W + 10, 10), "magnified\nopener", fill=(120, 120, 120), font=font(16))
    both = Image.new("RGB", (W_OUT, zc.height + canvas.height + 10), "white")
    both.paste(zc, (0, 0))
    both.paste(canvas, (0, zc.height + 10))
    return both, dict(box=box, xheight=xh, xheight_ok=ok, pitch=p, scale=s)


def sheet(items, title, path):
    f = font(18)
    hs = [im.height + 54 for _, im, _ in items]
    sh = Image.new("RGB", (W_OUT + 20, sum(hs) + 40), "white")
    d = ImageDraw.Draw(sh)
    d.text((10, 8), title, fill="black", font=f)
    yy = 40
    for (cid, im, text), h in zip(items, hs):
        d.text((10, yy), f"{cid}   first line: {text}", fill=(0, 0, 160), font=f)
        sh.paste(im, (10, yy + 28))
        yy += h
    sh.save(path)


def main():
    rows, loc = located()
    cdir = C.WORK / "crops"
    cdir.mkdir(parents=True, exist_ok=True)
    meta, crops = {}, {}
    for par, e in loc.items():
        if e.get("x") is None or e.get("y") is None or not e.get("image"):
            meta[par] = dict(located=False, note=e.get("note"))
            continue
        cv, m = crop_one(rows[par], e)
        cv.save(cdir / f"{par}.png")
        crops[par] = cv
        meta[par] = dict(located=True, image=e["image"], x=e["x"], y=e["y"], conf=e.get("conf"),
                         note=e.get("note"), composite_seen=e.get("composite_seen", False),
                         relocated=e.get("relocated", False), **m)
    missing = [p for p in rows if p not in loc]
    C.dump(C.RES / "located.json", dict(n_paragraphs=len(rows), n_located=len(crops), missing_from_locators=missing,
                                        meta=meta))
    pars = sorted(crops)
    rng = random.Random(C.SEED)
    rng.shuffle(pars)
    key = {"A": {}, "B": {}}
    sdir = C.WORK / "sheets2"
    sdir.mkdir(parents=True, exist_ok=True)
    for f in glob.glob(str(sdir / "*.png")):
        import os; os.remove(f)
    A = [(f"C{i + 1:03d}", p) for i, p in enumerate(pars)]
    for cid, p in A:
        key["A"][cid] = p
    for j in range(0, len(A), PER):
        chunk = A[j:j + PER]
        sheet([(cid, crops[p], rows[p]["first_line_text"]) for cid, p in chunk],
              f"sheet A{j // PER + 1:03d}", sdir / f"A{j // PER + 1:03d}.png")
    rng2 = random.Random(C.SEED + 1)
    samp = rng2.sample(pars, round(0.2 * len(pars)))
    B = [(f"B{i + 1:03d}", p) for i, p in enumerate(samp)]
    for cid, p in B:
        key["B"][cid] = p
    for j in range(0, len(B), PER):
        chunk = B[j:j + PER]
        sheet([(cid, crops[p], rows[p]["first_line_text"]) for cid, p in chunk],
              f"sheet B{j // PER + 1:03d}", sdir / f"B{j // PER + 1:03d}.png")
    C.dump(C.WORK / "sheet_key.json", key)  # same seeds: IDs identical to the v1 sheets
    print("located", len(crops), "of", len(rows), "A sheets", (len(A) + PER - 1) // PER, "B sheets", (len(B) + PER - 1) // PER)


if __name__ == "__main__":
    main()
