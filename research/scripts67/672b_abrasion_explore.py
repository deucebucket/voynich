#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 67 Test 1, EXPLORATORY (not preregistered; written after the preregistered run).

Two problems found in the preregistered run: (1) the background patch was missing for about 60% of
regions (crowded pages: both side patches fall in another figure's box), so A1 kept 43 of 242
figures; (2) the localisation audit showed the pelvis patch on the lower belly and the pubic/crotch
area mostly in the 'thigh' patch.  This script therefore uses the raw patch haze (no background
subtraction; the within-figure region relabelling already holds the page position roughly fixed)
and reports three labels: chest, pelvis (t=0.52) and 'crotch' = the thigh patch (t=0.65).
Same null (relabel within figure, 10,000 draws), same planted erasure for chest/pelvis (arrays saved
only for those two), random-placement negative control (raw haze from 671's second run).

  python3 672b_abrasion_explore.py -> results67/abrasion_explore.json
"""
import importlib.util
import json
import random
import sys

import numpy as np

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import lib67 as G  # noqa: E402

spec = importlib.util.spec_from_file_location("a67", G.BASE / "scripts67" / "672_abrasion.py")
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)


def main():
    key = json.load(open(G.DATA / "tile_key.json"))
    t1 = A.parse_tags(G.DATA / "tags_pass1.txt", key["pass1"])
    recs = {r["fid"]: r for r in json.load(open(G.RES / "patches.json"))}

    def raw(f, g):
        v = recs[f]["regions"][g]["fig"]
        return None if v is None else v["haze"]

    def mat(fids):
        rows, keep = [], []
        for f in fids:
            vals = [raw(f, g) for g in G.R5]
            if any(v is None for v in vals):
                continue
            rows.append(vals)
            keep.append(f)
        return np.array(rows, float), keep

    out = {}
    pelvis_vis = [f for f in recs if t1[f]["pelvis"] == "visible"]
    chest_vis = [f for f in recs if t1[f]["chest"] == "visible"]
    arr = np.load(G.BASE / "var" / "round67" / "patch_arrays.npz")
    rnd = json.load(open(G.RES / "patches_random.json"))
    for name, reg, fids in (("chest", "chest", chest_vis), ("pelvis", "pelvis", pelvis_vis), ("crotch_thigh", "thigh", pelvis_vis)):
        k = G.R5.index(reg)
        D, keep = mat(fids)
        r = A.region_test(D, k)
        r["seeds30"] = A.seeds30(D, k)
        for sec in ("bath", "zodiac"):
            idx = [i for i, f in enumerate(keep) if recs[f]["section"] == sec]
            r[sec] = A.region_test(D[idx], k) if len(idx) >= 10 else None
        r["region_means"] = {g: float(D[:, i].mean()) for i, g in enumerate(G.R5)}
        if reg in ("chest", "pelvis"):
            ps = []
            for s in range(6710, 6740):
                rng = random.Random(f"{s}|x|{name}")
                D2 = D.copy()
                for i in rng.sample(range(len(keep)), round(0.25 * len(keep))):
                    f = keep[i]
                    d = A.planted_D(arr[f"{f}|{reg}"], recs[f]["Lv"], recs[f]["h"], 0.0, 0.5)
                    if d is not None:
                        D2[i, k] = d
                ps.append(A.region_test(D2, k, 2000, s)["p"])
            r["positive_main_n_p01"] = sum(p < 0.01 for p in ps)
        neg = []
        want = set(keep)
        for s, rows in rnd.items():
            M = np.array([[x["raw"][g] for g in G.R5] for x in rows
                          if x["fid"] in want and all(x["raw"][g] is not None for g in G.R5)], float)
            neg.append(A.region_test(M, k, 2000, int(s))["p"])
        r["negative_n_p05"] = sum(p < 0.05 for p in neg)
        r["fids"] = keep
        out[name] = r
    # Owner's figures: raw haze profile and contrast percentile under each label
    jf = {}
    for fid in ("f76v_F2", "f72r2_m15", "f72r2_m01"):
        prof = {g: raw(fid, g) for g in G.REGIONS}
        jf[fid] = {"raw_haze": prof}
        for name in ("pelvis", "crotch_thigh"):
            reg = "pelvis" if name == "pelvis" else "thigh"
            D, keep = mat(list(recs))
            C = A.contrasts(D)[:, G.R5.index(reg)]
            if fid in keep:
                v = C[keep.index(fid)]
                jf[fid][name] = {"contrast": float(v), "percentile_all_figures": float((C < v).mean() * 100)}
    out["owner_figures"] = jf
    json.dump(out, open(G.RES / "abrasion_explore.json", "w"), indent=1)
    for n in ("chest", "pelvis", "crotch_thigh"):
        r = out[n]
        print(n, r["n"], round(r["obs"], 3), round(r["z"], 2), r["p"], "pos", r.get("positive_main_n_p01"), "neg", r["negative_n_p05"],
              "bath", r["bath"] and (round(r["bath"]["z"], 2), r["bath"]["p"]), "zod", r["zodiac"] and (round(r["zodiac"]["z"], 2), r["zodiac"]["p"]))
    print(json.dumps(jf))


if __name__ == "__main__":
    main()
