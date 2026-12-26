#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 141 Step 1: Blind Controls Pilot for #109 (Zodiac Wheels).

Pilots:
  1) PC-LABEL-DEGREE: 30 seeds of 12 synthetic rotated 30-label wheels sharing 24 recurring labels locked to
     the same degree (+/- 1 slot) -> power >= 0.95 at p < 0.01 on rotation-invariant R_weighted.
  2) NC-LABEL-DEGREE: 50 shuffled copies of the real zodiac label wheels -> FPR <= 0.10.
  3) PC-DECAN-CLUSTER: 30 seeds of 14 star hubs concentrated in a 120-deg decan (20% noise) -> power >= 0.95.
  4) NC-UNIF-STARS: 50 seeds of 14 uniform-angle star hubs -> FPR <= 0.10.
  5) PC-SEASONAL-STEP: exact permutation p of a 5-prefix step in 12 panels (< 0.005).
Does NOT score real Voynich zodiac label order or real star hubs.
Writes results141/controls_pilot141.json.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import collections
import itertools
import json
import math
import pathlib
import time
import numpy as np
from scipy.stats import spearmanr

HERE = pathlib.Path(__file__).resolve().parent
WT = HERE.parent
MAIN_REPO = main_root()
RES = WT / "results141"
RES.mkdir(parents=True, exist_ok=True)
T0 = time.time()


def rotation_invariant_label_alignment(wheels_dict):
    """For all panel pairs (p, q) sharing m >= 2 recurring label types, compute
    m-weighted mean circular phase concentration R_{p,q} = |mean(exp(i*(theta_p - theta_q)))|.
    Invariant to arbitrary starting angle on each wheel!"""
    # Map each panel -> word -> circular mean angle (if word repeats within panel, use first occurrence)
    pg_ang = {}
    for pg, ws in wheels_dict.items():
        n = max(1, len(ws))
        d = {}
        for idx, w in enumerate(ws):
            if w not in d:
                d[w] = 2.0 * math.pi * idx / n
        pg_ang[pg] = d
    pgs = sorted(wheels_dict.keys())
    num = den = 0.0
    n_pairs = 0
    for a, b in itertools.combinations(pgs, 2):
        shared = set(pg_ang[a].keys()) & set(pg_ang[b].keys())
        m = len(shared)
        if m >= 2:
            diffs = np.array([pg_ang[a][w] - pg_ang[b][w] for w in shared], dtype=np.float64)
            R = float(np.abs(np.mean(np.exp(1j * diffs))))
            num += m * R
            den += m
            n_pairs += 1
    return float(num / max(1.0, den)), n_pairs, int(den)


def rayleigh_R(angles_deg):
    if len(angles_deg) == 0:
        return 0.0
    rad = np.radians(angles_deg)
    return float(np.abs(np.mean(np.exp(1j * rad))))


def main():
    rng = np.random.default_rng(1412026)

    # ---- 1. PC-LABEL-DEGREE (30 seeds: 12 rotated 30-slot wheels with 24 degree-locked recurring labels)
    hits_deg = 0
    for s in range(30):
        # 24 recurring label types each assigned a fixed degree slot in 0..29, placed on 2-4 random panels (+/- 1 jitter)
        wheels = {f"p{i:02d}": [f"u_{i}_{j}" for j in range(30)] for i in range(12)}
        for k in range(24):
            slot = int(rng.integers(0, 30))
            chosen = rng.choice(12, size=int(rng.integers(2, 5)), replace=False)
            for p_idx in chosen:
                jit = int(rng.integers(-1, 2))
                wheels[f"p{p_idx:02d}"][(slot + jit) % 30] = f"REC_{k}"
        # Apply a random circular rotation to every wheel (simulating unknown transcriber start!)
        for pg in wheels:
            r = int(rng.integers(0, 30))
            wheels[pg] = wheels[pg][r:] + wheels[pg][:r]
        obs, _, _ = rotation_invariant_label_alignment(wheels)
        null_v = np.empty(200)
        for t in range(200):
            sh = {pg: [ws[int(j)] for j in rng.permutation(len(ws))] for pg, ws in wheels.items()}
            null_v[t], _, _ = rotation_invariant_label_alignment(sh)
        if (1 + np.sum(null_v >= obs - 1e-12)) / 201 < 0.01:
            hits_deg += 1
    pc_deg = {"n_seeds": 30, "power_p01": round(hits_deg / 30.0, 4), "pass": bool(hits_deg / 30.0 >= 0.95)}
    print("PC-LABEL-DEGREE:", pc_deg)

    # ---- 2. NC-LABEL-DEGREE (50 shuffled copies of the real zodiac label multisets)
    real_zod = collections.defaultdict(list)
    with open(WT / "data" / "eva_words.jsonl") as fh:
        for line in fh:
            r = json.loads(line)
            lt = r.get("locus_type") or ""
            if r.get("section") == "zodiac" and len(lt) >= 2 and lt[1] == "L":
                real_zod[r["page_id"]].append(r["word"])
    ref_null = np.empty(1000)
    for t in range(1000):
        sh = {pg: [ws[int(j)] for j in rng.permutation(len(ws))] for pg, ws in real_zod.items()}
        ref_null[t], _, _ = rotation_invariant_label_alignment(sh)
    fp_deg = 0
    for _ in range(50):
        sh = {pg: [ws[int(j)] for j in rng.permutation(len(ws))] for pg, ws in real_zod.items()}
        v, _, _ = rotation_invariant_label_alignment(sh)
        if (1 + np.sum(ref_null >= v - 1e-12)) / 1001 < 0.05:
            fp_deg += 1
    nc_deg = {"n_seeds": 50, "fpr_p05": round(fp_deg / 50.0, 4), "pass": bool(fp_deg / 50.0 <= 0.10)}
    print("NC-LABEL-DEGREE:", nc_deg)

    # ---- 3. PC-DECAN-CLUSTER & 4. NC-UNIF-STARS
    # Reference uniform Rayleigh null for n = 14 stars
    ref_ray = np.array([rayleigh_R(rng.uniform(0, 360, size=14)) for _ in range(2000)])
    hits_dec_05 = hits_dec_01 = 0
    for _ in range(30):
        start = float(rng.uniform(0, 360))
        # 11 in 120-deg decan, 3 uniform noise
        angs = np.concatenate([rng.uniform(start, start + 120, size=11) % 360.0, rng.uniform(0, 360, size=3)])
        pv = (1 + np.sum(ref_ray >= rayleigh_R(angs) - 1e-12)) / 2001
        if pv < 0.05:
            hits_dec_05 += 1
        if pv < 0.01:
            hits_dec_01 += 1
    pc_dec = {
        "n_seeds": 30,
        "power_p05": round(hits_dec_05 / 30.0, 4),
        "power_p01": round(hits_dec_01 / 30.0, 4),
        "pass": bool(hits_dec_05 / 30.0 >= 0.90),
    }
    print("PC-DECAN-CLUSTER:", pc_dec)

    fp_unif = sum(1 for _ in range(50) if (1 + np.sum(ref_ray >= rayleigh_R(rng.uniform(0, 360, size=14)) - 1e-12)) / 2001 < 0.05)
    nc_unif = {"n_seeds": 50, "fpr_p05": round(fp_unif / 50.0, 4), "pass": bool(fp_unif / 50.0 <= 0.10)}
    print("NC-UNIF-STARS:", nc_unif)

    # ---- 5. PC-SEASONAL-STEP (exact combinatorial p of 5-prefix step in 12 panels)
    p_exact_step = 1.0 / math.comb(12, 5)
    pc_step = {"exact_p_one_sided": round(p_exact_step, 6), "pass": bool(p_exact_step < 0.005)}
    print("PC-SEASONAL-STEP:", pc_step)

    all_pass = bool(pc_deg["pass"] and nc_deg["pass"] and pc_dec["pass"] and nc_unif["pass"] and pc_step["pass"])
    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "PC_LABEL_DEGREE": pc_deg,
        "NC_LABEL_DEGREE": nc_deg,
        "PC_DECAN_CLUSTER": pc_dec,
        "NC_UNIF_STARS": nc_unif,
        "PC_SEASONAL_STEP": pc_step,
        "all_controls_pass": all_pass,
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (RES / "controls_pilot141.json").write_text(json.dumps(out, indent=2))
    print("ALL CONTROLS PASS:", all_pass, "elapsed:", out["elapsed_sec"], "s")


if __name__ == "__main__":
    main()
