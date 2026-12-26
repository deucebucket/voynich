#!/usr/bin/env python3
"""Round 98 Voynich (prereg scripts98/PREREG98_LINE_START_88B.md). Run only after 981 and 982 (both prefix
sets) have written results98/rule_natural.json and results98/models_PFX4.json / models_PFX6.json.

Per prefix set (and the FIT-rule set if it differs from PFX4, as a sensitivity row): part A battery
(C, B, S, P, phi; R_prereg) and M1-M5 on re-carved EVAL (LM and unmatched), full, FIT (LM), Currier A / B on
EVAL pages (the model scopes) and on the full corpus; 200-replicate nulls, seeds 98000-98199.
-> results98/voynich.json
"""
import sys, json, time, pathlib, importlib.util
import multiprocessing as mp

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("l98", HERE / "980_lib.py")
L = importlib.util.module_from_spec(_spec)
sys.modules["l98"] = L
_spec.loader.exec_module(L)
N_VOY = 200
SEED = 98000


def main():
    for f in ("rule_natural.json", "models_PFX4.json", "models_PFX6.json"):
        if not (L.RES / f).exists():
            sys.exit(f"missing results98/{f}: run 981 and 982 first (prereg order)")
    rule = json.load(open(L.RES / "rule_natural.json"))["fit_rule"]
    t0 = time.time()
    tk = L.voynich_tokens()
    fitp, evp = L.quire_pages(tk, "fit"), L.quire_pages(tk, "eval")
    ce, _ = L.corp_pages(tk, evp)
    cf, _ = L.corp_pages(tk, fitp)
    cfull, _ = L.corp_pages(tk)
    psets = dict((k, v[0]) for k, v in L.PSETS.items())
    if not rule["equals_PFX4"] and rule["selected"]:
        psets["RULE"] = tuple(rule["selected"])
    runs = [("eval|LM", ce, None, True), ("eval|unmatched", ce, None, False), ("full|LM", cfull, None, True),
            ("fit|LM", cf, None, True), ("evalA|LM", ce, (None, ("cu", "A")), True),
            ("evalB|LM", ce, (None, ("cu", "B")), True), ("fullA|LM", cfull, (None, ("cu", "A")), True),
            ("fullB|LM", cfull, (None, ("cu", "B")), True)]
    out = {"psets": psets}
    with mp.get_context("fork").Pool(L.NPROC) as pool:
        for ps, pfx in psets.items():
            out[ps] = {}
            for key, c, lf, lm in runs:
                if ps == "RULE" and key not in ("eval|LM", "full|LM"):
                    continue
                r = L.score(c, pfx, lf, N_VOY, SEED, pool, lm=lm, detail=True, empirical=True)
                out[ps][key] = {"obs": r["obs"], "summary": r["summary"], "measures": r["measures"]}
                s = r["summary"]
                print(ps, key, "N", r["obs"]["N"], "R_pre %.3f" % r["obs"]["R_prereg"],
                      {k: round(s[k]["z"], 1) for k in L.L.STATS + ["Cs"]}, "phi_ex %.3f" % s["phi_ex"],
                      {k: (round(x, 3) if x is not None else None) for k, x in r["measures"].items()},
                      "%.0fs" % (time.time() - t0), flush=True)
    out["seconds"] = time.time() - t0
    L.jdump(out, L.RES / "voynich.json")


if __name__ == "__main__":
    main()
