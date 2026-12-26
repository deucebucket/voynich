#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 137 Step 2: Real Voynich #165 Evaluation.

Requires results137/controls_pilot137.json with all_controls_pass == True.
Runs:
  - Arm 1: Cross-section label-vocabulary reuse across all 10 pairs of the 5 major label sections
           (primary: pharmaceutical <-> zodiac), under:
             * NULL_MAIN_LEX_MATCHED (length + corpus-frequency matched draws from running text)
             * NULL_LABEL_POOL_PERM (token-level and page-level permutation across all 5 label sections)
           plus complete case table of all shared pharma & zodiac label words (okeos, otory, okody, ...).
  - Arm 2: f1r red V-marks (A_top_V, B_low_V) + non-V comparators (C_s_mark, D_top_right) vs:
             * Latin A..Z ({V,U,W,M} vs other 22)
             * Pre-1450 Hudd merchant marks (21 V/W/U/M-owner vs 220 other pre-1450; plus hudd.106 rank & top-10)
             * All 488 Hudd marks, 169 pre-1450 Rziha marks, all 1,136 Rziha marks, and 22 Voynich Font v3 masters.
Writes results137/labels_and_f1r_marks137.json.
"""
import collections
import itertools
import json
import pathlib
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common137 as K  # noqa: E402
import common130 as C130  # noqa: E402

sys.path.insert(0, str(K.WT / "scripts136"))
import common136 as K136  # noqa: E402

T0 = time.time()


def build_length_freq_bins(run_cnt):
    """Group all running-text word types by (length_bucket, freq_bin) for Null A."""
    def bin_of(w):
        L = min(len(w), 9)
        c = run_cnt[w]
        if c == 0:
            fb = 0
        elif c == 1:
            fb = 1
        elif c <= 3:
            fb = 2
        elif c <= 10:
            fb = 3
        elif c <= 30:
            fb = 4
        elif c <= 100:
            fb = 5
        else:
            fb = 6
        return (L, fb)

    bins = collections.defaultdict(list)
    for w in run_cnt:
        bins[bin_of(w)].append(w)
    # Include freq-0 fallback from freq-1 hapaxes
    for L in range(1, 10):
        bins[(L, 0)] = bins[(L, 1)]
    return bins, bin_of


def run_arm1(rng):
    print("=== ARM 1: Cross-Section Label Reuse (All 10 Pairs; Primary: pharmaceutical <-> zodiac) ===", flush=True)
    sec_toks, sec_pages, run_cnt, idf, default_idf = K.load_label_and_running_data(min_len=2)
    all_pool = [w for s in K.SECTIONS5 for w in sec_toks[s]]
    all_pool_arr = np.asarray(all_pool, dtype=object)

    # All label pages list for page-level permutation null
    page_items = [(pg, ws) for s in K.SECTIONS5 for pg, ws in sec_pages[s].items()]
    n_pages_by_sec = {s: len(sec_pages[s]) for s in K.SECTIONS5}

    # Length + freq bins from running text for Null A
    lf_bins, bin_of = build_length_freq_bins(run_cnt)
    all_run_types = list(run_cnt.keys())

    def sample_matched_from_run(toks):
        out = []
        for w in toks:
            b = lf_bins.get(bin_of(w))
            if not b:
                b = all_run_types
            out.append(b[int(rng.integers(0, len(b)))])
        return out

    # Pre-generate Null B (token permutation across 5 sections) & Null B2 (page permutation)
    N_PERM = 3000
    pairs = list(itertools.combinations(K.SECTIONS5, 2))
    obs_by_pair = {}
    for a, b in pairs:
        obs_by_pair[f"{a}|{b}"] = K.pair_overlap_stats(sec_toks[a], sec_toks[b], run_cnt, idf, default_idf)

    # Null B (token-level pool permutation)
    null_tok_sh = {f"{a}|{b}": np.empty(N_PERM) for a, b in pairs}
    null_tok_idf = {f"{a}|{b}": np.empty(N_PERM) for a, b in pairs}
    sizes = [len(sec_toks[s]) for s in K.SECTIONS5]
    offsets = np.cumsum([0] + sizes)
    for i in range(N_PERM):
        perm = all_pool_arr[rng.permutation(len(all_pool_arr))]
        slices = {K.SECTIONS5[k]: set(perm[offsets[k]:offsets[k + 1]]) for k in range(5)}
        for a, b in pairs:
            inter = slices[a] & slices[b]
            null_tok_sh[f"{a}|{b}"][i] = len(inter)
            null_tok_idf[f"{a}|{b}"][i] = sum(idf.get(w, default_idf) for w in inter)

    # Null B2 (page-level permutation across 5 sections)
    null_pg_sh = {f"{a}|{b}": np.empty(N_PERM) for a, b in pairs}
    null_pg_idf = {f"{a}|{b}": np.empty(N_PERM) for a, b in pairs}
    pg_sizes = [n_pages_by_sec[s] for s in K.SECTIONS5]
    pg_off = np.cumsum([0] + pg_sizes)
    for i in range(N_PERM):
        pidx = rng.permutation(len(page_items))
        slices = {}
        for k, s in enumerate(K.SECTIONS5):
            vs = set()
            for j in pidx[pg_off[k]:pg_off[k + 1]]:
                vs.update(page_items[int(j)][1])
            slices[s] = vs
        for a, b in pairs:
            inter = slices[a] & slices[b]
            null_pg_sh[f"{a}|{b}"][i] = len(inter)
            null_pg_idf[f"{a}|{b}"][i] = sum(idf.get(w, default_idf) for w in inter)

    # Null A (length + corpus-freq matched draws from running text)
    null_lex_sh = {f"{a}|{b}": np.empty(N_PERM) for a, b in pairs}
    null_lex_idf = {f"{a}|{b}": np.empty(N_PERM) for a, b in pairs}
    for i in range(N_PERM):
        sim = {s: set(sample_matched_from_run(sec_toks[s])) for s in K.SECTIONS5}
        for a, b in pairs:
            inter = sim[a] & sim[b]
            null_lex_sh[f"{a}|{b}"][i] = len(inter)
            null_lex_idf[f"{a}|{b}"][i] = sum(idf.get(w, default_idf) for w in inter)

    rows = {}
    pk_list, p_lex_sh_l, p_tok_sh_l, p_pg_sh_l = [], [], [], []
    p_lex_idf_l, p_tok_idf_l, p_pg_idf_l = [], [], []
    for a, b in pairs:
        pk = f"{a}|{b}"
        o = obs_by_pair[pk]
        def stat_block(val, arr):
            mu, sd = float(arr.mean()), float(arr.std())
            p_hi = float((1 + np.sum(arr >= val - 1e-12)) / (len(arr) + 1))
            p_lo = float((1 + np.sum(arr <= val + 1e-12)) / (len(arr) + 1))
            return {"null_mean": round(mu, 2), "null_sd": round(sd, 2), "z": round((val - mu) / (sd + 1e-12), 2),
                    "p_ge": round(p_hi, 5), "p_le": round(p_lo, 5)}

        r = {
            "n_types_a": len(set(sec_toks[a])),
            "n_types_b": len(set(sec_toks[b])),
            "obs_shared_types": o["n_shared_types"],
            "obs_jaccard": round(o["jaccard"], 4),
            "obs_idf_overlap": round(o["idf_overlap"], 2),
            "obs_rare_shared": o["rare_shared"],
            "null_main_lex_shared": stat_block(o["n_shared_types"], null_lex_sh[pk]),
            "null_main_lex_idf": stat_block(o["idf_overlap"], null_lex_idf[pk]),
            "null_label_tok_shared": stat_block(o["n_shared_types"], null_tok_sh[pk]),
            "null_label_tok_idf": stat_block(o["idf_overlap"], null_tok_idf[pk]),
            "null_label_pg_shared": stat_block(o["n_shared_types"], null_pg_sh[pk]),
            "null_label_pg_idf": stat_block(o["idf_overlap"], null_pg_idf[pk]),
        }
        rows[pk] = r
        pk_list.append(pk)
        p_lex_sh_l.append(r["null_main_lex_shared"]["p_ge"])
        p_tok_sh_l.append(r["null_label_tok_shared"]["p_ge"])
        p_pg_sh_l.append(r["null_label_pg_shared"]["p_ge"])
        p_lex_idf_l.append(r["null_main_lex_idf"]["p_ge"])
        p_tok_idf_l.append(r["null_label_tok_idf"]["p_ge"])
        p_pg_idf_l.append(r["null_label_pg_idf"]["p_ge"])

    for pk, hl, ht, hp, hli, hti, hpi in zip(
        pk_list,
        K.holm_pvals(p_lex_sh_l), K.holm_pvals(p_tok_sh_l), K.holm_pvals(p_pg_sh_l),
        K.holm_pvals(p_lex_idf_l), K.holm_pvals(p_tok_idf_l), K.holm_pvals(p_pg_idf_l),
    ):
        rows[pk]["p_holm_lex_ge"] = round(hl, 5)
        rows[pk]["p_holm_tok_ge"] = round(ht, 5)
        rows[pk]["p_holm_pg_ge"] = round(hp, 5)
        rows[pk]["p_holm_lex_idf_ge"] = round(hli, 5)
        rows[pk]["p_holm_tok_idf_ge"] = round(hti, 5)
        rows[pk]["p_holm_pg_idf_ge"] = round(hpi, 5)
        v = rows[pk]
        print(f"  {pk:28s}: shared={v['obs_shared_types']:2d} (idf={v['obs_idf_overlap']:5.1f}, rare={v['obs_rare_shared']:2d}) | lex_idf z={v['null_main_lex_idf']['z']:+5.2f} p_h={hli:.4f} | tok_idf z={v['null_label_tok_idf']['z']:+5.2f} p_h={hti:.4f} | pg_idf z={v['null_label_pg_idf']['z']:+5.2f} p_h={hpi:.4f}")

    # Detailed case table for all shared pharmaceutical <-> zodiac label words
    pz_shared = obs_by_pair["pharmaceutical|zodiac"]["shared_words"]
    case_table = []
    for w in pz_shared:
        by_s = {s: sec_toks[s].count(w) for s in K.SECTIONS5 if sec_toks[s].count(w) > 0}
        pgs_ph = sorted(pg for pg, ws in sec_pages["pharmaceutical"].items() if w in ws)
        pgs_zo = sorted(pg for pg, ws in sec_pages["zodiac"].items() if w in ws)
        case_table.append({
            "word": w,
            "running_text_count": int(run_cnt[w]),
            "label_counts_by_section": by_s,
            "pharma_pages": pgs_ph,
            "zodiac_pages": pgs_zo,
        })
    case_table.sort(key=lambda x: (x["running_text_count"], x["word"]))
    print(f"  pharma∩zodiac shared words ({len(case_table)}):", [(c["word"], f"run={c['running_text_count']}") for c in case_table])

    # All-tokens (including 1-char) sensitivity check for pharma<->zodiac
    st1, _, rc1, idf1, didf1 = K.load_label_and_running_data(min_len=1)
    pz_all1 = K.pair_overlap_stats(st1["pharmaceutical"], st1["zodiac"], rc1, idf1, didf1)
    return {
        "section_summary": {s: {"tokens": len(sec_toks[s]), "types": len(set(sec_toks[s])), "pages": len(sec_pages[s])} for s in K.SECTIONS5},
        "pairs": rows,
        "pharma_zodiac_case_table": case_table,
        "sensitivity_min_len1_pharma_zodiac_shared": pz_all1["n_shared_types"],
    }


def run_arm2():
    print("\n=== ARM 2: f1r Red V-Marks vs Latin A..Z, Pre-1450 Hudd & Rziha, and Voynich Font v3 ===", flush=True)
    f1r_masks = K.extract_f1r_red_masks()
    f1r_reps = {nm: C130.make_rep(mk) for nm, mk in f1r_masks.items()}

    # 1) Latin A..Z
    alphs = K136.load_ordered_alphabets()
    lat_u = [(ch, C130.make_rep(mk)) for ch, mk in alphs["latin_upper"]]
    vwum_set = {"V", "W", "U", "M"}

    # 2) Hudd merchant marks (all 488, pre-1450 = 241, pre-1450 V/W/U/M-owner = 21)
    hudd_idx = json.load(open(K.MAIN_REPO / "data31" / "merchant_marks" / "index.json"))["marks"]
    hudd_dir = K.MAIN_REPO / "data31" / "merchant_marks"
    hudd_reps = []
    for m in hudd_idx:
        p = hudd_dir / m["files"]["png"]
        mk = K.png_to_mask(p)
        if mk is None:
            continue
        owner = (m.get("owner") or "").strip()
        is_vwum = bool(owner and owner[0].upper() in vwum_set)
        is_pre = bool(m.get("pre1450") in (True, "yes"))
        hudd_reps.append({
            "id": f"hudd.{m['hudd_no']}",
            "owner": owner or "unattributed",
            "year": m.get("year"),
            "pre1450": is_pre,
            "vwum_owner": is_vwum,
            "rep": C130.make_rep(mk),
        })
    print(f"  Loaded Hudd reps: {len(hudd_reps)} (pre1450={sum(x['pre1450'] for x in hudd_reps)}, pre1450_vwum={sum(x['pre1450'] and x['vwum_owner'] for x in hudd_reps)})")

    # 3) Rziha masons' marks (pre-1450 = 169, all = 1,136)
    rz_idx = json.load(open(K.MAIN_REPO / "data32" / "masons_marks" / "index.json"))["items"]
    rz_dir = K.MAIN_REPO / "data32"
    rz_reps = []
    for item in rz_idx:
        p = rz_dir / item["png"]
        mk = K.png_to_mask(p)
        if mk is None:
            continue
        rz_reps.append({
            "id": item["id"],
            "place": item.get("place"),
            "pre1450": item.get("pre1450") == "yes",
            "rep": C130.make_rep(mk),
        })
    print(f"  Loaded Rziha reps: {len(rz_reps)} (pre1450={sum(x['pre1450'] for x in rz_reps)})")

    # 4) Voynich Font v3 core masters
    ph, _ = C130._load_helper_modules()
    v3_dir = K.WT / "results95" / "font_v3" / "glyphs" / "VoynichWorkshop"
    voy_reps = []
    for p in sorted(v3_dir.glob("*.svg")):
        g = p.stem
        if not g.startswith("at") and g != "space":
            voy_reps.append((g, C130.make_rep(ph.T.svg_mask(p, 400))))

    results = {}
    for idx_m, (nm, rep) in enumerate(f1r_reps.items()):
        # vs Latin A..Z
        lat_d = [(C130.d_reg_pair(rep, r), ch) for ch, r in lat_u]
        lat_d.sort()
        pos_l = [d for d, ch in lat_d if ch in vwum_set]
        neg_l = [d for d, ch in lat_d if ch not in vwum_set]
        auc_l, p_l = K.perm_p_auc(pos_l, neg_l, n_perm=5000, seed=13750 + idx_m)

        # vs Hudd (all & pre-1450)
        h_all = sorted([(C130.d_reg_pair(rep, x["rep"]), x) for x in hudd_reps], key=lambda t: t[0])
        h_pre = [(d, x) for d, x in h_all if x["pre1450"]]
        pos_hp = [d for d, x in h_pre if x["vwum_owner"]]
        neg_hp = [d for d, x in h_pre if not x["vwum_owner"]]
        auc_hp, p_hp = K.perm_p_auc(pos_hp, neg_hp, n_perm=5000, seed=13760 + idx_m)

        # Exact rank & distance of hudd.106 (Owner's cited match!)
        h106_all = next(((rk + 1, d) for rk, (d, x) in enumerate(h_all) if x["id"] == "hudd.106"), None)
        h106_pre = next(((rk + 1, d) for rk, (d, x) in enumerate(h_pre) if x["id"] == "hudd.106"), None)

        # vs Rziha (all & pre-1450)
        r_all = sorted([(C130.d_reg_pair(rep, x["rep"]), x) for x in rz_reps], key=lambda t: t[0])
        r_pre = [(d, x) for d, x in r_all if x["pre1450"]]

        # vs Voynich Font v3
        v_all = sorted([(C130.d_reg_pair(rep, r), g) for g, r in voy_reps])

        results[nm] = {
            "mask_px": int(f1r_masks[nm].sum()),
            "latin_vwum_auc": round(auc_l, 4),
            "latin_vwum_p": round(p_l, 5),
            "latin_top5": [(ch, round(d, 4)) for d, ch in lat_d[:5]],
            "hudd_pre1450_vwum_auc": round(auc_hp, 4),
            "hudd_pre1450_vwum_p": round(p_hp, 5),
            "hudd_pre1450_nn_d": round(h_pre[0][0], 4),
            "hudd_pre1450_median_d": round(float(np.median([d for d, _ in h_pre])), 4),
            "hudd_106_rank_pre1450": {"rank": h106_pre[0], "of": len(h_pre), "d_reg": round(h106_pre[1], 4)} if h106_pre else None,
            "hudd_106_rank_all": {"rank": h106_all[0], "of": len(h_all), "d_reg": round(h106_all[1], 4)} if h106_all else None,
            "hudd_pre1450_top8": [{"id": x["id"], "owner": x["owner"], "year": x["year"], "vwum": x["vwum_owner"], "d_reg": round(d, 4)} for d, x in h_pre[:8]],
            "rziha_pre1450_nn_d": round(r_pre[0][0], 4),
            "rziha_pre1450_median_d": round(float(np.median([d for d, _ in r_pre])), 4),
            "rziha_pre1450_top5": [{"id": x["id"], "place": x["place"], "d_reg": round(d, 4)} for d, x in r_pre[:5]],
            "rziha_all_nn_d": round(r_all[0][0], 4),
            "voynich_v3_top5": [(g, round(d, 4)) for d, g in v_all[:5]],
            "voynich_v3_nn_d": round(v_all[0][0], 4),
        }
        print(f"  {nm:12s}: Latin VWUM AUC={auc_l:.3f} (p={p_l:.4f}, top3={results[nm]['latin_top5'][:3]}) | Hudd pre1450 VWUM AUC={auc_hp:.3f} (p={p_hp:.4f}, nn={h_pre[0][0]:.3f}, h106={results[nm]['hudd_106_rank_pre1450']}) | Rziha pre1450 nn={r_pre[0][0]:.3f} | Voy v3 nn={v_all[0][0]:.3f} ({v_all[0][1]})")
    return results


def main():
    pilot = json.loads((K.RES / "controls_pilot137.json").read_text())
    assert pilot["all_controls_pass"], "Controls pilot failed!"
    rng = np.random.default_rng(137900)

    arm1 = run_arm1(rng)
    arm2 = run_arm2()

    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "arm1_cross_section_label_reuse": arm1,
        "arm2_f1r_red_marks_vs_hudd_rziha": arm2,
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (K.RES / "labels_and_f1r_marks137.json").write_text(json.dumps(out, indent=2))
    print("\nDONE Round 137 in", out["elapsed_sec"], "s")


if __name__ == "__main__":
    main()
