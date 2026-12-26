#!/usr/bin/env python3
"""Round 21, Test A step 1: automatic plant-part counter for the herbal pages.

Reads the folio images only (no text).  Per page:
  green_count   painted green regions, touching leaves split by distance transform + watershed
  flower_count  blue + red painted blobs (same procedure, smaller size threshold)
  knot_count    segments in the longest chain of brown stem/root segments separated by pale bands
  knot_width_count  local minima of the width profile along the skeleton of the brown mask
  drawing_count separate painted clusters (wide dilation of all counted paint)
  green_area_fraction  layout covariate
Usage: 10_count_parts.py [--overlay DIR page ...]   (overlays are for eye checks only)
Output: results21/part_counts.json
"""
import sys, json
import numpy as np, cv2
from scipy import ndimage as ndi
from common21 import RES, IMG, dump, load, pmap

W = 1100  # working width in pixels
PARAMS = {
    "green": {"h": (24, 92), "s_min": 30, "v": (25, 148), "min_area": 9e-4, "peak_rel": 0.55, "open": 5},
    "blue": {"h": (93, 130), "s_min": 45, "v": (12, 200), "min_area": 1.5e-4, "peak_rel": 0.6, "open": 3},
    "red": {"h_lo": 6, "h_hi": 172, "s_min": 150, "v": (110, 255), "min_area": 1.5e-4, "peak_rel": 0.6, "open": 3},
    "brown": {"h": (2, 14), "s_min": 105, "v": (60, 215), "min_area": 2e-4, "open": 3, "link": 23},
}


def load_page(fname):
    im = cv2.imread(str(IMG / fname))
    h, w = im.shape[:2]
    im = cv2.resize(im, (W, int(h * W / w)), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(cv2.GaussianBlur(im, (5, 5), 0), cv2.COLOR_BGR2HSV)
    # page mask: bright, low-saturation-ish vellum region, largest component, eroded
    v = hsv[..., 2]
    page = (v > 90).astype(np.uint8)
    page = cv2.morphologyEx(page, cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(page)
    if n > 1:
        page = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
    page = cv2.erode(page, np.ones((35, 35), np.uint8))
    # drop the outer 5% frame (neighbouring leaves, colour bars)
    H = page.shape[0]
    fr = np.zeros_like(page)
    fr[int(.05 * H):int(.95 * H), int(.10 * W):int(.93 * W)] = 1
    return im, hsv, page & fr


def colour_mask(hsv, page, p, kind):
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    if kind == "red":
        m = ((h <= p["h_lo"]) | (h >= p["h_hi"]))
    else:
        m = (h >= p["h"][0]) & (h <= p["h"][1])
    m &= (s >= p["s_min"]) & (v >= p["v"][0]) & (v <= p["v"][1]) & (page > 0)
    m = m.astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (p["open"], p["open"]))
    return cv2.morphologyEx(m, cv2.MORPH_OPEN, k)


def split_count(mask, min_area_frac, peak_rel):
    """Distance transform, seeds at its local maxima, seeded (nearest-seed) watershed split;
    returns (count, label image)."""
    area_page = mask.shape[0] * mask.shape[1]
    min_area = min_area_frac * area_page
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask)
    keep = np.zeros_like(mask)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= min_area:
            keep[lab == i] = 1
    if keep.sum() == 0:
        return 0, np.zeros(mask.shape, np.int32)
    filled = ndi.binary_fill_holes(keep).astype(np.uint8)
    dist = cv2.distanceTransform(filled, cv2.DIST_L2, 5)
    dist = cv2.GaussianBlur(dist, (0, 0), 2.0)
    n, lab = cv2.connectedComponents(filled)
    markers = np.zeros(mask.shape, np.int32)
    k = 0
    for i in range(1, n):
        comp = lab == i
        dmax = dist[comp].max()
        # seeds: connected regions where the width is at least peak_rel of the largest width nearby
        size = int(max(9, 2 * round(2.0 * dmax) + 1))
        near = ndi.maximum_filter(np.where(comp, dist, 0), size=size)
        sl, sn = ndi.label(comp & (dist >= peak_rel * near) & (dist >= 0.3 * dmax))
        for j in range(1, sn + 1):
            k += 1
            markers[sl == j] = k
    # every painted pixel goes to the nearest seed of its own component
    idx = ndi.distance_transform_edt(markers == 0, return_distances=False, return_indices=True)
    ws = markers[idx[0], idx[1]]
    ws[filled == 0] = 0
    cnt = 0
    out = np.zeros(mask.shape, np.int32)
    wid = {j: float(dist[ws == j].max()) for j in range(1, k + 1) if (ws == j).any()}
    wmax = max(wid.values()) if wid else 0.0
    for j in wid:
        # drop thin regions (stems): width under 0.3 of the page's widest region
        if (ws == j).sum() >= min_area and wid[j] >= 0.3 * wmax:
            cnt += 1
            out[ws == j] = cnt
    return cnt, out


def knot_counts(hsv, page):
    p = PARAMS["brown"]
    m = colour_mask(hsv, page, p, "brown")
    area_page = m.shape[0] * m.shape[1]
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    ids = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= p["min_area"] * area_page]
    if not ids:
        return 0, 0, m * 0
    keep = np.isin(lab, ids).astype(np.uint8)
    # chain: segments whose dilations touch (a pale band lies between them)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (p["link"], p["link"]))
    n2, lab2 = cv2.connectedComponents(cv2.dilate(keep, k))
    best = 0
    for j in range(1, n2):
        segs = len(set(np.unique(lab[(lab2 == j) & (keep > 0)])) - {0})
        best = max(best, segs)
    chain = best if best >= 2 else 0
    # width profile: minima of the distance transform along the skeleton
    dist = cv2.distanceTransform(keep, cv2.DIST_L2, 5)
    ridge = (dist == ndi.maximum_filter(dist, size=5)) & (keep > 0) & (dist > 1.5)
    rl, rn = ndi.label(ridge, structure=np.ones((3, 3)))
    wmin = 0
    for j in range(1, rn + 1):
        ys, xs = np.nonzero(rl == j)
        if len(ys) < 25:
            continue
        o = np.argsort(xs if np.ptp(xs) >= np.ptp(ys) else ys)
        prof = ndi.uniform_filter1d(dist[ys[o], xs[o]], 5)
        for a in range(4, len(prof) - 4):
            if prof[a] == prof[a - 4:a + 5].min() and prof[a] < 0.75 * max(prof[a - 4], prof[a + 4]):
                wmin += 1
    return int(chain), int(wmin), keep


def count_page(item):
    page_id, fname = item
    im, hsv, page = load_page(fname)
    out = {"page": page_id}
    masks = {}
    for kind in ("green", "blue", "red"):
        p = PARAMS[kind]
        m = colour_mask(hsv, page, p, kind)
        c, lab = split_count(m, p["min_area"], p["peak_rel"])
        out[kind + "_count"] = c
        masks[kind] = lab
        if kind == "green":
            out["green_area_fraction"] = float(m.sum() / max(1, page.sum()))
    kc, kw, kmask = knot_counts(hsv, page)
    # separate painted drawings: clusters of any counted paint after a wide dilation
    paint = ((masks["green"] > 0) | (masks["blue"] > 0) | (masks["red"] > 0) | (kmask > 0)).astype(np.uint8)
    big = cv2.dilate(paint, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (81, 81)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(big)
    out["drawing_count"] = int(sum(1 for i in range(1, n) if (paint[lab == i]).sum() >= 1.5e-3 * paint.size))
    out["flower_count"] = out["blue_count"] + out["red_count"]
    out["knot_count"], out["knot_width_count"] = kc, kw
    out["leafflower_count"] = out["green_count"] + out["flower_count"]
    out["total_count"] = out["leafflower_count"] + kc
    return out, im, masks, kmask


def _worker(item):
    return count_page(item)[0]


def overlay(page_id, fname, outdir):
    out, im, masks, kmask = count_page((page_id, fname))
    vis = (im * 0.45).astype(np.uint8)
    rng = np.random.default_rng(0)
    for kind, base in (("green", (0, 255, 0)), ("blue", (255, 120, 0)), ("red", (0, 0, 255))):
        lab = masks[kind]
        for j in range(1, lab.max() + 1):
            col = np.clip(np.array(base) * (0.5 + 0.5 * rng.random()) + rng.integers(0, 90, 3), 0, 255)
            vis[lab == j] = col
            ys, xs = np.nonzero(lab == j)
            cv2.putText(vis, str(j), (int(xs.mean()) - 8, int(ys.mean()) + 6), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    vis[kmask > 0] = (0, 200, 255)
    cv2.putText(vis, f"{page_id} g={out['green_count']} b={out['blue_count']} r={out['red_count']} knot={out['knot_count']}/{out['knot_width_count']}",
                (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    vis = cv2.resize(vis, (620, int(vis.shape[0] * 620 / vis.shape[1])))
    cv2.imwrite(f"{outdir}/{page_id}_ov.jpg", vis, [cv2.IMWRITE_JPEG_QUALITY, 75])
    return out


if __name__ == "__main__":
    sets = load("page_sets.json")
    if len(sys.argv) > 2 and sys.argv[1] == "--overlay":
        for p in sys.argv[3:]:
            print(overlay(p, sets["files"][p], sys.argv[2]))
        sys.exit()
    rows = pmap(_worker, [(p, sets["files"][p]) for p in sets["pages"]])
    dump({"params": PARAMS, "working_width": W, "counts": {r["page"]: r for r in rows}}, "part_counts.json")
    print(len(rows), "pages")
