#!/usr/bin/env python3
"""Round 53: estimate the line-grammar tables on the Voynich FIT half (quires D E G N O S T) and
calibrate lambda, p_qo, p_ch, a per base on FIT pages (prereg order, one pass, seed-0-style
calibration corpus per grid point). Writes results53/fit.json and results53/fit_log.txt.
"""
import sys, json, time, pathlib, multiprocessing as mp
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common53 as K  # noqa: E402
import sim53 as M  # noqa: E402

C = K.C
LAMS = [0, 0.5, 1, 1.5, 2, 3]
PTW = [0, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5]
ALTS = [0, 0.25, 0.5, 0.75, 1]
CAL_SEED = {"grille": 53901, "gscL": 53902, "gsc3": 53903, "abbr": 53904}
RULES_ALL = "J TW LS ALT LE"


def fit_stats(tok):
    sub = K.subset(tok, "fit")
    pairs = C.S36.find_pairs(sub, C.SWAPS2)
    return sub, pairs


def calibrate(args):
    base, tab, target = args
    log = []
    rules = RULES_ALL if base != "abbr" else "TW LS ALT LE"
    par = {"lam": 0.0, "p_qo": 0.0, "p_ch": 0.0, "a": 0.0}
    gen = lambda p: M.generate(CAL_SEED[base], base, rules, tab, p)
    if base != "abbr":
        best = None
        for lam in LAMS:
            p = dict(par, lam=lam)
            v = K.wl_excess(K.subset(gen(p), "fit"))
            log.append(["lam", lam, v])
            if best is None or abs(v - target["wl_excess"]) < best[0]:
                best = (abs(v - target["wl_excess"]), lam)
        par["lam"] = best[1]
    bq = bc = None
    for pt in PTW:
        p = dict(par, p_qo=pt, p_ch=pt)
        sub, pairs = fit_stats(gen(p))
        vq = len(pairs["qo/o"][0]) / max(1, pairs["qo/o"][1])
        vc = len(pairs["ch/sh"][0]) / max(1, pairs["ch/sh"][1])
        log.append(["p_tw", pt, vq, vc])
        if bq is None or abs(vq - target["qo_o_share"]) < bq[0]:
            bq = (abs(vq - target["qo_o_share"]), pt)
        if bc is None or abs(vc - target["ch_sh_share"]) < bc[0]:
            bc = (abs(vc - target["ch_sh_share"]), pt)
    par["p_qo"], par["p_ch"] = bq[1], bc[1]
    ba = None
    for a in ALTS:
        p = dict(par, a=a)
        v = K.y_alt(K.subset(gen(p), "fit"), 1, n_perm=100)
        log.append(["a", a, v])
        if ba is None or abs(v - target["y_alt1"]) < ba[0]:
            ba = (abs(v - target["y_alt1"]), a)
    par["a"] = ba[1]
    return base, par, log


def main():
    t0 = time.time()
    voy = K.K.voynich()
    fit_tok = K.subset(voy, "fit")
    tab = K.fit_tables(fit_tok)
    pairs = C.S36.find_pairs(fit_tok, C.SWAPS2)
    target = {"wl_excess": K.wl_excess(fit_tok),
              "qo_o_share": len(pairs["qo/o"][0]) / max(1, pairs["qo/o"][1]),
              "ch_sh_share": len(pairs["ch/sh"][0]) / max(1, pairs["ch/sh"][1]),
              "y_alt1": K.y_alt(fit_tok, 1, n_perm=100)}
    print("FIT tokens", len(fit_tok), "targets", target, "q", tab["q"], "c", tab["c"],
          "fu rate", tab["fu_map"]["rate"], "le rate", tab["le_map"]["rate"], flush=True)
    M.S.pools(); M.S.skeleton(); M.H._lines()
    with mp.get_context("fork").Pool(4) as pool:
        res = pool.map(calibrate, [(b, tab, target) for b in M.BASES])
    cal = {b: p for b, p, _ in res}
    logs = {b: lg for b, _, lg in res}
    out = {"fit_quires": sorted(K.FIT_Q), "eval_quires": sorted(K.EVAL_Q), "n_fit_tokens": len(fit_tok),
           "targets_fit": target, "tables": tab, "calibrated": cal, "calibration_log": logs,
           "sec": round(time.time() - t0, 1)}
    K.jdump(out, K.RES / "fit.json")
    with open(K.RES / "fit_log.txt", "w") as f:
        f.write(json.dumps({"targets": target, "q": tab["q"], "c": tab["c"], "ls_table": tab["ls_table"],
                            "fu_ex": list(zip(tab["fu_map"]["ex_units"], tab["fu_map"]["ex_w"])),
                            "le_ex": list(zip(tab["le_map"]["ex_units"], tab["le_map"]["ex_w"])),
                            "calibrated": cal, "log": logs}, indent=1) + "\n")
    print("calibrated", cal, "sec", out["sec"], flush=True)


if __name__ == "__main__":
    main()
