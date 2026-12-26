#!/usr/bin/env python3
"""Round 170 Arm E: C12 per hand.  (a) R122 opener information capacity (entropy H(F), H(L_cat), H(L_cat|F)) per hand
with a bifolium-block permutation heterogeneity test; (b) R123 `daiin` terminator verdict per hand.
Original functions reused: scripts122 (load_dataset, shannon_entropy_bits, cond_entropy_bits, bifolium_boot_entropy),
scripts123 (run_full_voynich and its controls' make_pc_period / make_nc_shuf_pos).  Design: PREREG170 section 5.
Usage: python3 1704_c12.py r122 | r123
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import collections
import importlib.util
import json
import pathlib
import random
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(HERE))
import lib170 as X  # noqa: E402


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, str(BASE / rel))
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def r122():
    P = load("pilot122", "scripts122/1221_controls_pilot.py")
    R = load("run122", "scripts122/1222_run_voynich.py")
    rows, kappa, _f, _e = P.load_dataset()
    byh = collections.defaultdict(list)
    for i, r in enumerate(rows):
        byh[r["hand"]].append(i)
    out = {"n_by_hand": {h: len(v) for h, v in byh.items()}, "hands": {}}

    def stats(idx, labs_override=None):
        labs = [rows[i]["lab"] for i in idx]
        forms = [str(l.get("F")) for l in labs]
        cat = [P.slot_tuple(l, P.CAT_SLOTS) for l in labs]
        if labs_override == "CONST":
            cat = [cat[0]] * len(cat)
            forms = [forms[0]] * len(forms)
        hF = P.shannon_entropy_bits(forms)
        hL = P.shannon_entropy_bits(cat)
        hc = R.cond_entropy_bits(cat, forms)
        return {"n": len(idx), "H_F_mm": hF["h_mm"], "H_L_mm": hL["h_mm"], "H_L_given_F_mm": hc["h_mm"]}

    for h in ("1", "2", "3"):
        s = stats(byh[h])
        rng = np.random.default_rng(170122)
        rr = [rows[i] for i in byh[h]]
        seq = [P.slot_tuple(r["lab"], P.CAT_SLOTS) for r in rr]
        s["H_L_boot"] = R.bifolium_boot_entropy(rr, seq, rng, n_boot=500)
        out["hands"][f"H{h}"] = s
    # heterogeneity: bifolium-block permutation of hand labels among the openers of hands 1-3
    idx = [i for h in ("1", "2", "3") for i in byh[h]]
    sizes = [len(byh[h]) for h in ("1", "2", "3")]
    bif = collections.defaultdict(list)
    for i in idx:
        bif[(rows[i]["hand"], rows[i]["bifolium"])].append(i)

    def spread(groups, const_last=False):
        v = []
        for k, g in enumerate(groups):
            v.append(stats(g, "CONST" if (const_last and k == 2) else None)["H_L_given_F_mm"])
        return max(v) - min(v), v

    real_sp, real_v = spread([byh[h] for h in ("1", "2", "3")])
    rng = random.Random(170123)
    keys = sorted(bif, key=str)
    null, ncount = [], 0
    pcs = []
    for it in range(1000):
        rng.shuffle(keys)
        groups, cur, k = [[], [], []], 0, 0
        for b in keys:
            g = min(range(3), key=lambda j: len(groups[j]) / sizes[j])
            groups[g].extend(bif[b])
        sp, _ = spread(groups)
        null.append(sp)
        if it < 30:
            pcs.append(spread(groups, const_last=True)[0])
    pc_hits = int(sum(x >= np.quantile(null, 0.95) for x in pcs))
    p = float((np.sum(np.array(null) >= real_sp) + 1) / (len(null) + 1))
    out["heterogeneity"] = {"real_spread_bits": real_sp, "per_hand_H_L_given_F": real_v, "null_mean": float(np.mean(null)),
                            "null_sd": float(np.std(null)), "p_perm": p, "pc_const_flagged_of_30": pc_hits}
    X.save_json(out, X.RES / "c12_r122_by_hand.json")
    print(json.dumps(out, indent=1))


def r123():
    P = load("pilot123", "scripts123/1231_controls_pilot.py")
    R = load("run123", "scripts123/1232_run_voynich.py")
    run, groups = X.page_groups()
    bf = R.bifolium_map()
    out = {"real": {}, "pc": {}, "nc": {}}
    for h in X.HANDS:
        toks = [t for t in run if t["pg"] in groups[h]]
        r = R.run_full_voynich(toks, bf, label=f"r170_{h}", R_gap=999, R_comp=299)
        out["real"][h] = {"n_tokens": len(toks), "daiin": r["daiin_positions"]["total"], "T1": r["T1_gap_posnull"],
                          "rank_z": r["T2_gap_rank"]["rank_z"], "n_pool": r["T2_gap_rank"]["n_pool"], "gates": r["gates"]}
        print(h, r["gates"], flush=True)
        for kind in ("pc", "nc"):
            vs = []
            for s in range(30):
                if kind == "pc":
                    ct = P.make_pc_clause(toks, 170300 + s)
                else:
                    ct = P.make_nc_shuf_pos(toks, 170400 + s)
                rr = R.run_full_voynich(ct, bf, label=f"r170_{h}_{kind}{s}", R_gap=499, R_comp=149)
                vs.append(rr["gates"]["verdict"])
            out[kind][h] = vs
            print(h, kind, vs, flush=True)
        X.save_json(out, X.RES / "c12_r123_by_hand.json")


if __name__ == "__main__":
    {"r122": r122, "r123": r123}[sys.argv[1]]()
