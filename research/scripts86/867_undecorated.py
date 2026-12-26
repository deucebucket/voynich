#!/usr/bin/env python3
"""Round 86 deviation D4 (post hoc): coupling on UNDECORATED junctions only.  A junction (gap, within-line
or break) is dropped if B's first word starts with a decoration unit or A's last word ends in a marker.
The same filter applies to every pool, so matched references are drawn from undecorated junctions.
Voynich sets: narrow {y, s, d, t} + {m, g} (units with a line-start excess, K44 C3b, plus y, the largest
after-gap excess here); wide {y, s, d, t, o, sh} + {m, g}.  Prose: {s, d, t, o, h} + {M, G} (the rule letters).
If text runs on across gaps with edge glyphs rewritten there (LINEGR), undecorated gap junctions stay coupled;
if segments are composed independently (SEG), they stay at null.  -> results86/undecorated.json"""
import sys, pathlib, importlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common86 as C  # noqa: E402
c862 = importlib.import_module("862_controls")


def undecorated(recs, pfx, mrk):
    return [r for r in recs if r["B"][0][0] not in pfx and r["A"][-1][-1] not in mrk]


def run(recs, seed, n_perm, n_ref, n_swap):
    eng = C.Engine(recs)
    gi = [i for i, r in enumerate(recs) if r["type"] == "gap"]
    row = {"gap": eng.test(gi, n_perm, seed, n_perm < 1000)}
    for nm, fn in (("wl", C.match_wl), ("brk", C.match_brk)):
        zs = {m: [] for m in C.MEASURES}
        for d in range(n_ref):
            rr = eng.test([x for x in fn(recs, gi, seed + 10 + d) if x is not None], 300, seed + 30 + d, True)
            for m in C.MEASURES:
                zs[m].append(rr[m]["z"])
        row[nm] = {m: float(np.mean(zs[m])) for m in C.MEASURES}
    row["D_wl"] = C.dtest(eng, list(zip(gi, C.match_wl(recs, gi, seed + 10))), n_swap, 30, seed + 50)
    return row


def main():
    out = {}
    voy = C.K.with_par(C.K.voynich())
    gaps, _ = C.gap_map(voy)
    base = C.records(voy, gaps)
    for nm, pfx in (("narrow", {"y", "s", "d", "t"}), ("wide", {"y", "s", "d", "t", "o", "sh"})):
        r = run(undecorated(base, pfx, {"m", "g"}), 8690, 2000, 10, 300)
        out[f"voynich|{nm}"] = r
        print("voynich", nm, r["gap"]["n"], {m: round(r["gap"][m]["z"], 1) for m in C.MEASURES},
              {m: round(r["wl"][m], 1) for m in C.MEASURES}, {m: round(r["brk"][m], 1) for m in C.MEASURES},
              {m: (round(r["D_wl"][m]["z"], 1), round(r["D_wl"][m]["p"], 3)) for m in C.MEASURES}, flush=True)
    c862.setup()
    S = c862._S
    for g in ("LINEGR", "SEG", "LINE"):
        mode, gr = c862.GENS[g]
        for t in c862.TEXTS:
            rows = []
            for s in range(10):
                ci = list(c862.GENS).index(g) * 3 + c862.TEXTS.index(t)
                seed = 8700 + 100 * ci + s
                tok = C.generate(S["lay"], S["gaps"], S["streams"][t], mode, gr, seed)
                r = run(undecorated(C.records(tok, S["gaps"]), {"s", "d", "t", "o", "h"}, {"M", "G"}), seed, 200, 3, 60)
                rows.append({"n": r["gap"]["n"], "gap": {m: r["gap"][m]["z"] for m in C.MEASURES}, "wl": r["wl"],
                             "brk": r["brk"], "D_wl": {m: r["D_wl"][m]["z"] for m in C.MEASURES},
                             "coupled": any(v < 0.05 for v in C.holm({m: r["gap"][m]["p"] for m in C.MEASURES}).values()),
                             "weaker": any(v < 0.05 for v in C.holm({m: r["D_wl"][m]["p"] for m in C.MEASURES}).values())})
            out[f"{g}|{t}"] = rows
            md = lambda k, m: round(float(np.median([x[k][m] for x in rows])), 1)
            print(g, t, rows[0]["n"], "gap G/W", md("gap", "G"), md("gap", "W"), "wl G/W", md("wl", "G"), md("wl", "W"),
                  "coupled", np.mean([x["coupled"] for x in rows]), "weaker", np.mean([x["weaker"] for x in rows]), flush=True)
    C.jdump(out, C.RES / "undecorated.json")


if __name__ == "__main__":
    main()
