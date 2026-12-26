"""Round 24, exploratory: are brown / tan painted regions browned copper green?  (issue #160)

Descriptive only: no text statistics.  CPU only.  Reuses scripts24/paintlib24.classify (same thresholds as
data24/paint_map.json, which stores shares but not region masks, so the page is re-classified here).

For every brown-ish paint region (red_brown and yellow_ochre pixels, merged and closed) on herbal / pharmaceutical
pages it measures
  (a) green adjacency: share of a 6 px ring around the region (half-res) that is green paint
  (b) crude shape: area, solidity, aspect, perimeter ratio -> compact / elongated / ragged
  (c) colour texture: hue circular spread, lightness spread, chroma, share of pixels leaning green (hue >= 88),
      share of green pixels inside the region's filled hull.
Reference groups: McCrone-verified red-ochre roots (f26r sample 5, f47r sample 8; matched by position, +-3 cm),
large green leaves, and everything else.  Crops of the candidates go to results24/browned_green/.
Output: results24/browned_green.json.   Usage: python3 scripts24/243_browned_green.py
"""
import json, re, sys, pathlib, math
from multiprocessing import Pool
BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts24"))
import paintlib24 as P
import numpy as np, cv2
from PIL import Image

OUT = BASE / "results24"
CROPS = OUT / "browned_green"
MIN_AREA = 400          # half-res px
RING = 14               # half-res px (~1.7 mm at 165 px/cm full-res); ink outlines sit between touching paints, so 6 px missed almost everything
RING_NEAR = 5
SPECIAL = {"102v-part", "102v-part-2", "101v-part-and-102r"}   # composites we do want
MCRONE = {  # sample no: (folio label, cm from top, cm from right, item, constituents)
    3: ("f26r", 14.2, 6.7, "green leaf", "copper-organic complex, atacamite (possible)"),
    4: ("f26r", 2.3, 4.0, "blue flower", "azurite"),
    5: ("f26r", 18.7, 9.1, "red-brown root", "red ochre (hematite), lead oxide"),
    7: ("f47r", 4.3, 5.4, "green leaf", "copper-organic complex, atacamite (probable)"),
    8: ("f47r", 0.8, 8.8, "red-brown root (from bottom)", "red ochre (hematite), iron sulfide, palmierite"),
}


def wanted(label):
    if label in SPECIAL:
        return True
    m = re.fullmatch(r"f(\d+)([rv])\d?", label)
    if not m:
        return False
    n = int(m.group(1))
    return n <= 66 or n >= 87      # herbal (1-66 incl. later herbal) and pharmaceutical / recipes; skip astro/cosmo/bath


def circ_std_deg(h):
    r = np.radians(h)
    R = np.hypot(np.cos(r).mean(), np.sin(r).mean())
    return float(np.degrees(np.sqrt(-2 * np.log(max(R, 1e-9)))))


def circ_mean_deg(h):
    r = np.radians(h)
    return float(np.degrees(np.arctan2(np.sin(r).mean(), np.cos(r).mean())) % 360)


def region_stats(comp, c, cls):
    """comp bool mask (half res)."""
    area = int(comp.sum())
    cu = comp.astype(np.uint8)
    cnts, _ = cv2.findContours(cu, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cnt = max(cnts, key=cv2.contourArea)
    hull = cv2.convexHull(cnt)
    ha = max(cv2.contourArea(hull), 1.0)
    per = cv2.arcLength(cnt, True)
    hper = max(cv2.arcLength(hull, True), 1.0)
    (_, _), (w, h), _ = cv2.minAreaRect(cnt)
    aspect = float(max(w, h) / max(min(w, h), 1.0))
    solidity = area / ha
    shape = "elongated" if aspect >= 2.5 else ("ragged" if solidity < 0.6 else "compact")
    ring = cv2.dilate(cu, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * RING + 1, 2 * RING + 1))).astype(bool) & ~comp
    ring &= (cls != P.OUTSIDE)
    rn = max(int(ring.sum()), 1)
    green_ring = float((cls[ring] == P.GREEN).sum()) / rn
    near = cv2.dilate(cu, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * RING_NEAR + 1, 2 * RING_NEAR + 1))).astype(bool) & ~comp & (cls != P.OUTSIDE)
    green_near = float((cls[near] == P.GREEN).sum()) / max(int(near.sum()), 1)
    paint_ring = float(np.isin(cls[ring], P.PAINT).sum()) / rn
    ink_ring = float((cls[ring] == P.INK).sum()) / rn
    core = cv2.erode(cu, np.ones((3, 3), np.uint8)).astype(bool)
    if core.sum() < 30:
        core = comp
    hue = c["hue"][core]
    L = c["lab"][..., 0][core]
    fill = np.zeros_like(cu)
    cv2.drawContours(fill, [cnt], -1, 1, -1)
    fill = fill.astype(bool)
    return dict(
        area_px=area, solidity=round(solidity, 3), aspect=round(aspect, 2), perim_ratio=round(per / hper, 2), shape=shape,
        green_ring_share=round(green_ring, 3), green_near_share=round(green_near, 3), paint_ring_share=round(paint_ring, 3), ink_ring_share=round(ink_ring, 3),
        hue_mean=round(circ_mean_deg(hue), 1), hue_std=round(circ_std_deg(hue), 1),
        L_mean=round(float(L.mean()), 1), L_std=round(float(L.std()), 2),
        chroma_mean=round(float(c["C"][core].mean()), 1),
        green_lean_share=round(float((hue >= 88).mean()), 3),
        inner_green_share=round(float((cls[fill] == P.GREEN).sum()) / max(int(fill.sum()), 1), 3),
        yellow_share=round(float((cls[comp] == P.YELLOW).sum()) / area, 3),
    )


def process(item):
    label, path = item
    rgb = P.load_rgb(path)
    c = P.classify(rgb)
    cls = c["cls"]
    H, W = cls.shape
    # page bbox (uneroded) for the McCrone coordinates
    pm = P.page_mask(c["gray"], 0)
    ys, xs = np.nonzero(pm)
    bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else [0, 0, W - 1, H - 1]
    brown = np.isin(cls, (P.RED, P.YELLOW)).astype(np.uint8)
    brown = cv2.morphologyEx(brown, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    brown = brown & (cls != P.OUTSIDE).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(brown, 8)
    regs = []
    for k in range(1, n):
        if st[k, cv2.CC_STAT_AREA] < MIN_AREA:
            continue
        comp = lab == k
        d = region_stats(comp, c, cls)
        x, y, w, h = [int(v) for v in st[k, :4]]
        d.update(label=label, bbox_half=[x, y, w, h], centroid_half=[round(float(cen[k][0]), 1), round(float(cen[k][1]), 1)])
        regs.append(d)
    # green reference: big green blobs
    gm = (cls == P.GREEN).astype(np.uint8)
    gm = cv2.morphologyEx(gm, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(gm, 8)
    greens = []
    for k in range(1, n2):
        if st2[k, cv2.CC_STAT_AREA] >= 3000:
            comp = lab2 == k
            core = cv2.erode(comp.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
            hue = c["hue"][core]
            greens.append(dict(label=label, area_px=int(comp.sum()), hue_mean=round(circ_mean_deg(hue), 1), hue_std=round(circ_std_deg(hue), 1),
                               L_mean=round(float(c["lab"][..., 0][core].mean()), 1), L_std=round(float(c["lab"][..., 0][core].std()), 2),
                               chroma_mean=round(float(c["C"][core].mean()), 1)))
    win = {}
    for no, (lab, top, right, item, const) in MCRONE.items():
        if lab != label:
            continue
        pxcm = (bbox[2] - bbox[0]) / 16.2
        px = bbox[2] - right * pxcm
        py = (bbox[3] - top * pxcm) if "from bottom" in item else (bbox[1] + top * pxcm)
        r = int(1.0 * pxcm)
        sub = cls[max(int(py) - r, 0):int(py) + r, max(int(px) - r, 0):int(px) + r]
        nn = max(int((sub != P.OUTSIDE).sum()), 1)
        win[str(no)] = dict(xy=[round(float(px)), round(float(py))], **{P.CLASS_NAMES[k]: round(float((sub == k).sum()) / nn, 3) for k in (P.VELLUM, P.INK, P.GREEN, P.BLUE, P.RED, P.YELLOW)})
    return dict(label=label, bbox_half=bbox, size_half=[W, H], regions=regs, greens=greens, mccrone_window=win)


def mccrone_check(res):
    out = {}
    for no, (lab, top, right, item, const) in MCRONE.items():
        r = res.get(lab)
        if r is None:
            out[str(no)] = dict(note="page not processed")
            continue
        x0, y0, x1, y1 = r["bbox_half"]
        pxcm = (x1 - x0) / 16.2                 # half-res px per cm, assuming the leaf is ~16.2 cm wide (codex width; +-5%)
        px = x1 - right * pxcm
        py = (y1 - top * pxcm) if "from bottom" in item else (y0 + top * pxcm)
        e = dict(folio=lab, item=item, mccrone=const, est_xy_half=[round(px), round(py)], px_per_cm=round(pxcm, 2), radius_cm=3.0)
        best = None
        for g in r["regions"]:
            cx, cy = g["centroid_half"]
            bx, by, bw, bh = g["bbox_half"]
            dx = max(bx - px, 0, px - (bx + bw)); dy = max(by - py, 0, py - (by + bh))
            dist = math.hypot(dx, dy) / pxcm
            if dist <= 3.0 and (best is None or dist < best[0]):
                best = (dist, g)
        if best:
            e["nearest_brown_region"] = dict(dist_cm=round(best[0], 2), **{k: best[1][k] for k in (
                "area_px", "shape", "hue_mean", "hue_std", "L_std", "yellow_share", "green_ring_share", "green_near_share", "green_lean_share", "inner_green_share", "bbox_half")})
        else:
            e["nearest_brown_region"] = None
        e["class_shares_within_1cm"] = r["mccrone_window"].get(str(no))
        out[str(no)] = e
    return out


def summarize(vals):
    a = np.array(vals, float)
    if a.size == 0:
        return None
    return dict(n=int(a.size), mean=round(float(a.mean()), 3), p10=round(float(np.percentile(a, 10)), 3),
                median=round(float(np.median(a)), 3), p90=round(float(np.percentile(a, 90)), 3))


def main():
    pm = json.load(open(BASE / "data24" / "paint_map.json"))["pages"]
    items = [(k, str(BASE / v["image"])) for k, v in pm.items() if wanted(k)]
    print(len(items), "pages", flush=True)
    with Pool(4) as pool:
        out = pool.map(process, items, chunksize=2)
    res = {o["label"]: o for o in out}
    mc = mccrone_check(res)
    # reference sets
    ochre_ids = set()
    for no in ("5", "8"):
        nb = mc[no].get("nearest_brown_region")
        if nb:
            ochre_ids.add((mc[no]["folio"], tuple(nb["bbox_half"])))
    allreg = [g for o in out for g in o["regions"]]
    ochre = [g for g in allreg if (g["label"], tuple(g["bbox_half"])) in ochre_ids]
    greens = [g for o in out for g in o["greens"]]
    keys = ["green_near_share", "hue_mean", "hue_std", "L_std", "chroma_mean", "green_ring_share", "green_lean_share", "inner_green_share", "yellow_share"]
    ref = dict(
        mccrone_ochre_roots={k: [g[k] for g in ochre] for k in keys},
        green_leaves={k: summarize([g[k] for g in greens if k in g]) for k in ("hue_mean", "hue_std", "L_std", "chroma_mean")},
        all_brown_regions={k: summarize([g[k] for g in allreg]) for k in keys},
    )
    # exploratory flag: touching green AND colour leaning green / containing green inside.  Thresholds set by eye from the
    # distributions above (not calibrated against a positive control: there is none for "browned green" in this repo).
    for g in allreg:
        g["browned_green_candidate"] = bool(g["area_px"] >= 1500 and g["green_ring_share"] >= 0.15
                                            and (g["green_lean_share"] >= 0.15 or g["inner_green_share"] >= 0.05 or g["hue_mean"] >= 82))
    cands = sorted([g for g in allreg if g["browned_green_candidate"]], key=lambda g: -g["green_ring_share"])
    f102 = {k: [g for g in res[k]["regions"] if g["area_px"] >= 800] for k in ("102v-part", "102v-part-2") if k in res}
    # crops
    CROPS.mkdir(parents=True, exist_ok=True)
    for f in CROPS.glob("*"):
        f.unlink()
    def crop(g, name, pad=40):
        rgb = P.load_rgb(BASE / pm[g["label"]]["image"])
        x, y, w, h = g["bbox_half"]
        X0, Y0, X1, Y1 = [max(int(v * 2), 0) for v in (x - pad, y - pad, x + w + pad, y + h + pad)]
        im = Image.fromarray(rgb[Y0:Y1, X0:X1])
        im.thumbnail((360, 360))
        im.save(CROPS / name, quality=84)
    for i, g in enumerate(cands[:24]):
        g["crop"] = f"browned_green/cand_{g['label']}_{i:02d}.jpg"
        crop(g, pathlib.Path(g["crop"]).name)
    for k, lst in f102.items():
        for i, g in enumerate(lst):
            g["crop"] = f"browned_green/f102v_{k}_{i:02d}.jpg"
            crop(g, pathlib.Path(g["crop"]).name)
    for no in ("5", "8"):
        nb = mc[no].get("nearest_brown_region")
        if nb:
            g = [h for h in allreg if h["label"] == mc[no]["folio"] and h["bbox_half"] == nb["bbox_half"]][0]
            crop(g, f"mccrone_sample{no}_{mc[no]['folio']}.jpg")
    # two dark grey-green / olive leaves on f102v part 1 (not in the brown list: they classify as ink or green). Boxes from the 1100 px
    # preview of 0181-102v-part.jpg (x2.71 -> full res, x0.5 -> half res); measured on pixels with L < 52.
    c1 = P.classify(P.load_rgb(BASE / pm["102v-part"]["image"]))
    dark = {}
    for nm, b in (("dark_leaf_left", (230, 190, 330, 290)), ("dark_leaf_right", (690, 570, 860, 700))):
        x0, y0, x1, y1 = [int(v * 2.71 * 0.5) for v in b]
        sl = (slice(y0, y1), slice(x0, x1))
        m = c1["lab"][..., 0][sl] < 52
        hh = c1["hue"][sl][m]
        cc = c1["cls"][sl][m]
        dark[nm] = dict(box_half=[x0, y0, x1, y1], n_dark_px=int(m.sum()), hue_median=round(float(np.median(hh)), 1), hue_std=round(circ_std_deg(hh), 1),
                        L_mean=round(float(c1["lab"][..., 0][sl][m].mean()), 1), chroma_mean=round(float(c1["C"][sl][m].mean()), 1),
                        class_shares={P.CLASS_NAMES[k]: round(float((cc == k).mean()), 3) for k in (P.INK, P.GREEN, P.RED, P.YELLOW, P.OTHER, P.VELLUM)})
    prev = Image.open(BASE / pm["102v-part"]["image"])
    for b, nm in (((230, 190, 330, 320), "f102v_part1_dark_leaf_left_and_tan_root.jpg"), ((690, 570, 860, 720), "f102v_part1_dark_leaf_right_and_tan_root.jpg")):
        cr = prev.crop(tuple(int(v * 2.71) for v in b)); cr.thumbnail((360, 360)); cr.save(CROPS / nm, quality=84)
    out_json = dict(
        issue=160,
        note=("Exploratory, descriptive. Photographs only, no spectroscopy. Candidate flag is a visual-triage rule, not a test; "
              "no positive control exists for browned-green in this repo."),
        params=dict(min_area_half_px=MIN_AREA, ring_px=RING, candidate_rule="area>=1500 & green_ring_share>=0.15 & (green_lean_share>=0.15 | inner_green_share>=0.05 | hue_mean>=82)"),
        pages_processed=len(res), n_brown_regions=len(allreg), n_candidates=len(cands),
        mccrone_sample_check=mc, reference=ref,
        candidates=cands, f102v_regions=f102, f102v_dark_leaves=dark,
        candidates_by_page={k: sum(1 for g in cands if g["label"] == k) for k in sorted({g["label"] for g in cands})},
    )
    json.dump(out_json, open(OUT / "browned_green.json", "w"), indent=1)
    print("brown regions", len(allreg), "candidates", len(cands))


if __name__ == "__main__":
    main()
