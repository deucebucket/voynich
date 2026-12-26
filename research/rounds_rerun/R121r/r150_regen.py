#!/usr/bin/env python3
"""121r use U3: round 150's R121 values on its own simulator outputs, original vs fixed detector.

Regenerates, with round 150's code imported unchanged (its canonical split, FIT-only tables, generator and
published locked configuration from results150/eval_150.json), the texts behind:
  gate3_r121_pc / gate3_r121_nc (seeds 15001 / 15002, 300 perms, detector seeds 151 / 152),
  m3_full_r121 (M3 fit SEED+9998 + eval SEED+9999 interleaved in page order, 500 perms, seed 1599),
  voynich_full_r121 (lib10 10b, 300 perms, seed 1500).
The original function is run first; a value is restated only if it equals the published one (then the
regeneration is exact).  Output: results121r/r150_regen.json.
"""
import collections
import importlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parents[1]
sys.path.insert(0, str(BASE))
from lib_r10 import leafturn as LT  # noqa: E402

M = LT.original_module()
L107, R119 = M.L107, M.R119
KEYS = LT.SUMMARY


def both(run, n, seed, published):
    o = LT.original(run, n_perm=n, seed=seed)
    f = {k: v for k, v in LT.eval_r121_leaf_turn(run, n_perm=n, seed=seed).items() if not k.startswith("_null")}
    same = all(o[k] == published[k] for k in KEYS)
    return {"published": {k: published[k] for k in KEYS}, "original_rerun": o, "fixed": f,
            "regeneration_exact": same, "duplicated_pages": LT.page_list_duplicates(run)}


def main():
    pub = json.load(open(BASE / "results150" / "eval_150.json"))
    ctl = json.load(open(BASE / "results150" / "controls_150.json"))
    lock = pub["locked_fit_config"]
    canon, _, _ = R119.build_equal_token_bifolium_split(seed=M.SEED)
    R119.install_split(canon)
    dom, lab, _ = M.build_fit_coupled_tables()
    out = {}
    c, _ = M.gen_proposal_l_barcode(15001, "fit", dom, lab, use_r121_leaf_turn=True, copy_p=0.04, p_persist=0.14)
    u, _ = M.gen_proposal_l_barcode(15002, "fit", dom, lab, use_r121_leaf_turn=False, copy_p=0.04, p_persist=0.14)
    out["gate3_r121_pc"] = both(c, 300, 151, ctl["gate3_r121_pc"])
    out["gate3_r121_nc"] = both(u, 300, 152, ctl["gate3_r121_nc"])
    kw = dict(use_slot_coupling=True, use_r127_c3b=True, use_r121_leaf_turn=True, beta_inner=lock["beta_inner"],
              copy_p=lock["copy_p"], set_frac=lock["set_frac"], p_persist=lock["p_persist"])
    e, _ = M.gen_proposal_l_barcode(M.SEED + 9999, "eval", dom, lab, **kw)
    f, _ = M.gen_proposal_l_barcode(M.SEED + 9998, "fit", dom, lab, **kw)
    seen = []
    for t in L107.voynich():
        if t["pg"] not in seen:
            seen.append(t["pg"])
    byp = collections.defaultdict(list)
    for t in f + e:
        byp[t["pg"]].append(t)
    out["m3_full_r121"] = both([t for p in seen for t in byp[p]], 500, 1599, pub["m3_full_r121"])
    out["voynich_full_r121"] = both(L107.voynich(), 300, 1500, pub["voynich_full_r121"])
    (BASE / "results121r" / "r150_regen.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: (v["regeneration_exact"], v["original_rerun"]["turn_whole"], v["fixed"]["turn_whole"],
                          v["fixed"]["turn_p"]) for k, v in out.items()}))


if __name__ == "__main__":
    main()
