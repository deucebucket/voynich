"""Synthetic evaluation (v2 tiles from gendata.py): trace metrics per condition, origin attribution of
interline strokes (on each tile AND its vertical flip, so "always the upper line" scores 50 %), and pen
direction features against known direction.

python3 -m tools.stroketrace.v2.eval_synth --data DIR --split tune|test --cache DIR --out OUT.json
        --configs NAME=JSON ... [--direction-fit]   (fit the direction model on this split; tune only)
"""
import argparse
import json
import pickle
from pathlib import Path

import numpy as np

from .. import metrics as M, lines as LN
from . import trace2, direction as D, lines2 as L2
from .evalset import V1_MODEL


def load_tiles(data, split):
    out = []
    for f in sorted(Path(data).glob(f"{split}_[0-9][0-9][0-9].npz")):
        d = np.load(f)
        meta = pickle.loads(f.with_suffix(".pkl").read_bytes())   # written by gendata.py (our own local file)
        for i in range(len(d["img"])):
            out.append((f"{f.stem}_{i:02d}", d["img"][i], meta[i]))
    return out


def tile_probs(cache, key, img, need):
    f = Path(cache) / f"{key}.npz"
    have = dict(np.load(f)) if f.exists() else {}
    ch = False
    if "v1" in need and "v1" not in have:
        from .. import enhance
        have["v1"] = enhance.ink_probability(img, 6.0, model=json.loads(V1_MODEL.read_text())).astype(np.float16); ch = True
    if need & {"unet", "centre"} and "unet" not in have:
        from . import unet
        have.update({k: v.astype(np.float16) for k, v in unet.predict(img).items()}); ch = True
    if "paint" in need and "paint" not in have:
        from . import paint
        have["paint"] = paint.paint_posterior(img).astype(np.float16); ch = True
    if ch:
        Path(cache).mkdir(parents=True, exist_ok=True)
        np.savez_compressed(f, **have)
    return {k: v.astype(np.float32) for k, v in have.items()}


def flip_meta(meta, H):
    m = dict(meta)
    st = []
    for s in meta["strokes"]:
        s2 = dict(s); p = np.asarray(s["pts"], float).copy(); p[:, 1] = H - 1 - p[:, 1]; s2["pts"] = p; st.append(s2)
    m["strokes"] = st
    m["junctions"] = [(x, H - 1 - y) for (x, y) in meta["junctions"]]
    n = len(meta["lines"])
    m["lines"] = [dict(l, cy=H - 1 - l["cy"]) for l in meta["lines"]]
    return m


def run_trace(img, cfg, probs):
    if cfg.get("impl") == "v1":
        from .. import trace as T
        return T.trace_image(img, prob=probs["v1"])
    return trace2.trace_image(img, cfg=cfg, probs=probs)


def attribution_cases(meta, res, attr="v1", img=None):
    """Interline strokes of the pen family (GT 'cross_to'): find the traced stroke covering most of the GT
    tail, check it is flagged as crossing, and compare its origin with the GT line."""
    out = []
    gts = [s for s in meta["strokes"] if s.get("cross_to")]
    if not gts:
        return out
    strokes = [dict(s, id=f"t{i}") for i, s in enumerate(res["strokes"])]
    lines = [dict(l) for l in meta["lines"]]
    if attr == "dir":
        D.annotate(strokes, img)
    LN.assign(strokes, lines, 0.0, 0.0, refine=False)
    for g in gts:
        G = M.resample_xy(np.asarray(g["pts"], float))
        best, bc = None, 0.0
        for s in strokes:
            Dd = np.asarray(s["dense"])
            d = np.min(np.hypot(G[:, None, 0] - Dd[None, :, 0], G[:, None, 1] - Dd[None, :, 1]), 1)
            c = float((d <= 3).mean())
            if c > bc:
                best, bc = s, c
        true = str(g["line"])
        if best is None or bc < 0.3:
            out.append(dict(true=true, found=False)); continue
        if attr == "v1":
            o = best.get("origin") if best.get("cross") else None
        elif attr == "dir":
            o, _, _ = L2.attribute_direction(best, lines, 0.0, 0.0) if best.get("cross") else (None, 0, [])
        else:
            o, _, _ = L2.attribute_continuation(best, lines, 0.0, 0.0) if best.get("cross") else (None, 0, [])
        out.append(dict(true=true, found=True, flagged=bool(best.get("cross")), origin=o,
                        correct=(o == true) if o not in (None, "uncertain") else None))
    return out


def direction_rows(meta, res, img):
    rows = []
    gts = [s for s in meta["strokes"] if s.get("dir") in ("forward", "backward") and s.get("cls") == "text"]
    if not gts:
        return rows
    dark = D.darkness(img)
    for g in gts:
        G = np.asarray(g["pts"], float)
        G = G if g["dir"] == "forward" else G[::-1]                # pen order
        Gr = M.resample_xy(G)
        for s in res["strokes"]:
            Dd = np.asarray(s["dense"])
            if len(Dd) < 12:
                continue
            d1 = np.min(np.hypot(Dd[:, None, 0] - Gr[None, :, 0], Dd[:, None, 1] - Gr[None, :, 1]), 1)
            if (d1 <= 3).mean() < 0.8:
                continue
            d2 = np.min(np.hypot(Gr[:, None, 0] - Dd[None, :, 0], Gr[:, None, 1] - Dd[None, :, 1]), 1)
            if (d2 <= 3).mean() < 0.8:
                continue
            # traced orientation vs pen order: the traced start is nearer the pen start
            fwd = np.hypot(*(Dd[0] - Gr[0])) + np.hypot(*(Dd[-1] - Gr[-1])) < np.hypot(*(Dd[0] - Gr[-1])) + np.hypot(*(Dd[-1] - Gr[0]))
            f = D.features(s, dark)
            if f is not None:
                rows.append(dict(f=f.tolist(), y=int(fwd), v1=s.get("direction")))
            break
    return rows


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(c - h, 3), round(c + h, 3))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True); ap.add_argument("--split", required=True)
    ap.add_argument("--cache", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--configs", nargs="+", required=True); ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--direction-fit", action="store_true"); ap.add_argument("--direction-cfg", default=None)
    a = ap.parse_args(argv)
    configs = {c.split("=", 1)[0]: json.loads(c.split("=", 1)[1]) for c in a.configs}
    from .evalset import needs
    need = set().union(*[needs(c) for c in configs.values()])
    tiles = load_tiles(a.data, a.split)
    if a.limit:
        tiles = tiles[:a.limit]
    per = {n: [] for n in configs}
    attr = {n: [] for n in configs}
    dirs = {n: [] for n in configs}
    for k, (key, img, meta) in enumerate(tiles):
        for flip in (False, True):
            im = img[::-1].copy() if flip else img
            mt = flip_meta(meta, img.shape[0]) if flip else meta
            probs = tile_probs(a.cache, key + ("_f" if flip else ""), im, need)
            for name, cfg in configs.items():
                res = run_trace(im, cfg, probs)
                if not flip:
                    gt = [np.asarray(s["pts"], float) for s in mt["strokes"]]
                    m = M.evaluate(gt, [s["dense"] for s in res["strokes"]], im.shape[:2], mt["junctions"], res["junctions"])
                    per[name].append(dict(condition=meta["condition"], family=meta["family"], metrics=m))
                    dirs[name] += direction_rows(mt, res, im)
                if meta["family"] == "pen":
                    am = cfg.get("attr", "v1" if cfg.get("impl") == "v1" else "v2")
                    attr[name] += [dict(c, flipped=flip) for c in attribution_cases(mt, res, am, im)]
        if k % 20 == 0:
            print(k, len(tiles), flush=True)
    out = dict(split=a.split, n_tiles=len(tiles), configs=configs, table={}, attribution={}, direction={})
    for name in configs:
        conds = sorted({r["condition"] for r in per[name]})
        out["table"][name] = {c: M.pool([r["metrics"] for r in per[name] if c == "all" or r["condition"] == c]) for c in conds + ["all"]}
        A = attr[name]
        fl = [x for x in A if x.get("flagged")]
        dec = [x for x in fl if x.get("correct") is not None]
        k_ = sum(x["correct"] for x in dec)
        out["attribution"][name] = dict(n_tails=len(A), found=sum(x["found"] for x in A), flagged=len(fl), attributed=len(dec),
                                        correct=k_, accuracy=round(k_ / len(dec), 3) if dec else None, wilson95=wilson(k_, len(dec)),
                                        coverage=round(len(dec) / max(1, len(A)), 3),
                                        by_flip={str(f): dict(n=len([x for x in dec if x["flipped"] == f]),
                                                              correct=sum(x["correct"] for x in dec if x["flipped"] == f)) for f in (False, True)})
        R = dirs[name]
        v1d = [r for r in R if r["v1"] in ("forward", "backward")]
        kv = sum((r["v1"] == "forward") == (r["y"] == 1) for r in v1d)
        out["direction"][name] = dict(n_strokes=len(R), v1_rule=dict(coverage=round(len(v1d) / max(1, len(R)), 3),
                                                                      accuracy=round(kv / len(v1d), 3) if v1d else None,
                                                                      wilson95=wilson(kv, len(v1d))))
        if a.direction_fit and name == (a.direction_cfg or name) and R:
            F = np.array([r["f"] for r in R]); y = np.array([r["y"] for r in R])
            model = D.fit(F, y)
            p = np.array([D.prob_forward(f, model) for f in F])
            model["margin"] = D.choose_margin(p, y, target=0.9)
            model["fitted_on"] = f"synthetic {a.split} split, config {name}, {len(R)} strokes"
            D.MODEL.write_text(json.dumps(model, indent=1))
            out["direction"][name]["fitted"] = model
        model = D.load()
        if model is not None and R:
            F = np.array([r["f"] for r in R]); y = np.array([r["y"] for r in R])
            p = np.array([D.prob_forward(f, model) for f in F])
            sel = np.abs(p - 0.5) >= model["margin"]
            kk = int(((p[sel] > 0.5) == (y[sel] == 1)).sum())
            out["direction"][name]["v2_model"] = dict(coverage=round(float(sel.mean()), 3), n=int(sel.sum()),
                                                      accuracy=round(kk / max(1, sel.sum()), 3), wilson95=wilson(kk, int(sel.sum())))
    Path(a.out).write_text(json.dumps(out, indent=1, default=float))
    for name in configs:
        t = out["table"][name]["all"]
        print(name, "F", round(t["cl_f"], 3), "strokeR/P", round(t["stroke_recall"], 3), round(t["stroke_precision"], 3),
              "juncR/P", round(t["junction_recall"], 3), round(t["junction_precision"], 3),
              {c: round(v["cl_f"], 3) for c, v in out["table"][name].items()})
        print("  attribution", out["attribution"][name])
        print("  direction", {k: v for k, v in out["direction"][name].items() if k != "fitted"})


if __name__ == "__main__":
    main()
