# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Erasure candidates: regions of faint stroke-like structure outside the known ink, from the
pre-rendered "Erasure finder" layer (filters-v2 cache), for a person to judge.

python3 -m tools.stroketrace.erasure_candidates scan --cache var/layers --manuscript voynich --out candidates.json
python3 -m tools.stroketrace.erasure_candidates check --cache var/layers --page f1r --box X0,Y0,X1,Y1
python3 -m tools.stroketrace.erasure_candidates push --cache var/layers --in candidates.json   # the glyph group

A candidate is a cluster of thin marks outside the known writing: the page's line boxes (text
layers), the ink trace's `text` strokes and large ink components (drawings), all grown by 10 px.
A mark is a component 25 px or longer and narrow for its length (holes and blots are round) of
either faint structure (erasure layer >= 110) or small dark ink (drawn at 70, under 2500 px), not
in a dense grainy patch (vellum texture, the binding). Location: margin (outside the text block)
or between lines (inside it). Page data (line boxes, ink trace) is read from the workshop's agent
API (--url, token in var/workshop-sync.token).
Nothing here says what a mark is: it is a list to look at.
"""
import argparse
import json
import sys
from pathlib import Path

from voyconfig import get, get_path, images_dir, main_root  # tools run from the repo root

import numpy as np
import cv2
from PIL import Image

Image.MAX_IMAGE_PIXELS = 200_000_000
cv2.setNumThreads(2)

BRIGHT = 110          # erasure layer value that counts as faint structure (visible ink is drawn at 70)
BIG_INK = 2500        # px: plain-ink components this large are drawings or main writing
BIG_GROW = 81         # px: around drawings, faint strokes and paint edges belong to the drawing
MAX_SIDE = 700        # px: a region larger than this is a drawing or a stain, not a mark
PER_PAGE = 12         # regions kept per page
MIN_SCORE = 0.8       # weaker regions are dropped (a single faint mark scores about 0.6-0.8)
INK_LEVEL = 70        # the erasure layer draws plainly visible ink at this value
MIN_LEN = 25          # px: shortest stroke-like component
MAX_LEN = 100         # px: longest; drawing outlines, folds and rules are long continuous curves, letters are not
MIN_MARKS = 2         # a region is at least two marks (a lone speck is grain)
MAX_FILL = 0.6        # area / bbox area: thin things only (a round blot or hole fills about 0.79)
DENSE = 0.09          # share of bright pixels in a 151 px window above which a patch is grain


def latest_dir(cache, ms, page):
    d = Path(cache) / ms / page
    keys = sorted(p for p in d.glob("filters-v*") if (p / "ready.json").is_file()) if d.is_dir() else []
    return keys[-1] if keys else None


def load(kdir):
    """The erasure layer, its plain-ink mask (JPEG: the dim ink level is matched within +-6) and the
    page mask (from the cached Inverted layer, the same rule the erasure layer used)."""
    from .erasure import page_mask
    e = np.asarray(Image.open(kdir / "erasure.jpg").convert("L"))
    inv = kdir / "inverted.jpg"
    if inv.is_file():
        pm = page_mask(255.0 - np.asarray(Image.open(inv).convert("L")).astype(np.float32))
    else:
        pm = cv2.dilate((e > 0).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61))) > 0
    ink = np.abs(e.astype(np.int16) - INK_LEVEL) <= 6
    ink = cv2.morphologyEx(ink.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))) > 0
    return e, ink, pm


def fetch_page(url, token, ms, page):
    """Line boxes (any text layer) and the ink trace's text strokes of a page, from the agent API."""
    import urllib.request
    def get(path):
        req = urllib.request.Request(url.rstrip("/") + path, headers={"Authorization": f"Bearer {token}"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    boxes, strokes = [], []
    try:
        for layer in get(f"/api/manuscripts/{ms}/pages/{page}/text"):
            boxes += [l["box"] for l in layer.get("lines", []) if l.get("box")]
    except Exception:
        pass
    try:
        names = [o["layer"] for o in get(f"/api/manuscripts/{ms}/pages/{page}/overlays") if o["layer"].split(".part")[0] == "inktrace"]
        for n in names:
            d = get(f"/api/manuscripts/{ms}/pages/{page}/overlays/{n}")
            sx, sy = 1.0, 1.0
            strokes += [dict(pts=i["pts"], frame=(d["width"], d["height"])) for i in d["items"] if i["class"] == "text"]
    except Exception:
        pass
    return dict(boxes=boxes, strokes=strokes)


def writing_zone(shape, page_data, ink, paint=None):
    """Known writing: line boxes, the trace's text strokes, large plain-ink components; grown 10 px."""
    H, W = shape
    z = np.zeros((H, W), np.uint8)
    for b in page_data.get("boxes", []):
        if not isinstance(b, dict) or not all(isinstance(b.get(k), (int, float)) for k in "xywh"):
            continue
        x0, y0 = b["x"] * W, b["y"] * H                 # fractions of the page image
        x1, y1 = x0 + b["w"] * W, y0 + b["h"] * H
        cv2.rectangle(z, (int(x0), int(y0)), (int(x1), int(y1)), 1, -1)
    for st in page_data.get("strokes", []):
        fw, fh = st["frame"]
        p = np.asarray(st["pts"], np.float64).reshape(-1, 3)
        q = np.stack([p[:, 0] * W / fw, p[:, 1] * H / fh], 1).round().astype(np.int32)
        cv2.polylines(z, [q.reshape(-1, 1, 2)], False, 1, max(3, int(np.median(p[:, 2]) * 2)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink.astype(np.uint8), 8)
    big = np.flatnonzero(st[:, cv2.CC_STAT_AREA] >= BIG_INK)
    big = big[big > 0]
    z = cv2.dilate(z, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))
    if big.size:
        draw = np.isin(lab, big).astype(np.uint8)
        z |= cv2.dilate(draw, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (BIG_GROW, BIG_GROW)))
    if paint is not None:
        z |= cv2.dilate(paint.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
    return z > 0


def paint_mask(image_path, shape):
    """Painted areas: colour saturation well above the vellum's (green, red, blue washes), or None."""
    if not image_path or not Path(image_path).is_file():
        return None
    rgb = np.asarray(Image.open(image_path).convert("RGB"))
    if rgb.shape[:2] != shape:
        return None
    s = cv2.cvtColor(cv2.resize(rgb, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2HSV)[..., 1].astype(np.float32)
    h = cv2.cvtColor(cv2.resize(rgb, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2HSV)[..., 0].astype(np.float32)
    med = np.median(s)
    # vellum and brown ink sit at hue 8-25 (OpenCV 0-180); paint is far from that or much more saturated
    m = ((s > med + 45) | ((s > med + 15) & ((h < 5) | (h > 30)))).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    return cv2.resize(m, (shape[1], shape[0]), interpolation=cv2.INTER_NEAREST) > 0


def writing_block(shape, page_data):
    """The text block from the line boxes, else the trace's text strokes (2nd-98th percentile), or None."""
    H, W = shape
    xs, ys = [], []
    for b in page_data.get("boxes", []):
        if isinstance(b, dict) and all(isinstance(b.get(k), (int, float)) for k in "xywh"):
            xs += [b["x"] * W, (b["x"] + b["w"]) * W]; ys += [b["y"] * H, (b["y"] + b["h"]) * H]
    if not xs:
        for st in page_data.get("strokes", []):
            fw, fh = st["frame"]
            p = np.asarray(st["pts"], np.float64).reshape(-1, 3)
            xs += list(p[:, 0] * W / fw); ys += list(p[:, 1] * H / fh)
    if len(xs) < 4:
        return None
    x0, x1 = np.percentile(xs, [2, 98]); y0, y1 = np.percentile(ys, [2, 98])
    return int(x0), int(y0), int(x1), int(y1)


def text_block(ink):
    """Bounding box of the dense plain ink (the written and drawn block), robust to stray marks:
    rows/columns where the ink share passes 15 % of its 98th percentile."""
    rows, cols = ink.mean(1), ink.mean(0)
    def span(v):
        if not v.any():
            return 0, len(v)
        t = 0.15 * np.percentile(v[v > 0], 98)
        idx = np.flatnonzero(v > t)
        return int(idx[0]), int(idx[-1])
    y0, y1 = span(cv2.blur(rows.reshape(-1, 1), (1, 41)).ravel())
    x0, x1 = span(cv2.blur(cols.reshape(1, -1), (41, 1)).ravel())
    return x0, y0, x1, y1


def candidates(e, ink, zone=None, max_regions=PER_PAGE, block=None, pm=None):
    known = zone if zone is not None else cv2.dilate(ink.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))) > 0
    bright = (e >= BRIGHT) & ~ink
    density = cv2.blur(bright.astype(np.float32), (151, 151))
    # the page, without a 15 px band along its edge (the vellum's edge lights up after flattening)
    pm = pm if pm is not None else np.ones(e.shape, bool)
    page = cv2.erode(pm.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))) > 0
    n0, lab0, st0, _ = cv2.connectedComponentsWithStats(ink.astype(np.uint8), 8)
    small_ink = (st0[:, cv2.CC_STAT_AREA] < BIG_INK)[lab0] & ink
    cand = (bright | small_ink) & ~known & page & (density < DENSE)
    # long continuous bright curves (drawing outlines, folds, rules) and what touches them are not marks
    n1, lab1, st1, _ = cv2.connectedComponentsWithStats(cand.astype(np.uint8), 8)
    longc = np.flatnonzero(np.maximum(st1[:, cv2.CC_STAT_WIDTH], st1[:, cv2.CC_STAT_HEIGHT]) > MAX_LEN)
    longc = longc[longc > 0]
    if longc.size:
        near = cv2.dilate(np.isin(lab1, longc).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))) > 0
        cand &= ~near
    cand = cv2.morphologyEx(cand.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(cand, 8)
    keep = np.zeros(n, bool)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if MIN_LEN <= max(w, h) <= MAX_LEN and a / float(w * h) <= MAX_FILL and a >= 20:
            keep[i] = True
    strokes = keep[lab]
    if not strokes.any():
        return []
    groups = cv2.dilate(strokes.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61)))
    m, glab, gst, _ = cv2.connectedComponentsWithStats(groups, 8)
    tb = block if block is not None else text_block(ink)
    out = []
    for j in range(1, m):
        x, y, w, h, _ = gst[j]
        if max(w, h) > MAX_SIDE:
            continue
        sel = (glab[y:y + h, x:x + w] == j) & strokes[y:y + h, x:x + w]
        ncomp = len(set(np.unique(lab[y:y + h, x:x + w][sel])) - {0})
        if ncomp < MIN_MARKS:
            continue
        ring = e[max(0, y - 40):y + h + 40, max(0, x - 40):x + w + 40]
        ring = ring[(ring > 0) & (np.abs(ring.astype(np.int16) - INK_LEVEL) > 6)]
        bg = float(np.median(ring)) if ring.size else 0.0
        # dark ink counts as strong evidence (it is masked to 70 in the layer): treat it as full brightness
        vals = e[y:y + h, x:x + w][sel].astype(np.float32)
        vals[np.abs(vals - INK_LEVEL) <= 6] = 255.0
        inside = float(vals.mean())
        contrast = (inside - bg) / 255.0
        cx, cy = x + w / 2, y + h / 2
        margin = not (tb[0] <= cx <= tb[2] and tb[1] <= cy <= tb[3])
        score = ncomp * contrast * (1.0 + 0.5 * margin)
        out.append(dict(box=[int(x), int(y), int(x + w), int(y + h)], strokes=int(ncomp), contrast=round(contrast, 3),
                        where="margin" if margin else "between lines", score=round(float(score), 3)))
    out = [r for r in out if r["score"] >= MIN_SCORE]
    out.sort(key=lambda r: -r["score"])
    return out[:max_regions]


GROUP_SET = dict(id="erasure-candidates", name="Erasure finder candidates", kind="erasure", verdict="to judge")
GROUP_KEY = "erasure-candidates:possible-erased-marks"
MAX_MEMBERS = 120
MAX_CROP = 12_000      # bytes of data URL per member (the group body is capped at 2 MB)


def crop_png(kdir, box, side=150):
    """The region as a small greyscale PNG data URL: the photo (inverted layer, re-inverted) beside the
    erasure layer, with 30 px of context, under MAX_CROP bytes."""
    import base64, io
    e = Image.open(kdir / "erasure.jpg").convert("L")
    inv = kdir / "inverted.jpg"
    g = Image.open(inv).convert("L").point(lambda v: 255 - v) if inv.is_file() else e
    x0, y0, x1, y1 = box
    pad = 30
    b = (max(0, x0 - pad), max(0, y0 - pad), min(e.width, x1 + pad), min(e.height, y1 + pad))
    for s in (side, 120, 96, 72):
        a, c = g.crop(b), e.crop(b)
        k = s / max(a.width, a.height)
        a = a.resize((max(1, int(a.width * k)), max(1, int(a.height * k))))
        c = c.resize(a.size)
        out = Image.new("L", (a.width * 2 + 4, a.height), 255)
        out.paste(a, (0, 0)); out.paste(c, (a.width + 4, 0))
        buf = io.BytesIO(); out.save(buf, "PNG", optimize=True)
        url = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
        if len(url) <= MAX_CROP:
            return url
    return None


def build_group(cache, scan, pinned=()):
    """The glyph group of the best candidates over the book (score order), with `pinned` (page,
    candidate index) pairs kept in first (the positive controls)."""
    ms = scan["manuscript"]
    flat = [(pg, i, c) for pg, r in scan["pages"].items() for i, c in enumerate(r["candidates"])]
    flat.sort(key=lambda t: -t[2]["score"])
    chosen = [t for t in flat if (t[0], t[1]) in set(pinned)]
    chosen += [t for t in flat if (t[0], t[1]) not in set(pinned)]
    members, n_margin = [], 0
    for pg, i, c in chosen:
        if len(members) >= MAX_MEMBERS:
            break
        kd = Path(cache) / ms / pg / scan["pages"][pg]["key"]
        members.append(dict(id=f"{pg}:{i}", page=pg, line=c["where"], dist=round(float(c["score"]), 3),
                            page_bbox=[float(v) for v in c["box"]], bbox_frame="page", crop_png_url=crop_png(kd, c["box"])))
        n_margin += c["where"] == "margin"
    return dict(set=GROUP_SET, label="Possible erased marks", n=len(flat), verdict="to judge",
                eva_composition={}, hands={"margin": n_margin, "between lines": len(members) - n_margin},
                representative=members[0]["id"] if members else None, members=members)


def put_group(url, token, ms, group):
    import urllib.request
    req = urllib.request.Request(f"{url.rstrip('/')}/api/manuscripts/{ms}/glyph-groups/{GROUP_KEY}", method="PUT",
                                 data=json.dumps(group).encode(), headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())


def overlap(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    return ix * iy


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python3 -m tools.stroketrace.erasure_candidates")
    ap.add_argument("cmd", choices=["scan", "check", "push"])
    ap.add_argument("--in", dest="inp", default=None, help="push: a scan's JSON")
    ap.add_argument("--pin", action="append", default=[], help="push: PAGE:INDEX kept in first (positive controls)")
    ap.add_argument("--cache", required=True)
    ap.add_argument("--manuscript", default="voynich")
    ap.add_argument("--page", action="append", default=[])
    ap.add_argument("--box", default=None, help="check: X0,Y0,X1,Y1 in page pixels")
    ap.add_argument("--out", default=None)
    ap.add_argument("--url", default=get("workshop_url"))
    ap.add_argument("--images", default=str(images_dir()),
                    help="the page photos (<n>-<page>.jpg), for the paint mask")
    ap.add_argument("--token-file", default=str(get_path("workshop_token_file") or main_root() / "var" / "workshop-sync.token"))
    a = ap.parse_args(argv)
    if a.cmd == "push":
        scan = json.loads(Path(a.inp).read_text())
        pins = [(p.rsplit(":", 1)[0], int(p.rsplit(":", 1)[1])) for p in a.pin]
        g = build_group(a.cache, scan, pins)
        r = put_group(a.url, Path(a.token_file).read_text().strip(), scan["manuscript"], g)
        print(json.dumps(dict(key=GROUP_KEY, members=len(g["members"]), of=g["n"], response=r)))
        return 0
    pages = a.page or sorted(p.name for p in (Path(a.cache) / a.manuscript).iterdir() if p.is_dir())
    res, skipped = {}, []
    for pg in pages:
        kd = latest_dir(a.cache, a.manuscript, pg)
        if kd is None or not (kd / "erasure.jpg").is_file():
            skipped.append(pg)
            continue
        e, ink, pm = load(kd)
        pd = fetch_page(a.url, Path(a.token_file).read_text().strip(), a.manuscript, pg)
        photo = next(iter(sorted(Path(a.images).glob(f"*-{pg}.jpg"))), None) if a.images else None
        zone = writing_zone(e.shape, pd, ink, paint_mask(photo, e.shape))
        res[pg] = dict(key=kd.name, size=[int(e.shape[1]), int(e.shape[0])], line_boxes=len(pd["boxes"]), text_strokes=len(pd["strokes"]),
                       candidates=candidates(e, ink, zone, block=writing_block(e.shape, pd), pm=pm))
        print(f"{pg}: {len(res[pg]['candidates'])} candidate regions", flush=True)
    if a.cmd == "check":
        box = [int(v) for v in a.box.split(",")]
        for pg, r in res.items():
            hits = [c for c in r["candidates"] if overlap(c["box"], box) > 0]
            print(json.dumps(dict(page=pg, box=box, hits=hits), indent=1))
    if a.out:
        Path(a.out).write_text(json.dumps(dict(manuscript=a.manuscript, pages=res, skipped=skipped), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
