"""Round 113 step 1: page accounting (prereg section 1). Resumable: one JSON + one map file per page.

python3 scripts113/1131_accounting.py [--pass 1|2] [--pages f1r,f2r] [--workers 2]
pass 1: before segmentation (drawing ink from long components and paint rims only).
pass 2: final, with the object polygons of data113/objects.json (drawing ink also from 'inside an object').
Outputs: data113/accounting/<page>.json (pass 2) or var/r113/acc1/<page>.json (pass 1);
maps var/r113/maps{1,2}/<page>.npz (cls, conf at 0.5x; plus the paint posterior and colour class).
"""
import argparse
import json
import os
import sys
import time
import traceback
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib113 as L  # noqa: E402
import numpy as np  # noqa: E402
import cv2  # noqa: E402

OBJ_FILE = L.DATA / "objects.json"


def load_polys(page, shape):
    """Object polygons of the page rasterised at 0.5x (pass 2)."""
    m = np.zeros(shape, np.uint8)
    if not OBJ_FILE.exists():
        return m.astype(bool), []
    objs = [o for o in json.loads(OBJ_FILE.read_text())["objects"] if o["page"] == page and o["level"] == "object"]
    for o in objs:
        pts = (np.asarray(o["polygon"], np.float32) * L.SCALE).round().astype(np.int32)
        if len(pts) >= 3:
            cv2.fillPoly(m, [pts.reshape(-1, 1, 2)], 1)
    return m.astype(bool), objs


def run(job):
    page, path, pas, outdir, mapdir = job
    out = Path(outdir) / f"{page}.json"
    if out.exists():
        return page, "skip", 0.0
    t0 = time.time()
    rgb = L.load_rgb(path)
    r = L.classify(rgb)
    H, W = r["mask"].shape
    post = L.v2_paint_posterior_small(rgb, (H, W))
    del rgb
    mask, marked, dark, chrom = r["mask"], r["marked"], r["dark"], r["chrom"]
    dL, C, cls24 = r["dL"], r["C"], r["cls"]
    # D2: faint dark marks count as ink when they are not strongly chromatic (data24 ink chroma limit)
    ink = marked & dark & ((cls24 == L.P24.INK) | (C < L.P24.CFG["ink_chroma_max"])) & (post < 0.5)
    doc, src = L.load_strokes(page)
    pitch = L.page_pitch(doc) or 38.0           # book median pitch at 0.5x (~76 px full size) where no lines
    tw = L.text_stroke_width(doc) or 2.6
    cls = np.zeros((H, W), np.uint8)
    conf = np.zeros((H, W), np.float32)

    def assign(sel, code, c):
        sel = sel & (cls == 0)
        cls[sel] = code
        conf[sel] = c if np.isscalar(c) else c[sel]

    # 1 text: marked pixels within 2 px of a v2 (else v1) text stroke
    tm, lid, tconf, lnames = L.raster_strokes(doc, (H, W), "text", tol=2)
    assign(marked & (tm > 0), L.C_TEXT, tconf)
    # text-line hull (for the margin rule)
    hull = np.zeros((H, W), np.uint8)
    ys, xs = np.nonzero(tm)
    if len(xs) > 50:
        pts = np.stack([xs, ys], 1).astype(np.int32)[:: max(1, len(xs) // 20000)]
        cv2.fillConvexPoly(hull, cv2.convexHull(np.ascontiguousarray(pts, np.int32)), 1)
    polys, objs = (load_polys(page, (H, W)) if pas == 2 else (np.zeros((H, W), bool), []))
    if polys.any():
        ys, xs = np.nonzero(polys)
        pts = np.stack([xs, ys], 1).astype(np.int32)[:: max(1, len(xs) // 20000)]
        if len(xs) > 50:
            allp = np.concatenate([pts, np.stack(np.nonzero(hull)[::-1], 1).astype(np.int32)[::50]]) if hull.any() else pts
            hull = np.zeros((H, W), np.uint8)
            cv2.fillConvexPoly(hull, cv2.convexHull(np.ascontiguousarray(allp, np.int32)), 1)
    # 2/5 text-like clusters (label text; margin additions in the margin band)
    rest_ink = ink & (cls == 0)
    zmap, clusters = L.text_like_clusters(rest_ink, pitch, tw)
    ys, xs = np.nonzero(mask)
    if len(xs):
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    else:
        x0, x1, y0, y1 = 0, W - 1, 0, H - 1
    band = np.zeros((H, W), bool)
    bw, bh = int(0.12 * (x1 - x0)), int(0.12 * (y1 - y0))
    band[y0:y0 + bh, :] = True
    band[y1 - bh:y1 + 1, :] = True
    band[:, x0:x0 + bw] = True
    band[:, x1 - bw:x1 + 1] = True
    folio_zone = np.zeros((H, W), bool)
    folio_zone[y0:y0 + int(0.08 * (y1 - y0)), x1 - int(0.30 * (x1 - x0)):x1 + 1] = True
    margin_zone = (band & (hull == 0)) | folio_zone
    for c in clusters:
        bx0, by0, bx1, by1 = c["box"]
        c["margin"] = bool(margin_zone[(by0 + by1) // 2, (bx0 + bx1) // 2])
        c["folio_number"] = bool(folio_zone[(by0 + by1) // 2, (bx0 + bx1) // 2])
    isz = np.isfinite(zmap)
    zc = np.where(isz, L.sigmoid(np.nan_to_num(zmap)), 0).astype(np.float32)
    # deviation D1 (dated in the report): margin clusters are margin additions before the general label rule
    assign(rest_ink & isz & margin_zone, L.C_MARGIN, zc)
    assign(rest_ink & isz, L.C_LABEL, zc)
    # 3 drawing ink: long components, paint rims, inside objects
    rest_ink = ink & (cls == 0)
    n, lab, st, cen = L.components(rest_ink)
    if n > 1:
        skl = L.skeleton_lengths(lab, n)
        long_ = np.zeros(n, bool)
        long_[1:] = skl[1:] > 3 * pitch
        assign(rest_ink & long_[lab], L.C_DRAW, 0.9)
    paintpx = marked & ~ink & (cls == 0)
    pz = cv2.dilate(((cls24 >= L.P24.GREEN) & (cls24 <= L.P24.OTHER) | (post >= 0.5)).astype(np.uint8),
                    cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
    assign(ink & pz, L.C_DRAW, 0.8)
    if polys.any():
        assign(ink & polys, L.C_DRAW, 0.75)
    # 4 paint by colour
    hue = r["hue"]
    pc = np.zeros((H, W), np.uint8)
    for k, code in L.P24_TO_C.items():
        pc[cls24 == k] = code
    # pixels data24 dropped as specks (or ink-coloured with high posterior): colour from hue, low confidence
    cfg = L.P24.CFG
    hc = np.full((H, W), L.C_OTHERP, np.uint8)
    hc[(hue >= 360 + cfg["hue_red"][0]) | (hue < cfg["hue_red"][1])] = L.C_RED
    hc[(hue >= cfg["hue_yellow"][0]) & (hue < cfg["hue_yellow"][1])] = L.C_YELLOW
    hc[(hue >= cfg["hue_green"][0]) & (hue < cfg["hue_green"][1])] = L.C_GREEN
    hc[(hue >= cfg["hue_blue"][0]) & (hue < cfg["hue_blue"][1])] = L.C_BLUE
    kept = pc > 0
    pconf = (0.6 + 0.4 * np.clip((C - 9.0) / 9.0, 0, 1)).astype(np.float32)
    sel = paintpx & kept
    cls[sel] = pc[sel]
    conf[sel] = pconf[sel]
    inkpaint = marked & dark & ~ink & (post >= 0.5) & (cls == 0)
    cls[inkpaint] = hc[inkpaint]
    conf[inkpaint] = post[inkpaint]
    sel = paintpx & ~kept & (cls == 0)
    cls[sel] = hc[sel]
    conf[sel] = 0.4
    # 6 stains and damage on what is left
    left = marked & ((cls == 0) | (conf < L.CONF_T))
    n, lab, st, cen = L.components(left)
    gray = r["gray"]
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    gmag = np.hypot(gx, gy)
    ref_lab = L.components(ink & (cls == L.C_TEXT))
    ink_edge = float(np.median(L.boundary_gradient(ref_lab[1], ref_lab[0], gmag)[1:])) if ref_lab[0] > 1 else 60.0
    stain = np.zeros((H, W), bool)
    if n > 1:
        bg = L.boundary_gradient(lab, n, gmag)
        area = st[:, cv2.CC_STAT_AREA]
        diffuse = (bg < 0.35 * ink_edge) & (area >= 400)
        diffuse[0] = False
        edgek = cv2.dilate((~mask).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        touch = np.bincount(lab[edgek & (lab > 0)], minlength=n) > 0
        dull = np.bincount(lab.ravel(), weights=((C >= 9) & (C < 14)).ravel(), minlength=n) / np.maximum(area, 1) > 0.5
        sk = (touch & dull)
        sk[0] = False
        stain = (diffuse | sk)[lab]
    hole = marked & (gray < 70)
    for sel, cv in ((stain, 0.7), (hole, 0.8)):
        s2 = sel & ((cls == 0) | (conf < L.CONF_T))
        cls[s2] = L.C_STAIN
        conf[s2] = cv
    # 7 unaccounted
    un = marked & ((cls == 0) | (conf < L.CONF_T))
    cls_out = cls.copy()
    cls_out[un] = L.C_UNACC
    cls_out[~marked] = 0
    # stats
    tot = int(marked.sum())
    counts = {L.CLASS[k]: int((cls_out == k).sum()) for k in L.CLASS}
    n, lab, st, cen = L.components(un)
    order = np.argsort(-st[1:, cv2.CC_STAT_AREA])[:200] + 1 if n > 1 else []
    rgb_small = r["small"]
    leftovers = []
    for k in order:
        x, y, w, h, a = (int(v) for v in st[k])
        mean = rgb_small[lab == k].mean(0) if a < 50000 else rgb_small[y:y + h, x:x + w].reshape(-1, 3).mean(0)
        leftovers.append(dict(box_full=[int(x / L.SCALE), int(y / L.SCALE), int((x + w) / L.SCALE), int((y + h) / L.SCALE)],
                              area_px_half=a, mean_rgb=[int(v) for v in mean]))
    res = dict(page=page, section=L.section_of(page), pass_=pas, trace=src, pitch_half=round(pitch, 1),
               text_stroke_w_half=round(tw, 2), shape_half=[H, W], page_mask_px=int(mask.sum()),
               outside_mask_px=int((~mask).sum()), marked_px=tot,
               marked_share_of_mask=round(tot / max(1, int(mask.sum())), 5),
               counts=counts, shares={k: round(v / max(tot, 1), 5) for k, v in counts.items()},
               accounted_pct=round(100.0 * (1 - counts["unaccounted"] / max(tot, 1)), 3),
               n_label_clusters=sum(1 for c in clusters if not c["margin"]), n_margin_clusters=sum(1 for c in clusters if c["margin"]),
               n_folio_number_clusters=sum(1 for c in clusters if c["folio_number"]),
               label_clusters=[dict(box_full=[int(v / L.SCALE) for v in c["box"]], n=c["n"], conf=round(float(L.sigmoid(c["z"])), 3),
                                    margin=c["margin"], folio_number=c["folio_number"]) for c in clusters],
               lines={str(k): v for k, v in lnames.items()}, n_objects_used=len(objs),
               unaccounted_components=leftovers, seconds=round(time.time() - t0, 1))
    Path(mapdir).mkdir(parents=True, exist_ok=True)
    np.savez_compressed(Path(mapdir) / f"{page}.npz", cls=cls_out, conf=(np.clip(conf, 0, 1) * 255).astype(np.uint8),
                        post=(post * 255).astype(np.uint8), paintc=np.where(np.isin(cls_out, L.PAINT_CODES), cls_out, 0).astype(np.uint8),
                        mask=mask, lid=lid.astype(np.int16), dL=np.clip(dL, -100, 50).astype(np.float16),
                        C=np.clip(C, 0, 100).astype(np.float16))
    L.atomic_json(res, out)
    return page, "ok", res["accounted_pct"]


def v2_complete():
    """The v2 book run is finished (its watchdog's rule), or it has stopped for good (R113_ALLOW_V1=1)."""
    if os.environ.get("R113_ALLOW_V1") == "1" or (L.VAR / "ALLOW_V1").exists():
        return True
    f = L.V2_PAGES.parent / "run_summary.json"
    try:
        d = json.loads(f.read_text())
        return d["n_pages"] >= 200 and d["ok"] + d["skipped"] == d["n_pages"] and not d["errors"]
    except Exception:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pass", dest="pas", type=int, default=1)
    ap.add_argument("--pages", default="")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--require-v2", action="store_true", help="skip pages the v2 book run has not reached (until it is complete)")
    a = ap.parse_args()
    outdir = L.DATA / "accounting" if a.pas == 2 else L.VAR / "acc1"
    mapdir = L.VAR / f"maps{a.pas}"
    want = set(a.pages.split(",")) if a.pages else None
    jobs = [(p, str(path), a.pas, str(outdir), str(mapdir)) for p, path in L.pages() if not want or p in want]
    if a.require_v2 and not v2_complete():
        jobs = [j for j in jobs if (L.V2_PAGES / f"{j[0]}.json").exists()]
    print(f"{time.strftime('%H:%M:%S')} pass {a.pas}: {len(jobs)} pages, {a.workers} workers", flush=True)
    with Pool(a.workers, maxtasksperchild=8) as pool:
        for page, st, v in pool.imap_unordered(_safe, jobs):
            print(f"{time.strftime('%H:%M:%S')} {page} {st} {v}", flush=True)


def _safe(job):
    try:
        return run(job)
    except Exception:
        return job[0], "ERROR " + traceback.format_exc().replace("\n", " | ")[-800:], 0.0


if __name__ == "__main__":
    main()
