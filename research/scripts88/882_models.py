#!/usr/bin/env python3
"""Round 88 simulated scribes and controls (prereg scripts88/PREREG88_LINE_START_72B.md).

Calibration on Voynich FIT (LM). Models SPELL, SET, WRAP, SPELL+WRAP, SET+WRAP: 30 calibration seeds
(EVAL and full scope) + 30 validation seeds (EVAL). Controls: shuffled Voynich, ADD, LEX-freq (30 seeds,
EVAL), SPELL5 / SPELL20 sensitivity (30 seeds, EVAL), Timm (EVAL, full). Natural line-broken texts:
Herbarium, Pittura (full), Pliny (first pages >= 1,600 eligible lines). Every corpus has its own 30-replicate null.
No Voynich EVAL/full measure is computed here. -> results88/models.json
"""
import sys, time, pathlib, importlib.util, collections
import multiprocessing as mp

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("l88", HERE / "880_lib.py")
L = importlib.util.module_from_spec(_spec)
sys.modules["l88"] = L
_spec.loader.exec_module(L)

N_SEEDS = 30
G = {}


def brief(r):
    o, s = r["obs"], r["summary"]
    return {"N": o["N"], "R": o["R"], "R_code": o["R_code"], "n_stems": o["n_stems"], "measures": r["measures"],
            "z": {k: s[k]["z"] for k in L.STATS + ["Cs"]}, "p": {k: s[k]["p"] for k in L.STATS + ["Cs"]},
            "holm4": s["holm"], "phi": o["phi"], "phi_ex": s["phi_ex"], "rho": s["rho"], "E_z": s["E"]["z"],
            "D_null_mean": s["D_null_mean"]}


def job(args):
    kind, seed, scope = args
    v, meta, cal = G["v"], G["meta"], G["cal"]
    c = L.shuffle(v, seed) if kind == "shuffled" else L.build(kind, v, meta, cal, seed)
    lf = G["scopes"][scope]
    b = brief(L.score(c, L.PFX_V, lf, L.N_NULL, 1_000_000 + seed * 100))
    b.update(kind=kind, seed=seed, scope=scope)
    return b


def main():
    t0 = time.time()
    v = L.voynich_corp()
    toks = L.K51.voynich()
    fit, ev = L.quire_pages(v, "fit"), L.quire_pages(v, "eval")
    cal = L.calibrate(v, fit)
    G.update(v=v, meta=L.line_meta(v, toks), cal=cal, scopes={"eval": L.line_filter(v, ev), "full": None})
    out = {"calibration": {"N_fit": cal["N_fit"], "r_u": cal["r_u"], "R_prereg": cal["R_prereg"],
                           "R_code": cal["R_code"], "set_q": cal["set_q"], "set_size": len(cal["set_V"]),
                           "set_top": [[".".join(w), x] for w, x in zip(cal["set_V"][:25], cal["set_w"][:25])],
                           "spell_map": {".".join(x): d for x, d in cal["spell"].items()},
                           "spell5": {".".join(x): d for x, d in cal["spell5"].items()},
                           "spell20": {".".join(x): d for x, d in cal["spell20"].items()}}}
    print("calibration R_prereg %.3f R_code %.3f q %.3f" % (cal["R_prereg"], cal["R_code"], cal["set_q"]), flush=True)
    jobs = []
    for k, kind in enumerate(L.MODELS):
        jobs += [(kind, 88200 + 100 * k + j, "eval") for j in range(N_SEEDS)]
        jobs += [(kind, 88200 + 100 * k + j, "full") for j in range(N_SEEDS)]
        jobs += [(kind, 88700 + 100 * k + j, "eval") for j in range(N_SEEDS)]
    jobs += [("shuffled", 88600 + j, "eval") for j in range(N_SEEDS)]
    jobs += [("ADD", 88630 + j, "eval") for j in range(N_SEEDS)]
    jobs += [("LEX_freq", 88660 + j, "eval") for j in range(N_SEEDS)]
    jobs += [("SPELL5", 88200 + j, "eval") for j in range(N_SEEDS)]
    jobs += [("SPELL20", 88200 + j, "eval") for j in range(N_SEEDS)]
    with mp.get_context("fork").Pool(L.NPROC) as pool:
        res = pool.map(job, jobs, chunksize=4)
    print("simulations done %.0fs" % (time.time() - t0), flush=True)
    sims = collections.defaultdict(list)
    for r in res:
        if r["kind"] in L.MODELS:
            part = "cal" if r["seed"] < 88700 else "val"
            sims[f"{r['kind']}|{part}|{r['scope']}"].append(r)
        else:
            sims[f"{r['kind']}|ctl|{r['scope']}"].append(r)
    out["sims"] = dict(sims)
    # single corpora with their own null
    single = {}
    with mp.get_context("fork").Pool(L.NPROC) as pool:
        tm = L.M.Corp(L.K51.control("timm"))
        single["timm|eval"] = brief(L.score(tm, L.PFX_V, L.line_filter(tm, ev), L.N_NULL, 2_000_000, pool, detail=True))
        single["timm|full"] = brief(L.score(tm, L.PFX_V, None, L.N_NULL, 2_001_000, pool, detail=True))
        for k, name in enumerate(["herbarium_de", "pittura_it", "pliny_la"]):
            c = L.M.Corp(L.K51.control(name))
            lf = L.line_filter(c, L.first_pages_with(c, 1600)) if name == "pliny_la" else None
            r = L.score(c, L.PFX_P, lf, L.N_NULL, 3_000_000 + k * 1000, pool, detail=True)
            single[name] = brief(r)
            single[name]["stems"] = r["obs"].get("stems")
            print(name, single[name]["N"], {k2: round(x, 3) if x is not None else None
                                            for k2, x in single[name]["measures"].items()}, flush=True)
    out["single"] = single
    out["seconds"] = time.time() - t0
    L.jdump(out, L.RES / "models.json")
    for key in sorted(sims):
        rows = sims[key]
        med = {m: sorted(r["measures"][m] for r in rows)[len(rows) // 2] for m in ("M1", "M2", "M3", "M4", "M5")}
        print(key, len(rows), {m: round(x, 3) for m, x in med.items()})
    print("done %.0fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
