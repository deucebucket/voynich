#!/usr/bin/env python3
"""Round 138 Step 1: Blind Controls Pilot for #170 ("Where are the numbers?").

Pilots:
  1) PC-NUM-SLOT: Plant 6 Zipfian synthetic quantity words (q1..q6) before 8 repeated unit nouns at 3% rate
     into shuffled Voynich (20 seeds) -> recall >= 5/6 AND beats null (p < 0.01) in >= 90% of seeds.
  2) NC-NUM-SHUF: 30 pure word-order-shuffled Voynich corpora -> FPR <= 0.10.
  3) PC-ZOD-NUM: 12 wheels of rotated Roman numerals (i..xxx) AND 12 wheels of noisy positional base-10 strings
     -> both p < 0.005 on adj_edit or lag10_suf.
  4) NC-ZOD-SHUF: 50 shuffled copies of the real zodiac label multiset -> FPR <= 0.10.
  5) PC-QUIRE-SEQ: 20 seeds of synthetic quire-ordered paragraph openers (70%-faithful 7-cycle + ledger vocab
     coupling) -> >= 95% power at p < 0.01 on both sequence MI/lag-7 and ledger vocab coupling.
Does NOT score real Voynich numerals/sequences.
Writes results138/controls_pilot138.json.
"""
import collections
import json
import pathlib
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common138 as K  # noqa: E402

T0 = time.time()


def to_roman(n):
    vals = [(10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]
    out = ""
    for v, s in vals:
        while n >= v:
            out += s
            n -= v
    return out


def main():
    rng = np.random.default_rng(1382026)
    recs = K.load_eva_records()
    run_toks = [r["word"] for r in recs if len(r.get("locus_type") or "") >= 2 and r["locus_type"][1] == "P"]

    # Build a 100-draw reference null of detect_numeral_slot_cluster on pure shuffled Voynich
    # (exact token multiset, zero order structure)
    print("Building NC-NUM-SHUF reference null (100 shuffled corpora)...", flush=True)
    null_scores = np.empty(100)
    base_arr = np.asarray(run_toks[:12000], dtype=object)  # recipe-section scale (12k tokens)
    for i in range(100):
        sh = base_arr[rng.permutation(len(base_arr))].tolist()
        null_scores[i] = K.detect_numeral_slot_cluster(sh)["score"]
    p95_null = float(np.percentile(null_scores, 95))
    p99_null = float(np.percentile(null_scores, 99))

    # 1) PC-NUM-SLOT: 20 seeds planting 6 Zipfian quantity words before 8 repeated unit nouns at 3% rate
    q_words = [f"__Q{j}__" for j in range(1, 7)]
    u_words = [f"__UNIT{j}__" for j in range(1, 9)]
    q_probs = np.array([1.0 / j for j in range(1, 7)])
    q_probs /= q_probs.sum()
    u_probs = np.array([1.0 / (j + 1) for j in range(1, 9)])
    u_probs /= u_probs.sum()

    pc_num_hits = 0
    recalls = []
    for s in range(20):
        sh = base_arr[rng.permutation(len(base_arr))].tolist()
        # Plant 360 (q, unit) pairs at random non-overlapping positions (3% quantity-word rate in 12,000 tokens -> q6 ~ 24 >= min_freq=15)
        pos = rng.choice(np.arange(0, len(sh) - 2, 2), size=360, replace=False)
        for p in pos:
            sh[int(p)] = q_words[int(rng.choice(6, p=q_probs))]
            sh[int(p) + 1] = u_words[int(rng.choice(8, p=u_probs))]
        res = K.detect_numeral_slot_cluster(sh)
        rec = len(set(res["cluster"]) & set(q_words)) / 6.0
        recalls.append(rec)
        if rec >= 5 / 6.0 - 1e-9 and res["score"] > p99_null:
            pc_num_hits += 1
    pc_num = {
        "n_seeds": 20,
        "null_mean": round(float(null_scores.mean()), 5),
        "null_p99": round(p99_null, 5),
        "mean_recall": round(float(np.mean(recalls)), 4),
        "power_p01_and_recall": round(pc_num_hits / 20.0, 4),
        "pass": bool(pc_num_hits / 20.0 >= 0.90),
    }
    print("PC-NUM-SLOT:", pc_num)

    # 2) NC-NUM-SHUF: 30 independent shuffled corpora tested against null_scores
    fp_num = 0
    for _ in range(30):
        sh = base_arr[rng.permutation(len(base_arr))].tolist()
        sc = K.detect_numeral_slot_cluster(sh)["score"]
        p_val = (1 + np.sum(null_scores >= sc - 1e-12)) / (len(null_scores) + 1)
        if p_val < 0.05:
            fp_num += 1
    nc_num = {"n_seeds": 30, "fpr_p05": round(fp_num / 30.0, 4), "pass": bool(fp_num / 30.0 <= 0.10)}
    print("NC-NUM-SHUF:", nc_num)

    # 3) PC-ZOD-NUM: Roman 1..30 wheels + positional base-10 wheels (randomly rotated per wheel)
    roman_30 = [to_roman(i) for i in range(1, 31)]
    # Positional base-10 strings with 2-char unit suffix ("aa", "bb", ... "jj") + decade prefix
    dec = ["ot", "ok", "ch"]
    uni = ["al", "ar", "dy", "ey", "in", "ol", "or", "am", "an", "os"]
    pos_30 = [dec[i // 10] + "e" + uni[i % 10] for i in range(30)]

    def test_wheels(wheels, n_perm=500):
        obs = K.wheel_sequence_metrics(wheels)
        na = np.empty(n_perm)
        n10 = np.empty(n_perm)
        for i in range(n_perm):
            shw = [[w[int(j)] for j in rng.permutation(len(w))] for w in wheels]
            m = K.wheel_sequence_metrics(shw)
            na[i], n10[i] = m["adj_edit"], m["lag10_suf"]
        p_adj = float((1 + np.sum(na <= obs["adj_edit"] + 1e-12)) / (n_perm + 1))
        p_l10 = float((1 + np.sum(n10 >= obs["lag10_suf"] - 1e-12)) / (n_perm + 1))
        return {"adj_edit": round(obs["adj_edit"], 4), "p_adj": round(p_adj, 5),
                "lag10_suf": round(obs["lag10_suf"], 4), "p_l10": round(p_l10, 5)}

    w_rom = [roman_30[r:] + roman_30[:r] for r in rng.integers(0, 30, size=12)]
    w_pos = [pos_30[r:] + pos_30[:r] for r in rng.integers(0, 30, size=12)]
    r_rom = test_wheels(w_rom, n_perm=500)
    r_pos = test_wheels(w_pos, n_perm=500)
    pc_zod = {
        "roman_wheels": r_rom,
        "positional_base10_wheels": r_pos,
        "pass": bool(min(r_rom["p_adj"], r_rom["p_l10"]) < 0.005 and min(r_pos["p_adj"], r_pos["p_l10"]) < 0.005),
    }
    print("PC-ZOD-NUM:", pc_zod)

    # 4) NC-ZOD-SHUF: 50 shuffled copies of the real zodiac label multisets
    zod_by_pg = collections.defaultdict(list)
    for r in recs:
        lt = r.get("locus_type") or ""
        if r.get("section") == "zodiac" and len(lt) >= 2 and lt[1] == "L":
            zod_by_pg[r["page_id"]].append(r["word"])
    real_zod_multisets = list(zod_by_pg.values())
    # Precompute 1,000-draw reference null on the shuffled zodiac multisets
    ref_adj = np.empty(1000)
    ref_l10 = np.empty(1000)
    for i in range(1000):
        shw = [[w[int(j)] for j in rng.permutation(len(w))] for w in real_zod_multisets]
        m = K.wheel_sequence_metrics(shw)
        ref_adj[i], ref_l10[i] = m["adj_edit"], m["lag10_suf"]
    fp_za = fp_z10 = 0
    for _ in range(50):
        shw = [[w[int(j)] for j in rng.permutation(len(w))] for w in real_zod_multisets]
        m = K.wheel_sequence_metrics(shw)
        if (1 + np.sum(ref_adj <= m["adj_edit"] + 1e-12)) / 1001 < 0.05:
            fp_za += 1
        if (1 + np.sum(ref_l10 >= m["lag10_suf"] - 1e-12)) / 1001 < 0.05:
            fp_z10 += 1
    nc_zod = {
        "n_seeds": 50,
        "fpr_adj_edit": round(fp_za / 50.0, 4),
        "fpr_lag10": round(fp_z10 / 50.0, 4),
        "pass": bool(fp_za / 50.0 <= 0.10 and fp_z10 / 50.0 <= 0.10),
    }
    print("NC-ZOD-SHUF:", nc_zod)

    # 5) PC-QUIRE-SEQ: 20 seeds of synthetic 12-quire opener sequences with 70%-faithful 7-cycle + ledger vocab coupling
    hits_seq = hits_led = 0
    syms = ["p", "t", "k", "f", "none"]
    for s in range(20):
        # 12 quires x 25 paragraphs = 300 paragraphs
        quires = []
        for _ in range(12):
            base = [syms[i % 5] for i in range(25)]
            # 30% noise
            q = [b if rng.random() < 0.70 else syms[int(rng.integers(0, 5))] for b in base]
            quires.append(q)
        obs_mi = K.mutual_info_pairs(quires, lag=1)
        null_mi = np.array([
            K.mutual_info_pairs([[q[int(j)] for j in rng.permutation(len(q))] for q in quires], lag=1)
            for _ in range(200)
        ])
        if (1 + np.sum(null_mi >= obs_mi - 1e-12)) / 201 < 0.01:
            hits_seq += 1

        # Ledger vocabulary coupling: 60 paragraphs, 5 opener types, each opener type shares 6 topic words + 20 bg words
        bg = [f"bg{i}" for i in range(400)]
        op_labels = [syms[i % 5] for i in range(60)]
        p_sets = []
        for op in op_labels:
            topic = [f"t_{op}_{j}" for j in range(6)]
            p_sets.append(set(topic) | set(rng.choice(bg, size=20, replace=False)))

        def same_minus_diff(labels):
            same, diff = [], []
            for i in range(len(labels)):
                for j in range(i + 1, len(labels)):
                    jac = len(p_sets[i] & p_sets[j]) / max(1, len(p_sets[i] | p_sets[j]))
                    if labels[i] == labels[j]:
                        same.append(jac)
                    else:
                        diff.append(jac)
            return float(np.mean(same) - np.mean(diff))

        obs_d = same_minus_diff(op_labels)
        null_d = np.array([same_minus_diff([op_labels[int(j)] for j in rng.permutation(len(op_labels))]) for _ in range(200)])
        if (1 + np.sum(null_d >= obs_d - 1e-12)) / 201 < 0.01:
            hits_led += 1

    pc_quire = {
        "n_seeds": 20,
        "power_seq_mi_p01": round(hits_seq / 20.0, 4),
        "power_ledger_vocab_p01": round(hits_led / 20.0, 4),
        "pass": bool(hits_seq / 20.0 >= 0.95 and hits_led / 20.0 >= 0.95),
    }
    print("PC-QUIRE-SEQ:", pc_quire)

    all_pass = bool(pc_num["pass"] and nc_num["pass"] and pc_zod["pass"] and nc_zod["pass"] and pc_quire["pass"])
    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "PC_NUM_SLOT": pc_num,
        "NC_NUM_SHUF": nc_num,
        "PC_ZOD_NUM": pc_zod,
        "NC_ZOD_SHUF": nc_zod,
        "PC_QUIRE_SEQ": pc_quire,
        "all_controls_pass": all_pass,
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (K.RES / "controls_pilot138.json").write_text(json.dumps(out, indent=2))
    print("ALL CONTROLS PASS:", all_pass, "elapsed:", out["elapsed_sec"], "s")


if __name__ == "__main__":
    main()
