#!/usr/bin/env python3
"""Round 24 / issue #160, parts 2 and 3: paint map + ink-only pages.  DATA ONLY: no text statistics.

For every manuscript page image (library/manuscripts/voynich/source, orders 3-206):
  * classify pixels into vellum / ink / green / blue / red_brown / yellow_ochre / other_pigment (paintlib24.classify)
  * write per-page class shares, a 4x3 grid of paint shares, an overlay PNG (results24/paint_overlays/)
  * for pages whose lines are in the round-22 manifest: per line, the pigment on the text band and in a ring around it
    (deskewed with the round-17 angle, so boxes line up), plus a low-confidence "paint over text" flag
  * write a paint-removed (ink-only) gray image to var/ink_only/<label>.jpg, and for manifest pages the deskewed
    darkness npz in var/ink_only/dark/ (same format as results17/cache/dark)
Outputs: data24/paint_map.json, data24/ink_only_manifest.json (round-22 format), data24/ink_only_images_manifest.json
"""
import sys, json, pathlib, re, time, collections, multiprocessing as mp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import cv2
import paintlib24 as P

B = P.BASE
OUT_DATA = B / "data24"
OUT_RES = B / "results24"
OVER = OUT_RES / "paint_overlays"
INKDIR = B / "var" / "ink_only"
R22 = B / "results22" / "work" / "voynich_manifest.json"
DARK17 = B / "results17" / "cache" / "dark"
N_WORKERS = 4
GRID = (4, 3)   # rows, cols
PAINT_KEYS = ["green", "blue", "red_brown", "yellow_ochre", "other_pigment"]
LINE_ON_MIN = 0.03      # paint share of the text band for a dominant pigment to be reported
LINE_FLAG_ON = 0.10     # paint share of the text band for the paint-over-text candidate flag
LINE_FLAG_TOUCH = 0.25  # share of the band's ink pixels within 3 px of paint for the flag


def inventory():
    out = []
    for p in sorted(P.SRC.glob("*.jpg")):
        order, label = p.stem.split("-", 1)
        if 3 <= int(order) <= 206:
            out.append((int(order), label, str(p)))
    return out


def deskew_cls(cls, theta, ty_full):
    """Deskew the half-res label map with the round-17 affine (scaled to half res). 7 = outside the image."""
    d = P.deskew(cls.astype(np.uint8) + 1, theta, ty_full * P.SCALE, interp=cv2.INTER_NEAREST)
    d = d.astype(np.int16) - 1
    d[d < 0] = P.OUTSIDE
    return d.astype(np.uint8)


def count_classes(region_cls):
    valid = region_cls != P.OUTSIDE
    n = int(valid.sum())
    if n == 0:
        return None
    return n, {k: int((region_cls == c).sum()) for k, c in
               (("vellum", P.VELLUM), ("ink", P.INK), ("green", P.GREEN), ("blue", P.BLUE), ("red_brown", P.RED),
                ("yellow_ochre", P.YELLOW), ("other_pigment", P.OTHER))}


def line_stats(cls_d, lines):
    """cls_d: deskewed half-res label map.  lines: round-22 line boxes in full-res deskewed pixels."""
    Hh, Wh = cls_d.shape
    out = []
    ink_d = (cls_d == P.INK)
    pig_d = np.isin(cls_d, P.PAINT)
    pig_near = cv2.dilate(pig_d.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)   # within 3 px
    for ln in lines:
        s = P.SCALE
        pitch = ln["pitch"] * s
        cy = ln["cy"] * s
        x0, x1 = ln["x0"] * s, ln["x1"] * s
        ya, yb = int(max(0, cy - 0.5 * pitch)), int(min(Hh, cy + 0.5 * pitch))
        xa, xb = int(max(0, x0)), int(min(Wh, x1))
        m = pitch
        ya2, yb2 = int(max(0, cy - 0.5 * pitch - m)), int(min(Hh, cy + 0.5 * pitch + m))
        xa2, xb2 = int(max(0, x0 - m)), int(min(Wh, x1 + m))
        if yb <= ya or xb <= xa:
            out.append(dict(line_id=ln["id"], error="empty band"))
            continue
        band = cls_d[ya:yb, xa:xb]
        r = count_classes(band)
        ring = cls_d[ya2:yb2, xa2:xb2].copy()
        ring[ya - ya2:yb - ya2, xa - xa2:xb - xa2] = P.OUTSIDE        # blank out the band itself
        rr = count_classes(ring)
        rec = dict(line_id=ln["id"])
        if r is None:
            rec["error"] = "band outside image"
            out.append(rec)
            continue
        n, c = r
        on = {k: round(c[k] / n, 4) for k in PAINT_KEYS}
        rec["on_text"] = on
        tot_on = sum(on.values())
        rec["on_text_paint_share"] = round(tot_on, 4)
        rec["on_text_dominant"] = max(on, key=on.get) if max(on.values()) >= LINE_ON_MIN else "none"
        if rr:
            n2, c2 = rr
            near = {k: round(c2[k] / n2, 4) for k in PAINT_KEYS}
            rec["next_to_text"] = near
            rec["next_to_dominant"] = max(near, key=near.get) if max(near.values()) >= LINE_ON_MIN else "none"
        ib = ink_d[ya:yb, xa:xb]
        nink = int(ib.sum())
        touch = float((ib & pig_near[ya:yb, xa:xb]).sum()) / nink if nink >= 30 else None
        rec["ink_px"] = nink
        rec["ink_touching_paint_frac"] = None if touch is None else round(touch, 4)
        rec["paint_over_text_candidate"] = bool(tot_on >= LINE_FLAG_ON or (touch is not None and touch >= LINE_FLAG_TOUCH))
        out.append(rec)
    return out


def grid_shares(cls):
    H, W = cls.shape
    rows, cols = GRID
    cells = []
    for i in range(rows):
        for j in range(cols):
            reg = cls[i * H // rows:(i + 1) * H // rows, j * W // cols:(j + 1) * W // cols]
            r = count_classes(reg)
            if r is None or r[0] < 500:
                cells.append(None)
            else:
                n, c = r
                cells.append([round(c[k] / n, 3) for k in PAINT_KEYS])
    return cells


def _one(item):
    order, label, path = item
    t0 = time.time()
    rgb = P.load_rgb(path)
    H, W = rgb.shape[:2]
    R = P.classify(rgb)
    cls = R["cls"]
    sh, npx = P.shares(cls)
    rec = dict(order=order, label=label, image=str(pathlib.Path(path).relative_to(B)), size_px=[W, H],
               mask_px_half_res=npx, shares=sh,
               paint_share_total=round(sum(sh[k] for k in PAINT_KEYS), 5),
               grid_4x3_rowmajor_paint_shares=grid_shares(cls))
    # overlay
    small = R["small"]
    s = 420.0 / small.shape[0]
    a = cv2.resize(small, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    b = cv2.resize(P.colour_map(cls), None, fx=s, fy=s, interpolation=cv2.INTER_NEAREST)
    cv2.imwrite(str(OVER / f"{label}.png"), np.hstack([a, b])[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 9])
    # ink-only
    G = P.load_gray_full(path)
    Rg = P.paint_region(cls)
    out, st = P.ink_only_gray(G, Rg, cls, R["gray"])
    rec["ink_only"] = dict(st, file=f"var/ink_only/{label}.jpg")
    cv2.imwrite(str(INKDIR / f"{label}.jpg"), out, [cv2.IMWRITE_JPEG_QUALITY, 95])
    # darkness before/after inside the paint region (how much of the painted area still reads as ink)
    if Rg.any():
        Rf = cv2.resize(Rg.astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST).astype(bool)
        d0 = P.darkness_of(G)
        d1 = P.darkness_of(out.astype(np.float32))
        rec["ink_only"]["dark_gt_0.15_in_paint_region_before"] = round(float((d0[Rf] > 38).mean()), 4)
        rec["ink_only"]["dark_gt_0.15_in_paint_region_after"] = round(float((d1[Rf] > 38).mean()), 4)
    # round-22 lines
    z = DARK17 / f"{label}.npz"
    lines = LINES.get(label)
    if z.exists() and lines is not None:
        zz = np.load(z)
        theta, ty = float(zz["theta"]), float(zz["ty"])
        cls_d = deskew_cls(cls, theta, ty)
        rec["lines"] = line_stats(cls_d, lines)
        rec["n_lines_flagged_paint_over_text"] = sum(1 for l in rec["lines"] if l.get("paint_over_text_candidate"))
        d_ink = P.darkness_of(P.deskew(out.astype(np.float32), theta, ty))
        assert d_ink.shape == zz["d"].shape, (label, d_ink.shape, zz["d"].shape)
        (INKDIR / "dark").mkdir(exist_ok=True)
        np.savez_compressed(INKDIR / "dark" / f"{label}.npz", d=d_ink, ty=np.array(ty), theta=np.array(theta))
        rec["ink_only"]["darkness_npz"] = f"var/ink_only/dark/{label}.npz"
        rec["ink_only"]["darkness_differs_from_original_frac"] = round(float((d_ink != zz["d"]).mean()), 5)
    rec["seconds"] = round(time.time() - t0, 1)
    return rec


def init():
    global LINES
    m = json.load(open(R22))
    LINES = {p["id"]: p["lines"] for p in m["pages"]}


if __name__ == "__main__":
    for d in (OUT_DATA, OUT_RES, OVER, INKDIR):
        d.mkdir(parents=True, exist_ok=True)
    inv = inventory()
    if len(sys.argv) > 1:
        keep = set(sys.argv[1:])
        inv = [x for x in inv if x[1] in keep]
    init()
    pages = {}
    with mp.Pool(N_WORKERS, initializer=init) as pool:
        for rec in pool.imap_unordered(_one, inv):
            pages[rec["label"]] = rec
            print(rec["label"], rec["paint_share_total"], rec["seconds"], flush=True)
    if len(sys.argv) > 1:
        sys.exit(0)
    pages = dict(sorted(pages.items(), key=lambda kv: kv[1]["order"]))
    meta = dict(
        issue=160, built_by="scripts24/241_build_paint_and_ink_only.py",
        note="Data only. No text statistic is computed from this file. Shares are fractions of the eroded page mask at 0.5x resolution.",
        classes=[P.CLASS_NAMES[k] for k in (P.VELLUM, P.INK, P.GREEN, P.BLUE, P.RED, P.YELLOW, P.OTHER)],
        thresholds={k: (list(v) if isinstance(v, tuple) else v) for k, v in P.CFG.items()},
        ink_only_params=P.INK_ONLY,
        line_rules=dict(text_band="cy +- 0.5 pitch, x0..x1 of the round-22 line box", ring="band expanded by 1 pitch on all sides, band excluded",
                        dominant_min_share=LINE_ON_MIN, flag_paint_share=LINE_FLAG_ON, flag_ink_touch_frac=LINE_FLAG_TOUCH),
        grid="4 rows x 3 cols over the image, row-major; each cell = [green, blue, red_brown, yellow_ochre, other_pigment] shares; null if <500 mask px",
        n_pages=len(pages),
        n_pages_with_line_boxes=sum(1 for p in pages.values() if "lines" in p),
    )
    json.dump(dict(meta=meta, pages=pages), open(OUT_DATA / "paint_map.json", "w"), separators=(",", ":"))
    # ink-only manifests (round-22 format)
    m22 = json.load(open(R22))
    man = dict(name="Voynich ink-only (paint removed)", pages=[], params=m22["params"])
    for p in m22["pages"]:
        if p["id"] in pages and "darkness_npz" in pages[p["id"]]["ink_only"]:
            man["pages"].append(dict(id=p["id"], darkness_npz=str(B / pages[p["id"]]["ink_only"]["darkness_npz"]), lines=p["lines"]))
    json.dump(man, open(OUT_DATA / "ink_only_manifest.json", "w"), indent=1)
    man2 = dict(name="Voynich ink-only (paint removed), full image set", pages=[
        dict(id=l, image=str(B / p["ink_only"]["file"])) for l, p in pages.items()], params=m22["params"])
    json.dump(man2, open(OUT_DATA / "ink_only_images_manifest.json", "w"), indent=1)
    print("done", len(pages))
