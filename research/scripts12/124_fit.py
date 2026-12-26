#!/usr/bin/env python3
"""Round 12, step 5: detection table, consistency bands and joint fit.
Reads results12/grid_singles.json (+ grid_combos.json, grid_top.json) and results12/voynich.json, writes results12/fit.json."""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from spacing import common as C, fit as F  # noqa: E402
from spacing.criteria import ALL_STATS, CORE_STATS  # noqa: E402


def main():
    g = C.load("grid_singles.json")
    grid, langs = dict(g["grid"]), g["languages"]
    seeds = {k: g["n_seeds"] for k in grid}
    for fn in ("grid_combos.json", "grid_top.json"):     # top (30 seeds) overrides the screen
        if (C.RESULTS12 / fn).exists():
            h = C.load(fn)
            for k, v in h["grid"].items():
                if k != "none":
                    grid[k] = v
                    seeds[k] = h["n_seeds"]
    voy = C.load("voynich.json")
    vs = {"written": voy["suite"], "uncertain_joined": voy["suite_joined"]}
    base = grid["none"]
    mu, sd = F.reference(base, ALL_STATS, langs)
    out = {"scale_sd": sd, "language_means": mu, "transforms": {}, "voynich": {k: {s: v[s] for s in ALL_STATS} for k, v in vs.items()}}

    # untransformed languages: distance to each other and Voynich's distance to them
    out["language_to_language"] = {
        a: {b: F.distance(mu[a], mu[b], sd, CORE_STATS) for b in langs if b != a} for a in langs}
    for name, per_lang in grid.items():
        r = {"detect": {}, "fit": {}, "n_seeds": seeds[name]}
        for k in ALL_STATS:
            hits, zs = 0, []
            for l in langs:
                d, z = F.detects(base[l][k], per_lang[l][k])
                hits += d
                zs.append(z)
            r["detect"][k] = {"n_langs": hits, "median_z": float(np.median(zs))}
        best = max(v["n_langs"] for v in r["detect"].values())
        best_core = max(r["detect"][k]["n_langs"] for k in CORE_STATS)
        r["visible"] = "visible" if best == 4 else ("partly" if best > 0 else "blind")
        r["visible_core"] = "visible" if best_core == 4 else ("partly" if best_core > 0 else "blind")
        r["detected_by"] = [k for k in ALL_STATS if r["detect"][k]["n_langs"] == 4]
        for l in langs:
            tm = {k: float(np.mean(per_lang[l][k])) for k in ALL_STATS}
            bands = {k: F.band(per_lang[l][k]) for k in ALL_STATS}
            f = {"mean": tm, "band": bands, "n_tokens": float(np.mean(per_lang[l]["n_tokens"])),
                 "wl_tv_voynich": float(np.mean(per_lang[l]["wl_tv_voynich"]))}
            for vk, v in vs.items():
                inb = {k: bool(bands[k][0] <= v[k] <= bands[k][1]) for k in ALL_STATS}
                z = {k: (v[k] - tm[k]) / sd[k] for k in ALL_STATS}
                f[vk] = {"in_band_core": sum(inb[k] for k in CORE_STATS),
                         "in_band_all": sum(inb.values()),
                         "in_band": [k for k in ALL_STATS if inb[k]],
                         "d_core": F.distance(v, tm, sd, CORE_STATS),
                         "d_all": F.distance(v, tm, sd, ALL_STATS),
                         "z": z,
                         "worst_core": max(CORE_STATS, key=lambda k: abs(z[k]))}
            r["fit"][l] = f
        out["transforms"][name] = r

    rows = []
    for name, r in out["transforms"].items():
        for l in langs:
            f = r["fit"][l]["written"]
            rows.append((f["d_core"], f["d_all"], name, l, f["in_band_core"], f["in_band_all"], f["worst_core"]))
    out["ranking_core"] = [dict(zip(("d_core", "d_all", "transform", "language", "in_band_core", "in_band_all", "worst_core"), x))
                           for x in sorted(rows)[:40]]
    out["ranking_all"] = [dict(zip(("d_core", "d_all", "transform", "language", "in_band_core", "in_band_all", "worst_core"), x))
                          for x in sorted(rows, key=lambda x: x[1])[:40]]
    for lst in (out["ranking_core"], out["ranking_all"]):
        for x in lst:
            x["n_seeds"] = seeds[x["transform"]]
    out["consistent_core"] = [(x[2], x[3]) for x in rows if x[4] == len(CORE_STATS)]
    out["consistent_all"] = [(x[2], x[3]) for x in rows if x[5] == len(ALL_STATS)]
    C.save("fit.json", out)
    for x in out["ranking_core"][:15]:
        print(x)
    print("consistent core:", out["consistent_core"], "all:", out["consistent_all"])


if __name__ == "__main__":
    main()
