#!/usr/bin/env python3
"""Round 140 Step 2: Real Voynich #92 Evaluation.

Requires results140/controls_pilot140.json with all_controls_pass == True.
Runs:
  - Arm 1: Bench gallows compositionality (cth/ckh/cph/cfh vs ch & G, odd->even held-out convex blend)
           AND composition order (inside cGh vs before Gch vs alone G, ch) across all 4 gallows (t, k, p, f)
  - Arm 2: Tokenizer sensitivity check (fusing cph/cfh vs legacy split on h1, h2, h1-h2, word length)
  - Arm 3: Complete raw-ZL split-gallows ("bridge") inventory (@132/@133/@155/@196): paragraph-start rate,
           post-bridge -y ending enrichment, and enclosed-token attestation
  - Arm 4: dain/daiin and all 10 frequent -in/-iin minimal pairs under PPMI (left, right) word-context cosine
           vs 3,000 frequency-matched unrelated Voynich word pairs
Writes results140/bench_and_split_gallows140.json.
"""
import collections
import json
import math
import pathlib
import re
import sys
import time
import numpy as np
from scipy.stats import binomtest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common140 as K  # noqa: E402

T0 = time.time()


def entropy_h1_h2(unit_lists):
    u_cnt = collections.Counter()
    bi_cnt = collections.Counter()
    tot_u = tot_bi = 0
    for us in unit_lists:
        seq = ["<BOS>"] + us + ["<EOS>"]
        for u in us:
            u_cnt[u] += 1; tot_u += 1
        for a, b in zip(seq[:-1], seq[1:]):
            bi_cnt[(a, b)] += 1; tot_bi += 1
    h1 = -sum((c / tot_u) * math.log2(c / tot_u) for c in u_cnt.values())
    # Conditional H2 = H(X_t | X_{t-1}) over internal + boundary bigrams
    a_tot = collections.Counter()
    for (a, _), c in bi_cnt.items():
        a_tot[a] += c
    h2 = -sum((c / tot_bi) * math.log2(c / a_tot[a]) for (a, _), c in bi_cnt.items())
    return {
        "n_words": len(unit_lists),
        "n_units": tot_u,
        "mean_units_per_word": round(tot_u / max(1, len(unit_lists)), 4),
        "h1_bits": round(h1, 4),
        "h2_cond_bits": round(h2, 4),
        "mi_h1_minus_h2": round(h1 - h2, 4),
        "cph_count": int(u_cnt["cph"]),
        "cfh_count": int(u_cnt["cfh"]),
    }


def main():
    pilot = json.loads((K.RES / "controls_pilot140.json").read_text())
    assert pilot["all_controls_pass"], "Controls pilot failed!"

    recs = []
    with open(K.WT / "data" / "eva_words.jsonl") as fh:
        for line in fh:
            recs.append(json.loads(line))
    run_recs = [r for r in recs if len(r.get("locus_type") or "") >= 2 and r["locus_type"][1] == "P"]

    # Tokenize running words (full with cph/cfh, plus odd/even page split for held-out convex blend!)
    pages_ordered = sorted({r["page_id"] for r in run_recs})
    even_pages = {p for i, p in enumerate(pages_ordered) if i % 2 == 0}

    words_all = [r["word"] for r in run_recs]
    units_full = [K.tokenize_voy_word(w, K.VOY_MULTI_FULL) for w in words_all]
    units_legacy = [K.tokenize_voy_word(w, K.VOY_MULTI_LEGACY) for w in words_all]
    units_odd = [u for r, u in zip(run_recs, units_full) if r["page_id"] not in even_pages]
    units_even = [u for r, u in zip(run_recs, units_full) if r["page_id"] in even_pages]

    # =========================================================================
    # ARM 1: Bench Gallows Compositionality (cGh) & Order (cGh vs Gch vs G/ch)
    # =========================================================================
    print("=== ARM 1: Bench Gallows Compositionality & Order ===", flush=True)
    L_all, R_all, pos_all = K.collect_unit_lr_contexts(units_full)
    L_odd, R_odd, _ = K.collect_unit_lr_contexts(units_odd)
    L_ev, R_ev, _ = K.collect_unit_lr_contexts(units_even)

    pre_bench = [("t", "ch"), ("k", "ch"), ("p", "ch"), ("f", "ch")]
    L_pb, R_pb, pos_pb = K.collect_bigram_lr_contexts(units_full, pre_bench)
    unrel_u = ["d", "l", "r", "s", "o", "y", "e", "a", "q", "sh"]
    ctx_vocab = sorted({k for d in (L_all, R_all) for u in list(d.keys()) for k in d[u].keys()} | {"<BOS>", "<EOS>"})
    # Keep top 25 context units for sharp JSD
    top_ctx = [k for k, _ in collections.Counter(u for us in units_full for u in us).most_common(23)] + ["<BOS>", "<EOS>"]

    def dict_to_prob(d):
        v = np.array([d.get(k, 0.0) + 0.5 for k in top_ctx], dtype=np.float64)
        return v / v.sum()

    def fit_blend_heldout(target_u, part_a, part_b, D_odd, D_ev):
        pa_o, pb_o, pt_o = dict_to_prob(D_odd[part_a]), dict_to_prob(D_odd[part_b]), dict_to_prob(D_odd[target_u])
        best_a, best_j = 0.5, 9.0
        for a in np.linspace(0.0, 1.0, 41):
            j = K.jsd_vec_bits(pt_o, a * pa_o + (1.0 - a) * pb_o)
            if j < best_j:
                best_j = j; best_a = float(a)
        pa_e, pb_e, pt_e = dict_to_prob(D_ev[part_a]), dict_to_prob(D_ev[part_b]), dict_to_prob(D_ev[target_u])
        j_blend_ev = K.jsd_vec_bits(pt_e, best_a * pa_e + (1.0 - best_a) * pb_e)
        j_a_ev = K.jsd_vec_bits(pt_e, pa_e)
        j_b_ev = K.jsd_vec_bits(pt_e, pb_e)
        j_unrel_ev = [K.jsd_vec_bits(pt_e, dict_to_prob(D_ev[u])) for u in unrel_u]
        return {
            "alpha_ch_fit_odd": round(best_a, 3),
            "jsd_ev_to_ch": round(j_a_ev, 4),
            "jsd_ev_to_G": round(j_b_ev, 4),
            "jsd_ev_blend": round(j_blend_ev, 4),
            "jsd_ev_med_unrel": round(float(np.median(j_unrel_ev)), 4),
            "jsd_ev_best_unrel": round(float(min(j_unrel_ev)), 4),
        }

    # Also compute stratum stats (word_init, line1_para, currier_A, right_y, right_e) for each form
    def form_profile(form_key, is_bigram=False):
        n_tok = n_winit = n_p1 = n_curA = n_ry = n_re = 0
        for r, us in zip(run_recs, units_full):
            m = len(us)
            if not is_bigram:
                for i, u in enumerate(us):
                    if u == form_key:
                        n_tok += 1
                        if i == 0: n_winit += 1
                        if r.get("line_in_paragraph") == 1: n_p1 += 1
                        if r.get("currier_language") == "A": n_curA += 1
                        rv = "<EOS>" if i == m - 1 else us[i + 1]
                        if rv == "y": n_ry += 1
                        if rv == "e": n_re += 1
            else:
                a, b = form_key
                for i in range(m - 1):
                    if us[i] == a and us[i + 1] == b:
                        n_tok += 1
                        if i == 0: n_winit += 1
                        if r.get("line_in_paragraph") == 1: n_p1 += 1
                        if r.get("currier_language") == "A": n_curA += 1
                        rv = "<EOS>" if i + 1 == m - 1 else us[i + 2]
                        if rv == "y": n_ry += 1
                        if rv == "e": n_re += 1
        return {
            "n": n_tok,
            "word_init_rate": round(n_winit / max(1, n_tok), 4),
            "para_line1_rate": round(n_p1 / max(1, n_tok), 4),
            "currier_A_rate": round(n_curA / max(1, n_tok), 4),
            "right_y_rate": round(n_ry / max(1, n_tok), 4),
            "right_e_rate": round(n_re / max(1, n_tok), 4),
        }

    arm1 = {"bench_cGh": {}, "pre_bench_Gch": {}, "parts_alone": {}}
    for u in ("ch", "t", "k", "p", "f"):
        arm1["parts_alone"][u] = form_profile(u, False)

    for g in ("t", "k", "p", "f"):
        cgh = f"c{g}h"
        gch = f"{g}ch"
        arm1["bench_cGh"][cgh] = {
            "profile": form_profile(cgh, False),
            "heldout_L": fit_blend_heldout(cgh, "ch", g, L_odd, L_ev),
            "heldout_R": fit_blend_heldout(cgh, "ch", g, R_odd, R_ev),
            "top4_L": L_all[cgh].most_common(4),
            "top4_R": R_all[cgh].most_common(4),
        }
        # Pre-bench Gch JSD against ch, G, unrel
        d_l_ch = K.jsd_bits(L_pb[gch], L_all["ch"], top_ctx)
        d_l_g = K.jsd_bits(L_pb[gch], L_all[g], top_ctx)
        d_r_ch = K.jsd_bits(R_pb[gch], R_all["ch"], top_ctx)
        d_r_g = K.jsd_bits(R_pb[gch], R_all[g], top_ctx)
        d_r_med = float(np.median([K.jsd_bits(R_pb[gch], R_all[u], top_ctx) for u in unrel_u]))
        d_l_med = float(np.median([K.jsd_bits(L_pb[gch], L_all[u], top_ctx) for u in unrel_u]))
        arm1["pre_bench_Gch"][gch] = {
            "profile": form_profile((g, "ch"), True),
            "jsd_L_to_G": round(d_l_g, 4), "jsd_L_to_ch": round(d_l_ch, 4), "jsd_L_med_unrel": round(d_l_med, 4),
            "jsd_R_to_ch": round(d_r_ch, 4), "jsd_R_to_G": round(d_r_g, 4), "jsd_R_med_unrel": round(d_r_med, 4),
            "top4_L": L_pb[gch].most_common(4),
            "top4_R": R_pb[gch].most_common(4),
        }
        b = arm1["bench_cGh"][cgh]
        pb = arm1["pre_bench_Gch"][gch]
        print(f"  {cgh} (n={b['profile']['n']:3d}): L->ch={b['heldout_L']['jsd_ev_to_ch']:.3f} L->G={b['heldout_L']['jsd_ev_to_G']:.3f} (unrel {b['heldout_L']['jsd_ev_med_unrel']:.3f}) | R->ch={b['heldout_R']['jsd_ev_to_ch']:.3f} R->G={b['heldout_R']['jsd_ev_to_G']:.3f} (unrel {b['heldout_R']['jsd_ev_med_unrel']:.3f}) | R_y={b['profile']['right_y_rate']:.2f} R_e={b['profile']['right_e_rate']:.2f} | curA={b['profile']['currier_A_rate']:.2f}")
        print(f"  {gch} (n={pb['profile']['n']:3d}): L->G={pb['jsd_L_to_G']:.3f} L->ch={pb['jsd_L_to_ch']:.3f} | R->ch={pb['jsd_R_to_ch']:.3f} R->G={pb['jsd_R_to_G']:.3f} | R_y={pb['profile']['right_y_rate']:.2f} R_e={pb['profile']['right_e_rate']:.2f} | curA={pb['profile']['currier_A_rate']:.2f}")

    # =========================================================================
    # ARM 2: Tokenizer Sensitivity Check (cph/cfh fused vs legacy split)
    # =========================================================================
    print("\n=== ARM 2: Tokenizer Sensitivity (cph/cfh fused vs legacy split) ===", flush=True)
    arm2 = {
        "full_with_cph_cfh": entropy_h1_h2(units_full),
        "legacy_missing_cph_cfh": entropy_h1_h2(units_legacy),
    }
    arm2["delta_h2_bits"] = round(arm2["full_with_cph_cfh"]["h2_cond_bits"] - arm2["legacy_missing_cph_cfh"]["h2_cond_bits"], 4)
    arm2["delta_h1_bits"] = round(arm2["full_with_cph_cfh"]["h1_bits"] - arm2["legacy_missing_cph_cfh"]["h1_bits"], 4)
    print("  Full:", arm2["full_with_cph_cfh"])
    print("  Legacy:", arm2["legacy_missing_cph_cfh"], "delta_h2:", arm2["delta_h2_bits"])

    # =========================================================================
    # ARM 3: Split Gallows ("Bridge" / Circumfix) Complete Inventory from ZL
    # =========================================================================
    print("\n=== ARM 3: Complete Raw-ZL Split-Gallows Inventory ===", flush=True)
    zl_path = K.MAIN_REPO / "ledger" / "sources" / "voynich_nu_transliterations" / "ZL3b-n.txt"
    run_w_cnt = collections.Counter(words_all)
    para_init_words = [r["word"] for r in run_recs if r.get("paragraph_initial")]
    base_y_all = sum(1 for w in words_all if w.endswith("y")) / len(words_all)
    base_y_pinit = sum(1 for w in para_init_words if w.endswith("y")) / len(para_init_words)

    bridges = []
    pat_right = re.compile(r"\{[ci]@(?:133|196);h\}([a-z]*)")
    pat_left = re.compile(r"\{c@(?:132|155|181|216);h?\}")
    for line in zl_path.read_text(errors="ignore").splitlines():
        if line.startswith("#") or not any(c in line for c in ("@132", "@133", "@155", "@196")):
            continue
        m_hdr = re.match(r"<([^>]+)>\s+(.*)", line.strip())
        if not m_hdr:
            continue
        loc, txt = m_hdr.group(1), m_hdr.group(2)
        is_pstart = "<%>" in txt
        clean = re.sub(r"<![^>]*>", "", txt).replace("<%>", "").strip()
        is_word1 = bool(re.match(r"^(?:\{c@|@183;)", clean))
        ml = pat_left.search(clean)
        mr = pat_right.search(clean)
        enclosed = ""
        if ml and mr and mr.start() >= ml.end():
            enclosed = clean[ml.end():mr.start()]
        ending = mr.group(1) if mr else None
        enc_toks = [t for t in re.split(r"[.,]", enclosed) if t and not t.startswith("@") and "{" not in t]
        att = [(t, int(run_w_cnt[t])) for t in enc_toks]
        bridges.append({
            "locus": loc,
            "is_para_start": is_pstart,
            "is_word1": is_word1,
            "has_left_leg": bool(ml),
            "has_right_leg": bool(mr),
            "enclosed_raw": enclosed,
            "enclosed_tokens_attestation": att,
            "post_bridge_ending": ending,
            "ends_in_y": bool(ending and ending.endswith("y")),
            "line_excerpt": clean[:90],
        })

    n_with_end = sum(1 for b in bridges if b["post_bridge_ending"])
    n_y_end = sum(1 for b in bridges if b["ends_in_y"])
    p_y_vs_all = float(binomtest(n_y_end, n_with_end, base_y_all, alternative="greater").pvalue) if n_with_end else 1.0
    p_y_vs_pinit = float(binomtest(n_y_end, n_with_end, base_y_pinit, alternative="greater").pvalue) if n_with_end else 1.0
    n_pstart = sum(1 for b in bridges if b["is_para_start"])
    base_pstart_line = len(para_init_words) / len({r["line_id"] for r in run_recs})
    p_pstart = float(binomtest(n_pstart, len(bridges), base_pstart_line, alternative="greater").pvalue)

    arm3 = {
        "n_total_lines": len(bridges),
        "n_para_start": n_pstart,
        "base_para_start_line_rate": round(base_pstart_line, 4),
        "p_para_start_binom": round(p_pstart, 7),
        "n_with_post_bridge_ending": n_with_end,
        "n_ending_in_y": n_y_end,
        "y_ending_rate": round(n_y_end / max(1, n_with_end), 4),
        "base_y_all_words": round(base_y_all, 4),
        "base_y_para_init_words": round(base_y_pinit, 4),
        "p_y_vs_all_binom": round(p_y_vs_all, 5),
        "p_y_vs_pinit_binom": round(p_y_vs_pinit, 5),
        "instances": bridges,
    }
    print(f"  Bridges: {len(bridges)} total, {n_pstart} para-start (p={p_pstart:.2e}), {n_y_end}/{n_with_end} ({arm3['y_ending_rate']:.1%}) end in -y (base all={base_y_all:.1%} p={p_y_vs_all:.4f}, base pinit={base_y_pinit:.1%} p={p_y_vs_pinit:.4f})")

    # =========================================================================
    # ARM 4: dain/daiin & 10 -in/-iin Minimal Pairs (PPMI Word-Context Cosine)
    # =========================================================================
    print("\n=== ARM 4: -in / -iin Minimal Pairs PPMI Context Substitution ===", flush=True)
    v_idx, cnt, ppmi_n = K.build_ppmi_word_context(words_all, min_freq=10, top_ctx=600)
    # Find top 10 most frequent (X+in, X+iin) minimal pairs both with freq >= 15
    min_pairs = []
    for w, c in cnt.most_common():
        if w.endswith("iin") and not w.endswith("iiin") and c >= 15:
            short = w[:-3] + "in"
            if cnt[short] >= 15:
                min_pairs.append((short, w))
    min_pairs = min_pairs[:12]
    arm4 = K.freq_matched_pair_null(min_pairs, v_idx, cnt, ppmi_n, n_perm=3000, seed=14090)
    # Also isolate dain/daiin individually against its exact frequency-matched null
    dain_solo = K.freq_matched_pair_null([("dain", "daiin")], v_idx, cnt, ppmi_n, n_perm=3000, seed=14091)
    arm4["dain_daiin_solo"] = dain_solo
    print(f"  -in/-iin ({arm4['n_pairs']} pairs): mean PPMI cos={arm4['obs_mean']} vs null={arm4['null_mean']}±{arm4['null_sd']} (z={arm4['z']:+.2f}, p={arm4['p_ge']:.5f})")
    print(f"  dain/daiin solo: cos={dain_solo['obs_mean']} vs null={dain_solo['null_mean']}±{dain_solo['null_sd']} (z={dain_solo['z']:+.2f}, p={dain_solo['p_ge']:.5f})")
    for row in arm4["per_pair"]:
        print(f"    {row['a']:10s} ({row['freq_a']:3d}) <-> {row['b']:10s} ({row['freq_b']:3d}): PPMI_cos={row['ppmi_cos']:.4f}")

    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "arm1_bench_compositionality_and_order": arm1,
        "arm2_tokenizer_cph_cfh_sensitivity": arm2,
        "arm3_split_gallows_inventory": arm3,
        "arm4_in_iin_ppmi_minimal_pairs": arm4,
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (K.RES / "bench_and_split_gallows140.json").write_text(json.dumps(out, indent=2))
    print("\nDONE Round 140 in", out["elapsed_sec"], "s")


if __name__ == "__main__":
    main()
