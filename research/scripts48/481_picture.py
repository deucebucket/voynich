#!/usr/bin/env python3
"""Round 48 Part 1: picture similarity without meaning (prereg scripts48/PREREG48_TEXT_PICTURE.md).

Plant region per herbal page image from the round-24 pigment classifier; colour / shape / texture
features; page x page picture distance; fragments (paint components) on the pharmaceutical images;
validation V1 (documented fragment->herbal links), V2 (documented herbal->herbal pairs), V3 (Currier
A/B from picture neighbours).  CPU only.  Writes results48/picture.json and results48/picture_dist.npz."""
import collections
import json
import pathlib
import sys
from multiprocessing import Pool

import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts24"))
sys.path.insert(0, str(BASE / "scripts10"))
import paintlib24 as P  # noqa: E402  (caps native threads at 1)
import cv2  # noqa: E402

RES = BASE / "results48"
SRC = BASE / "library" / "manuscripts" / "voynich" / "source"
N_NULL = 10000
SEED = 4801
# pharmaceutical images: file stem -> pages it shows (composites listed in full)
PHARMA_IMAGES = {
    "0161-f88r": ["f88r"], "0162-88v-and-89r": ["f88v", "f89r1", "f89r2"], "0163-89v-part": ["f89v1", "f89v2"],
    "0164-89v-part-and-90r": ["f89v1", "f89v2"], "0175-f99r": ["f99r"], "0176-f99v": ["f99v"], "0177-f100r": ["f100r"],
    "0178-100v-and-101r": ["f100v", "f101r"], "0179-101v-part": ["f101v"], "0180-101v-part-and-102r": ["f101v", "f102r1", "f102r2"],
    "0181-102v-part": ["f102v1", "f102v2"], "0182-102v-part-2": ["f102v1", "f102v2"]}
HUE_BINS = 12


def fill_holes(m):
    m = m.astype(np.uint8)
    inv = (1 - m).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(inv, 4)
    out = m.copy()
    H, W = m.shape
    for k in range(1, n):
        x, y, w, h, a = st[k]
        if x > 0 and y > 0 and x + w < W and y + h < H:
            out[lab == k] = 1
    return out.astype(bool)


def region_feats(m, cls, C, hue, dL, gray):
    """features of one region (bool mask m, full working-res arrays)."""
    ys, xs = np.nonzero(m)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    mc = m[y0:y1, x0:x1]
    clsc, Cc, huec, dLc, gc = cls[y0:y1, x0:x1], C[y0:y1, x0:x1], hue[y0:y1, x0:x1], dL[y0:y1, x0:x1], gray[y0:y1, x0:x1]
    pig = np.isin(clsc, P.PAINT) & mc
    npig = max(int(pig.sum()), 1)
    hh = np.histogram(huec[pig], bins=HUE_BINS, range=(0, 360))[0] / npig
    shares = [float((clsc[pig] == k).sum()) / npig for k in (P.GREEN, P.BLUE, P.RED, P.YELLOW, P.OTHER)]
    chroma = float(Cc[pig].mean()) if pig.any() else 0.0
    colour = list(hh) + shares + [chroma]
    h, w = mc.shape
    area = float(mc.sum())
    m8 = mc.astype(np.uint8)
    cnts, _ = cv2.findContours(m8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    per = sum(cv2.arcLength(c, True) for c in cnts)
    pts = np.vstack([c.reshape(-1, 2) for c in cnts])
    hull = cv2.convexHull(pts)
    hull_area = max(cv2.contourArea(hull), 1.0)
    hu = cv2.HuMoments(cv2.moments(m8, binaryImage=True)).ravel()
    hu = [-np.sign(v) * np.log10(abs(v) + 1e-30) for v in hu]
    vp = mc.sum(1).astype(float); hp = mc.sum(0).astype(float)
    vprof = np.array([a.sum() for a in np.array_split(vp, 8)]); vprof = vprof / max(vprof.sum(), 1)
    hprof = np.array([a.sum() for a in np.array_split(hp, 8)]); hprof = hprof / max(hprof.sum(), 1)
    ncomp = cv2.connectedComponents(m8, connectivity=8)[0] - 1
    shape = [np.log(h / w), area / (h * w), area / hull_area, np.log(per ** 2 / max(area, 1))] + hu + list(vprof) + list(hprof) + [np.log1p(ncomp)]
    gx = cv2.Sobel(gc, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(gc, cv2.CV_32F, 0, 1, ksize=3)
    mag = np.hypot(gx, gy); ang = np.mod(np.arctan2(gy, gx), np.pi)
    oh = np.histogram(ang[mc], bins=8, range=(0, np.pi), weights=mag[mc])[0]
    oh = oh / max(oh.sum(), 1e-9)
    edges = cv2.Canny(np.clip(gc, 0, 255).astype(np.uint8), 50, 150) > 0
    texture = list(oh) + [float(edges[mc].sum()) / max(area, 1), float(dLc[mc].mean()), float(dLc[mc].std())]
    return {"colour": [float(v) for v in colour], "shape": [float(v) for v in shape], "texture": [float(v) for v in texture],
            "area_frac": None, "bbox": [int(x0), int(y0), int(x1), int(y1)]}


def process(args):
    stem, kind = args
    path = SRC / f"{stem}.jpg"
    r = P.classify(P.load_rgb(path))
    cls, mask = r["cls"], r["mask"]
    plant = P.paint_region(cls) & mask
    plant = fill_holes(plant) & mask
    marea = float(mask.sum())
    n, lab, st, _ = cv2.connectedComponentsWithStats(plant.astype(np.uint8), 8)
    out = {"stem": stem, "kind": kind, "mask_px": marea}
    if kind == "herbal":
        keep = 1 + np.flatnonzero(st[1:, cv2.CC_STAT_AREA] >= 0.0005 * marea)
        m = np.isin(lab, keep)
        out["plant_frac"] = float(m.sum()) / marea
        out["feats"] = region_feats(m, cls, r["C"], r["hue"], r["dL"], r["gray"]) if m.sum() > 200 else None
    else:
        comps = []
        for k in 1 + np.flatnonzero(st[1:, cv2.CC_STAT_AREA] >= 0.001 * marea):
            x, y, w, h, a = st[k]
            sub = np.zeros_like(plant)
            sub[y:y + h, x:x + w] = lab[y:y + h, x:x + w] == k
            f = region_feats(sub, cls, r["C"], r["hue"], r["dL"], r["gray"])
            f["area_frac"] = float(a) / marea
            comps.append(f)
        out["components"] = comps
    return out


def zblocks(rows, mu=None, sd=None):
    X = {b: np.array([r[b] for r in rows], float) for b in ("colour", "shape", "texture")}
    if mu is None:
        mu = {b: X[b].mean(0) for b in X}
        sd = {b: np.where(X[b].std(0) > 1e-9, X[b].std(0), 1.0) for b in X}
    return {b: (X[b] - mu[b]) / sd[b] for b in X}, mu, sd


def bdist(A, B):
    """block distance matrix between rows of A and rows of B (Euclidean / sqrt(dim))."""
    d = A.shape[1]
    D = np.sqrt(np.maximum(((A[:, None, :] - B[None, :, :]) ** 2).sum(-1), 0)) / np.sqrt(d)
    return D


def pct_rank(drow, j, valid):
    """percentile (1 = closest) of column j among valid columns by distance row drow."""
    v = np.flatnonzero(valid)
    others = drow[v[v != j]]
    return float((others > drow[j]).sum() + 0.5 * (others == drow[j]).sum()) / len(others)


def main():
    import lib10 as L
    rep = json.load(open(RES / "repeats.json"))
    voy = L.load_corpus("voynich_all", version="10b")
    meta = {}
    for t in voy:
        meta.setdefault(t["pg"], {"se": t["se"], "cu": t["cu"], "hd": t["hd"]})
    herbal = [p for p, m in meta.items() if m["se"] == "herbal"]
    stems = {f.stem.split("-", 1)[1]: f.stem for f in SRC.glob("*.jpg")}
    herb_img = [(p, stems[p]) for p in herbal if p in stems]
    no_img = [p for p in herbal if p not in stems]
    jobs = [(s, "herbal") for _, s in herb_img] + [(s, "pharma") for s in PHARMA_IMAGES]
    with Pool(8) as pool:
        res = pool.map(process, jobs, chunksize=1)
    by = {r["stem"]: r for r in res}
    pages = [p for p, s in herb_img if by[s]["feats"] is not None]
    rows = [by[dict(herb_img)[p]]["feats"] for p in pages]
    Z, mu, sd = zblocks(rows)
    Db = {b: bdist(Z[b], Z[b]) for b in Z}
    D = (Db["colour"] + Db["shape"] + Db["texture"]) / 3
    idx = {p: i for i, p in enumerate(pages)}
    n = len(pages)
    rng = np.random.default_rng(SEED)
    out = {"built_by": "scripts48/481_picture.py", "n_herbal_pages": len(herbal), "n_with_image": len(pages),
           "herbal_no_single_image": no_img, "pages": pages,
           "plant_frac": {p: by[dict(herb_img)[p]]["plant_frac"] for p in pages}}
    # fragments
    frag = {}
    for stem, pgs in PHARMA_IMAGES.items():
        comps = by[stem]["components"]
        if not comps:
            continue
        Zc, _, _ = zblocks(comps, mu, sd)
        Dc = sum(bdist(Zc[b], Z[b]) for b in Zc) / 3        # components x herbal pages
        Dcb = {b: bdist(Zc[b], Z[b]) for b in Zc}
        for p in pgs:
            frag.setdefault(p, []).append((stem, Dc, Dcb))
    out["n_components"] = {s: len(by[s]["components"]) for s in PHARMA_IMAGES}

    def v1(links, which="combined"):
        pr = []
        for l in links:
            h = l["herbal_page"]
            if h not in idx or l["pharma_page"] not in frag:
                continue
            mats = [x[1] if which == "combined" else x[2][which] for x in frag[l["pharma_page"]]]
            score = np.min(np.vstack(mats), axis=0)        # best component per herbal page
            pr.append(pct_rank(score, idx[h], np.ones(n, bool)))
        pr = np.array(pr)
        if len(pr) == 0:
            return {"n": 0}
        null = rng.random((N_NULL, len(pr))).mean(1)      # uniform percentile under no information
        return {"n": int(len(pr)), "mean_pct": float(pr.mean()), "null_mean": 0.5, "null_sd": float(null.std()),
                "p_one_sided": float(((null >= pr.mean()).sum() + 1) / (N_NULL + 1)), "pcts": [round(float(x), 3) for x in pr]}
    links = rep["links"]
    out["V1_all"] = v1(links)
    out["V1_same"] = v1([l for l in links if l["tier"] == "same"])
    out["V1_blocks"] = {b: v1(links, b) for b in ("colour", "shape", "texture")}
    # V2 herbal pairs
    pr, used = [], []
    for hp in rep["herbal_pairs"]:
        a, b = hp["page"], hp["partner"]
        if a in idx and b in idx:
            pr.append(0.5 * (pct_rank(D[idx[a]], idx[b], np.arange(n) != idx[a]) + pct_rank(D[idx[b]], idx[a], np.arange(n) != idx[b])))
            used.append([a, b])
    pr = np.array(pr)
    null = rng.random((N_NULL, max(len(pr), 1))).mean(1)
    out["V2"] = {"n": len(pr), "pairs": used, "pcts": [round(float(x), 3) for x in pr],
                 "mean_pct": float(pr.mean()) if len(pr) else None,
                 "p_one_sided": float(((null >= pr.mean()).sum() + 1) / (N_NULL + 1)) if len(pr) else None}
    # V3 Currier from 5-NN
    cu = np.array([meta[p]["cu"] for p in pages])
    ok = np.isin(cu, ["A", "B"])
    Dv = D[np.ix_(ok, ok)].copy(); np.fill_diagonal(Dv, np.inf)
    lab = (cu[ok] == "B").astype(int)
    nn = np.argsort(Dv, axis=1)[:, :5]

    def acc(lb):
        pred = (lb[nn].mean(1) > 0.5).astype(int)
        return float((pred == lb).mean())
    a0 = acc(lab)
    nulls = np.array([acc(rng.permutation(lab)) for _ in range(N_NULL)])
    out["V3"] = {"n": int(ok.sum()), "n_B": int(lab.sum()), "accuracy": a0, "null_mean": float(nulls.mean()), "null_sd": float(nulls.std()),
                 "p_one_sided": float(((nulls >= a0).sum() + 1) / (N_NULL + 1))}
    for b in Db:
        Dv = Db[b][np.ix_(ok, ok)].copy(); np.fill_diagonal(Dv, np.inf); nn = np.argsort(Dv, axis=1)[:, :5]
        out["V3"][f"accuracy_{b}"] = acc(lab)
    ident = (out["V1_all"].get("mean_pct", 0) >= 0.60 and out["V1_all"]["p_one_sided"] < 0.05) or \
            (out["V2"]["n"] and out["V2"]["mean_pct"] >= 0.60 and out["V2"]["p_one_sided"] < 0.05)
    out["reading"] = "identity-validated" if ident else ("style-only" if out["V3"]["p_one_sided"] < 0.05 else "not validated")
    np.savez_compressed(RES / "picture_dist.npz", pages=np.array(pages), D=D, colour=Db["colour"], shape=Db["shape"], texture=Db["texture"])
    json.dump(out, open(RES / "picture.json", "w"), indent=1)
    print(json.dumps({k: out[k] for k in ("n_with_image", "V1_all", "V1_same", "V2", "V3", "reading")}, indent=1)[:3000])
    print({b: (v.get("mean_pct"), v.get("p_one_sided")) for b, v in out["V1_blocks"].items()})


if __name__ == "__main__":
    main()
