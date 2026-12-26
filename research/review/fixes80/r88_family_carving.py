#!/usr/bin/env python3
"""Review 3 reference fix for round 88 (and round 72): the stem family misses most prefixed ch-forms.

Round 72/88 define the family of a stem X as {X} + {u + X : u in PFX}, PFX = (s, d, t, o, sh), on lib10
units. Two things remove prefixed forms from the families of ch-initial stems:
  1. lib10 writes d+ch, t+ch, s+ch as ONE unit (dch, tch, sch), so 'dchedy' is (dch, e, d, y), not
     d + (ch, e, d, y), and is never counted in the chedy family;
  2. y is not in PFX, although y is the most enriched line-start first unit after s
     (0.175 of line starts against 0.036 mid-line; o and sh, which ARE in PFX, are depleted).

Variants (EVAL, length-matched, prereg R, 30 null replicates; report used 200):
  A  published: lib10 units, PFX (s, d, t, o, sh)
  B  re-carved: dch/tch/sch split into d|t|s + ch, same PFX
  C  re-carved + y in PFX
For each: Voynich M2 (z_S), M3 (z_Cs), M4 (D), M5 (B18), R, and the per-stem family ratios.
For A and C also 10 seeds each of the round-88 SPELL and SET scribes, re-calibrated on FIT under the same
carving and prefix set (indicative only: 10 seeds, the report used 30 + 30).
Writes review/fixes80/r88_family_carving.json. Nothing under results88/ is touched.
"""
import os, sys, pathlib, importlib.util, json, time
os.environ["OMP_NUM_THREADS"] = "1"
import multiprocessing as mp
import numpy as np
BASE = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("l88", BASE / "scripts88" / "880_lib.py")
L = importlib.util.module_from_spec(spec); sys.modules["l88"] = L; spec.loader.exec_module(L)
SPLIT = {"dch": ("d", "ch"), "tch": ("t", "ch"), "sch": ("s", "ch")}


def recarve(c):
    out = []
    for w in c.words:
        if w and w[0] in SPLIT:
            w = SPLIT[w[0]] + tuple(w[1:])
        out.append(tuple(w))
    return c.copy_with(out)


def brief(r):
    s = r["summary"]
    return {"R_prereg": r["obs"]["R_prereg"], "r_u": r["obs"]["r_u"], "M2_zS": s["S"]["z"], "M3_zCs": s["Cs"]["z"],
            "M4_D": r["obs"]["D"], "M5_B18": r["obs"]["B18"], "phi_ex": s["phi_ex"], "C_z": s["C"]["z"]}


if __name__ == "__main__":
    t0 = time.time()
    v0 = L.voynich_corp()
    out = {}
    with mp.get_context("fork").Pool(2) as pool:
        for tag, v, pfx, sims in (("A_published", v0, L.PFX_V, True),
                                  ("B_recarved", recarve(v0), L.PFX_V, False),
                                  ("C_recarved_plus_y", recarve(v0), L.PFX_V + ("y",), True)):
            fit, ev = L.quire_pages(v, "fit"), L.quire_pages(v, "eval")
            lf = L.line_filter(v, ev)
            r = L.score(v, pfx, lf, 30, 88000, pool, lm=True, detail=True)
            o = {"voynich": brief(r), "stems": [{k: s[k] for k in ("stem", "O_bare", "O_pfx", "O_fam", "E_fam_LM", "ratio", "by_prefix")} for s in r["obs"]["stems"]]}
            print(tag, {k: (round(x, 3) if isinstance(x, float) else x) for k, x in o["voynich"].items() if k != "r_u"}, "%.0fs" % (time.time() - t0), flush=True)
            for s in o["stems"]:
                print("   %-10s bare %3d pfx %3d  O/E %3d / %5.1f  ratio %.2f  %s" % (s["stem"].replace(".", ""), s["O_bare"], s["O_pfx"], s["O_fam"], s["E_fam_LM"], s["ratio"], {u: n for u, n in s["by_prefix"].items() if n}))
            if sims:
                cal = L.calibrate(v, fit, pfx)
                o["calibration"] = {"R_prereg_fit": cal["R_prereg"], "set_q": cal["set_q"], "spell": {".".join(x): round(d["pi"], 2) for x, d in cal["spell"].items()}}
                for kind in ("SPELL", "SET"):
                    rows = []
                    for j in range(10):
                        c = L.build(kind, v, None, cal, 88200 + (0 if kind == "SPELL" else 100) + j)
                        rows.append(brief(L.score(c, pfx, lf, 30, 1_000_000 + j * 100, pool)))
                    o[kind] = {k: [float(np.mean([x[k] for x in rows])), float(np.std([x[k] for x in rows], ddof=1))] for k in ("R_prereg", "M2_zS", "M3_zCs", "M4_D", "M5_B18")}
                    print("  ", kind, {k: "%.2f +- %.2f" % tuple(x) for k, x in o[kind].items()}, "%.0fs" % (time.time() - t0), flush=True)
            out[tag] = o
    json.dump(out, open(pathlib.Path(__file__).with_suffix(".json"), "w"), indent=1, default=float)
