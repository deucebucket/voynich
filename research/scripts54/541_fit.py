#!/usr/bin/env python3
"""Round 54 fit (prereg scripts54/PREREG54_WORD_SOURCE.md): FIT-only tables (LES line-end maps,
PO opener units, 12-slot grammar) and per-base calibration on FIT pages, one pass, in order:
source parameter (rugg R / timmL p_fresh on M3), lambda (within-line MI excess), p_qo/p_ch (M12/M13),
a (Y6), p_po (M20). Round-53 grids and calibration statistics. Writes results54/fit.json, fit_log.txt.
"""
import sys, json, time, pathlib, multiprocessing as mp
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common54 as K  # noqa: E402

K53 = K.K53
C = K.C
LAMS = [0, 0.5, 1, 1.5, 2, 3]
PTW = [0, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5]
ALTS = [0, 0.25, 0.5, 0.75, 1]
PPO = [0, 0.25, 0.5, 0.75, 1]
SRC = {"rugg": [40, 80, 160, 320, 640, 1280], "timmL": [0.1, 0.2, 0.3, 0.5, 0.7]}
RULES = "J TW LS ALT LES PO"


def m20(sub):
    return C.profile_stat(sub, table=True).get("all|P_first|once", float("nan"))


def calibrate(args):
    import sim54 as M
    base, fit, target, ci = args
    seed = 54901 + ci
    log = []
    par = {"lam": 0.0, "p_qo": 0.0, "p_ch": 0.0, "a": 0.0, "p_po": 0.0}
    gen = lambda p: K53.subset(M.generate(seed, base, RULES, fit, p), "fit")

    def pick(key, grid, stat, tgt):
        best = None
        for v in grid:
            p = dict(par, **{key: v})
            x = stat(gen(p))
            log.append([key, v, x])
            if best is None or abs(x - tgt) < best[0]:
                best = (abs(x - tgt), v)
        par[key] = best[1]

    if base in SRC:
        pick("src", SRC[base], K.L.type_token_ratio, target["ttr"])
    sub0 = gen(par)
    log.append(["sanity_fit", {"ttr": K.L.type_token_ratio(sub0), "h2": K.L.H2(sub0)}])
    pick("lam", LAMS, K53.wl_excess, target["wl_excess"])
    bq = bc = None
    for pt in PTW:
        sub = gen(dict(par, p_qo=pt, p_ch=pt))
        pairs = C.S36.find_pairs(sub, C.SWAPS2)
        vq = len(pairs["qo/o"][0]) / max(1, pairs["qo/o"][1])
        vc = len(pairs["ch/sh"][0]) / max(1, pairs["ch/sh"][1])
        log.append(["p_tw", pt, vq, vc])
        if bq is None or abs(vq - target["qo_o_share"]) < bq[0]:
            bq = (abs(vq - target["qo_o_share"]), pt)
        if bc is None or abs(vc - target["ch_sh_share"]) < bc[0]:
            bc = (abs(vc - target["ch_sh_share"]), pt)
    par["p_qo"], par["p_ch"] = bq[1], bc[1]
    pick("a", ALTS, lambda s: K53.y_alt(s, 1, n_perm=100), target["y_alt1"])
    pick("p_po", PPO, m20, target["pfirst_once"])
    return base, par, log


def main():
    t0 = time.time()
    fit_tok = K.fit_tokens()
    f53 = json.load(open(K.FIT53))
    les = K.les_tables(fit_tok)
    po = K.po_table(fit_tok)
    slot = K.fit_slots(fit_tok, log=lambda s: print(s, flush=True))
    target = dict(f53["targets_fit"])
    target["ttr"] = K.L.type_token_ratio(fit_tok)
    target["pfirst_once"] = m20(fit_tok)
    target["h2"] = K.L.H2(fit_tok)
    print("targets", target, flush=True)
    print("LES levels", les["level"], flush=True)
    print("LES rates", {lev: {k: round(m["rate"], 3) for k, m in d.items()} for lev, d in les["maps"].items()}, flush=True)
    fit = {"les": les, "po": po, "slot": slot, "t53": f53["tables"]}
    import sim54 as M
    M.S.skeleton(); M.H._lines()
    jobs = [(b, fit, target, i) for i, b in enumerate(M.BASES)]
    with mp.get_context("fork").Pool(len(jobs)) as pool:
        res = pool.map(calibrate, jobs)
    cal = {b: p for b, p, _ in res}
    logs = {b: lg for b, _, lg in res}
    out = {"fit_quires": sorted(K53.FIT_Q), "targets_fit": target, "les": les, "po": po, "slot": slot,
           "calibrated": cal, "calibration_log": logs, "sec": round(time.time() - t0, 1)}
    K.jdump(out, K.RES / "fit.json")
    with open(K.RES / "fit_log.txt", "w") as f:
        f.write(json.dumps({"targets": target, "les_level": les["level"],
                            "les_rates": {lev: {k: m["rate"] for k, m in d.items()} for lev, d in les["maps"].items()},
                            "les_n_lines": les["n_lines"], "po_top": list(zip(po["units"][:10], po["w"][:10])),
                            "slot_history": slot["history"], "slot_conformance_tokens": slot["conformance_fit_tokens"],
                            "calibrated": cal, "log": logs}, indent=1, default=float) + "\n")
    print("calibrated", cal, "sec", out["sec"], flush=True)


if __name__ == "__main__":
    main()
