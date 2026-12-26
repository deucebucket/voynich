#!/usr/bin/env python3
"""Round 57 sub-test B (scripts57/PREREG57B_CURLED_BAR_LIGCH.md): curled/hooked crossbars (bh, bc) of all 434 dated
Hudd marks vs straight bars (bs) and null-script letters, as targets for the Voynich lig_ch query.  Round-45 metric
(scripts45/451_shape_test.py code, calibration as tools/glyphs/pair_hudd.py), 8 orientations, clean and fast-hand.
Writes results57/curled_bar_ligch.json and results57/curled_bar_crops.png.  CPU only.  Usage: 572_curled_bar_ligch.py [--quick]"""
import importlib.util, json, sys, time
from multiprocessing import Pool
from pathlib import Path
import cv2, numpy as np
BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts45")); sys.path.insert(0, str(BASE / "tools")); sys.path.insert(0, str(BASE / "tools/glyphs"))
spec = importlib.util.spec_from_file_location("t451", BASE / "scripts45/451_shape_test.py"); T = importlib.util.module_from_spec(spec); sys.modules["t451"] = T; spec.loader.exec_module(T)
spec2 = importlib.util.spec_from_file_location("pair_hudd", BASE / "tools/glyphs/pair_hudd.py"); PH = importlib.util.module_from_spec(spec2); sys.modules["pair_hudd"] = PH; spec2.loader.exec_module(PH)
Shape = T.S.Shape
QUICK = "--quick" in sys.argv
NPERM = 500 if QUICK else 10000
OUT = BASE / "results57"
BANDS = {"T": (0.0, 0.25), "U": (0.0, 0.40), "M": (0.30, 0.70), "F": (0.60, 1.0), "-": (0.0, 1.0)}
T0 = time.time()
def log(*a): print("[%5.0fs]" % (time.time() - T0), *a, flush=True)


def labels():
    L = {k: v["tokens"] for k, v in json.load(open(BASE / "results41/labels.json"))["pass1"].items()}
    for line in open(OUT / "labels57_extra.txt"):
        if line.strip() and not line.startswith("#"):
            w = line.split(); L[w[0]] = w[2:]
    return L


def extract(key, toks, size=400):
    """-> list of (type, pos, crop mask (bool, full 400 frame), box) for the bh/bc/bs tokens of one mark."""
    ras = T.raster_svg(open(BASE / f"data31/merchant_marks/marks/{key}.svg").read(), size)
    ink = ras < 170
    ys, xs = np.nonzero(ink)
    if not len(ys): return [], 0
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    H, W = y1 - y0, x1 - x0
    klen = max(3, int(0.20 * W))
    horiz = cv2.morphologyEx(ink.astype(np.uint8), cv2.MORPH_OPEN, np.ones((1, klen), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(horiz, 8)
    runs = [(st[i, cv2.CC_STAT_WIDTH], cen[i][1], st[i, cv2.CC_STAT_LEFT], st[i, cv2.CC_STAT_LEFT] + st[i, cv2.CC_STAT_WIDTH]) for i in range(1, n)]
    want = {}
    for t in toks:
        ty, _, pos = t.partition(":")
        if ty in ("bh", "bc", "bs"):
            h = pos[0] if pos and pos != "-" else "-"
            want.setdefault((ty, h), []).append(pos or "-")
    taken, out, missing = set(), [], 0
    for (ty, h), plist in want.items():
        lo, hi = BANDS[h]
        cand = [(w, cy, a, b) for (w, cy, a, b) in runs if y0 + lo * H <= cy <= y0 + hi * H and (round(cy), a) not in taken]
        cand.sort(key=lambda r: -r[0])
        for j, pos in enumerate(plist):
            if j >= len(cand): missing += 1; continue
            w, cy, a, b = cand[j]; taken.add((round(cy), a))
            r0, r1 = int(max(0, cy - 0.09 * H)), int(min(size, cy + 0.09 * H + 1))
            c0, c1 = int(max(0, a - 0.05 * W)), int(min(size, b + 0.05 * W))
            m = np.zeros_like(ink); m[r0:r1, c0:c1] = ink[r0:r1, c0:c1]
            if m.sum() < 30: missing += 1; continue
            out.append((ty, pos, m, (r0, r1, c0, c1)))
    return out, missing


def warped_copies(mask, n, seed):
    rng = np.random.default_rng(seed); out = []
    im = (~mask).astype(np.uint8) * 255
    for i in range(n):
        sx, sy = rng.uniform(.85, 1.15, 2); sh = rng.uniform(-.15, .15)
        h, w = im.shape
        A = np.array([[sx, sh, 0], [0, sy, 0]], np.float32)
        A[:, 2] = np.array([w / 2, h / 2]) - A[:, :2] @ np.array([w / 2, h / 2])
        wim = cv2.warpAffine(im, A, (w, h), borderValue=255) < 128
        out.append(T.orient(wim, int(rng.integers(8))))
    return out


def main():
    L = labels()
    marks = json.load(open(BASE / "data31/merchant_marks/index.json"))["marks"]
    dated = [str(m["hudd_no"]) for m in marks if m["year"] is not None]
    parts, miss = [], 0
    for k in dated:
        ex, mi = extract(k, L[k]); miss += mi
        for ty, pos, m, box in ex: parts.append(dict(mark=k, type=ty, pos=pos, mask=m, box=box))
    log("parts", len(parts), "missing", miss, {t: sum(p["type"] == t for p in parts) for t in ("bh", "bc", "bs")})
    # check vs the hand crop of 139 (pair_hudd: rows 148-222, cols 120-385 of a 400 render)
    hand = np.zeros((400, 400), bool); hand[148:222, 120:385] = True
    iou = None
    for p in parts:
        if p["mark"] == "139" and p["type"] == "bh":
            r0, r1, c0, c1 = p["box"]; auto = np.zeros((400, 400), bool); auto[r0:r1, c0:c1] = True
            iou = float((auto & hand).sum() / (auto | hand).sum())
    log("139 IoU", iou)
    # crops sheet
    sheet_parts = [p for p in parts if p["type"] in ("bh", "bc")][:60]
    tiles = []
    for p in sheet_parts:
        r0, r1, c0, c1 = p["box"]; c = (~p["mask"][r0:r1, c0:c1]).astype(np.uint8) * 255
        c = cv2.resize(c, (160, max(20, int(160 * c.shape[0] / max(1, c.shape[1])))))[:80]
        t = np.full((100, 170), 255, np.uint8); t[18:18 + c.shape[0], 5:165] = c
        cv2.putText(t, p["mark"] + " " + p["type"] + ":" + p["pos"], (3, 13), cv2.FONT_HERSHEY_SIMPLEX, .4, 0, 1); tiles.append(t)
    while len(tiles) % 10: tiles.append(np.full((100, 170), 255, np.uint8))
    cv2.imwrite(str(OUT / "curled_bar_crops.png"), np.vstack([np.hstack(tiles[i:i + 10]) for i in range(0, len(tiles), 10)]))

    # metric calibration exactly as pair_hudd
    Q = T.load_queries(); Lp = T.S.letter_pool(); Ldb = T.DB([p["shape"] for p in Lp])
    Qsh = [Shape(q["mask"]) for q in Q]
    hus, chs, dds = [], [], []
    for s in Qsh:
        h, c, dd = Ldb.raw(s, T.descriptor(s)); hus.append(h); chs.append(c); dds.append(dd)
    hus, chs, dds = np.array(hus), np.array(chs), np.array(dds)
    s_k = np.median(dds.reshape(-1, 6), axis=0); s_k[s_k == 0] = dds.reshape(-1, 6).mean(0)[s_k == 0] + 1e-6
    M = T.Metric(float(np.median(hus)), float(np.median(chs)), s_k.astype(np.float32), float(np.median((dds / s_k).mean(-1)))); log("calibrated")
    NP = T.null_pool(); nulls_up = [p["shape"].mask for p in NP]
    lig = T.svg_mask(BASE / "results30/v2/glyphs/lig_ch.svg", 1000)
    plants = warped_copies(lig, 10, 57)
    rng0 = np.random.default_rng(5757)
    neg_q = [int(i) for i in rng0.choice(len(NP), 5, replace=False)]
    res = dict(meta=dict(prereg="scripts57/PREREG57B_CURLED_BAR_LIGCH.md", n_parts=len(parts), missing_tokens=miss, iou_139_auto_vs_hand=iou,
                         counts={t: sum(p["type"] == t for p in parts) for t in ("bh", "bc", "bs")}, n_null_letters=len(NP), nperm=NPERM,
                         negative_query_letters=[NP[i]["key"] for i in neg_q]))
    raw_p = {}
    for fast in (False, True):
        tag = "fast_hand" if fast else "clean"
        with Pool(14) as pool:
            psh = pool.starmap(PH.to_shape, [(p["mask"], fast) for p in parts] + [(m, fast) for m in plants])
            nsh = pool.starmap(PH.to_shape, [(m, fast) for m in nulls_up])
            def eight(shs):
                return pool.starmap(PH.to_shape, [(T.orient(s.mask, o), False) for s in shs for o in range(8)])
            p8 = eight(psh); n8 = eight(nsh)
        log(tag, "shapes built")
        dbp, dbn = T.DB(p8), T.DB(n8)
        def dist(db, q, n):
            hu, ch, dd = db.raw(q, T.descriptor(q)); return M.combine(hu, ch, dd)[2].reshape(n, 8).min(1)
        nd = np.array([T.descriptor(s) for s in nsh]); edges = np.quantile(nd[:, 4], [.2, .4, .6, .8])
        cell = lambda d: int(np.digitize(d[4], edges)) * 4 + (1 if d[1] > 0 else 0) * 2 + (1 if d[3] > 0 else 0)
        ncell = np.array([cell(d) for d in nd])
        pcell = np.array([cell(T.descriptor(s)) for s in psh])

        def run(query_shape, seed, plant=False, drop139=False):
            dp = dist(dbp, query_shape, len(psh)); dn = dist(dbn, query_shape, len(nsh))
            ty = np.array([p["type"] for p in parts] + ["plant"] * len(plants))
            keep = np.ones(len(ty), bool)
            if not plant: keep[len(parts):] = False
            if drop139: keep[:len(parts)] &= np.array([p["mark"] != "139" for p in parts])
            cur = keep & np.isin(ty, ["bh", "bc", "plant"]); st = keep & (ty == "bs")
            rng = np.random.default_rng(seed)
            # (a)
            obs_a = float(np.median(dp[cur]) - np.median(dp[st]))
            allb = np.where(cur | st)[0]; nc = int(cur.sum())
            null_a = np.empty(NPERM)
            for r in range(NPERM):
                pr = rng.permutation(allb); null_a[r] = np.median(dp[pr[:nc]]) - np.median(dp[pr[nc:]])
            pa = float((1 + (null_a <= obs_a).sum()) / (1 + NPERM))
            # (b)
            ci = np.where(cur)[0]
            pools = {}
            for i in ci:
                c = pcell[i]
                if c not in pools: pools[c] = np.where(ncell == c)[0] if (ncell == c).sum() >= 15 else np.arange(len(nsh))
            score = np.array([(dn[pools[pcell[i]]] <= dp[i]).mean() for i in ci])
            obs_b = float(score.mean())
            null_b = np.empty(NPERM)
            for r in range(NPERM):
                s = 0.0
                for i in ci:
                    pl = pools[pcell[i]]; x = dn[pl[rng.integers(len(pl))]]; s += (dn[pl] <= x).mean()
                null_b[r] = s / len(ci)
            pb = float((1 + (null_b <= obs_b).sum()) / (1 + NPERM))
            out = dict(n_curled=int(cur.sum()), n_straight=int(st.sum()),
                       a=dict(median_curled=float(np.median(dp[cur])), median_straight=float(np.median(dp[st])), diff=obs_a,
                              null_mean=float(null_a.mean()), null_sd=float(null_a.std()), z=float((obs_a - null_a.mean()) / (null_a.std() or 1e-9)), p=pa),
                       b=dict(mean_score=obs_b, null_mean=float(null_b.mean()), null_sd=float(null_b.std()), z=float((obs_b - null_b.mean()) / (null_b.std() or 1e-9)), p=pb))
            if not plant:
                for sub in ("bh", "bc"):
                    m = keep & (ty == sub)
                    out["median_" + sub] = float(np.median(dp[m])) if m.any() else None
                i139 = [i for i, p in enumerate(parts) if p["mark"] == "139" and p["type"] == "bh"]
                if i139 and not drop139:
                    i = i139[0]
                    out["hudd139_bar"] = dict(D=float(dp[i]), rank_in_curled=int((dp[cur] < dp[i]).sum()) + 1, of_curled=int(cur.sum()),
                                              rank_in_all_bars=int((dp[cur | st] < dp[i]).sum()) + 1, of_all=int((cur | st).sum()),
                                              null_letter_share_closer=float((dn <= dp[i]).mean()))
                order = np.argsort(dp[: len(parts)])
                out["closest_parts"] = [dict(mark=parts[i]["mark"], type=parts[i]["type"], pos=parts[i]["pos"], D=float(dp[i])) for i in order[:12] if keep[i]]
            return out
        qsh = PH.to_shape(lig, fast)
        res[tag] = dict(real=run(qsh, 1), without_139=run(qsh, 2, drop139=True), positive_control_plants=run(qsh, 3, plant=True),
                        negative_queries=[run(nsh[i], 10 + j) for j, i in enumerate(neg_q)])
        for k in ("a", "b"): raw_p[f"{tag}_{k}"] = res[tag]["real"][k]["p"]
        for nq in res[tag]["negative_queries"]:
            for k in ("closest_parts", "hudd139_bar"): nq.pop(k, None)
        log(tag, "done", {k: res[tag]["real"][k]["p"] for k in ("a", "b")}, "plants", {k: res[tag]["positive_control_plants"][k]["p"] for k in ("a", "b")})
    keys = list(raw_p); ps = np.array([raw_p[k] for k in keys])
    order = np.argsort(ps); holm = np.empty(len(ps)); run_max = 0
    for r, i in enumerate(order):
        run_max = max(run_max, min(1, (len(ps) - r) * ps[i])); holm[i] = run_max
    res["holm"] = {k: dict(p=float(raw_p[k]), p_holm=float(h)) for k, h in zip(keys, holm)}
    (OUT / ("curled_bar_ligch_quick.json" if QUICK else "curled_bar_ligch.json")).write_text(json.dumps(res, indent=1))
    log("written", res["holm"])


if __name__ == "__main__":
    main()
