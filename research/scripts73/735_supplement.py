#!/usr/bin/env python3
"""Round 73 supplement (deviations, labelled as such in the report; not part of the prereg verdict).

D1  Timm fake: it has no m or g unit at all, so the preregistered m/g class is empty. Rerun with
    the letter rule used for the language controls (final unit whose eligible-line-final share is
    closest to Voynich's G share), seeds 7400-7429, 1,000 perms.
D2  NC-marker false-positive rate on more seeds (7700-7899, 200 seeds, 1,000 perms): is the
    preregistered 26/30 within +-2 a seed-count accident or a biased instrument?
D3  Exploratory (after seeing H1 and H2 disagree): is the disagreement a page-subset effect or a
    measure effect? R_txt (pre) on the same 798 boxed lines as H1, on all eligible lines of the
    boxed pages, and on the unboxed pages; R_img for m-final, g-final and n-final lines apart.

  python3 scripts73/735_supplement.py   -> results73/controls_supp.json
"""
import sys, pathlib, importlib.util, collections
from multiprocessing import Pool
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_spec = importlib.util.spec_from_file_location("c732", HERE / "732_controls.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)
M = C.M


def _init():
    C._init(0.0)


def job(a):
    kind, seed = a
    if kind == "timm_letter":
        return kind, seed, C.skeleton_test(C.K.with_par(C.K.C.C36.timm_tokens(C.K.voynich(), seed)), "letter", seed, 1000)
    if kind == "NC_marker_more":
        r = C.latin_measure(C.latin_layout(seed, 0.0, None), seed, marker_q=C._ST["target"])
        return kind, seed, {m: {"z": r[m]["z"], "p_one": r[m]["p_one"]} for m in ("txt", "img")}
    raise ValueError(kind)


def d3():
    voy, rows = M.voynich()
    recs, _ = M.image_recs()
    byln = {r["ln"]: r for r in rows}
    out = {}
    pg = [x["pg"] for x in recs]
    y = np.array([x["cls"] == "G" for x in recs], float)
    pre = np.array([byln[x["ln"]]["pre"] for x in recs])
    gap = np.array([x["gap"] for x in recs])
    order = np.arange(len(recs))
    keys = ("n_lines", "n_pages", "share", "z", "p_one", "OR_per_third", "OR_ci95", "P_by_third")
    r, _ = M.gradient(pre, y, pg, 5000, 7351, 1000, order)
    out["txt_on_boxed_lines"] = {k: r[k] for k in keys}
    boxed = {x["pg"] for x in recs}
    E = [r_ for r_ in rows if r_["eligible"]]
    for nm, sel in (("txt_all_lines_boxed_pages", [r_ for r_ in E if r_["pg"] in boxed]),
                    ("txt_unboxed_pages", [r_ for r_ in E if r_["pg"] not in boxed])):
        r, _ = M.gradient(np.array([x["pre"] for x in sel]), np.array([x["cls"] == "G" for x in sel], float),
                          [x["pg"] for x in sel], 5000, 7352, 1000, np.array([x["k"] for x in sel]))
        out[nm] = {k: r[k] for k in keys}
    last = np.array([voy[byln[x["ln"]]["idx"][-1]]["u"][-1] for x in recs])
    for u in ("m", "g", "n"):
        yy = (last == u).astype(float)
        r, _ = M.gradient(-gap, yy, pg, 5000, 7353, 0, order)
        out[f"img_{u}_final"] = {k: r[k] for k in keys if k in r}
    corr = float(np.corrcoef(pre, -gap)[0, 1])
    out["corr_pre_vs_minus_gap_boxed_lines"] = corr
    return out


def main():
    jobs = [("timm_letter", 7400 + i) for i in range(30)] + [("NC_marker_more", 7700 + i) for i in range(200)]
    res = collections.defaultdict(dict)
    with Pool(3, initializer=_init) as pool:
        for k, (kind, seed, r) in enumerate(pool.imap_unordered(job, jobs)):
            res[kind][str(seed)] = r
            if k % 25 == 0:
                print(k, len(jobs), kind, seed, flush=True)
    out = {"seeded": res, "summary": {}}
    v = list(res["timm_letter"].values())
    z = np.array([x["z"] for x in v])
    out["summary"]["timm_letter"] = {"classes": dict(collections.Counter(x["class"] for x in v)), "z_mean": float(z.mean()),
                                     "z_sd": float(z.std(ddof=1)), "frac_absz_lt_2": float(np.mean(np.abs(z) < 2)),
                                     "pass": bool(np.mean(np.abs(z) < 2) >= 0.9)}
    v = list(res["NC_marker_more"].values())
    for m in ("txt", "img"):
        z = np.array([x[m]["z"] for x in v])
        out["summary"][f"NC_marker_more_{m}"] = {"n_seeds": len(z), "z_mean": float(z.mean()), "z_sd": float(z.std(ddof=1)),
                                                 "frac_absz_lt_2": float(np.mean(np.abs(z) < 2)),
                                                 "frac_p_lt_0.05": float(np.mean([x[m]["p_one"] < 0.05 for x in v]))}
    out["D3_exploratory"] = d3()
    print(out["summary"], out["D3_exploratory"], flush=True)
    M.jdump(out, M.RES / "controls_supp.json")


if __name__ == "__main__":
    main()
