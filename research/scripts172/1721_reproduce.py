#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 172, stage 1: reproduce rounds 144 and 159 with their own code (imported, not rewritten).

  R144 Arm 2: c144.eval_positional_semantics on the R144 Voynich loader (eva_words.jsonl, paragraph
              lines, raw characters / atomic regex), with R144's own seeds (300..303, n_perm=200).
  R159 A3:    1591.axis3 on 1591.voynich_corpus, with R159's own rng sequence (seed 159000,
              axis1 -> axis2 -> axis3, N_NULL=1000, B_BOOT=200).
Rounds 154/157a are reproduced by 1720_repro_r154_r157a.py (their whole scripts).
Writes results172/repro_144_159.json.  No meanings are assigned.
"""
import importlib
import json
import pathlib
import sys
import time

import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
OUT = BASE / "results172"
OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(BASE / "scripts144"))
sys.path.insert(0, str(BASE / "scripts159"))
c144 = importlib.import_module("144_controls")
e144 = importlib.import_module("144_eval")
e144.WT = BASE                       # read data/eva_words.jsonl from this checkout
m159 = importlib.import_module("1591_faceted_tags")


def r144():
    pub = json.load(open(BASE / "results144/eval_144.json"))["arm2"]
    corp = {
        "voynich_raw": e144.load_voynich_tokens("raw", None, None),
        "voynich_atomic": e144.load_voynich_tokens("atomic", None, None),
        "voynich_currier_A": e144.load_voynich_tokens("raw", "A", None),
        "voynich_currier_B": e144.load_voynich_tokens("raw", "B", None),
    }
    out = {}
    for i, (nm, toks) in enumerate(corp.items()):
        t0 = time.time()
        r = c144.eval_positional_semantics(toks, min_freq=5, n_perm=200, seed=300 + i)
        p = pub[nm]
        out[nm] = {"rerun": r, "published": {k: p[k] for k in ("gain_pos", "z_gain", "gain_init", "gain_med", "gain_final")},
                   "match": all(abs(r[k] - p[k]) < 1e-3 for k in ("gain_pos", "gain_init", "gain_med", "gain_final")),
                   "secs": round(time.time() - t0, 1)}
        print("R144", nm, {k: r[k] for k in ("gain_pos", "z_gain", "gain_init", "gain_med", "gain_final")},
              "published", out[nm]["published"], "match", out[nm]["match"], flush=True)
    return out


def r159():
    pub = json.load(open(BASE / "results159/eval_159.json"))["A3"]
    sk = m159.voynich_skeleton()
    v = m159.voynich_corpus(sk)
    rng = np.random.default_rng(159000)
    isqo = np.array([x["u"][0] == "qo" for x in sk["run"]])
    m159.axis1(v, rng)
    m159.axis2(v, rng)
    a3 = m159.axis3(v, rng, qo=isqo)
    keys = [f"{s}_lag{d}" for s in m159.SLOTS for d in (1, 2)]
    out = {"rerun": {k: {"MI": a3[k]["real"], "z": a3[k]["z"], "X": a3[k]["X"]} for k in keys},
           "published": {k: {"MI": pub[k]["real"], "z": pub[k]["z"], "X": pub[k]["X"]} for k in keys},
           "D3_rerun": a3["D3"], "D3_published": pub["D3"], "H_class": a3["H_class"]}
    out["match"] = all(abs(out["rerun"][k]["MI"] - out["published"][k]["MI"]) < 1e-9 and
                       abs(out["rerun"][k]["z"] - out["published"][k]["z"]) < 0.05 for k in keys)
    for k in keys:
        print("R159", k, out["rerun"][k], "published", out["published"][k], flush=True)
    print("R159 match", out["match"])
    return out


if __name__ == "__main__":
    t0 = time.time()
    res = {"r159_A3": r159(), "r144_arm2": r144()}
    res["runtime_s"] = round(time.time() - t0)
    (OUT / "repro_144_159.json").write_text(json.dumps(res, indent=1, default=str))
    print("wrote results172/repro_144_159.json", res["runtime_s"], "s")
