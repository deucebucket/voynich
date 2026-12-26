#!/usr/bin/env python3
"""Round 105 T3 (Gemini #9): is the line-final glyph horizontally compressed on tight lines?
Final-glyph width ratio (tight vs loose third of the room before the final glyph), m/g/n vs y, with the
planted 15% compression positive control (ink recomputed and re-aligned) and the mid-line negative control.

Inputs results105/work/lines.json, junctions.json, pages/*.json, em.json; stroketrace pages.
-> results105/t3.json (primary threshold 0.9, sensitivity 0.7), log results105/run1054_log.txt
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import collections
import json
import math
import sys
import time
import pathlib
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib105 as X  # noqa: E402

SEED = 20261122 + 3000
CLASSES = {"m": {"m"}, "g": {"g"}, "n": {"n"}, "y": {"y"}, "MGN": {"m", "g", "n"}, "all": None}
N_PERM = 2000
N_BOOT = 1000
N_PLANT = 30


def measure_final(l, thr):
    """Final unit alone in the last piece: P(junction n-1 at the blank before the last piece) >= thr."""
    m = len(l["pieces"])
    p = l["post_last"].get(str(m - 1), l["post_last"].get(m - 1, 0.0))
    if m < 2 or p < thr:
        return None
    a, b = l["pieces"][-1]
    u = l["units"][-1]
    fw = X.unit_width(u, X.font_widths(l["hd"]))
    return {"unit": u, "w": (b - a) / l["s"] / fw, "x0": a, "x1": b, "p": p}


def mid_tokens(l, jl, thr):
    """Interior units alone in one piece: junctions before and after anchored (>= thr) at consecutive blanks."""
    out = []
    n = len(l["units"])
    fw = X.font_widths(l["hd"])
    for i in range(1, n - 1):            # unit index i (0-based); left junction j=i, right j=i+1 (1-based)
        a, b = jl.get(i), jl.get(i + 1)
        if not a or not b or a["pmap"] < thr or b["pmap"] < thr:
            continue
        ka, kb = a["map"], b["map"]
        if ka is None or kb is None or ka < 1 or kb != ka + 1 or kb > len(l["pieces"]) - 1:
            continue
        p0, p1 = l["pieces"][kb - 1]
        out.append({"unit": l["units"][i], "w": (p1 - p0) / l["s"] / X.unit_width(l["units"][i], fw)})
    return out


def thirds(vals):
    """0 = tight (least room) ... 2 = loose, pooled terciles."""
    q1, q2 = np.quantile(vals, [1 / 3, 2 / 3])
    return np.where(vals <= q1, 0, np.where(vals <= q2, 1, 2))


def ratio(w, t, cls_mask):
    a = w[(t == 0) & cls_mask]
    b = w[(t == 2) & cls_mask]
    if len(a) < 3 or len(b) < 3:
        return None
    return float(np.median(a) / np.median(b))


def class_stats(rec, rng):
    w = np.array([r["w"] for r in rec])
    t = np.array([r["third"] for r in rec])
    u = np.array([r["unit"] for r in rec])
    pg = np.array([r["page"] for r in rec])
    pages = sorted(set(pg))
    pidx = {p: np.where(pg == p)[0] for p in pages}
    out = {}
    masks = {c: (np.ones(len(u), bool) if s is None else np.isin(u, list(s))) for c, s in CLASSES.items()}
    perm_t = []
    for _ in range(N_PERM):
        tt = t.copy()
        for p, ix in pidx.items():
            tt[ix] = rng.permutation(t[ix])
        perm_t.append(tt)
    boot = [np.concatenate([pidx[p] for p in rng.choice(pages, len(pages))]) for _ in range(N_BOOT)]
    for c, mk in masks.items():
        r0 = ratio(w, t, mk)
        n3 = [int(((t == k) & mk).sum()) for k in range(3)]
        if r0 is None:
            out[c] = {"n_thirds": n3}
            continue
        pr = [ratio(w, tt, mk) for tt in perm_t]
        pr = np.array([x for x in pr if x])
        p = float((1 + np.sum(np.abs(np.log(pr)) >= abs(math.log(r0)) - 1e-12)) / (len(pr) + 1))
        bs = [ratio(w[ix], t[ix], mk[ix]) for ix in boot]
        bs = np.array([x for x in bs if x])
        out[c] = {"n_thirds": n3, "ratio": r0, "ci": [float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))],
                  "p_perm": p, "median_w": [float(np.median(w[(t == k) & mk])) if ((t == k) & mk).any() else None
                                            for k in range(3)]}
    # MGN vs y difference
    if out.get("MGN", {}).get("ratio") and out.get("y", {}).get("ratio"):
        d0 = math.log(out["MGN"]["ratio"]) - math.log(out["y"]["ratio"])
        dd = []
        for tt in perm_t:
            a, b = ratio(w, tt, masks["MGN"]), ratio(w, tt, masks["y"])
            if a and b:
                dd.append(math.log(a) - math.log(b))
        dd = np.array(dd)
        out["MGN_vs_y"] = {"dlog": d0, "p_perm": float((1 + np.sum(np.abs(dd) >= abs(d0) - 1e-12)) / (len(dd) + 1))}
    return out


def logit_or(y, x):
    """OR per unit of x from a 1-predictor logistic regression (Newton)."""
    y = np.asarray(y, float)
    X1 = np.stack([np.ones(len(x)), np.asarray(x, float)], 1)
    b = np.zeros(2)
    for _ in range(50):
        p = 1 / (1 + np.exp(-X1 @ b))
        g = X1.T @ (y - p)
        H = X1.T @ (X1 * (p * (1 - p))[:, None])
        b = b + np.linalg.solve(H + 1e-9 * np.eye(2), g)
    return float(math.exp(b[1]))


def build(lines, J, thr):
    jby = collections.defaultdict(dict)
    for j in J:
        if j["set"] == "voynich":
            jby[j["key"]][j["j"]] = j
    E = {}
    by_page = collections.defaultdict(list)
    for l in lines:
        by_page[l["page"]].append(l)
    for p, ls in by_page.items():
        E[p] = float(np.quantile([l["pieces"][-1][1] for l in ls], 0.9))
    fin, mid = [], []
    for l in lines:
        f = measure_final(l, thr)
        if f:
            f.update(page=l["page"], key=l["key"], hd=l["hd"], se=l["se"], s=l["s"],
                     r_left=(E[l["page"]] - f["x0"]) / l["s"], r_right=(E[l["page"]] - f["x1"]) / l["s"])
            fin.append(f)
        for t in mid_tokens(l, jby[l["key"]], thr):
            t.update(page=l["page"], key=l["key"], hd=l["hd"], se=l["se"])
            mid.append(t)
    return fin, mid, E


def analyse(fin, mid, rng):
    if len(fin) < 30:
        return {"n_final": len(fin)}
    rl = np.array([f["r_left"] for f in fin])
    tt = thirds(rl)
    for f, t in zip(fin, tt):
        f["third"] = int(t)
    third_of = {f["key"]: f["third"] for f in fin}
    res = {"n_final": len(fin), "classes": class_stats(fin, rng)}
    mid2 = [dict(m, third=third_of[m["key"]]) for m in mid if m["key"] in third_of]
    res["n_mid"] = len(mid2)
    if len(mid2) >= 30:
        res["mid_negative"] = class_stats(mid2, rng)
    # R87-style frequency gradient of m/g finals by thirds of R_left and R_right
    rr = np.array([f["r_right"] for f in fin])
    for nm, v in (("R_left", rl), ("R_right", rr)):
        t3 = thirds(v)
        y = np.array([f["unit"] in ("m", "g") for f in fin])
        res[f"mg_by_{nm}"] = {"p_tight_mid_loose": [float(y[t3 == k].mean()) for k in range(3)],
                              "OR_per_third_toward_tight": logit_or(y, 2 - t3)}
    # by hand and section
    res["by_hand"], res["by_section"] = {}, {}
    for key, field in (("by_hand", "hd"), ("by_section", "se")):
        for v in sorted({f[field] for f in fin}, key=str):
            sub = [f for f in fin if f[field] == v]
            if len(sub) >= 30:
                res[key][str(v)] = {"n": len(sub), "classes": {c: x for c, x in class_stats(sub, rng).items()
                                                              if c in ("MGN", "y", "all", "MGN_vs_y")}}
    return res


# ------------------------------------------------------------------ planted compression (positive control)
_P = {}


def plant_page(args):
    pid, src, targets, emg = args          # targets: {line key: x0 of final glyph}
    d = json.loads((X.ST_PAGES / f"{pid}.json").read_text())
    pj = json.loads((X.RES / "work" / "pages" / f"{pid}.json").read_text())
    g = d["geometry"]
    out = {}
    if src == "manifest":
        mods = {k.split(":")[1]: x0 for k, x0 in targets.items()}
        rows = X.manifest_rows(d["strokes"], g, mods=mods)
        for k in targets:
            r = rows.get(k.split(":")[1])
            if r:
                out[k] = [[a, b] for a, b in r["pieces"]]
    else:
        rowof = {l["ln"]: l["row"] for l in pj["lines"]}
        mods = {rowof[k]: x0 for k, x0 in targets.items() if k in rowof}
        pr = X.page_rows(d["strokes"], g, mods=mods)
        for k in targets:
            ri = rowof.get(k)
            if ri is not None and pr and ri < len(pr["rows"]):
                out[k] = [[a, b] for a, b in pr["rows"][ri]["pieces"]]
    return pid, out


def realign(l, pieces, W, pen):
    ew = [X.unit_width(u, W) for u in l["units"]]
    pw = [b - a for a, b in pieces]
    res = X.align(pw, ew, pen)
    if res is None:
        return None
    m = len(pieces)
    post_last = res["post"].get(len(ew) - 1, {})
    return dict(l, pieces=pieces, s=res["s"], post_last={str(k): v for k, v in post_last.items()})


def main():
    t0 = time.time()
    lines = [l for l in json.loads((X.RES / "work" / "lines.json").read_text()) if l["set"] == "voynich"]
    J = json.loads((X.RES / "work" / "junctions.json").read_text())
    em = json.loads((X.RES / "em.json").read_text())
    rng = np.random.default_rng(SEED)
    out = {}
    for thr in (0.9, 0.7):
        fin, mid, E = build(lines, J, thr)
        out[f"thr_{thr}"] = analyse(fin, mid, rng)
        print(f"thr {thr}: {len(fin)} finals, {len(mid)} mid tokens ({time.time() - t0:.0f}s)", flush=True)
        X.jdump(out, X.RES / "t3.json")
    # positive control at the primary threshold and the sensitivity threshold
    src_of = {json.loads(f.read_text())["pid"]: json.loads(f.read_text())["source"]
              for f in (X.RES / "work" / "pages").glob("*.json") if not f.name.startswith("ctl__")}
    lkey = {l["key"]: l for l in lines}
    for thr in (0.9, 0.7):
        fin, mid, E = build(lines, J, thr)
        if len(fin) < 30:
            continue
        rl = np.array([f["r_left"] for f in fin])
        tt = thirds(rl)
        tight = [f for f, t in zip(fin, tt) if t == 0]
        by_page = collections.defaultdict(dict)
        for f in tight:
            by_page[f["page"]][f["key"]] = f["x0"]
        jobs = [(p, src_of[p], tg, None) for p, tg in by_page.items()]
        planted_pieces = {}
        with Pool(2) as pool:
            for pid, o in pool.imap_unordered(plant_page, jobs):
                planted_pieces.update(o)
        # re-align planted lines with the final EM widths / priors of their hand group
        planted = {}
        for k, pcs in planted_pieces.items():
            l = lkey[k]
            hd = l["hd"] if l["hd"] in ("1", "2", "3", "5") else "x"
            grp = em[f"voy_h{hd}"]
            pen = {tuple(int(x) for x in kk.split(",")): v for kk, v in grp["pen"].items()}
            r = realign(l, pcs, grp["widths"], pen)
            if r:
                f = measure_final(r, thr)
                if f:
                    planted[k] = f["w"]
        print(f"thr {thr}: planted {len(planted)}/{len(tight)} tight finals re-measured ({time.time() - t0:.0f}s)", flush=True)
        base = [dict(f, third=int(t)) for f, t in zip(fin, tt)]
        mgn = np.array([f["unit"] in CLASSES["MGN"] for f in base])
        pages = sorted({f["page"] for f in base})
        seeds = []
        for s in range(N_PLANT):
            r2 = np.random.default_rng(SEED + 100 + s)
            chosen = {f["key"] for f in tight if r2.random() < 2 / 3}
            w_pl = np.array([planted.get(f["key"], np.nan) if f["key"] in chosen else f["w"] for f in base])
            keep = np.isfinite(w_pl)
            w0 = np.array([f["w"] for f in base])
            t_ = np.array([f["third"] for f in base])
            pg = np.array([f["page"] for f in base])
            r_real = ratio(w0[keep], t_[keep], mgn[keep])
            r_pl = ratio(w_pl[keep], t_[keep], mgn[keep])
            pidx = {p: np.where((pg == p) & keep)[0] for p in pages}
            bs = []
            for _ in range(500):
                ix = np.concatenate([pidx[p] for p in r2.choice(pages, len(pages))])
                a, b = ratio(w_pl[ix], t_[ix], mgn[ix]), ratio(w0[ix], t_[ix], mgn[ix])
                if a and b:
                    bs.append(a / b)
            ci = [float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))] if bs else None
            seeds.append({"seed": s, "ratio_real": r_real, "ratio_planted": r_pl,
                          "planted_over_real": (r_pl / r_real) if (r_pl and r_real) else None, "ci": ci,
                          "detected": bool(ci and ci[1] < 1.0)})
        out[f"thr_{thr}"]["planted"] = {
            "n_tight": len(tight), "n_planted_measured": len(planted),
            "median_planted_width_ratio": float(np.median([planted[k] / next(f["w"] for f in tight if f["key"] == k)
                                                           for k in planted])) if planted else None,
            "detect_rate": float(np.mean([s["detected"] for s in seeds])),
            "median_planted_over_real": float(np.median([s["planted_over_real"] for s in seeds if s["planted_over_real"]])),
            "seeds": seeds}
        X.jdump(out, X.RES / "t3.json")
        print(f"thr {thr}: detect {out[f'thr_{thr}']['planted']['detect_rate']:.2f}", flush=True)
    print("done", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
