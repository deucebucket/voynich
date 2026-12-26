"""Synthetic validation: tiles with known strokes; ensemble vs single methods; per condition.

python3 -m tools.stroketrace.validate_synth --pages P1.jpg P2.jpg ... --out DIR [--per 16] [--workers 3]

Writes DIR/synth_tiles.pkl (cache), DIR/fusion_model.json (learned weights), DIR/synth_metrics.json,
DIR/synth_examples.png.
Design: per family (pen, master) x condition (clean, faded, paint, drawings) `per` tiles, half train /
half test (alternating). The learned fusion and each method's pick are fitted on train tiles only;
every number reported is on test tiles. 'best single' = the single view/threshold with the highest
mean centreline F on the train tiles.
"""
import argparse
import json
import os
import pickle
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import cv2

from . import enhance, lines as LN, metrics as M, synth, trace as T

FAMILIES = ("pen", "master")
CONDITIONS = ("clean", "faded", "paint", "drawings")
THRESH_GRID = [(0.5, 0.3), (0.6, 0.35), (0.7, 0.4), (0.6, 0.25), (0.75, 0.3)]


def build_tiles(pages, per, seed, cache):
    # cache is written by this function only (local scratch file), never fetched from elsewhere
    if cache.exists():
        return pickle.loads(cache.read_bytes())
    clean, paint, ink = synth.harvest_backgrounds(pages, n_clean=60, n_paint=60, seed=seed)
    bgs = dict(clean=clean, paint=paint)
    masters = {k: v for k, v in np.load(Path(__file__).resolve().parents[2] / "results30/canon/v2_shapes.npz").items()
               if not k.startswith("@")}
    rng = np.random.default_rng(seed)
    tiles = []
    for fam in FAMILIES:
        for cond in CONDITIONS:
            for i in range(per):
                t = synth.make_tile(rng, fam, cond, bgs, ink, masters)
                t["split"] = "train" if i % 2 == 0 else "test"
                t["id"] = f"{fam}-{cond}-{i:02d}"
                tiles.append(t)
    meta = dict(ink_ratio=[float(v) for v in ink], n_clean_bg=len(clean), n_paint_cols=len(paint),
                bg_sources=sorted({c["src"].rsplit("/", 1)[-1] for c in clean}))
    cache.write_bytes(pickle.dumps((tiles, meta)))
    return tiles, meta


def tile_views(t):
    names, V, vnames, votes, aux = enhance.views(t["img"], 6.0)
    vf = enhance.vote_fraction(votes)
    return names, V, vnames, votes, vf, aux["mask"]


def sample_pixels(t, n=6000, seed=0):
    names, V, vnames, votes, vf, mask = tile_views(t)
    F = enhance.feature_stack(V, votes, vf)
    rng = np.random.default_rng(seed)
    gt = t["gt_mask"]
    pos = np.flatnonzero(gt.ravel())
    near = cv2.dilate(gt.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool) & ~gt
    negn = np.flatnonzero(near.ravel())
    negf = np.flatnonzero((~gt & ~near).ravel())
    idx = np.concatenate([rng.choice(pos, min(n, len(pos)), replace=False) if len(pos) else [],
                          rng.choice(negn, min(n // 2, len(negn)), replace=False) if len(negn) else [],
                          rng.choice(negf, min(n // 2, len(negf)), replace=False) if len(negf) else []]).astype(int)
    X = F.reshape(-1, F.shape[-1])[idx]
    y = gt.ravel()[idx].astype(int)
    return X, y, enhance.feature_names(names, vnames)


def train_fusion(tiles, workers):
    with Pool(workers) as pool:
        res = pool.map(sample_pixels, [t for t in tiles if t["split"] == "train"])
    X = np.concatenate([r[0] for r in res]); y = np.concatenate([r[1] for r in res]); names = res[0][2]
    from sklearn.linear_model import LogisticRegression
    mu = X.mean(0); sc = X.std(0) + 1e-6
    lr = LogisticRegression(C=0.05, max_iter=2000)
    lr.fit((X - mu) / sc, y)
    return dict(features=names, mean=mu.tolist(), scale=sc.tolist(), coef=lr.coef_[0].tolist(),
                intercept=float(lr.intercept_[0]), C=0.05, n_pixels=int(len(y)), pos_share=float(y.mean()))


def gt_polys(t):
    return [s["pts"] for s in t["strokes"]]


def eval_tile(args):
    t, model, methods_thr = args
    names, V, vnames, votes, vf, mask = tile_views(t)
    H, W = t["gt_mask"].shape
    region = np.zeros((H, W), bool)
    region[8:H - 8, 8:W - 8] = True
    probs = {}
    for n, v in zip(vnames, votes):
        probs["single:" + n] = v.astype(np.float32)
    probs["ensemble:vote"] = vf
    if model is not None:
        probs["ensemble:learned"] = enhance.lr_prob(enhance.feature_stack(V, votes, vf), model)
    out = {}
    for mname, p in probs.items():
        thr_list = methods_thr.get(mname, [(0.5, 0.5)] if mname.startswith("single:") else THRESH_GRID)
        for (th, tl) in thr_list:
            prm = dict(t_hi=th, t_lo=tl)
            r = T.trace_image(t["img"], prm=prm, prob=p, keep_maps=True)
            pred = [s["dense"] for s in r["strokes"]]
            met = M.evaluate(gt_polys(t), pred, (H, W), t["junctions"], r["junctions"], region=region)
            met.update(M.mask_f1(r["mask"], t["gt_mask"], region))
            key = mname if len(thr_list) == 1 else f"{mname}@{th}/{tl}"
            out[key] = met
            if mname == "ensemble:learned" or (model is None and mname == "ensemble:vote"):
                out[key]["_strokes"] = r["strokes"]
    return t["id"], out


def cross_eval(t, strokes):
    """Cross-line strokes: detection and origin attribution against the pen family's ground truth."""
    lines = [dict(l) for l in t["lines"]]
    for i, s in enumerate(strokes):
        s["id"] = f"s{i}"
    joins = LN.assign(strokes, lines)
    res = []
    for g in t["strokes"]:
        if not g.get("cross_to"):
            continue
        G = M.resample_xy(g["pts"])
        # the tail part only (the extension into the next line) and the predicted strokes covering it
        tail = G[G[:, 1] > lines[g["line"] - 1]["cy"] + 0.3 * lines[g["line"] - 1]["pitch"]]
        if len(tail) < 3:
            continue
        best, bc = None, 0.0
        for s in strokes:
            D = np.asarray(s["dense"])
            if len(D) < 2:
                continue
            d = np.min(np.hypot(tail[:, None, 0] - D[None, :, 0], tail[:, None, 1] - D[None, :, 1]), 1)
            c = float((d <= 3).mean())
            if c > bc:
                best, bc = s, c
        found = best is not None and bc >= 0.5
        res.append(dict(tile=t["id"], gt_origin=str(g["line"]), found=found, cover=round(bc, 2),
                        flagged=bool(found and best.get("cross")), origin=(best.get("origin") if found else None),
                        conf=(best.get("origin_conf") if found else None)))
    return res, joins


def direction_eval(t, strokes):
    """Pen direction where the GT stroke has a known taper direction."""
    res = []
    for g in t["strokes"]:
        if g.get("dir") is None or g["cls"] != "text":
            continue
        G = M.resample_xy(g["pts"])
        best, bc = None, 0.0
        for s in strokes:
            D = np.asarray(s["dense"])
            d = np.min(np.hypot(D[:, None, 0] - G[None, :, 0], D[:, None, 1] - G[None, :, 1]), 1)
            c = float((d <= 3).mean())
            if c > bc and len(D) >= 0.6 * len(G):
                best, bc = s, c
        if best is None or bc < 0.8:
            res.append(dict(matched=False))
            continue
        D = np.asarray(best["dense"])
        a0 = int(np.argmin(np.hypot(*(G - D[0]).T)))
        a1 = int(np.argmin(np.hypot(*(G - D[-1]).T)))
        same = a1 > a0
        truth = g["dir"] if same else ("backward" if g["dir"] == "forward" else "forward")
        res.append(dict(matched=True, pred=best["direction"], truth=truth))
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--per", type=int, default=16)
    ap.add_argument("--seed", type=int, default=96)
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args(argv)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    tiles, meta = build_tiles(a.pages, a.per, a.seed, out / "synth_tiles.pkl")
    print(f"tiles {len(tiles)} ({time.time() - t0:.0f}s)", flush=True)
    model = train_fusion(tiles, a.workers)
    (out / "fusion_model.json").write_text(json.dumps(model, indent=1))
    print(f"fusion trained ({time.time() - t0:.0f}s)", flush=True)
    # phase 1: train tiles, all methods; pick thresholds for ensembles and the best single
    with Pool(a.workers) as pool:
        tr = dict(pool.map(eval_tile, [(t, model, {}) for t in tiles if t["split"] == "train"]))
    keys = sorted(next(iter(tr.values())).keys())
    mean_f = {k: float(np.mean([tr[i][k]["cl_f"] for i in tr])) for k in keys}
    best_vote = max((k for k in keys if k.startswith("ensemble:vote")), key=mean_f.get)
    best_lr = max((k for k in keys if k.startswith("ensemble:learned")), key=mean_f.get)
    best_single = max((k for k in keys if k.startswith("single:")), key=mean_f.get)
    singles_rank = sorted((k for k in keys if k.startswith("single:")), key=mean_f.get, reverse=True)
    print("train picks", best_single, mean_f[best_single], best_vote, mean_f[best_vote], best_lr, mean_f[best_lr], flush=True)
    thr = lambda k: [tuple(float(v) for v in k.split("@")[1].split("/"))]
    chosen = {best_single.split("@")[0]: [(0.5, 0.5)], "ensemble:vote": thr(best_vote), "ensemble:learned": thr(best_lr)}
    # phase 2: test tiles with the chosen settings (+ top 5 singles for context)
    for k in singles_rank[:5]:
        chosen[k] = [(0.5, 0.5)]
    with Pool(a.workers) as pool:
        te = dict(pool.map(eval_tile, [(t, model, chosen) for t in tiles if t["split"] == "test"]))
    by_id = {t["id"]: t for t in tiles}
    table = {}
    for meth in chosen:
        for fam in FAMILIES + ("all",):
            for cond in CONDITIONS + ("all",):
                rows = [te[i][meth] for i in te if (fam == "all" or by_id[i]["family"] == fam) and
                        (cond == "all" or by_id[i]["condition"] == cond) and meth in te[i]]
                if rows:
                    table.setdefault(meth, {}).setdefault(fam, {})[cond] = M.pool(rows)
    # cross-line attribution + direction on test pen tiles, learned-fusion traces
    cross, dirs, joins_cmp = [], [], []
    for i in te:
        t = by_id[i]
        sts = te[i]["ensemble:learned"].get("_strokes")
        if sts is None:
            continue
        if t["family"] == "pen":
            c, j = cross_eval(t, sts)
            cross += c
            dirs += direction_eval(t, sts)
            joins_cmp.append(dict(tile=i, gt=sum(1 for g in t["strokes"] if g.get("cross_to")), found=len(j)))
    def rate(xs):
        return round(float(np.mean(xs)), 3) if len(xs) else None
    cross_sum = dict(n_gt=len(cross), found=rate([c["found"] for c in cross]),
                     flagged=rate([c["flagged"] for c in cross]),
                     origin_correct_of_flagged=rate([c["origin"] == c["gt_origin"] for c in cross if c["flagged"]]),
                     origin_uncertain_of_flagged=rate([c["origin"] == "uncertain" for c in cross if c["flagged"]]),
                     origin_wrong_of_flagged=rate([c["origin"] not in (c["gt_origin"], "uncertain") for c in cross if c["flagged"]]),
                     origin_correct_of_all=rate([c["flagged"] and c["origin"] == c["gt_origin"] for c in cross]))
    dm = [d for d in dirs if d["matched"]]
    det = [d for d in dm if d["pred"] != "not determinable"]
    dir_sum = dict(n_gt_known=len(dirs), matched=len(dm), determinable=rate([d["pred"] != "not determinable" for d in dm]),
                   correct_of_determinable=rate([d["pred"] == d["truth"] for d in det]))
    for i in te:
        for k in te[i]:
            te[i][k].pop("_strokes", None)
    res = dict(meta=meta, n_tiles=len(tiles), n_test=len(te), picks=dict(best_single=best_single, vote=best_vote, learned=best_lr),
               train_mean_cl_f={k: round(v, 4) for k, v in sorted(mean_f.items(), key=lambda kv: -kv[1])},
               table=table, cross=cross_sum, cross_cases=cross, direction=dir_sum, joins=joins_cmp,
               per_tile_test=te, seconds=round(time.time() - t0))
    (out / "synth_metrics.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(dict(picks=res["picks"], cross=cross_sum, direction=dir_sum), indent=1))
    for meth in chosen:
        a_ = table[meth]["all"]
        print(meth, {c: (round(a_[c]["cl_f"], 3), round(a_[c]["mean_dist"], 2)) for c in a_})



def cross_only(out_dir):
    """Re-run only the grouping checks (cross-line flags, origin, pen direction, join counts) on the
    pen test tiles with the learned fusion and the picked thresholds; writes synth_cross.json."""
    out = Path(out_dir)
    tiles, _ = pickle.loads((out / "synth_tiles.pkl").read_bytes())
    model = json.loads((out / "fusion_model.json").read_text())
    picks = json.loads((out / "synth_metrics.json").read_text())["picks"]
    th, tl = (float(v) for v in picks["learned"].split("@")[1].split("/"))
    cross, dirs, joins = [], [], []
    for t in tiles:
        if t["split"] != "test" or t["family"] != "pen":
            continue
        names, V, vnames, votes, vf, mask = tile_views(t)
        p = enhance.lr_sum(V, votes, vf, model)
        r = T.trace_image(t["img"], prm=dict(t_hi=th, t_lo=tl), prob=p)
        c, j = cross_eval(t, r["strokes"])
        cross += c
        dirs += direction_eval(t, r["strokes"])
        joins.append(dict(tile=t["id"], gt=sum(1 for g in t["strokes"] if g.get("cross_to")), found=len(j)))
    rate = lambda xs: round(float(np.mean(xs)), 3) if len(xs) else None
    fl = [c for c in cross if c["flagged"]]
    res = dict(n_gt=len(cross), found=rate([c["found"] for c in cross]), flagged=rate([c["flagged"] for c in cross]),
               origin_correct_of_flagged=rate([c["origin"] == c["gt_origin"] for c in fl]),
               origin_uncertain_of_flagged=rate([c["origin"] == "uncertain" for c in fl]),
               origin_wrong_of_flagged=rate([c["origin"] not in (c["gt_origin"], "uncertain") for c in fl]),
               origin_correct_of_all=rate([c["flagged"] and c["origin"] == c["gt_origin"] for c in cross]),
               joins_gt=sum(j["gt"] for j in joins), joins_found=sum(j["found"] for j in joins),
               joins_exact_tiles=rate([j["gt"] == j["found"] for j in joins]), cases=cross, joins=joins)
    (out / "synth_cross.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps({k: v for k, v in res.items() if k not in ("cases", "joins")}, indent=1))


if __name__ == "__main__":
    import sys as _s
    if len(_s.argv) > 2 and _s.argv[1] == "cross-only":
        cross_only(_s.argv[2])
    else:
        main()
