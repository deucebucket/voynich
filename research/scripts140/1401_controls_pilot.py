#!/usr/bin/env python3
"""Round 140 Step 1: Blind Controls Pilot for #92.

Pilots:
  1) PC-LATIN-LIG: 6 frequent Latin concatenative digraphs (st, nt, qu, pr, tr, ch) in latin_bede ->
     L(AB) closer to L(A) than median unrelated letter AND R(AB) closer to R(B) than median unrelated (>= 5/6).
  2) NC-IND-LETTER: 6 single letters tested against unrelated random (A, B) pairs -> 0/6 pass both by >= 0.15 bits.
  3) PC-LATIN-MINPAIR: 10 real Latin inflectional minimal pairs in latin_bede -> PPMI cosine beats frequency-matched
     null at p < 0.005 (z >= 3.0).
  4) NC-RAND-MINPAIR: 50 random sets of 10 frequency-matched unrelated pairs in latin_bede -> FPR <= 0.10.
Does NOT evaluate real Voynich bench gallows, split gallows, or dain/daiin.
Writes results140/controls_pilot140.json.
"""
import collections
import json
import pathlib
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common140 as K  # noqa: E402

T0 = time.time()


def main():
    rng = np.random.default_rng(1402026)
    c10 = json.load(open(K.MAIN_REPO / "data10" / "corpora10b.json"))["corpora"]
    b_obj = c10["latin_bede"]
    bede_toks = [t["w"].lower() if isinstance(t, dict) else str(t).lower()
                 for t in (b_obj["tokens"] if isinstance(b_obj, dict) else b_obj)]
    bede_chars = [list(w) for w in bede_toks if w.isalpha()]

    # ---- 1. PC-LATIN-LIG & 2. NC-IND-LETTER
    L_ch, R_ch, _ = K.collect_unit_lr_contexts(bede_chars)
    lat_digraphs = [("s", "t"), ("n", "t"), ("q", "u"), ("p", "r"), ("t", "r"), ("c", "h")]
    L_bi, R_bi, _ = K.collect_bigram_lr_contexts(bede_chars, lat_digraphs)
    unrel_letters = list("aeioudlrmnscptbfg")
    vocab_ctx = sorted(set(unrel_letters) | {"<BOS>", "<EOS>", "q", "u", "h", "v", "x"})

    pc_lig_rows = {}
    n_pass_lig = 0
    for a, b in lat_digraphs:
        ab = a + b
        d_la = K.jsd_bits(L_bi[ab], L_ch[a], vocab_ctx)
        d_l_med = float(np.median([K.jsd_bits(L_bi[ab], L_ch[x], vocab_ctx) for x in unrel_letters if x not in (a, b)]))
        d_rb = K.jsd_bits(R_bi[ab], R_ch[b], vocab_ctx)
        d_r_med = float(np.median([K.jsd_bits(R_bi[ab], R_ch[x], vocab_ctx) for x in unrel_letters if x not in (a, b)]))
        ok = bool(d_la < d_l_med and d_rb < d_r_med)
        if ok:
            n_pass_lig += 1
        pc_lig_rows[ab] = {
            "jsd_L_to_A": round(d_la, 4), "jsd_L_med_unrel": round(d_l_med, 4),
            "jsd_R_to_B": round(d_rb, 4), "jsd_R_med_unrel": round(d_r_med, 4),
            "pass": ok,
        }
    pc_lig = {"pairs": pc_lig_rows, "n_pass": n_pass_lig, "pass": bool(n_pass_lig >= 5)}
    print("PC-LATIN-LIG:", n_pass_lig, "/ 6 pass:", pc_lig["pass"])

    # NC-IND-LETTER: test single letter X against unrelated (A, B)
    nc_triples = [("d", "s", "t"), ("m", "p", "r"), ("l", "q", "u"), ("f", "n", "t"), ("b", "c", "h"), ("g", "t", "r")]
    n_fp_ind = 0
    nc_ind_rows = {}
    for x, a, b in nc_triples:
        d_la = K.jsd_bits(L_ch[x], L_ch[a], vocab_ctx)
        d_l_med = float(np.median([K.jsd_bits(L_ch[x], L_ch[u], vocab_ctx) for u in unrel_letters if u not in (x, a, b)]))
        d_rb = K.jsd_bits(R_ch[x], R_ch[b], vocab_ctx)
        d_r_med = float(np.median([K.jsd_bits(R_ch[x], R_ch[u], vocab_ctx) for u in unrel_letters if u not in (x, a, b)]))
        fp = bool((d_l_med - d_la) >= 0.15 and (d_r_med - d_rb) >= 0.15)
        if fp:
            n_fp_ind += 1
        nc_ind_rows[f"{x}|({a},{b})"] = {
            "margin_L": round(d_l_med - d_la, 4), "margin_R": round(d_r_med - d_rb, 4), "fp": fp
        }
    nc_ind = {"triples": nc_ind_rows, "n_fp": n_fp_ind, "pass": bool(n_fp_ind == 0)}
    print("NC-IND-LETTER:", n_fp_ind, "/ 6 fp, pass:", nc_ind["pass"])

    # ---- 3. PC-LATIN-MINPAIR & 4. NC-RAND-MINPAIR (PPMI word-context cosine)
    v_idx, cnt, ppmi_n = K.build_ppmi_word_context(bede_toks, min_freq=10, top_ctx=600)
    cand_lat_pairs = [
        ("rex", "regis"), ("regis", "regi"), ("regi", "regem"),
        ("anno", "annis"), ("annos", "annis"), ("die", "dies"),
        ("loco", "locis"), ("terra", "terrae"), ("terrae", "terram"),
        ("tempore", "temporibus"), ("vita", "vitae"), ("gentis", "gentem"),
        ("ecclesiae", "ecclesiam"), ("episcopus", "episcopi"), ("dei", "deo"),
    ]
    lat_pairs = [(a, b) for a, b in cand_lat_pairs if a in v_idx and b in v_idx][:10]
    pc_mp = K.freq_matched_pair_null(lat_pairs, v_idx, cnt, ppmi_n, n_perm=3000, seed=14010)
    pc_mp["pass"] = bool(pc_mp["n_pairs"] >= 8 and pc_mp["p_ge"] < 0.005 and pc_mp["z"] >= 3.0)
    print(f"PC-LATIN-MINPAIR ({pc_mp['n_pairs']} pairs): obs={pc_mp['obs_mean']} null={pc_mp['null_mean']} z={pc_mp['z']} p={pc_mp['p_ge']} pass={pc_mp['pass']}")

    # NC-RAND-MINPAIR: 50 random sets of 10 unrelated Latin words
    vocab_list = list(v_idx.keys())
    fp_mp = 0
    for s in range(50):
        rp = []
        while len(rp) < 10:
            a = vocab_list[int(rng.integers(0, len(vocab_list)))]
            b = vocab_list[int(rng.integers(0, len(vocab_list)))]
            if a != b and a[:3] != b[:3]:
                rp.append((a, b))
        r = K.freq_matched_pair_null(rp, v_idx, cnt, ppmi_n, n_perm=500, seed=14050 + s)
        if r["p_ge"] < 0.05:
            fp_mp += 1
    nc_mp = {"n_seeds": 50, "fpr_p05": round(fp_mp / 50.0, 4), "pass": bool(fp_mp / 50.0 <= 0.10)}
    print("NC-RAND-MINPAIR:", nc_mp)

    all_pass = bool(pc_lig["pass"] and nc_ind["pass"] and pc_mp["pass"] and nc_mp["pass"])
    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "PC_LATIN_LIG": pc_lig,
        "NC_IND_LETTER": nc_ind,
        "PC_LATIN_MINPAIR": pc_mp,
        "NC_RAND_MINPAIR": nc_mp,
        "all_controls_pass": all_pass,
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (K.RES / "controls_pilot140.json").write_text(json.dumps(out, indent=2))
    print("ALL CONTROLS PASS:", all_pass, "elapsed:", out["elapsed_sec"], "s")


if __name__ == "__main__":
    main()
