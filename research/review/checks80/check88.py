#!/usr/bin/env python3
"""Review 3 spot check, round 88: EVAL length-matched battery with 30 null replicates (report: 200), 2 processes.
Also prints R of the SPELL model against Voynich's R (the model cannot reach the Voynich prefix rate)."""
import os, sys, pathlib, importlib.util, json
os.environ["OMP_NUM_THREADS"] = "1"
import multiprocessing as mp
BASE = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("l88", BASE / "scripts88" / "880_lib.py")
L = importlib.util.module_from_spec(spec); sys.modules["l88"] = L; spec.loader.exec_module(L)
if __name__ == "__main__":
    v = L.voynich_corp()
    ev = L.quire_pages(v, "eval")
    with mp.get_context("fork").Pool(2) as pool:
        r = L.score(v, L.PFX_V, L.line_filter(v, ev), 30, 88000, pool, lm=True, detail=True, empirical=True)
    s = r["summary"]
    print("EVAL LM  N", r["obs"]["N"], "R_prereg %.3f R_code %.3f" % (r["obs"]["R_prereg"], r["obs"]["R_code"]))
    print({k: round(s[k]["z"], 1) for k in L.STATS + ["Cs"]}, "phi_ex %.3f" % s["phi_ex"])
    print({k: (round(x, 3) if x is not None else None) for k, x in r["measures"].items()})
    m = json.load(open(BASE / "results88" / "models.json"))
    print("models.json keys:", list(m.keys())[:12])
