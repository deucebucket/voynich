#!/usr/bin/env python3
"""Round 86 deviation D2 control (post hoc): does the D2 stripping recover gap coupling when text runs on
across gaps but edge rules are written at the gaps (LINEGR), and stay null for SEG?  Prose prefix set
{s,d,t,o,h}, markers {M,G}; 10 seeds per text, generator seeds as 862 (seed index 0-9).
-> results86/stripped_controls.json"""
import sys, pathlib, importlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common86 as C  # noqa: E402
c862 = importlib.import_module("862_controls")
s865 = importlib.import_module("865_stripped")
s865.PFX = {"s", "d", "t", "o", "h"}
s865.MRK = {"M", "G"}


def main():
    c862.setup()
    S = c862._S
    out = {}
    for g in ("LINEGR", "SEG", "LINE"):
        mode, gr = c862.GENS[g]
        for t in c862.TEXTS:
            rows = []
            for s in range(10):
                ci = list(c862.GENS).index(g) * 3 + c862.TEXTS.index(t)
                seed = 8700 + 100 * ci + s
                tok = C.generate(S["lay"], S["gaps"], S["streams"][t], mode, gr, seed)
                base = C.records(tok, S["gaps"])
                row = {}
                for op in ("S0", "Sa", "Sc"):
                    recs = base if op == "S0" else s865.strip(base, op)
                    eng = C.Engine(recs)
                    gi = [i for i, r in enumerate(recs) if r["type"] == "gap"]
                    gz = eng.test(gi, 200, seed, True)
                    wl = eng.test([x for x in C.match_wl(recs, gi, seed + 1) if x is not None], 200, seed + 2, True)
                    row[op] = {"gap": {m: gz[m]["z"] for m in C.MEASURES}, "wl": {m: wl[m]["z"] for m in C.MEASURES}}
                rows.append(row)
            out[f"{g}|{t}"] = rows
            md = lambda op, k, m: float(np.median([r[op][k][m] for r in rows]))
            print(g, t, {op: (round(md(op, "gap", "G"), 1), round(md(op, "wl", "G"), 1)) for op in ("S0", "Sa", "Sc")}, flush=True)
    C.jdump(out, C.RES / "stripped_controls.json")


if __name__ == "__main__":
    main()
