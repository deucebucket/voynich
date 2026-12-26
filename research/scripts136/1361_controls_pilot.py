#!/usr/bin/env python3
"""Round 136 Step 1: Blind Controls Pilot for f57v as a Key (#182).

Pilots:
  1) PC-ALPHA-ORDER: True historical sister alphabets (Greek upper vs Cyrillic, Latin upper vs Greek upper,
     Latin upper vs Cyrillic) aligned in traditional order vs 500 random order permutations
  2) PC-FREQ-ORDER: Italian (dante) letter frequencies aligned to Latin (bede) traditional a..z order vs 2,000 perms
  3) PC-SUBSEQ: 30 seeds of noisy 34-symbol sequence (50% ordered Ring-3 subsequence + 50% random distractors)
  4) NC-SHUF-RING: 50 random permutations of Ring-3 order on Arm 3 -> FPR <= 0.10
Does NOT score real f57v Ring 3 against Voynich/alphabets.
Writes results136/controls_pilot136.json.
"""
import collections
import json
import pathlib
import sys
import time
import numpy as np
from scipy.stats import spearmanr

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common136 as K  # noqa: E402
import common130 as C130  # noqa: E402

T0 = time.time()


def main():
    rng = np.random.default_rng(1362026)

    # ---- 1. PC-ALPHA-ORDER (True sister alphabets in traditional historical order!)
    alphs = K.load_ordered_alphabets()
    print(f"Loaded {len(alphs)} ordered scripts")
    sister_pairs = [
        ("greek_upper", "cyrillic"),
        ("latin_upper", "greek_upper"),
        ("latin_upper", "cyrillic"),
    ]
    reps_cache = {}
    for a, b in sister_pairs:
        for nm in (a, b):
            if nm not in reps_cache:
                # Use full traditional alphabet (up to 33 letters) so monotonic DP handles insertions (e.g. Cyrillic Б/Ж/Й)
                reps_cache[nm] = [C130.make_rep(mk) for _, mk in alphs[nm][:33]]

    pc_alpha = {}
    n_pass_alpha = 0
    for a, b in sister_pairs:
        M = K.dist_matrix_d_reg(reps_cache[a][:18], reps_cache[b])
        res_obs = K.best_circular_align_score(M)
        obs_c, obs_sim = res_obs[0], res_obs[3]
        n_perm = 500
        null_c = np.empty(n_perm)
        null_sim = np.empty(n_perm)
        for i in range(n_perm):
            Mp = M[rng.permutation(M.shape[0]), :]
            rp = K.best_circular_align_score(Mp)
            null_c[i], null_sim[i] = rp[0], rp[3]
        p_c = float((1 + np.sum(null_c <= obs_c + 1e-12)) / (n_perm + 1))
        p_sim = float((1 + np.sum(null_sim >= obs_sim - 1e-12)) / (n_perm + 1))
        ok = bool(p_sim < 0.01)
        if ok:
            n_pass_alpha += 1
        pc_alpha[f"{a}|{b}"] = {
            "sim_dp_obs": round(obs_sim, 4), "sim_dp_null_mean": round(float(null_sim.mean()), 4), "p_sim_dp": round(p_sim, 5),
            "contig_obs": round(obs_c, 4), "contig_null_mean": round(float(null_c.mean()), 4), "p_contig": round(p_c, 5),
            "pass": ok,
        }
    pc_alpha_pass = bool(n_pass_alpha >= 2)
    print("PC-ALPHA-ORDER:", pc_alpha, "pass:", pc_alpha_pass)

    # Negative control on Arm 1: 100 independent random permutations vs a 2,000-draw null -> FPR <= 0.10
    M_lg = K.dist_matrix_d_reg(reps_cache["latin_upper"][:18], reps_cache["greek_upper"])
    null_ref = np.array([K.best_circular_align_score(M_lg[rng.permutation(M_lg.shape[0]), :])[3] for _ in range(2000)])
    fpr_a1 = 0
    for _ in range(100):
        obs_r = K.best_circular_align_score(M_lg[rng.permutation(M_lg.shape[0]), :])[3]
        if (1 + np.sum(null_ref >= obs_r - 1e-12)) / 2001 < 0.05:
            fpr_a1 += 1
    nc_alpha = {"n_seeds": 100, "fpr_sim_dp": round(fpr_a1 / 100.0, 4), "pass": bool(fpr_a1 / 100.0 <= 0.10)}
    print("NC-ALPHA-SHUF:", nc_alpha)

    # ---- 2. PC-FREQ-ORDER (Italian dante vs Latin bede sqrt-frequency in traditional a..z order)
    c10 = json.load(open(K.MAIN_REPO / "data10" / "corpora10b.json"))["corpora"]
    def get_letter_freqs(key_sub, alphabet):
        k = next(kk for kk in c10 if key_sub in kk.lower())
        obj = c10[k]
        toks = obj["tokens"] if isinstance(obj, dict) else obj
        cnt = collections.Counter()
        for t in toks:
            w = t["w"] if isinstance(t, dict) else str(t)
            for ch in w.lower():
                if ch in alphabet:
                    cnt[ch] += 1
        tot = max(1, sum(cnt.values()))
        return np.array([cnt[ch] / tot for ch in alphabet], dtype=np.float64)

    lat_az = list("abcdefghiklmnopqrstuvxyz")  # 24-letter medieval Latin alphabet
    f_bede = get_letter_freqs("bede", lat_az)
    f_dante = get_letter_freqs("dante", lat_az)
    # Take 18-letter contiguous slice of Italian (rotated randomly on a circle!) vs full Latin alphabet order
    f_it18 = np.roll(f_dante[:18], -7)

    obs_rho = K.max_circ_freq_corr(f_it18, f_bede)
    n_pf = 2000
    null_rho = np.array([K.max_circ_freq_corr(rng.permutation(f_it18), f_bede) for _ in range(n_pf)])
    p_freq = float((1 + np.sum(null_rho >= obs_rho - 1e-12)) / (n_pf + 1))
    pc_freq = {
        "obs_max_r": round(obs_rho, 4),
        "null_mean": round(float(null_rho.mean()), 4),
        "p": round(p_freq, 5),
        "pass": bool(p_freq < 0.005),
    }
    print("PC-FREQ-ORDER:", pc_freq)

    # ---- 3. PC-SUBSEQ (30 seeds: noisy 34-symbol sequence with 50% ordered Ring-3 subsequence + 50% distractors)
    ring = K.SEQ18
    distractors = ["a", "e", "i", "n", "s", "q", "ch", "sh", "qo"]
    sig_sub = 0
    for s in range(30):
        rot = int(rng.integers(0, len(ring)))
        base = ring[rot:] + ring[:rot]
        if rng.random() < 0.5:
            base = list(reversed(base))
        # Keep 17 slots in order (wrapping), interleave 17 random distractors
        keep = [base[i % len(base)] for i in range(17)]
        seq = []
        ki = 0
        for pos in range(34):
            if ki < len(keep) and (pos % 2 == 0):
                seq.append(keep[ki]); ki += 1
            else:
                seq.append(distractors[int(rng.integers(0, len(distractors)))])
        pt = K.perm_test_circular_order(ring, seq, n_perm=300, seed=136300 + s)
        if min(pt["adj_undir"]["p"], pt["lcs_circ"]["p"]) < 0.01:
            sig_sub += 1
    pc_subseq = {
        "n_seeds": 30,
        "power_p01": round(sig_sub / 30.0, 4),
        "pass": bool(sig_sub / 30.0 >= 0.90),
    }
    print("PC-SUBSEQ:", pc_subseq)

    # ---- 4. NC-SHUF-RING (50 random shuffles of a 34-symbol margin-like sequence -> FPR <= 0.10)
    fpr_adj = fpr_lcs = 0
    for s in range(50):
        # Random multiset matching f66r's 34-symbol length drawn from Ring 3 + distractors
        pool = list(ring) + list(rng.choice(ring + distractors, size=16, replace=True))
        rng.shuffle(pool)
        pt = K.perm_test_circular_order(ring, pool, n_perm=300, seed=136500 + s)
        if pt["adj_undir"]["p"] < 0.05:
            fpr_adj += 1
        if pt["lcs_circ"]["p"] < 0.05:
            fpr_lcs += 1
    nc_shuf = {
        "n_seeds": 50,
        "fpr_adj_undir": round(fpr_adj / 50.0, 4),
        "fpr_lcs_circ": round(fpr_lcs / 50.0, 4),
        "pass": bool(fpr_adj / 50.0 <= 0.10 and fpr_lcs / 50.0 <= 0.10),
    }
    print("NC-SHUF-RING:", nc_shuf)

    all_pass = bool(pc_alpha_pass and nc_alpha["pass"] and pc_freq["pass"] and pc_subseq["pass"] and nc_shuf["pass"])
    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "PC_ALPHA_ORDER": {"pairs": pc_alpha, "pass": pc_alpha_pass},
        "NC_ALPHA_SHUF": nc_alpha,
        "PC_FREQ_ORDER": pc_freq,
        "PC_SUBSEQ": pc_subseq,
        "NC_SHUF_RING": nc_shuf,
        "all_controls_pass": all_pass,
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (K.RES / "controls_pilot136.json").write_text(json.dumps(out, indent=2))
    print("ALL CONTROLS PASS:", all_pass, "elapsed:", out["elapsed_sec"], "s")


if __name__ == "__main__":
    main()
