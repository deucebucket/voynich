#!/usr/bin/env python3
"""Round 98: FIT rule check for the prefix set and the natural-text gate (prereg scripts98/PREREG98_LINE_START_88B.md).

1. FIT rule (#371): on re-carved Voynich FIT, first units (words >= 2 units, >= 30 line starts) with
   line-start share / mid-line share > 1.5. Reported; PFX4 stays primary.
2. Natural line-broken texts (Herbarium 1485, Della Pittura, Pliny; full text; letter prefix sets
   PFX4_P, PFX6_P; own 30-replicate null; LM and unmatched): phi_ex, null sd, z; g_nat per prefix set.
Written before 983 (Voynich). -> results98/rule_natural.json
"""
import sys, time, pathlib, importlib.util
import multiprocessing as mp

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("l98", HERE / "980_lib.py")
L = importlib.util.module_from_spec(_spec)
sys.modules["l98"] = L
_spec.loader.exec_module(L)


def main():
    t0 = time.time()
    tk = L.voynich_tokens()
    cf, _ = L.corp_pages(tk, L.quire_pages(tk, "fit"))
    sel, tab = L.first_unit_rule(cf, None)
    out = {"fit_rule": {"selected": sel, "equals_PFX4": tuple(sorted(sel)) == tuple(sorted(L.PFX4)),
                        "table": {u: d for u, d in sorted(tab.items(), key=lambda kv: -kv[1]["ls"]) if d["ls"] >= 10}}}
    print("FIT rule selects", sel, "equals PFX4:", out["fit_rule"]["equals_PFX4"], flush=True)
    with mp.get_context("fork").Pool(L.NPROC) as pool:
        for ps, (_, pfx_p) in L.PSETS.items():
            out[ps] = {}
            for k, name in enumerate(["herbarium_de", "pittura_it", "pliny_la"]):
                c = L.M.Corp(L.K51.control(name))
                out[ps][name] = {}
                for lm in (True, False):
                    r = L.score(c, pfx_p, None, L.N_NULL, 3_100_000 + k * 1000, pool, lm=lm, detail=True)
                    s, o = r["summary"], r["obs"]
                    out[ps][name]["LM" if lm else "unmatched"] = {
                        "N": o["N"], "R_prereg": o["R_prereg"], "phi": o["phi"], "phi_ex": s["phi_ex"],
                        "phi_null_sd": s["phi"]["null_sd"], "z": {x: s[x]["z"] for x in L.L.STATS + ["Cs"]},
                        "measures": r["measures"]}
                    print(ps, name, "LM" if lm else "raw", o["N"], "phi_ex %.3f sd %.3f" % (s["phi_ex"], s["phi"]["null_sd"]),
                          "%.0fs" % (time.time() - t0), flush=True)
            names = ["herbarium_de", "pittura_it", "pliny_la"]
            out[ps]["g_nat"] = max(out[ps][n]["LM"]["phi_ex"] + 2 * out[ps][n]["LM"]["phi_null_sd"] for n in names)
            print(ps, "g_nat %.4f" % out[ps]["g_nat"], flush=True)
    out["seconds"] = time.time() - t0
    L.jdump(out, L.RES / "rule_natural.json")


if __name__ == "__main__":
    main()
