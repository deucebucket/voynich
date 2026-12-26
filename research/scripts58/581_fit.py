#!/usr/bin/env python3
"""Round 58 fit (prereg scripts58/PREREG58_VERBOSE_SPACING.md).

1. Learned space model on the FIT pages' within-line gaps (+ a units-since-last-space-only baseline),
   evaluated on FIT and EVAL (teacher-forced AUC, sampled re-spacing word length and word-token F1).
2. Per setting, round 54's one-pass calibration on FIT (lambda, p_qo/p_ch, a, p_po; same grids/order).
3. Stream sanity on FIT (seed 0): mean word length, type/token, h2; distinct groups per position.
  python3 scripts58/581_fit.py            # all settings except SEL_seq
  python3 scripts58/581_fit.py --sel NAME # after FIT selection: calibrate SEL_seq = NAME with SEQ
Writes results58/fit.json, results58/fit_log.txt (appends for --sel).
"""
import sys, json, time, pathlib, multiprocessing as mp
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common58 as K  # noqa: E402

K53 = K.K53
C = K.C
L = K.L
F54 = K.C._load("fit54", K.BASE / "scripts54" / "541_fit.py")
LAMS, PTW, ALTS, PPO = F54.LAMS, F54.PTW, F54.ALTS, F54.PPO
WORKERS = 12


def calibrate(args):
    import sim58 as M
    name, fit, target, ci = args
    seed = 58901 + ci
    spec = M.spec_of(name, fit)
    log = []
    par = {"lam": 0.0, "p_qo": 0.0, "p_ch": 0.0, "a": 0.0, "p_po": 0.0}
    gen = lambda p: K53.subset(M.generate(seed, spec, M.RULES, fit, p), "fit")

    def pick(key, grid, stat, tgt):
        best = None
        for v in grid:
            p = dict(par, **{key: v})
            x = stat(gen(p))
            log.append([key, v, x])
            if best is None or abs(x - tgt) < best[0]:
                best = (abs(x - tgt), v)
        par[key] = best[1]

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
    pick("p_po", PPO, F54.m20, target["pfirst_once"])
    # stream sanity (FIT half of scored seed 0, final parameters) + raw stream
    sub = K53.subset(M.make(name, 0, par=par), "fit")
    raw, info = M.build_stream(spec, M.gen_seed(name, 0), fit["space"])
    sanity = {"fit_mean_word_len": sum(len(t["u"]) for t in sub) / len(sub), "fit_ttr": L.type_token_ratio(sub),
              "fit_h2": L.H2(sub), "stream_mean_word_len": sum(map(len, raw)) / len(raw),
              "stream_ttr": len({tuple(w) for w in raw}) / len(raw), "distinct_groups": info["distinct_groups"]}
    return name, par, log, sanity


def main():
    t0 = time.time()
    import sim58 as M
    sel = sys.argv[sys.argv.index("--sel") + 1] if "--sel" in sys.argv else None
    target = dict(json.load(open(K.K54.RES / "fit.json"))["targets_fit"])
    if sel is None:
        fit_tok = K.K54.fit_tokens()
        eval_tok = K53.subset(K.K.voynich(), "eval")
        sm = K.fit_space_model(fit_tok)
        base = K.fit_space_model(fit_tok, len_only=True)
        ev = {"model": {"fit": K.eval_space_model(sm, fit_tok), "eval": K.eval_space_model(sm, eval_tok)},
              "baseline_len_only": {"fit": K.eval_space_model(base, fit_tok), "eval": K.eval_space_model(base, eval_tok)}}
        ev["transfers_to_eval_voynich"] = bool(ev["model"]["eval"]["auc"] >= ev["model"]["fit"]["auc"] - 0.02 and
                                               ev["model"]["eval"]["auc"] >= ev["baseline_len_only"]["eval"]["auc"] + 0.05)
        print("space model", json.dumps(ev, indent=1), flush=True)
        out = {"fit_quires": sorted(K53.FIT_Q), "targets_fit": target, "space_model": sm, "space_baseline": base,
               "space_eval": ev, "calibrated": {}, "calibration_log": {}, "sanity": {}, "selected": None}
        K.jdump(out, K.RES / "fit.json")
        names = [n for n in M.NAMES if n != "SEL_seq"]
    else:
        out = json.load(open(K.RES / "fit.json"))
        assert sel in M.CANDIDATES
        out["selected"] = sel
        K.jdump(out, K.RES / "fit.json")
        names = ["SEL_seq"]
    M._FIT.clear()
    fit = M.load_fit()
    M.S.skeleton(); M.H._lines()
    jobs = [(n, fit, target, M.INDEX[n]) for n in names]
    with mp.get_context("fork").Pool(min(WORKERS, len(jobs))) as pool:
        res = pool.map(calibrate, jobs, chunksize=1)
    for n, p, lg, sa in res:
        out["calibrated"][n] = p
        out["calibration_log"][n] = lg
        out["sanity"][n] = sa
    out.setdefault("sec", {})[sel or "main"] = round(time.time() - t0, 1)
    K.jdump(out, K.RES / "fit.json")
    with open(K.RES / "fit_log.txt", "a") as f:
        f.write(json.dumps({"run": sel or "main", "space_eval": out["space_eval"] if sel is None else None,
                            "calibrated": {n: out["calibrated"][n] for n in names},
                            "sanity": {n: out["sanity"][n] for n in names}}, indent=1, default=float) + "\n")
    for n in names:
        print(n, out["calibrated"][n], {k: (round(v, 3) if isinstance(v, float) else v) for k, v in out["sanity"][n].items()}, flush=True)
    print("sec", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
