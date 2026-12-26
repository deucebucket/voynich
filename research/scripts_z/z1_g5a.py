#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Proposal Z stage 1: G5a rank-stable distance, G2 rank stability, G1 own-half.

Design locked in PREREG_Z_WAVE6A.md (2026-11-27) before this script ran.
G5a Stage 1 statistic S1 = mean |z| over h2, F1, slot_balance, cpl, z on the
certified R168 sd_half_v2 scale against the canonical R119 EVAL target, no
clipping anywhere. Stage 2 = lib107's 14-constraint vote, reported, never
averaged into S1. slot_balance is the R148 statistic as implemented there:
positional gains from scripts144 eval_positional_semantics over
character-split tokens, balance = min/max with the R148 floor rule.

Subcommands: splits (slot_balance for canonical halves + 400 R168 splits),
blocks (slot_balance per R165 block), main (G1 + G2 from the caches).
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import code_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import collections
import json
import math
import pathlib
import sys
import time

import numpy as np

BASE = code_root()
for d in ("scripts107", "scripts144", "scripts165", "scripts163", "scripts168", "scripts119"):
    sys.path.insert(0, str(BASE / d))

import lib107 as L107  # noqa: E402
import common168 as C168  # noqa: E402
import importlib  # noqa: E402
c144 = importlib.import_module("144_controls")

OUT = BASE / "results_z"
OUT.mkdir(parents=True, exist_ok=True)
SEED = 170100
AXES = ("h2", "F1", "cpl")


def slot_balance(words):
    """words: list of word strings. R148 definition, character-split tokens."""
    toks = [list(w) for w in words if w]
    if len(toks) < 500:
        return 0.0
    a2 = c144.eval_positional_semantics(toks, min_freq=5, n_perm=100, seed=148)
    gi, gm, gf = a2["gain_init"], a2["gain_med"], a2["gain_final"]
    if min(gi, gm, gf) > 0.005 and max(gi, gm, gf) > 0.01:
        return float(min(gi, gm, gf) / max(gi, gm, gf))
    return 0.0


def words_of(tokens):
    return ["".join(t["u"]) for t in tokens]


def load_scale():
    ref = json.loads((BASE / "results107" / "voynich_ref.json").read_text())
    target = ref["eval"]
    c168 = json.loads((BASE / "results168" / "controls_168.json").read_text())
    sd2 = c168["sd_half_v2"]
    return target, sd2


# ------------------------------------------------------------------ splits
def stage_splits():
    t0 = time.time()
    voy = L107.voynich()
    er, _ = L107.half("eval")
    fr, _ = L107.half("fit")
    target_sb = slot_balance(words_of(er))
    fit_sb = slot_balance(words_of(fr))
    print(f"canonical: target_sb (EVAL) {target_sb:.4f}, FIT sb {fit_sb:.4f}", flush=True)
    per_seed = {}
    diffs = []
    for seed in range(168000, 168400):
        side, nf, ne, _tries = C168.build_random_stratified_split(L107, seed)
        fw = words_of([t for t in voy if side[t["pg"]] == "fit"])
        ew = words_of([t for t in voy if side[t["pg"]] == "eval"])
        sf, se = slot_balance(fw), slot_balance(ew)
        per_seed[str(seed)] = {"fit": sf, "eval": se}
        diffs.append(sf - se)
        if seed % 100 == 0:
            print(f"  seed {seed} ({time.time() - t0:.0f}s)", flush=True)
    sd_sb = float(np.sqrt(np.mean(np.square(diffs))))
    out = {"target_sb": target_sb, "fit_sb_canonical": fit_sb, "sd_sb": sd_sb,
           "mean_diff": float(np.mean(diffs)), "per_seed": per_seed}
    (OUT / "split_sb.json").write_text(json.dumps(out, indent=1))
    print(f"splits done: sd_sb {sd_sb:.4f} in {time.time() - t0:.0f}s")


# ------------------------------------------------------------------ blocks
def stage_blocks():
    t0 = time.time()
    p165 = importlib.import_module("1651_proposal_x")
    streams, blocks, maps, vrank, meta, L = p165.setup()
    rows = json.loads((BASE / "results165" / "blocks_165.json").read_text())
    want = {}
    for r in rows:
        arm, nm = r["name"].split("|", 1)
        if arm == "RANKMAP":
            want[(nm, int(r["b"]))] = True
    out = {}
    for (nm, b) in sorted(want):
        seed_off = blocks[nm][b]
        words = p165.block_words(streams, maps, nm, seed_off[1], L, "RANKMAP")
        strs = ["".join(w) for w in words]
        out[f"{nm}|{b}"] = slot_balance(strs)
    (OUT / "block_sb.json").write_text(json.dumps(out, indent=1))
    print(f"blocks done: {len(out)} blocks in {time.time() - t0:.0f}s")


# ------------------------------------------------------------------ main
def s1_of(z, sb_val, target_sb, sd_sb):
    vals = [abs(z[m]) for m in AXES]
    if any(v != v for v in vals) or sd_sb == 0:
        return float("nan")
    vals.append(abs((sb_val - target_sb) / sd_sb))
    return float(np.mean(vals))


def stage_main():
    from scipy.stats import kendalltau
    target, sd2 = load_scale()
    sbj = json.loads((OUT / "split_sb.json").read_text())
    target_sb, sd_sb = sbj["target_sb"], sbj["sd_sb"]

    # ---- G1: 400 R168 splits
    rows = []
    for fn in ("splits_A.json", "splits_B.json"):
        rows += json.loads((BASE / "results168" / "work" / fn).read_text())
    fit_bat = {r["seed"]: r["battery"] for r in rows if r["half"] == "fit"}
    counts, s1s, full = [], [], 0
    for seed, bat in sorted(fit_bat.items()):
        z = L107.zvec(bat, target, sd2)
        met = L107.constraints_met(z)
        n_met = sum(1 for v in met.values() if v)
        counts.append(n_met)
        full += int(n_met == 14)
        s1s.append(s1_of(z, sbj["per_seed"][str(seed)]["fit"], target_sb, sd_sb))
    counts = np.array(counts, float)
    s1s = np.array([v for v in s1s if v == v])
    g1 = {"n_splits": len(fit_bat), "median_constraints_met": float(np.median(counts)),
          "share_14_of_14": float(full / len(fit_bat)),
          "median_S1": float(np.median(s1s)),
          "S1_p95": float(np.percentile(s1s, 95)),
          "pass": bool(np.median(counts) == 14 and np.median(s1s) <= 1.20)}
    print("G1:", json.dumps(g1), flush=True)

    # ---- G2: R165 panel rank stability under S1
    brows = json.loads((BASE / "results165" / "blocks_165.json").read_text())
    by = collections.defaultdict(dict)
    for r in brows:
        arm, nm = r["name"].split("|", 1)
        if arm == "RANKMAP":
            by[nm][int(r["b"])] = {m: (float(r["battery"][m]) if isinstance(r["battery"].get(m), (int, float)) else float("nan"))
                                   for m in L107.METRICS}
    rk = {nm: [v[i] for i in sorted(v)] for nm, v in by.items()}
    bsb = json.loads((OUT / "block_sb.json").read_text())
    names = sorted(rk)

    def half_s1(nm, idx):
        bats = [rk[nm][i] for i in idx]
        z = L107.zvec(L107.mean_vec(bats), target, sd2)
        sb_half = float(np.mean([bsb[f"{nm}|{i}"] for i in idx]))
        return s1_of(z, sb_half, target_sb, sd_sb)

    a1 = [half_s1(nm, range(15)) for nm in names]
    a2v = [half_s1(nm, range(15, 30)) for nm in names]
    tau_first = float(kendalltau(a1, a2v).correlation)
    taus = []
    capped = 0
    total_ax = 0
    for s in range(167400, 167430):
        ix = list(range(30))
        import random as _r
        _r.Random(s).shuffle(ix)
        x = [half_s1(nm, ix[:15]) for nm in names]
        y = [half_s1(nm, ix[15:]) for nm in names]
        taus.append(float(kendalltau(x, y).correlation))
    # saturation diagnostic: axis |z| at or beyond the old ZCAP of 10
    for nm in names:
        z = L107.zvec(L107.mean_vec(rk[nm]), target, sd2)
        for m in AXES:
            total_ax += 1
            capped += int(abs(z[m]) >= 10.0)
        total_ax += 1
        capped += int(abs((float(np.mean([bsb[f"{nm}|{i}"] for i in range(30)])) - target_sb) / sd_sb) >= 10.0)
    g2 = {"n_corpora": len(names), "tau_first_vs_second_half": tau_first,
          "tau_halvings_mean": float(np.mean(taus)), "tau_halvings_sd": float(np.std(taus, ddof=1)),
          "tau_halvings_min": float(np.min(taus)),
          "saturation_share_formal": 0.0,
          "would_have_capped_share_at_old_ZCAP10": float(capped / total_ax),
          "per_corpus_S1_first_half": {nm: a1[i] for i, nm in enumerate(names)},
          "per_corpus_S1_second_half": {nm: a2v[i] for i, nm in enumerate(names)},
          "pass": bool(tau_first >= 0.80 and np.mean(taus) >= 0.80)}
    print("G2:", json.dumps({k: g2[k] for k in ("n_corpora", "tau_first_vs_second_half", "tau_halvings_mean", "pass")}), flush=True)

    out = {"seed": SEED, "target_sb": target_sb, "sd_sb": sd_sb,
           "G1_PC_OWN_HALF_V2": g1, "G2_G5A_RANK_STABILITY": g2,
           "DISTANCE_CERTIFIED": bool(g2["pass"])}
    (OUT / "g5a_g1_g2.json").write_text(json.dumps(out, indent=1))
    print("main done. DISTANCE_CERTIFIED:", g2["pass"])


if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else "main"
    {"splits": stage_splits, "blocks": stage_blocks, "main": stage_main}[stage]()
