#!/usr/bin/env python3
"""Round 72 controls (prereg scripts72/PREREG72_LINE_START_CONSERVATION.md).

ADD (added prefix, FIT rates), SIGN (round-51 sign scribe units p t s d y at 0.5), LEX-real (24 real
P-initial types, rate R_FIT), LEX-freq (every P-initial FIT type at its FIT rate), shuffled Voynich:
30 seeds each, scored on EVAL and full, each seed against its own 30-seed null.
Bede, Dante, Timm on the skeleton (EVAL, full); real-line texts (full, references).
-> results72/controls.json
"""
import sys, time, random, pathlib, importlib.util, collections
import multiprocessing as mp

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("c721", HERE / "721_conservation.py")
M = importlib.util.module_from_spec(_spec)
sys.modules["c721"] = M
_spec.loader.exec_module(M)

N_SEEDS = 30
SIGN_PFX = ("p", "t", "s", "d", "y")
SIGN_R = {u: 0.5 * w for u, w in zip(SIGN_PFX, [0.3, 0.2, 0.2, 0.15, 0.15])}
REAL = ["herbarium_de", "pittura_it", "pliny_la"]


def calibrate(v, fit):
    lf = M.line_filter(v, fit)
    cal = M.stats(v, M.PFX_V, lf)
    lines = [ix for ix in M.eligible(v) if M._keep(v, ix, lf)]
    mid = collections.Counter(v.words[i] for ix in lines for i in ix[1:-1])
    ptypes = sorted((w for w, c in mid.items() if M.is_p(w, M.PFX_V) and not M.has_at(w)),
                    key=lambda w: (-mid[w], w))
    lex_pool = [w for w in ptypes if mid[w] >= 5]
    return {"R": cal["R"], "r_u": cal["r_u"], "lex_pool": lex_pool,
            "freq_types": ptypes, "freq_w": [mid[w] for w in ptypes]}


def lex_scribe(c, lex, wts, q, seed):
    rng = random.Random(seed)
    w = list(c.words)
    for ix in M.eligible(c):
        if rng.random() < q:
            w[ix[0]] = rng.choices(lex, weights=wts)[0]
    return c.copy_with(w)


def build(kind, v, cal, seed):
    s = M.shuffle(v, seed)
    if kind == "ADD":
        return M.add_prefix(s, cal["r_u"], seed + 1), M.PFX_V
    if kind == "SIGN":
        return M.add_prefix(s, SIGN_R, seed + 1), SIGN_PFX
    if kind == "LEX_real":
        rng = random.Random(seed + 2)
        lex = rng.sample(cal["lex_pool"], 24)
        return lex_scribe(s, lex, [1.0 / (r + 1) for r in range(24)], cal["R"], seed + 3), M.PFX_V
    if kind == "LEX_freq":
        return lex_scribe(s, cal["freq_types"], cal["freq_w"], cal["R"], seed + 3), M.PFX_V
    if kind == "shuffled":
        return s, M.PFX_V
    raise ValueError(kind)


SEEDS = {"ADD": 72200, "SIGN": 72230, "LEX_real": 72300, "LEX_freq": 72400, "shuffled": 72500}


def brief(r):
    s = r["summary"]
    return {"R": r["obs"]["R"], "N": r["obs"]["N"], "n_stems": r["obs"]["n_stems"],
            "z": {k: s[k]["z"] for k in M.STATS}, "p": {k: s[k]["p"] for k in M.STATS},
            "holm": s["holm"], "phi": r["obs"]["phi"], "phi_ex": s["phi_ex"], "rho": s["rho"],
            "E_z": s["E"]["z"], "class": s["class"]}


def main():
    t0 = time.time()
    v = M.voynich_corp()
    fit, ev = M.quire_pages(v, "fit"), M.quire_pages(v, "eval")
    cal = calibrate(v, fit)
    out = {"calibration": {"R_FIT": cal["R"], "r_u_FIT": cal["r_u"], "lex_pool_size": len(cal["lex_pool"]),
                           "freq_types": len(cal["freq_types"])}}
    print("calibration", out["calibration"], flush=True)
    scopes = {"eval": M.line_filter(v, ev), "full": None}
    with mp.get_context("fork").Pool(M.NPROC) as pool:
        for kind, s0 in SEEDS.items():
            out[kind] = {sc: [] for sc in scopes}
            for j in range(N_SEEDS):
                c, pfx = build(kind, v, cal, s0 + j)
                for sc, lf in scopes.items():
                    r = M.score(c, pfx, lf, M.N_NULL, 1_000_000 + (s0 + j) * 100, pool)
                    b = brief(r)
                    b["seed"] = s0 + j
                    out[kind][sc].append(b)
            e = out[kind]["eval"]
            print(kind, "eval classes", collections.Counter(x["class"] for x in e),
                  "C holm sig", sum(x["holm"]["C"] < 0.05 for x in e), f"{time.time()-t0:.0f}s", flush=True)
        for k, name in enumerate(["latin_bede", "italian_dante", "timm"]):
            toks = K51control(name)
            c = M.Corp(toks)
            out[name] = {}
            for sc, lf in scopes.items():
                lf2 = M.line_filter(c, ev) if sc == "eval" else None
                if sc == "eval" and not any(M._keep(c, ix, lf2) for ix in M.eligible(c)):
                    continue  # pseudo pages (Bede, Dante): no quire, full scope only
                r = M.score(c, M.PFX_P if name != "timm" else M.PFX_V, lf2, M.N_NULL, 2_000_000 + k * 1000, pool,
                            detail=True)
                out[name][sc] = brief(r)
                out[name][sc + "_detail"] = r
            print(name, {sc: out[name][sc]["class"] for sc in ("eval", "full") if sc in out[name]}, f"{time.time()-t0:.0f}s", flush=True)
        for k, name in enumerate(REAL):
            c = M.Corp(M.K51.control(name))
            r = M.score(c, M.PFX_P, None, M.N_NULL, 3_000_000 + k * 1000, pool, detail=True)
            out[name] = {"full": brief(r), "full_detail": r}
            print(name, out[name]["full"]["class"], out[name]["full"]["z"], f"{time.time()-t0:.0f}s", flush=True)
    out["seconds"] = time.time() - t0
    M.jdump(out, M.RES / "controls.json")


def K51control(name):
    return M.K51.control(name)


if __name__ == "__main__":
    main()
