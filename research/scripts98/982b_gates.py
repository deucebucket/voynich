#!/usr/bin/env python3
"""Round 98: instrument gates from the simulations only, written before 983 (Voynich) runs.
-> results98/gates_pre.json (984 recomputes the same gates from the same files)."""
import json, pathlib, importlib.util, statistics as st
HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("v98", HERE / "984_verdict.py")
V = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V)
out = {}
for ps in ("PFX4", "PFX6"):
    Mo = json.load(open(V.RES / f"models_{ps}.json"))
    sims = Mo["sims"]
    out[ps] = {}
    for sc in ("eval", "evalA", "evalB"):
        g = V.val_gates(sims, V.dists(sims, "cal", sc), sc)
        out[ps][sc] = g
        print(ps, sc, {k: g[k] for k in ("G_own", "G_ss", "G_lay", "G_pos")}, "own", {j: round(x, 2) for j, x in g["own_fit_share"].items()},
              "ss", {k: round(x, 2) for k, x in g["ss_shares"].items()}, "lay", {k: round(x, 2) for k, x in g["lay_shares"].items()}, "pos", g["pos_share"])
    shuf = sims["shuffled|ctl|eval"]
    ok = sum(1 for r in shuf if min(V.holm({"S": r["p"]["S"], "Cs": r["p"]["Cs"]}).values()) >= 0.05) / len(shuf)
    out[ps]["shuffled_nonsig_share"] = ok
    out[ps]["timm"] = {sc: Mo["single"][f"timm|{sc}"]["z"] for sc in ("eval", "full")}
    print(ps, "shuffled", ok, "timm", {sc: {k: round(v, 2) for k, v in z.items()} for sc, z in out[ps]["timm"].items()})
json.dump(out, open(V.RES / "gates_pre.json", "w"), indent=1)
