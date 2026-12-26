#!/usr/bin/env python3
"""Round 157a: M5 rerun with multi-seed slot_balance (PREREG157A_SLOT_BALANCE_REPAIR.md).
Everything else is scripts157/1571_m5_open_stem_barcode.py, imported.  Only Gate 4's slot_balance and the
per-arm slot_balance / B1 change (multi-seed means).  Writes results157/controls_157a.json and eval_157a.json."""
import importlib.util
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("m5", HERE / "1571_m5_open_stem_barcode.py")
m5 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(m5)

_orig_cb = m5.R150.eval_r144_r145_r148
_orig_bag = m5.M4.gen_flat_fit_unigram_bag
_STATE = {"arm_runs": []}
KEYS = ("slot_balance", "slot_gain_init", "slot_gain_med", "slot_gain_fin", "slot_gain_full",
        "k25_dH2", "k25_ari", "r145_u2s3_dH", "r145_u2s3_OFC")


def _multi(runs, metric_seeds):
    vals = [_orig_cb(r, seed=s) for r in runs for s in metric_seeds]
    out = {k: float(np.mean([v[k] for v in vals])) for k in KEYS}
    out["slot_balance_sd"] = float(np.std([v["slot_balance"] for v in vals], ddof=1))
    out["slot_balance_values"] = [v["slot_balance"] for v in vals]
    out["n_evals"] = len(vals)
    return out


def bag_patch(seed, half):
    r, l = _orig_bag(seed, half)
    _STATE["bag_runs"] = [r] + [_orig_bag(s, half)[0] for s in (15704, 15705)]
    return r, l


def cb_patch(run, seed=150):
    if seed == 1573 and "bag_runs" in _STATE:            # Gate 4 bag evaluation
        return _multi(_STATE.pop("bag_runs"), (1573, 1574))
    if seed == 1575:                                      # per-arm cross battery: all 4 EVAL seed runs
        runs = _STATE["arm_runs"][-4:]
        return _multi(runs, (1575, 1576))
    return _orig_cb(run, seed=seed)


_orig_gen = m5.gen_m5


def gen_patch(seed, half_name, T5, **kw):
    rr, ll = _orig_gen(seed, half_name, T5, **kw)
    if half_name == "eval" and m5.SEED + 7000 <= seed < m5.SEED + 7100:
        _STATE["arm_runs"].append(rr)
    return rr, ll


m5.M4.gen_flat_fit_unigram_bag = bag_patch
m5.R150.eval_r144_r145_r148 = cb_patch
m5.gen_m5 = gen_patch
_orig_write = pathlib.Path.write_text


def write_patch(self, data, *a, **k):
    if self.parent == m5.OUT and self.name in ("controls_157.json", "eval_157.json"):
        self = self.with_name(self.name.replace("157", "157a"))
    return _orig_write(self, data, *a, **k)


pathlib.Path.write_text = write_patch

if __name__ == "__main__":
    m5.main()
