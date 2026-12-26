#!/usr/bin/env python3
"""Round 25 self-test (no Voynich muting numbers): transforms on toy words, exact restoration of
every planted text by its matching mode, and that the clean Voynich battery reproduces round 15b.
Writes results25/selftest.json."""
import json
import time

import numpy as np

import m25 as M


def toy():
    t = [{"w": w, "u": u, "pg": "p1", "ln": "p1:1", "pi": i == 0, "brk": False, "li": i == 0, "lf": i == 2}
         for i, (w, u) in enumerate([("qokedy", ["qo", "k", "e", "d", "y"]), ("dar", ["d", "a", "r"]), ("d", ["d"])])]
    out = {}
    for m in M.MODES:
        pos = M.target_positions(t, lambda x: x == "d", m)
        out[m] = [x["w"] for x in M.apply_positions(t, pos, m, lambda x: [])]
    pos = M.target_positions(t, lambda x: x == "qo", "M3")
    out["Q_ALONE_M3"] = [x["w"] for x in M.apply_positions(t, pos, "M3", lambda x: ["o"])]
    exp = {"M1": ["qokey", "ar"], "M2": ["qokey", "dar", "d"], "M3": ["qoke", "y", "ar"], "M4": ["qokedy", "ar"],
           "Q_ALONE_M3": ["okedy", "dar", "d"]}
    return out, out == exp


def same(a, b):
    k = ("w", "u", "pg", "ln", "li", "lf")
    return len(a) == len(b) and all(all(x[q] == y[q] for q in k) for x, y in zip(a, b))


def main():
    res = {}
    res["toy"], res["toy_ok"] = toy()
    lv = M.plant_levels()
    res["plant_levels"] = lv
    rest = {}
    for b in M.CONTROL_LANGS:
        nu = M.n_units(b)
        for kind, modes in M.PLANT_KINDS.items():
            for lvl, rate in lv.items():
                n = max(1, int(round(rate * nu)))
                for s in (0, 1):
                    toks, k = M.plant(b, kind, n, s)
                    for m in modes:
                        pos = M.target_positions(toks, lambda x: x == M.PLANT, m)
                        back = M.apply_positions(toks, pos, m, lambda x: [])
                        rest[f"{b}|{kind}|{lvl}|{m}|{s}"] = {"restored": same(back, M.base_text(b)), "planted": k, "asked": n,
                                                             "removed": M.count_positions(pos)}
    res["restoration"] = rest
    res["restoration_all_ok"] = all(v["restored"] for v in rest.values())
    t0 = time.time()
    r = M.run_job({"op": "none", "base": "voynich"})
    res["battery_seconds"] = time.time() - t0
    fb, s, w, tau, v15 = M.pool()
    v = M.vec_of(r["features"])
    res["voynich_vs_15b_max_abs_feature_diff"] = float(np.max(np.abs(v - v15)))
    res["voynich_d_near"] = M.d_near(v)
    res["tau"] = tau
    res["n_units"] = {b: M.n_units(b) for b in ("voynich",) + M.CONTROL_LANGS}
    res["english_first_words"] = [t["w"] for t in M.base_text("english")[:12]]
    json.dump(res, open(M.R25 / "selftest.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "restoration"}, indent=1))


if __name__ == "__main__":
    main()
