#!/usr/bin/env python3
"""Round 98 simulated scribes and controls (prereg scripts98/PREREG98_LINE_START_88B.md).

Usage: 982_models.py PFX4|PFX6. Calibration on re-carved Voynich FIT (LM) per prefix set: pooled, and per
Currier language. Models SPELL (any-word), SET, WRAP, SPELL+WRAP, SET+WRAP: 30 calibration seeds (EVAL,
full) + 30 validation seeds (EVAL); Currier A / B: 30 + 30 on EVAL pages with the language filter.
Planted SPELL10 (EVAL, A, B), shuffled Voynich, ADD, LEX-freq (EVAL). Timm (EVAL, full); natural texts
(Herbarium, Pittura full; Pliny first pages >= 1,600 lines). Every corpus has its own 30-replicate null.
No Voynich measure is computed here. -> results98/models_<set>.json
"""
import sys, time, pathlib, importlib.util, collections
import multiprocessing as mp

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("l98", HERE / "980_lib.py")
L = importlib.util.module_from_spec(_spec)
sys.modules["l98"] = L
_spec.loader.exec_module(L)
G = {}
CU_OFF = {"eval": 0, "full": 0, "evalA": 10000, "evalB": 20000}


def job(args):
    kind, seed, scope = args
    c, meta = G["corp"][scope]
    cal = G["cal"][{"evalA": "A", "evalB": "B"}.get(scope, "pooled")]
    lf = G["lf"][scope]
    s = L.shuffle(c, seed) if kind == "shuffled" else L.build(kind, c, meta, cal, seed)
    b = L.brief(L.score(s, G["pfx"], lf, L.N_NULL, 1_000_000 + seed * 100))
    b.update(kind=kind, seed=seed, scope=scope)
    return b


def cal_summary(cal):
    return {"N_fit": cal["N_fit"], "r_u": cal["r_u"], "R_prereg": cal["R_prereg"], "R_code": cal["R_code"],
            "set_q": cal["set_q"], "set_size": len(cal["set_V"]),
            "set_top": [[".".join(w), x] for w, x in zip(cal["set_V"][:25], cal["set_w"][:25])],
            "spell10": {".".join(x): d for x, d in cal["spell"].items()},
            "spell_any_map": {".".join(x): d for x, d in cal["spell_any"]["map"].items()},
            "spell_any_res": cal["spell_any"]["res"]}


def main():
    ps = sys.argv[1]
    pfx, pfx_p = L.PSETS[ps]
    t0 = time.time()
    tk = L.voynich_tokens()
    fitp, evp = L.quire_pages(tk, "fit"), L.quire_pages(tk, "eval")
    cf, _ = L.corp_pages(tk, fitp)
    ce, tke = L.corp_pages(tk, evp)
    cfull, tkf = L.corp_pages(tk)
    cal = {"pooled": L.calibrate(cf, None, pfx),
           "A": L.calibrate(cf, (None, ("cu", "A")), pfx),
           "B": L.calibrate(cf, (None, ("cu", "B")), pfx)}
    meta_e, meta_f = L.L.line_meta(ce, tke), L.L.line_meta(cfull, tkf)
    G.update(pfx=pfx, cal=cal,
             corp={"eval": (ce, meta_e), "full": (cfull, meta_f), "evalA": (ce, meta_e), "evalB": (ce, meta_e)},
             lf={"eval": None, "full": None, "evalA": (None, ("cu", "A")), "evalB": (None, ("cu", "B"))})
    out = {"prefix_set": pfx, "calibration": {k: cal_summary(v) for k, v in cal.items()}}
    for k, v in cal.items():
        print(ps, k, "R_prereg %.3f q %.3f |spell_any map| %d res %s" % (
            v["R_prereg"], v["set_q"], len(v["spell_any"]["map"]),
            {u: round(x, 3) for u, x in v["spell_any"]["res"].items()}), flush=True)
    jobs = []
    for k, kind in enumerate(L.MODELS):
        for j in range(L.N_SEEDS):
            cs, vs = 98200 + 100 * k + j, 98700 + 100 * k + j
            jobs += [(kind, cs, "eval"), (kind, vs, "eval"), (kind, cs, "full")]
            for sc in ("evalA", "evalB"):
                jobs += [(kind, cs + CU_OFF[sc], sc), (kind, vs + CU_OFF[sc], sc)]
    for j in range(L.N_SEEDS):
        jobs += [("SPELL10", 99200 + j, "eval"), ("SPELL10", 99200 + j + 10000, "evalA"),
                 ("SPELL10", 99200 + j + 20000, "evalB"),
                 ("shuffled", 98600 + j, "eval"), ("ADD", 98630 + j, "eval"), ("LEX_freq", 98660 + j, "eval")]
    jobs.sort(key=lambda a: a[2] != "full")  # long jobs first
    print(ps, len(jobs), "jobs", flush=True)
    res = []
    with mp.get_context("fork").Pool(L.NPROC) as pool:
        for i, r in enumerate(pool.imap_unordered(job, jobs, chunksize=2)):
            res.append(r)
            if (i + 1) % 100 == 0:
                print(ps, i + 1, "%.0fs" % (time.time() - t0), flush=True)
    sims = collections.defaultdict(list)
    for r in res:
        if r["kind"] in L.MODELS:
            base = r["seed"] - CU_OFF[r["scope"]]
            part = "cal" if base < 98700 else "val"
            sims[f"{r['kind']}|{part}|{r['scope']}"].append(r)
        else:
            sims[f"{r['kind']}|ctl|{r['scope']}"].append(r)
    for v in sims.values():
        v.sort(key=lambda r: r["seed"])
    out["sims"] = dict(sims)
    single = {}
    with mp.get_context("fork").Pool(L.NPROC) as pool:
        ttk = L.recarve_tokens(L.K51.control("timm"))
        tfull, _ = L.corp_pages(ttk)
        teval, _ = L.corp_pages(ttk, L.quire_pages(ttk, "eval"))
        single["timm|eval"] = L.brief(L.score(teval, pfx, None, L.N_NULL, 2_000_000, pool, detail=True))
        single["timm|full"] = L.brief(L.score(tfull, pfx, None, L.N_NULL, 2_001_000, pool, detail=True))
        for k, name in enumerate(["herbarium_de", "pittura_it", "pliny_la"]):
            c = L.M.Corp(L.K51.control(name))
            lf = L.line_filter(c, L.L.first_pages_with(c, 1600)) if name == "pliny_la" else None
            r = L.score(c, pfx_p, lf, L.N_NULL, 3_000_000 + k * 1000, pool, detail=True)
            single[name] = L.brief(r)
            single[name]["stems"] = r["obs"].get("stems")
            print(ps, name, single[name]["N"], {k2: round(x, 3) if x is not None else None
                                                for k2, x in single[name]["measures"].items()}, flush=True)
    out["single"] = single
    out["seconds"] = time.time() - t0
    L.jdump(out, L.RES / f"models_{ps}.json")
    for key in sorted(sims):
        rows = sims[key]
        med = {m: sorted(r["measures"][m] for r in rows)[len(rows) // 2] for m in ("M1", "M2", "M3", "M4", "M5")}
        print(key, len(rows), {m: round(x, 3) for m, x in med.items()})
    print("done %.0fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
