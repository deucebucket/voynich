#!/usr/bin/env python3
"""Round 88 part A, natural-text-calibrated vocabulary gate (prereg scripts88/PREREG88_LINE_START_72B.md).

The three natural line-broken texts (Herbarium 1485, Della Pittura, Pliny; full text, PFX_P, own 30-replicate
null; LM primary, unmatched reported): phi_ex and its null sd; g_nat = max(phi_ex_LM + 2 sd).
Written before the Voynich script (883) is run. -> results88/natural_gate.json
"""
import sys, time, pathlib, importlib.util
import multiprocessing as mp

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("l88", HERE / "880_lib.py")
L = importlib.util.module_from_spec(_spec)
sys.modules["l88"] = L
_spec.loader.exec_module(L)


def main():
    t0 = time.time()
    out = {}
    with mp.get_context("fork").Pool(L.NPROC) as pool:
        for k, name in enumerate(["herbarium_de", "pittura_it", "pliny_la"]):
            c = L.M.Corp(L.K51.control(name))
            out[name] = {}
            for lm in (True, False):
                r = L.score(c, L.PFX_P, None, L.N_NULL, 3_100_000 + k * 1000, pool, lm=lm, detail=True)
                s, o = r["summary"], r["obs"]
                out[name]["LM" if lm else "unmatched"] = {
                    "N": o["N"], "R_prereg": o["R_prereg"], "R_code": o["R_code"], "phi": o["phi"],
                    "phi_ex": s["phi_ex"], "phi_null_sd": s["phi"]["null_sd"],
                    "z": {x: s[x]["z"] for x in L.STATS + ["Cs"]}, "holm4": s["holm"],
                    "measures": r["measures"], "lambda": o["lambda"], "stems": o.get("stems")}
                print(name, "LM" if lm else "raw", o["N"], "phi_ex %.3f sd %.3f" % (s["phi_ex"], s["phi"]["null_sd"]),
                      {x: round(s[x]["z"], 1) for x in L.STATS + ["Cs"]}, "%.0fs" % (time.time() - t0), flush=True)
    names = list(out)
    g = max(out[n]["LM"]["phi_ex"] + 2 * out[n]["LM"]["phi_null_sd"] for n in names)
    out["g_nat"] = g
    out["g_nat_unmatched"] = max(out[n]["unmatched"]["phi_ex"] + 2 * out[n]["unmatched"]["phi_null_sd"] for n in names)
    out["seconds"] = time.time() - t0
    L.jdump(out, L.RES / "natural_gate.json")
    print("g_nat (LM) %.4f, unmatched %.4f" % (g, out["g_nat_unmatched"]))


if __name__ == "__main__":
    main()
