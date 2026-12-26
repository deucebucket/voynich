#!/usr/bin/env python3
"""Round 88 Voynich (prereg scripts88/PREREG88_LINE_START_72B.md). Run only after 881 and 882 have written
results88/natural_gate.json and results88/models.json.

Part A battery (C, B, S, P, phi; R_prereg) LM and unmatched on EVAL / full / FIT, 200-replicate nulls
(seeds 88000-88199), Currier A / B strata (full, LM); part B measures M1-M5 from the same LM runs.
-> results88/voynich.json
"""
import sys, time, pathlib, importlib.util
import multiprocessing as mp

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("l88", HERE / "880_lib.py")
L = importlib.util.module_from_spec(_spec)
sys.modules["l88"] = L
_spec.loader.exec_module(L)
N_VOY = 200
SEED = 88000


def pack(r):
    o, s = r["obs"], r["summary"]
    return {"obs": o, "summary": s, "measures": r["measures"]}


def main():
    for f in ("natural_gate.json", "models.json"):
        if not (L.RES / f).exists():
            sys.exit(f"missing results88/{f}: run 881 and 882 first (prereg order)")
    t0 = time.time()
    v = L.voynich_corp()
    fit, ev = L.quire_pages(v, "fit"), L.quire_pages(v, "eval")
    sets = {"eval": L.line_filter(v, ev), "full": None, "fit": L.line_filter(v, fit)}
    out = {}
    with mp.get_context("fork").Pool(L.NPROC) as pool:
        for name, lf in sets.items():
            for lm in (True, False):
                key = f"{name}|{'LM' if lm else 'unmatched'}"
                out[key] = pack(L.score(v, L.PFX_V, lf, N_VOY, SEED, pool, lm=lm, detail=True, empirical=True))
                s = out[key]["summary"]
                print(key, "R_pre %.3f R_code %.3f" % (out[key]["obs"]["R_prereg"], out[key]["obs"]["R_code"]),
                      {k: round(s[k]["z"], 1) for k in L.STATS + ["Cs"]}, "phi_ex %.3f" % s["phi_ex"],
                      {k: (round(x, 3) if x is not None else None) for k, x in out[key]["measures"].items()},
                      "%.0fs" % (time.time() - t0), flush=True)
        for cu in ("A", "B"):
            lf = L.line_filter(v, None, ("cu", cu))
            key = f"currier_{cu}|LM"
            out[key] = pack(L.score(v, L.PFX_V, lf, N_VOY, SEED, pool, lm=True, detail=True, empirical=True))
            print(key, out[key]["obs"]["N"], {k: round(out[key]["summary"][k]["z"], 1) for k in L.STATS + ["Cs"]},
                  {k: (round(x, 3) if x is not None else None) for k, x in out[key]["measures"].items()}, flush=True)
    out["seconds"] = time.time() - t0
    L.jdump(out, L.RES / "voynich.json")


if __name__ == "__main__":
    main()
