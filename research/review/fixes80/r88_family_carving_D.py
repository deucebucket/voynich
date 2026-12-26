#!/usr/bin/env python3
"""Variant D of r88_family_carving.py: re-carved units and a data-driven prefix set (s, d, t, y): the four
first units enriched at line start; o and sh, which are depleted there, are left inside the stems.
Voynich EVAL and full, length-matched, 30 nulls; SPELL and SET re-calibrated, 10 seeds each (EVAL)."""
import os, sys, pathlib, importlib.util, json
os.environ["OMP_NUM_THREADS"] = "1"
import multiprocessing as mp
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("fx", HERE / "r88_family_carving.py")
F = importlib.util.module_from_spec(spec); spec.loader.exec_module(F)
L = F.L
if __name__ == "__main__":
    v = F.recarve(L.voynich_corp()); pfx = ("s", "d", "t", "y")
    fit, ev = L.quire_pages(v, "fit"), L.quire_pages(v, "eval")
    out = {}
    with mp.get_context("fork").Pool(2) as pool:
        for scope, lf in (("eval", L.line_filter(v, ev)), ("full", None)):
            r = L.score(v, pfx, lf, 30, 88000, pool, lm=True, detail=True)
            out[scope] = {"voynich": F.brief(r), "stems": r["obs"]["stems"]}
            print("D", scope, {k: (round(x, 3) if isinstance(x, float) else x) for k, x in out[scope]["voynich"].items() if k != "r_u"})
            for s in r["obs"]["stems"]:
                print("   %-10s bare %3d pfx %3d  O/E %3d / %5.1f  ratio %.2f  %s" % (s["stem"].replace(".", ""), s["O_bare"], s["O_pfx"], s["O_fam"], s["E_fam_LM"], s["ratio"], {u: n for u, n in s["by_prefix"].items() if n}))
        cal = L.calibrate(v, fit, pfx); lf = L.line_filter(v, ev)
        for kind in ("SPELL", "SET"):
            rows = [F.brief(L.score(L.build(kind, v, None, cal, 88200 + (0 if kind == "SPELL" else 100) + j), pfx, lf, 30, 1_000_000 + j * 100, pool)) for j in range(10)]
            out[kind] = {k: [float(np.mean([x[k] for x in rows])), float(np.std([x[k] for x in rows], ddof=1))] for k in ("R_prereg", "M2_zS", "M3_zCs", "M4_D", "M5_B18")}
            print("  ", kind, {k: "%.2f +- %.2f" % tuple(x) for k, x in out[kind].items()})
    json.dump(out, open(HERE / "r88_family_carving_D.json", "w"), indent=1, default=float)
