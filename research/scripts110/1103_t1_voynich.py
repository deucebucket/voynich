#!/usr/bin/env python3
"""Round 110 T1 Voynich (prereg PREREG110_FOLLOWUPS.md, T1). Runs only after results110/t1_models.json and
t1_gates_pre.json exist. Part A battery and M1-M5 (round 98 score; 200-replicate nulls, seeds 98000..98199) on the
EVAL half (LM, unmatched) and FIT half (LM) of each direction, and all of Currier B (LM), PFX4 and PFX6.
-> results110/t1_voynich.json"""
import sys, time, pathlib, importlib.util
import multiprocessing as mp
HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("t1lib", HERE / "1100_t1_lib.py")
T = importlib.util.module_from_spec(_spec)
sys.modules["t1lib"] = T
_spec.loader.exec_module(T)
L = T.L
N_VOY, SEED = 200, 98000


def main():
    for f in ("t1_models.json", "t1_gates_pre.json"):
        if not (T.RES / f).exists():
            sys.exit(f"missing results110/{f}: run 1101 and 1102 first (prereg order)")
    t0 = time.time()
    tk = T.b_tokens()
    sp = T.split(tk)
    corp = {"H1": L.corp_pages(tk, sp["pages"]["H1"])[0], "H2": L.corp_pages(tk, sp["pages"]["H2"])[0], "B": L.corp_pages(tk)[0]}
    runs = [("d1|eval|LM", "H2", True), ("d1|eval|unmatched", "H2", False), ("d1|fit|LM", "H1", True),
            ("d2|eval|LM", "H1", True), ("d2|eval|unmatched", "H1", False), ("d2|fit|LM", "H2", True), ("B|LM", "B", True)]
    out = {}
    with mp.get_context("fork").Pool(L.NPROC) as pool:
        for ps, (pfx, _) in L.PSETS.items():
            out[ps] = {}
            for key, h, lm in runs:
                if key.startswith("d2|fit") or key.startswith("d2|eval|LM"):   # same corpus as d1|eval / d1|fit
                    src = {"d2|fit|LM": "d1|eval|LM", "d2|eval|LM": "d1|fit|LM"}[key]
                    out[ps][key] = out[ps][src]
                    continue
                r = L.score(corp[h], pfx, None, N_VOY, SEED, pool, lm=lm, detail=True, empirical=True)
                out[ps][key] = {"obs": r["obs"], "summary": r["summary"], "measures": r["measures"]}
                s = r["summary"]
                print(ps, key, "N", r["obs"]["N"], "R_pre %.3f" % r["obs"]["R_prereg"],
                      {k: round(s[k]["z"], 1) for k in L.L.STATS + ["Cs"]}, "phi_ex %.3f" % s["phi_ex"],
                      {k: (round(x, 3) if x is not None else None) for k, x in r["measures"].items()},
                      "%.0fs" % (time.time() - t0), flush=True)
    out["seconds"] = time.time() - t0
    L.jdump(out, T.RES / "t1_voynich.json")


if __name__ == "__main__":
    main()
