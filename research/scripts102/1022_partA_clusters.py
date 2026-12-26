#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 102 part A: shape grouping of the font-v3 glyph crops (reused from round 95, not re-extracted).

python3 scripts102/1022_partA_clusters.py [features] [cluster] [sheet]
  features: crops -> image embedding (32x32 blurred, PCA 40) + HOG (PCA 20) + stroke-graph features
            -> results102/work/partA_feats.npz, partA_meta.json
  cluster : k-means and Ward, comparison with EVA, splits / merges / outliers, gate A
            -> results102/partA_summary.json, results102/work/partA_assign.npz
  sheet   : results102/clusters.png
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "2"
import collections
import json
import pathlib
import pickle
import sys

import numpy as np
import cv2
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import scratch_dir  # noqa: E402  (portability: no hard-coded paths)

sys.path.insert(0, os.path.dirname(__file__))
import lib102 as K  # noqa: E402

cv2.setNumThreads(2)
FONTV3 = scratch_dir() / "fontv3_wt"
CROPS = None
for root in (K.BASE, K.MAIN, FONTV3):
    if (root / "results95/work/crops").exists():
        CROPS = root / "results95/work/crops"
        RECS = root / "results95/work/recs.pkl"
        break
CH, CW, BASE_ROW, XH = 324, 336, 240, 48
CLASSES = ["a", "d", "e", "f", "g", "i", "k", "l", "m", "n", "o", "p", "q", "r", "s", "t", "y",
           "lig_ch", "lig_sh", "lig_cth", "lig_ckh", "lig_cph"]
EVA = {"lig_ch": "ch", "lig_sh": "sh", "lig_cth": "cth", "lig_ckh": "ckh", "lig_cph": "cph"}
WORK = K.RES / "work"
RNG = np.random.default_rng(K.SEED)


def unpack(p):
    a, (y0, x0) = p
    c = np.zeros((CH, CW), np.float32)
    c[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = a.astype(np.float32) / 255
    return c


def zs_thin(b):
    """Vectorised Zhang-Suen thinning of a boolean image."""
    img = np.pad(b.astype(np.uint8), 1)
    while True:
        changed = False
        for step in (0, 1):
            P = img
            p2, p3, p4 = P[:-2, 1:-1], P[:-2, 2:], P[1:-1, 2:]
            p5, p6, p7 = P[2:, 2:], P[2:, 1:-1], P[2:, :-2]
            p8, p9 = P[1:-1, :-2], P[:-2, :-2]
            nb = [p2, p3, p4, p5, p6, p7, p8, p9]
            B = sum(x.astype(np.int32) for x in nb)
            seq = nb + [p2]
            A = sum(((seq[i] == 0) & (seq[i + 1] == 1)).astype(np.int32) for i in range(8))
            c = P[1:-1, 1:-1] == 1
            if step == 0:
                m = c & (B >= 2) & (B <= 6) & (A == 1) & ((p2 * p4 * p6) == 0) & ((p4 * p6 * p8) == 0)
            else:
                m = c & (B >= 2) & (B <= 6) & (A == 1) & ((p2 * p4 * p8) == 0) & ((p2 * p6 * p8) == 0)
            if m.any():
                img[1:-1, 1:-1][m] = 0
                changed = True
        if not changed:
            break
    return img[1:-1, 1:-1].astype(bool)


def stroke_feats(c):
    b = c > 0.35
    if b.sum() < 5:
        return None
    ys, xs = np.nonzero(b)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    sub = b[y0:y1, x0:x1]
    small = cv2.resize(sub.astype(np.uint8), (max(2, sub.shape[1] // 2), max(2, sub.shape[0] // 2)),
                       interpolation=cv2.INTER_AREA) > 0
    sk = zs_thin(small)
    k = np.ones((3, 3), np.uint8)
    nbc = cv2.filter2D(sk.astype(np.uint8), -1, k, borderType=cv2.BORDER_CONSTANT) - sk.astype(np.uint8)
    ends = int((sk & (nbc == 1)).sum())
    junc = int((sk & (nbc >= 3)).sum())
    inv = (~np.pad(sub, 1)).astype(np.uint8)
    n_lab, _ = cv2.connectedComponents(inv, connectivity=4)
    holes = n_lab - 2                            # minus the outer background
    h = (y1 - y0)
    return [ends, junc, max(holes, 0), sk.sum() * 2.0 / max(h, 1), (BASE_ROW - XH - y0) / XH,
            (y1 - BASE_ROW) / XH, (x1 - x0) / XH, (x1 - x0) / max(h, 1), b.sum() / (XH * XH)]


def embed(c, size=32):
    m = c > 0.02
    ys, xs = np.nonzero(m)
    sub = c[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = sub.shape
    s = (size - 2) / max(h, w)
    r = cv2.resize(sub, (max(1, int(round(w * s))), max(1, int(round(h * s)))), interpolation=cv2.INTER_AREA)
    out = np.zeros((size, size), np.float32)
    oy, ox = (size - r.shape[0]) // 2, (size - r.shape[1]) // 2
    out[oy:oy + r.shape[0], ox:ox + r.shape[1]] = r
    out = cv2.GaussianBlur(out, (0, 0), 1.0)
    return out


def hog(img):
    gx = cv2.Sobel(img, cv2.CV_32F, 1, 0, ksize=1)
    gy = cv2.Sobel(img, cv2.CV_32F, 0, 1, ksize=1)
    mag = np.hypot(gx, gy)
    ang = (np.arctan2(gy, gx) % np.pi) / np.pi * 9
    b = np.minimum(ang.astype(int), 8)
    out = np.zeros((4, 4, 9), np.float32)
    for cy in range(4):
        for cx in range(4):
            sl = (slice(cy * 8, cy * 8 + 8), slice(cx * 8, cx * 8 + 8))
            out[cy, cx] = np.bincount(b[sl].ravel(), weights=mag[sl].ravel(), minlength=9)
    v = out.ravel()
    return v / (np.linalg.norm(v) + 1e-6)


def word_context(recs22):
    """(page, line, box) -> (corpus word units (B1 carving), slot index, record info) via round-22 recs."""
    toks = __import__("lib10").load_corpus("voynich_running", version="10b")
    pfl = K.para_first_lines(toks)
    by_line = collections.defaultdict(list)
    for t in toks:
        by_line[t["ln"]].append(t)
    out = {}
    lines_ok = {}
    for r in recs22:
        ln = r["line"]
        if ln not in lines_ok:
            ws = by_line.get(ln)
            if not ws:
                lines_ok[ln] = None
            else:
                units = [K.carve(t["w"], K.B1_MULTI) for t in ws]
                flat = [u for w in units for u in w]
                lines_ok[ln] = (ws, units) if flat == list(r["line_units"]) else None
        info = lines_ok[ln]
        if info is None:
            continue
        ws, units = info
        i = r["uidx"]
        for wi, w in enumerate(units):
            if i < len(w):
                t = ws[wi]
                out[(r["page"], ln, tuple(int(v) for v in r["box"]))] = dict(
                    u=w, slot=i, li=bool(t["li"]), lf=bool(t["lf"]), pf=ln in pfl, pi=bool(t["pi"]),
                    hd=t["hd"], se=t["se"], cu=t["cu"], w=t["w"])
                break
            i -= len(w)
    return out


def stage_features():
    recs22 = pickle.load(open(RECS, "rb"))
    ctx = word_context(recs22)
    imgs, hogs, strokes, meta = [], [], [], []
    for name in CLASSES:
        items = pickle.load(open(CROPS / f"{name}.pkl", "rb"))
        for pk, m, fl in items:
            c = unpack(pk)
            sf = stroke_feats(c)
            if sf is None:
                continue
            e = embed(c)
            imgs.append((e / (np.linalg.norm(e) + 1e-6)).ravel())
            hogs.append(hog(e))
            strokes.append(sf)
            key = (m["page"], m["line"], tuple(m["box"]))
            meta.append(dict(cls=name, eva=EVA.get(name, name), page=m["page"], line=m["line"], box=m["box"],
                             hand=m["hand"], section=m["section"], flags={k: v for k, v in fl.items()},
                             ctx=ctx.get(key)))
    imgs, hogs, strokes = np.array(imgs, np.float32), np.array(hogs, np.float32), np.array(strokes, np.float32)
    np.savez_compressed(WORK / "partA_feats.npz", img=imgs, hog=hogs, stroke=strokes)
    K.dump(WORK / "partA_meta.json", meta)
    print("crops:", len(meta), collections.Counter(x["cls"] for x in meta), "with word context:",
          sum(x["ctx"] is not None for x in meta))


def pca(X, k):
    Xc = X - X.mean(0)
    U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
    return Xc @ Vt[:k].T


def feature_matrix():
    z = np.load(WORK / "partA_feats.npz")
    emb = np.hstack([pca(z["img"], 40), pca(z["hog"], 20)])
    st = z["stroke"].copy()
    st = (st - st.mean(0)) / (st.std(0) + 1e-9)
    emb = (emb - emb.mean(0)) / (emb.std(0) + 1e-9)
    # equal block weight: each block's total variance = 1
    emb = emb / np.sqrt(emb.shape[1])
    st = st / np.sqrt(st.shape[1])
    return np.hstack([emb, st]).astype(np.float64)


# ------------------------------------------------------------------ clustering helpers
def kmeans(X, k, seed=K.SEED, n_init=10):
    from sklearn.cluster import KMeans
    return KMeans(k, n_init=n_init, random_state=seed).fit(X)


def ward(X, k):
    from sklearn.cluster import AgglomerativeClustering
    return AgglomerativeClustering(n_clusters=k, linkage="ward").fit_predict(X)


def ari(a, b):
    from sklearn.metrics import adjusted_rand_score
    return float(adjusted_rand_score(a, b))


def nmi(a, b):
    from sklearn.metrics import normalized_mutual_info_score
    return float(normalized_mutual_info_score(a, b))


def sil(X, lab, sample=None, seed=0):
    from sklearn.metrics import silhouette_score
    if len(set(lab)) < 2:
        return -1.0
    return float(silhouette_score(X, lab, sample_size=sample, random_state=seed))


def split_info(X, seed=K.SEED):
    """Within-set 2-split by k-means and Ward; silhouette, method agreement, half-sample stability."""
    km = kmeans(X, 2, seed, 5).labels_
    wd = ward(X, 2) if len(X) <= 6000 else km
    s = sil(X, km)
    rng = np.random.default_rng(seed)
    stab = []
    from sklearn.cluster import KMeans
    for b in range(30):
        idx = rng.permutation(len(X))
        h1, h2 = idx[: len(X) // 2], idx[len(X) // 2:]
        m1 = KMeans(2, n_init=3, random_state=b).fit(X[h1])
        m2 = KMeans(2, n_init=3, random_state=b).fit(X[h2])
        stab.append(ari(m1.predict(X), m2.predict(X)))
    return dict(km=km, ward=wd, sil=s, agree=ari(km, wd), stability=float(np.median(stab)))


def gauss_null_sil(X, seeds=30, seed=K.SEED):
    from sklearn.cluster import KMeans
    rng = np.random.default_rng(seed)
    mu, cov = X.mean(0), np.cov(X.T)
    vals = []
    for s in range(seeds):
        Y = rng.multivariate_normal(mu, cov, size=len(X))
        lab = KMeans(2, n_init=3, random_state=s).fit_predict(Y)
        vals.append(sil(Y, lab))
    return np.array(vals)


def knn_cv_acc(X, y, k=5, seed=K.SEED):
    """Balanced 5-fold kNN accuracy for a two-label set."""
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.model_selection import StratifiedKFold
    from sklearn.metrics import balanced_accuracy_score
    y = np.asarray(y)
    if min(collections.Counter(y).values()) < 5:
        return None
    pred = np.empty(len(y), dtype=y.dtype)
    for tr, te in StratifiedKFold(5, shuffle=True, random_state=seed).split(X, y):
        pred[te] = KNeighborsClassifier(k).fit(X[tr], y[tr]).predict(X[te])
    return float(balanced_accuracy_score(y, pred))


def stage_cluster():
    meta = json.loads((WORK / "partA_meta.json").read_text())
    X = feature_matrix()
    y = np.array([m["eva"] for m in meta])
    n = len(y)
    # k selection on a 3000 subsample
    sub = RNG.choice(n, min(3000, n), replace=False)
    ks = list(range(10, 61, 5))
    sils = {k: sil(X[sub], kmeans(X[sub], k).labels_) for k in ks}
    kbest = max(sils, key=sils.get)
    km = kmeans(X, kbest)
    lab_km = km.labels_
    lab_wd = ward(X, kbest)
    comp = dict(k=kbest, silhouettes=sils, ari_km_eva=ari(lab_km, y), nmi_km_eva=nmi(lab_km, y),
                ari_ward_eva=ari(lab_wd, y), nmi_ward_eva=nmi(lab_wd, y), ari_km_ward=ari(lab_km, lab_wd))
    print("k", kbest, comp, flush=True)

    def composition(lab):
        out = {}
        for c in sorted(set(lab)):
            cnt = collections.Counter(y[lab == c])
            out[int(c)] = dict(n=int((lab == c).sum()), eva=dict(cnt.most_common()))
        return out
    comp_km, comp_wd = composition(lab_km), composition(lab_wd)
    maj_km = {c: max(v["eva"], key=v["eva"].get) for c, v in comp_km.items()}
    maj_wd = {c: max(v["eva"], key=v["eva"].get) for c, v in comp_wd.items()}

    # ---- gate A: planted merges and splits on the real crops
    gate = dict(merge=[], split=[])
    for a, b in (("o", "y"), ("r", "s"), ("a", "e"), ("d", "l"), ("k", "t")):
        idx = np.where((y == a) | (y == b))[0]
        si = split_info(X[idx])
        truth = (y[idx] == a).astype(int)
        r_km, r_wd = ari(si["km"], truth), ari(si["ward"], truth)
        gate["merge"].append(dict(pair=[a, b], ari_km=r_km, ari_ward=r_wd, ok=bool(r_km >= 0.5 and r_wd >= 0.5)))
    for a in ("a", "o", "e", "y", "d"):
        idx = np.where(y == a)[0]
        fake = (RNG.random(len(idx)) < 0.5).astype(int)
        si = split_info(X[idx])
        r = max(ari(si["km"], fake), ari(si["ward"], fake))
        acc = knn_cv_acc(X[idx], fake)
        gate["split"].append(dict(letter=a, ari=r, knn_acc=acc, ok=bool(r <= 0.1 and acc < 0.75)))
    gate_pass = sum(g["ok"] for g in gate["merge"]) >= 4 and sum(g["ok"] for g in gate["split"]) >= 4
    print("gate A", gate_pass, gate, flush=True)

    # ---- per-letter splits
    splits = {}
    letters = sorted(set(y))
    for a in letters:
        idx = np.where(y == a)[0]
        if len(idx) < 40:
            continue
        si = split_info(X[idx])
        nulls = gauss_null_sil(X[idx])
        thr = float(np.percentile(nulls, 95))
        hands = collections.Counter(zip(si["km"], [meta[i]["hand"] for i in idx]))
        call = bool(si["sil"] > thr and si["stability"] >= 0.5 and si["agree"] >= 0.5)
        splits[a] = dict(n=int(len(idx)), sil=si["sil"], null_sil_95=thr, null_sil_mean=float(nulls.mean()),
                         stability=si["stability"], km_ward_agree=si["agree"], split=call,
                         sizes=[int((si["km"] == 0).sum()), int((si["km"] == 1).sum())],
                         hand_by_half={f"{h}|{k}": int(v) for (k, h), v in hands.items()})
        np.save(WORK / f"partA_split_{a}.npy", np.stack([idx, si["km"]]))
        print("split", a, splits[a]["split"], round(si["sil"], 3), round(thr, 3), round(si["stability"], 2),
              round(si["agree"], 2), flush=True)

    # ---- merges: pairwise separability
    sep = {}
    for i, a in enumerate(letters):
        for b in letters[i + 1:]:
            idx = np.where((y == a) | (y == b))[0]
            acc = knn_cv_acc(X[idx], y[idx])
            if acc is None:
                continue
            share = any(set(v["eva"]).issuperset({a, b}) and maj_km[c] in (a, b) and
                        min(v["eva"][a], v["eva"][b]) >= 0.2 * v["n"] for c, v in comp_km.items()) and \
                any(set(v["eva"]).issuperset({a, b}) and maj_wd[c] in (a, b) and
                    min(v["eva"][a], v["eva"][b]) >= 0.2 * v["n"] for c, v in comp_wd.items())
            sep[f"{a}|{b}"] = dict(acc=acc, shared_cluster=bool(share), merge=bool(acc < 0.75 and share))
    order = sorted(sep.items(), key=lambda kv: kv[1]["acc"])
    a_merge = [k.split("|") for k, _ in order[:3]]

    # ---- outliers
    from sklearn.neighbors import NearestNeighbors
    nn = NearestNeighbors(n_neighbors=6).fit(X)
    dist, ind = nn.kneighbors(X)
    kd = dist[:, 1:].mean(1)
    cent = km.cluster_centers_
    dcent = ((X[:, None, :] - cent[None]) ** 2).sum(-1)
    near = np.argsort(dcent, 1)
    outl = []
    thr_l = {a: float(np.percentile(kd[y == a], 99)) for a in letters}
    mism = []
    for i in range(n):
        nc = int(near[i, 0])
        top3 = []
        for c in near[i]:
            m_ = maj_km[int(c)]
            if m_ not in top3:
                top3.append(m_)
            if len(top3) == 3:
                break
        rec = dict(i=i, eva=str(y[i]), kd=float(kd[i]), near_cluster=nc, near_major=maj_km[nc], near3=top3)
        if kd[i] > thr_l[y[i]] and maj_km[nc] != y[i]:
            outl.append(rec)
        elif maj_km[nc] != y[i]:
            mism.append(rec)
    np.savez_compressed(WORK / "partA_assign.npz", km=lab_km, ward=lab_wd, kd=kd, near=near[:, :3])
    summ = dict(n=n, comparison=comp, comp_km=comp_km, comp_ward=comp_wd, gate=gate, gate_A_pass=bool(gate_pass),
                splits=splits, separability=dict(order), a_merge=a_merge,
                outliers=outl, n_outliers=len(outl), n_mismatch=len(mism), mismatch=mism)
    K.dump(K.RES / "partA_summary.json", summ)
    print("outliers", len(outl), "mismatch", len(mism), "a_merge", a_merge, flush=True)


def stage_sheet():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    meta = json.loads((WORK / "partA_meta.json").read_text())
    X = feature_matrix()
    A = np.load(WORK / "partA_assign.npz")
    lab = A["km"]
    summ = json.loads((K.RES / "partA_summary.json").read_text())
    by = collections.defaultdict(list)
    for name in CLASSES:
        for pk, m, fl in pickle.load(open(CROPS / f"{name}.pkl", "rb")):
            by[(m["page"], m["line"], tuple(m["box"]))] = pk
    clusters = sorted(set(lab), key=lambda c: -int((lab == c).sum()))
    ncol = 15
    fig, axes = plt.subplots(len(clusters), ncol + 1, figsize=(ncol * 0.9 + 3, len(clusters) * 0.95))
    for r, c in enumerate(clusters):
        idx = np.where(lab == c)[0]
        cen = X[idx].mean(0)
        d = ((X[idx] - cen) ** 2).sum(1)
        o = idx[np.argsort(d)]
        pick = list(o[:12]) + list(o[-3:])
        ax = axes[r, 0]
        ax.axis("off")
        comp = summ["comp_km"][str(int(c))]
        txt = ", ".join(f"{k} {v}" for k, v in list(comp["eva"].items())[:4])
        ax.text(0, 0.5, f"C{int(c)} n={comp['n']}\n{txt}", fontsize=6, va="center")
        for j, i in enumerate(pick):
            ax = axes[r, j + 1]
            ax.axis("off")
            m = meta[i]
            pk = by.get((m["page"], m["line"], tuple(m["box"])))
            if pk is None:
                continue
            im = unpack(pk)[60:300, 40:300]
            ax.imshow(1 - im, cmap="gray", vmin=0, vmax=1)
            ax.set_title(m["eva"] + ("*" if j >= 12 else ""), fontsize=5, pad=1)
    fig.suptitle("Round 102 part A: k-means shape clusters of font-v3 crops (12 nearest the centroid, * = 3 farthest). "
                 "Shape/structure groups, not readings.", fontsize=8)
    plt.tight_layout(rect=(0, 0, 1, 0.995))
    fig.savefig(K.RES / "clusters.png", dpi=110)
    print("sheet written")


if __name__ == "__main__":
    st = sys.argv[1:] or ["features", "cluster", "sheet"]
    WORK.mkdir(parents=True, exist_ok=True)
    if "features" in st:
        stage_features()
    if "cluster" in st:
        stage_cluster()
    if "sheet" in st:
        stage_sheet()
