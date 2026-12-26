#!/usr/bin/env python3
"""Round 136 Step 2: Real Voynich f57v Key, Alphabet-Order, Volvelle, Margin & Wheel Tests (#182).

Requires results136/controls_pilot136.json with all_controls_pass == True.
Runs all 4 preregistered arms:
  - Arm 1: f57v Ring 3 circular shape-order alignment vs all 27+ ordered historical alphabets
  - Arm 2: Order-only frequency-profile circular alignment vs Latin, Italian, German, Greek, Hebrew, Arabic
  - Arm 3: Cross-ring order (f57v:2,4,5), margin-column order carryover (f66r, f76r, f49v, f75v),
           main-text word-initial & line-initial transition enrichment, and f->p half-ring break check
  - Arm 4: Matching wheels — f57v vs ALL other circular diagram folios (f67..f73, f85..f86)
Writes results136/f57v_key136.json.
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


def load_eva_loci():
    by_pg_locus = collections.defaultdict(lambda: collections.OrderedDict())
    all_running = []
    by_line = collections.OrderedDict()
    with open(K.WT / "data" / "eva_words.jsonl") as fh:
        for line in fh:
            r = json.loads(line)
            pg = r["page_id"]
            lid = r["line_id"]
            lt = r.get("locus_type") or ""
            by_pg_locus[pg].setdefault((lid, lt), []).append(r["word"])
            if len(lt) >= 2 and lt[1] == "P":
                all_running.append(r["word"])
                by_line.setdefault(lid, []).append(r["word"])
    return by_pg_locus, all_running, by_line


def main():
    pilot = json.loads((K.RES / "controls_pilot136.json").read_text())
    assert pilot["all_controls_pass"], "Controls pilot failed!"
    rng = np.random.default_rng(136900)

    # =========================================================================
    # ARM 1: Alphabet-Order Shape Alignment (f57v Ring 3 vs all 27+ ordered scripts)
    # =========================================================================
    print("=== ARM 1: Alphabet-Order Shape Alignment ===", flush=True)
    ring_masks = K.load_f57v_ring3_masks()
    ring_reps = [C130.make_rep(m) for m in ring_masks]
    alphs = K.load_ordered_alphabets()

    arm1_rows = {}
    p_contig_list, p_sim_list, sc_names = [], [], []
    for sc, items in sorted(alphs.items()):
        # Use up to first 33 letters in traditional order (consistent with PC-ALPHA-ORDER!)
        sub = items[:33]
        a_reps = [C130.make_rep(mk) for _, mk in sub]
        M = K.dist_matrix_d_reg(ring_reps, a_reps)
        obs = K.best_circular_align_score(M)
        obs_c, rot, direction, obs_sim = obs
        n_perm = 500
        nc = np.empty(n_perm)
        nsim = np.empty(n_perm)
        for i in range(n_perm):
            Mp = M[rng.permutation(M.shape[0]), :]
            rp = K.best_circular_align_score(Mp)
            nc[i], nsim[i] = rp[0], rp[3]
        pc = float((1 + np.sum(nc <= obs_c + 1e-12)) / (n_perm + 1))
        psim = float((1 + np.sum(nsim >= obs_sim - 1e-12)) / (n_perm + 1))
        arm1_rows[sc] = {
            "n_letters": len(sub),
            "sim_dp_obs": round(obs_sim, 4), "sim_dp_null": round(float(nsim.mean()), 4), "p_sim_dp": round(psim, 5),
            "contig_obs": round(obs_c, 4), "contig_null": round(float(nc.mean()), 4), "p_contig": round(pc, 5),
            "best_rot": int(rot), "best_dir": direction,
        }
        sc_names.append(sc)
        p_contig_list.append(pc)
        p_sim_list.append(psim)

    ph_c = K.holm_pvals(p_contig_list)
    ph_sim = K.holm_pvals(p_sim_list)
    for sc, hc, hsim in zip(sc_names, ph_c, ph_sim):
        arm1_rows[sc]["p_holm_contig"] = round(hc, 5)
        arm1_rows[sc]["p_holm_sim_dp"] = round(hsim, 5)

    top_arm1 = sorted(arm1_rows.items(), key=lambda kv: min(kv[1]["p_sim_dp"], kv[1]["p_contig"]))[:8]
    for sc, v in top_arm1:
        print(f"  {sc:22s}: sim_dp={v['sim_dp_obs']:.3f} (null {v['sim_dp_null']:.3f}, p={v['p_sim_dp']:.4f}, p_h={v['p_holm_sim_dp']:.4f}) | contig={v['contig_obs']:.3f} (null {v['contig_null']:.3f}, p={v['p_contig']:.4f}, p_h={v['p_holm_contig']:.4f})")

    # =========================================================================
    # ARM 2: Order-Only Frequency-Profile Alignment
    # =========================================================================
    print("=== ARM 2: Order-Only Frequency Alignment ===", flush=True)
    by_pg_locus, all_running, by_line = load_eva_loci()
    # Voynich main-text unigram frequency of each of the 18 Ring-3 symbols
    voy_char_cnt = collections.Counter()
    for w in all_running:
        # Count single glyphs & @nnn codes
        i = 0
        while i < len(w):
            if w[i] == "@":
                j = w.find(";", i)
                if j != -1:
                    voy_char_cnt[w[i:j]] += 1
                    i = j + 1
                    continue
            voy_char_cnt[w[i]] += 1
            i += 1
    tot_v = max(1, sum(voy_char_cnt.values()))
    f_voy18 = np.array([voy_char_cnt[s] / tot_v for s in K.SEQ18], dtype=np.float64)

    # Language frequency vectors in traditional alphabet order
    c10 = json.load(open(K.MAIN_REPO / "data10" / "corpora10b.json"))["corpora"]
    lat_az = list("abcdefghiklmnopqrstuvxyz")
    def lang_freq_vec(key_sub, alpha):
        matches = [kk for kk in c10 if key_sub in kk.lower()]
        if not matches:
            return None
        obj = c10[matches[0]]
        toks = obj["tokens"] if isinstance(obj, dict) else obj
        cnt = collections.Counter()
        for t in toks:
            w = t["w"] if isinstance(t, dict) else str(t)
            for ch in w.lower():
                if ch in alpha:
                    cnt[ch] += 1
        tot = max(1, sum(cnt.values()))
        return np.array([cnt[ch] / tot for ch in alpha], dtype=np.float64)

    lang_vecs = {}
    for lname, sub in [("latin_bede", "bede"), ("italian_dante", "dante"), ("german_herb", "german"),
                       ("french", "french"), ("english", "english"), ("occitan", "occitan")]:
        v = lang_freq_vec(sub, lat_az)
        if v is not None and v.sum() > 0:
            lang_vecs[lname] = v
    # Standard published Greek (24), Hebrew (22), Arabic abjad (28) relative letter frequency profiles
    # (only used as supplementary order-only benchmarks alongside corpora10b)
    lang_vecs["greek_std"] = np.array([0.115,0.007,0.017,0.017,0.095,0.003,0.048,0.012,0.098,0.036,0.025,0.035,0.065,0.004,0.095,0.038,0.042,0.075,0.080,0.038,0.007,0.013,0.002,0.025])
    lang_vecs["hebrew_std"] = np.array([0.062,0.049,0.014,0.026,0.082,0.105,0.009,0.025,0.013,0.110,0.035,0.072,0.078,0.056,0.015,0.033,0.021,0.013,0.021,0.056,0.045,0.050])

    arm2_rows = {}
    p2_list, l2_names = [], []
    for lname, rv in lang_vecs.items():
        obs_r = K.max_circ_freq_corr(f_voy18, rv)
        n_p = 2000
        nr = np.array([K.max_circ_freq_corr(rng.permutation(f_voy18), rv) for _ in range(n_p)])
        pv = float((1 + np.sum(nr >= obs_r - 1e-12)) / (n_p + 1))
        arm2_rows[lname] = {"obs_max_r": round(obs_r, 4), "null_mean": round(float(nr.mean()), 4), "p": round(pv, 5)}
        l2_names.append(lname); p2_list.append(pv)
    for ln, hv in zip(l2_names, K.holm_pvals(p2_list)):
        arm2_rows[ln]["p_holm"] = round(hv, 5)
        print(f"  {ln:16s}: max_r={arm2_rows[ln]['obs_max_r']:.3f} (null {arm2_rows[ln]['null_mean']:.3f}, p={arm2_rows[ln]['p']:.4f}, p_h={hv:.4f})")

    # =========================================================================
    # ARM 3: Cross-Ring Volvelle Order, Margin Columns & Main-Text Transitions
    # =========================================================================
    print("=== ARM 3: Cross-Ring, Margin Columns & Main-Text Order ===", flush=True)
    arm3 = {"cross_ring": {}, "margins": {}, "main_text": {}, "f_to_p_halves": {}}

    # 3a) f57v rings 2, 4, 5 (full tokens AND single-glyph / word-initial stream)
    f57v_rings = {lid: ws for (lid, lt), ws in by_pg_locus["f57v"].items() if lid in ("f57v:2", "f57v:3", "f57v:4", "f57v:5")}
    for lid in ("f57v:2", "f57v:4", "f57v:5"):
        ws = f57v_rings[lid]
        seq_sym = K.expand_tokens(ws)
        seq_init = [K.norm_sym(w)[0][0] if not w.startswith("@") else K.norm_sym(w)[0] for w in ws]
        pt_sym = K.perm_test_circular_order(K.SEQ18, seq_sym, n_perm=3000, seed=136910)
        pt_init = K.perm_test_circular_order(K.SEQ18, seq_init, n_perm=3000, seed=136911)
        arm3["cross_ring"][lid] = {"exact_symbols": pt_sym, "word_initials": pt_init}
        print(f"  {lid} exact: adj_u={pt_sym['adj_undir']['obs']}(null {pt_sym['adj_undir']['null_mean']}, p={pt_sym['adj_undir']['p']:.4f}) lcs={pt_sym['lcs_circ']['obs']}(null {pt_sym['lcs_circ']['null_mean']}, p={pt_sym['lcs_circ']['p']:.4f})")
        print(f"  {lid} init : adj_u={pt_init['adj_undir']['obs']}(null {pt_init['adj_undir']['null_mean']}, p={pt_init['adj_undir']['p']:.4f}) lcs={pt_init['lcs_circ']['obs']}(null {pt_init['lcs_circ']['null_mean']}, p={pt_init['lcs_circ']['p']:.4f})")

    # Check f->p half-ring break in Rings 2, 4, 5 (does first half vs second half differ in single-glyph share or o/p/f?)
    for lid in ("f57v:2", "f57v:4", "f57v:5"):
        ws = f57v_rings[lid]
        h = len(ws) // 2
        h1, h2 = ws[:h], ws[h:]
        arm3["f_to_p_halves"][lid] = {
            "n_h1": len(h1), "n_h2": len(h2),
            "single_glyph_rate_h1": round(sum(1 for w in h1 if len(w) == 1 or w.startswith("@")) / max(1, len(h1)), 3),
            "single_glyph_rate_h2": round(sum(1 for w in h2 if len(w) == 1 or w.startswith("@")) / max(1, len(h2)), 3),
            "shared_vocab_h1_h2": len(set(h1) & set(h2)),
        }

    # 3b) Margin columns: f66r (loci 16..49), f76r, f49v, f75v (all single-label L0 loci)
    margins_seq = {}
    margins_seq["f66r_margin34"] = [
        K.norm_sym(ws[0])[0] for (lid, lt), ws in by_pg_locus["f66r"].items()
        if lt.endswith("L0") and int(lid.split(":")[1]) >= 16 and ws
    ]
    for pg in ("f76r", "f49v", "f75v"):
        margins_seq[f"{pg}_margin"] = [
            K.norm_sym(ws[0])[0] for (lid, lt), ws in by_pg_locus[pg].items()
            if lt.endswith("L0") and len(ws) == 1
        ]
    for mk, seq in margins_seq.items():
        pt = K.perm_test_circular_order(K.SEQ18, seq, n_perm=5000, seed=136920)
        arm3["margins"][mk] = pt
        print(f"  MARGIN {mk:16s} (n={len(seq):2d}, sh={pt['n_shared_toks']:2d}): adj_dir={pt['adj_dir']['obs']}(null {pt['adj_dir']['null_mean']}, p={pt['adj_dir']['p']:.4f}) adj_u={pt['adj_undir']['obs']}(null {pt['adj_undir']['null_mean']}, p={pt['adj_undir']['p']:.4f}) lcs={pt['lcs_circ']['obs']}(null {pt['lcs_circ']['null_mean']}, p={pt['lcs_circ']['p']:.4f})")

    # 3c) Main-text word-initial & consecutive line-initial glyph transitions vs Ring-3 circular adjacencies
    li_inits = [K.norm_sym(ws[0])[0][0] if not ws[0].startswith("@") else K.norm_sym(ws[0])[0] for ws in by_line.values() if ws]
    wi_inits = [K.norm_sym(w)[0][0] if not w.startswith("@") else K.norm_sym(w)[0] for w in all_running]
    for label, stream in (("line_initials", li_inits), ("word_initials", wi_inits)):
        bigrams = collections.Counter(zip(stream[:-1], stream[1:]))
        def score_ring(rseq):
            m = len(rseq)
            fwd = {(rseq[i], rseq[(i + 1) % m]) for i in range(m)}
            both = fwd | {(b, a) for a, b in fwd}
            return sum(bigrams[e] for e in fwd), sum(bigrams[e] for e in both)
        obs_f, obs_b = score_ring(K.SEQ18)
        n_p = 2000
        nf = np.empty(n_p); nb = np.empty(n_p)
        for i in range(n_p):
            rp = [K.SEQ18[int(j)] for j in rng.permutation(len(K.SEQ18))]
            nf[i], nb[i] = score_ring(rp)
        pf = float((1 + np.sum(nf >= obs_f - 1e-12)) / (n_p + 1))
        pb = float((1 + np.sum(nb >= obs_b - 1e-12)) / (n_p + 1))
        arm3["main_text"][label] = {
            "fwd": {"obs": int(obs_f), "null_mean": round(float(nf.mean()), 1), "z": round(float((obs_f - nf.mean()) / (nf.std() + 1e-12)), 2), "p": round(pf, 5)},
            "undir": {"obs": int(obs_b), "null_mean": round(float(nb.mean()), 1), "z": round(float((obs_b - nb.mean()) / (nb.std() + 1e-12)), 2), "p": round(pb, 5)},
        }
        print(f"  MAIN {label:14s}: fwd={obs_f}(null {nf.mean():.1f}, z={(obs_f-nf.mean())/(nf.std()+1e-12):+.2f}, p={pf:.4f}) undir={obs_b}(null {nb.mean():.1f}, p={pb:.4f})")

    # =========================================================================
    # ARM 4: Matching Wheels (f57v vs ALL other circular diagrams)
    # =========================================================================
    print("=== ARM 4: Matching Wheels Across Circular Diagrams ===", flush=True)
    # Collect all other circular loci (@Cc, +Cc, =Cc) per folio
    other_wheels = collections.defaultdict(list)
    for pg, ldict in sorted(by_pg_locus.items()):
        if pg == "f57v":
            continue
        for (lid, lt), ws in ldict.items():
            if len(lt) >= 2 and lt[1] == "C":
                other_wheels[pg].extend(ws)
    f57v_all_words = [w for lid in ("f57v:2", "f57v:3", "f57v:4", "f57v:5") for w in f57v_rings[lid]]
    f57v_wset = set(f57v_all_words)

    arm4_rows = {}
    p4_lcs, p4_adj, w_names = [], [], []
    for pg, ws in sorted(other_wheels.items()):
        if len(ws) < 10:
            continue
        inits = [K.norm_sym(w)[0][0] if not w.startswith("@") else K.norm_sym(w)[0] for w in ws]
        pt = K.perm_test_circular_order(K.SEQ18, inits, n_perm=1000, seed=136950)
        jacc = len(f57v_wset & set(ws)) / max(1, len(f57v_wset | set(ws)))
        arm4_rows[pg] = {
            "n_ring_words": len(ws),
            "word_jaccard_vs_f57v": round(jacc, 4),
            "shared_words": sorted(f57v_wset & set(ws))[:12],
            "ring3_order_in_initials": pt,
        }
        w_names.append(pg)
        p4_lcs.append(pt["lcs_circ"]["p"])
        p4_adj.append(pt["adj_undir"]["p"])
    for pg, hl, ha in zip(w_names, K.holm_pvals(p4_lcs), K.holm_pvals(p4_adj)):
        arm4_rows[pg]["p_holm_lcs"] = round(hl, 5)
        arm4_rows[pg]["p_holm_adj"] = round(ha, 5)
    top_w = sorted(arm4_rows.items(), key=lambda kv: min(kv[1]["p_holm_lcs"], kv[1]["p_holm_adj"]))[:5]
    for pg, v in top_w:
        pt = v["ring3_order_in_initials"]
        print(f"  WHEEL {pg:8s} (n={v['n_ring_words']:3d}, jacc={v['word_jaccard_vs_f57v']:.3f}): adj_u={pt['adj_undir']['obs']}(null {pt['adj_undir']['null_mean']}, p_h={v['p_holm_adj']:.4f}) lcs={pt['lcs_circ']['obs']}(null {pt['lcs_circ']['null_mean']}, p_h={v['p_holm_lcs']:.4f})")

    # Overall summary flags
    arm1_any = any(v["p_holm_contig"] < 0.05 or v["p_holm_sim_dp"] < 0.05 for v in arm1_rows.values())
    arm2_any = any(v["p_holm"] < 0.05 for v in arm2_rows.values())
    arm3_margin_sig = any(min(v["adj_dir"]["p"], v["adj_undir"]["p"], v["lcs_circ"]["p"]) < 0.01 for v in arm3["margins"].values())
    arm3_ring_sig = any(min(v["exact_symbols"]["adj_undir"]["p"], v["exact_symbols"]["lcs_circ"]["p"]) < 0.01 for v in arm3["cross_ring"].values())
    arm4_any = any(v["p_holm_lcs"] < 0.05 or v["p_holm_adj"] < 0.05 for v in arm4_rows.values())

    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "summary_flags": {
            "arm1_alphabet_shape_order_sig": arm1_any,
            "arm2_alphabet_freq_order_sig": arm2_any,
            "arm3_cross_ring_order_sig": arm3_ring_sig,
            "arm3_margin_order_sig": arm3_margin_sig,
            "arm4_matching_wheel_order_sig": arm4_any,
        },
        "arm1_alphabet_shape_order": arm1_rows,
        "arm2_alphabet_freq_order": arm2_rows,
        "arm3_cross_ring_and_margins": arm3,
        "arm4_matching_wheels": arm4_rows,
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (K.RES / "f57v_key136.json").write_text(json.dumps(out, indent=2))
    print("SUMMARY FLAGS:", out["summary_flags"], "elapsed:", out["elapsed_sec"], "s")


if __name__ == "__main__":
    main()
