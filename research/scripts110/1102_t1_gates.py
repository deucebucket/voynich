#!/usr/bin/env python3
"""Round 110 T1: instrument gates from the simulations only (round 98's 984_verdict.val_gates, imported), written
before 1103 (Voynich) runs.  -> results110/t1_gates_pre.json"""
import json, pathlib, importlib.util
HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
_spec = importlib.util.spec_from_file_location("v98", BASE / "scripts98" / "984_verdict.py")
V = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V)
RES = BASE / "results110"


def main():
    Mo = json.load(open(RES / "t1_models.json"))
    out = {}
    for dk, sims in Mo["sims"].items():
        g = V.val_gates(sims, V.dists(sims, "cal", "eval"), "eval")
        shuf = sims["shuffled|ctl|eval"]
        ok = sum(1 for r in shuf if min(V.holm({"S": r["p"]["S"], "Cs": r["p"]["Cs"]}).values()) >= 0.05) / len(shuf)
        g["shuffled_nonsig_share"] = ok
        g["shuffled_pass"] = ok >= 0.9
        out[dk] = g
        print(dk, {k: g[k] for k in ("G_own", "G_ss", "G_lay", "G_pos")}, "own", {j: round(x, 2) for j, x in g["own_fit_share"].items()},
              "ss", {k: round(x, 2) for k, x in g["ss_shares"].items()}, "pos", g["pos_share"], "shuffled", round(ok, 2))
    json.dump(out, open(RES / "t1_gates_pre.json", "w"), indent=1)


if __name__ == "__main__":
    main()
