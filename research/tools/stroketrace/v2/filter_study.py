"""Which preprocessing finds the ink the tracer misses, without adding false ink? (development data only)

python3 -m tools.stroketrace.v2.filter_study --images DIR --agent-url URL --token-file F --out OUT.json

Development ground truth only: data96/gt_A.json, data96/gt_B.json and data96v2/regression.json (the frozen
held-out set, data96v2/gt_heldout.json, is not touched; a filter chosen here needs a fresh held-out set).

Per snippet (box + context window), each view gives a binary ink mask:
  tracer_inkmask  the current v1 ink mask (learned fusion + hysteresis; the 'inkmask' layer)
  otsu_gray       one global Otsu threshold on the flattened grey image (the plain single-threshold case)
  sauvola         Sauvola local threshold on the flattened grey image (49 px, k 0.2)
  redfree_otsu    Otsu on the flattened red-free (green+blue) image
  inksharp        tools/stroketrace/inksharp.ink_only (stroke-scale contrast + fold / shadow rejection)
Scores inside the box: GT centreline recall (share of GT centreline points within 2 px of mask ink) and
precision (share of mask pixels within 4 px of a GT centreline; untraced faint marks count against every view).
Blank parchment: 64 x 64 windows from 12 pages, at least 40 px from every Round 112 glyph instance, low colour
saturation (no paint), inside the vellum (gutters, folds and shadows included): share of pixels called ink.
"""
import argparse
import json
import random
import urllib.request
from pathlib import Path

from voyconfig import get  # tools run from the repo root

import cv2
import numpy as np
from PIL import Image

from .. import enhance, metrics as M, trace
from .. import inksharp

ROOT = Path(__file__).resolve().parents[3]
CTX = 160


def masks(rgb):
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    page = enhance.page_region(gray)
    fg = np.clip(gray / enhance.background(gray, 6.0), 0, 1.25)
    out = {}
    model = json.loads((ROOT / "tools/stroketrace/fusion_model.json").read_text())
    out["tracer_inkmask"] = trace.ink_mask(enhance.ink_probability(rgb, 6.0, model=model), trace.DEFAULTS)
    out["otsu_gray"] = ~enhance._otsu01(np.clip(fg, 0, 1), page) & page
    out["sauvola"] = enhance.sauvola(np.clip(fg, 0, 1).astype(np.float32), 48, 0.2) & page
    rf = inksharp._flat_redfree(rgb)
    out["redfree_otsu"] = ~enhance._otsu01(np.clip(rf, 0, 1), page) & page
    out["inksharp"] = inksharp.ink_only(rgb)
    return out


def snippets():
    for f in ("data96/gt_A.json", "data96/gt_B.json", "data96v2/regression.json"):
        for s in json.loads((ROOT / f).read_text())["snippets"]:
            if s.get("strokes"):
                yield f, s


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", required=True)
    ap.add_argument("--agent-url", default=get("workshop_url"))
    ap.add_argument("--token-file", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    rows = []
    for f, s in snippets():
        im = np.asarray(Image.open(Path(a.images) / s["image"]).convert("RGB"))
        x0, y0, x1, y1 = [int(v) for v in s["box"]]
        X0, Y0 = max(0, x0 - CTX), max(0, y0 - CTX)
        X1, Y1 = min(im.shape[1], x1 + CTX), min(im.shape[0], y1 + CTX)
        crop = np.ascontiguousarray(im[Y0:Y1, X0:X1])
        ms = masks(crop)
        polys = [np.asarray(st["pts"], float) - [X0, Y0] for st in s["strokes"]]
        dm = M.dist_map(polys, crop.shape[:2])
        gt_pts = np.concatenate([M.resample_xy(p, 1.0) for p in polys])
        box = np.zeros(crop.shape[:2], bool)
        box[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = True
        r = {"source": f, "id": s["id"], "page": s["page"]}
        for k, m in ms.items():
            ink_d = cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5)
            rec = float((M._sample(ink_d, gt_pts) <= 2.0).mean())
            mm = m & box
            prec = float((dm[mm] <= 4.0).mean()) if mm.any() else float("nan")
            r[k] = {"recall": round(rec, 4), "precision": round(prec, 4)}
        rows.append(r)
        print(s["id"], {k: (r[k]["recall"], r[k]["precision"]) for k in ms}, flush=True)

    tok = Path(a.token_file).read_text().strip()

    def get(path):
        req = urllib.request.Request(a.agent_url + path, headers={"Authorization": "Bearer " + tok})
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read())

    rng = random.Random(9696)
    pages = ["f3r", "f9v", "f17r", "f26v", "f33r", "f42r", "f55v", "f66r", "f78r", "f88r", "f103r", "f111v"]
    names = {p.name.split("-", 1)[1].rsplit(".", 1)[0]: p for p in Path(a.images).glob("*.jpg")}
    blank = {k: [] for k in ("tracer_inkmask", "otsu_gray", "sauvola", "redfree_otsu", "inksharp")}
    nwin = 0
    for pg in pages:
        if pg not in names:
            continue
        im = np.asarray(Image.open(names[pg]).convert("RGB"))
        H, W = im.shape[:2]
        inst = get(f"/api/manuscripts/voynich/pages/{pg}/glyph-instances")["instances"]
        occ = np.zeros((H, W), np.uint8)
        for g in inst:
            b = g["box"]
            cv2.rectangle(occ, (int(b[0] * W) - 40, int(b[1] * H) - 40), (int(b[2] * W) + 40, int(b[3] * H) + 40), 1, -1)
        sat = cv2.cvtColor(im, cv2.COLOR_RGB2HSV)[..., 1]
        page = enhance.page_region(cv2.cvtColor(im, cv2.COLOR_RGB2GRAY).astype(np.float32))
        got = 0
        for _ in range(4000):
            if got >= 12:
                break
            x, y = rng.randrange(200, W - 264), rng.randrange(200, H - 264)
            if occ[y:y + 64, x:x + 64].any() or not page[y:y + 64, x:x + 64].all() or np.percentile(sat[y:y + 64, x:x + 64], 90) > 90:
                continue
            crop = np.ascontiguousarray(im[y - 200:y + 264, x - 200:x + 264])
            for k, m in masks(crop).items():
                blank[k].append(float(m[200:264, 200:264].mean()))
            got += 1
            nwin += 1
        print(pg, "blank windows", got, flush=True)

    summ = {}
    for k in blank:
        rec = np.array([r[k]["recall"] for r in rows])
        prec = np.array([r[k]["precision"] for r in rows])
        summ[k] = {"recall_mean": round(float(np.mean(rec)), 4), "recall_min": round(float(np.min(rec)), 4),
                   "precision_mean": round(float(np.nanmean(prec)), 4),
                   "blank_ink_share_mean": round(float(np.mean(blank[k])), 5), "blank_windows_with_any_ink": round(float(np.mean(np.array(blank[k]) > 0.001)), 4)}
    out = {"note": __doc__.split("\n\n")[0], "n_snippets": len(rows), "n_blank_windows": nwin, "summary": summ, "per_snippet": rows}
    Path(a.out).write_text(json.dumps(out, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
