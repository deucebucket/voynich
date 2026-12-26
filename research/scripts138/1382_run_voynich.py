#!/usr/bin/env python3
"""Round 138 Step 2: Real Voynich #170 ("Where are the numbers?") Five-Arm Evaluation.

Requires results138/controls_pilot138.json with all_controls_pass == True.
Runs:
  - Arm 1: Closed-class quantity/number-word slot cluster search (Voynich all, stars, herbal+pharma, Latin Bede)
  - Arm 2: `daiin` within-Currier-A and within-Currier-B section enrichment, i-stroke monotonicity, and
           correlation against 119 blind herbal plant counts (results59/counts.json)
  - Arm 3: Zodiac 30-figure ring labels as incrementing day numbers (sequential smoothness, lag-10/lag-5,
           and cross-folio rotational alignment across 12 zodiac folios)
  - Arm 4: Margin sequences (f49v, f66r, f75v, f76r) — facing-page f75v vs f76r LCS, line-alignment on
           f49v/f76r/f75v, and f66r left-margin 15-word main-text clustering
  - Arm 5: Paragraph-opener gallows sequence in quire order (MI, lag-1/7/12) and ledger-style within-stratum
           vocabulary coupling
Writes results138/numerals_and_sequences138.json.
"""
import collections
import itertools
import json
import pathlib
import sys
import time
import numpy as np
from scipy.stats import spearmanr

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common138 as K  # noqa: E402

T0 = time.time()


def first_gallows(w):
    if not w:
        return "none"
    for g in ("cph", "cfh", "cth", "ckh"):
        if w.startswith(g):
            return g
    if w[0] in ("p", "t", "k", "f"):
        return w[0]
    return "none"


def main():
    pilot = json.loads((K.RES / "controls_pilot138.json").read_text())
    assert pilot["all_controls_pass"], "Controls pilot failed!"
    rng = np.random.default_rng(138900)
    recs = K.load_eva_records()

    # =========================================================================
    # ARM 1: Closed-Class Number-Word / Quantity-Slot Search
    # =========================================================================
    print("=== ARM 1: Closed-Class Quantity-Slot Cluster Search ===", flush=True)
    run_all = [r["word"] for r in recs if len(r.get("locus_type") or "") >= 2 and r["locus_type"][1] == "P"]
    run_stars = [r["word"] for r in recs if len(r.get("locus_type") or "") >= 2 and r["locus_type"][1] == "P" and r.get("section") == "stars"]
    run_hp = [r["word"] for r in recs if len(r.get("locus_type") or "") >= 2 and r["locus_type"][1] == "P" and r.get("section") in ("herbal", "pharmaceutical")]
    c10 = json.load(open(K.MAIN_REPO / "data10" / "corpora10b.json"))["corpora"]
    bede_obj = c10["latin_bede"]
    bede_toks = [t["w"] if isinstance(t, dict) else str(t) for t in (bede_obj["tokens"] if isinstance(bede_obj, dict) else bede_obj)]

    arm1 = {}
    for label, toks in [
        ("voynich_running_all", run_all),
        ("voynich_stars_recipes", run_stars),
        ("voynich_herbal_pharma", run_hp),
        ("latin_bede_benchmark", bede_toks[:len(run_all)]),
    ]:
        obs = K.detect_numeral_slot_cluster(toks)
        arr = np.asarray(toks, dtype=object)
        n_perm = 100
        null_sc = np.array([K.detect_numeral_slot_cluster(arr[rng.permutation(len(arr))].tolist())["score"] for _ in range(n_perm)])
        p = float((1 + np.sum(null_sc >= obs["score"] - 1e-12)) / (n_perm + 1))
        # Also report top-5 right neighbours of the winning cluster!
        cl_set = set(obs["cluster"])
        rn = collections.Counter(toks[i + 1] for i in range(len(toks) - 1) if toks[i] in cl_set)
        arm1[label] = {
            "n_tokens": len(toks),
            "obs": obs,
            "null_mean": round(float(null_sc.mean()), 5),
            "null_sd": round(float(null_sc.std()), 5),
            "z": round(float((obs["score"] - null_sc.mean()) / (null_sc.std() + 1e-12)), 2),
            "p": round(p, 5),
            "top8_right_neighbors": rn.most_common(8),
        }
        print(f"  {label:24s}: score={obs['score']:.5f} (null {null_sc.mean():.5f}, z={arm1[label]['z']:+5.2f}, p={p:.4f}) cluster={obs['cluster']} counts={obs['counts']} top_R={rn.most_common(4)}")

    # =========================================================================
    # ARM 2: `daiin` Within-Dialect Enrichment, i-Stroke Family & Plant Counts
    # =========================================================================
    print("\n=== ARM 2: daiin Within-Currier-A/B Enrichment, i-Strokes & Blind Plant Counts ===", flush=True)
    pg_stats = collections.defaultdict(lambda: {"cur": "?", "sec": "?", "hand": "?", "tot": 0, "daiin": 0})
    istroke_by_sec = collections.defaultdict(lambda: collections.Counter())
    istroke_by_hand = collections.defaultdict(lambda: collections.Counter())
    istroke_words = ("dan", "dain", "daiin", "daiiin", "daiiiin")

    for r in recs:
        lt = r.get("locus_type") or ""
        if len(lt) < 2 or lt[1] != "P":
            continue
        pg = r["page_id"]
        st = pg_stats[pg]
        st["cur"] = r.get("currier_language") or "?"
        st["sec"] = r.get("section") or "?"
        st["hand"] = r.get("hand") or "?"
        st["tot"] += 1
        w = r["word"]
        if w == "daiin":
            st["daiin"] += 1
        if w in istroke_words:
            istroke_by_sec[st["sec"]][w] += 1
            istroke_by_hand[st["hand"]][w] += 1

    # Within-Currier-A and within-Currier-B section permutation tests
    arm2_dial = {}
    for cur in ("A", "B"):
        pgs = [v for v in pg_stats.values() if v["cur"] == cur and v["tot"] >= 20]
        by_s = collections.defaultdict(lambda: [0, 0, 0])  # daiin, tot, n_pg
        for v in pgs:
            by_s[v["sec"]][0] += v["daiin"]
            by_s[v["sec"]][1] += v["tot"]
            by_s[v["sec"]][2] += 1
        # Keep sections with >= 3 pages
        valid_secs = sorted(s for s, x in by_s.items() if x[2] >= 3)
        sub_pgs = [v for v in pgs if v["sec"] in valid_secs]
        rates = {s: round(1000.0 * by_s[s][0] / max(1, by_s[s][1]), 2) for s in valid_secs}

        def chi2_stat(sec_labels):
            s_d = collections.Counter()
            s_t = collections.Counter()
            for v, sl in zip(sub_pgs, sec_labels):
                s_d[sl] += v["daiin"]
                s_t[sl] += v["tot"]
            tot_d = sum(s_d.values())
            tot_n = sum(s_t.values())
            p0 = tot_d / max(1, tot_n)
            c2 = 0.0
            for s in valid_secs:
                e = s_t[s] * p0
                if e > 0:
                    c2 += (s_d[s] - e) ** 2 / e
            return c2

        obs_labels = [v["sec"] for v in sub_pgs]
        obs_c2 = chi2_stat(obs_labels)
        n_perm = 5000
        ge = 0
        for _ in range(n_perm):
            pl = [obs_labels[int(j)] for j in rng.permutation(len(obs_labels))]
            if chi2_stat(pl) >= obs_c2 - 1e-12:
                ge += 1
        p_val = float((1 + ge) / (n_perm + 1))
        arm2_dial[cur] = {
            "n_pages": len(sub_pgs),
            "sections": {s: {"daiin": by_s[s][0], "tokens": by_s[s][1], "pages": by_s[s][2], "per_1k": rates[s]} for s in valid_secs},
            "chi2_obs": round(obs_c2, 3),
            "p_page_perm": round(p_val, 5),
        }
        print(f"  Currier {cur} ({len(sub_pgs)} pgs): rates={rates} chi2={obs_c2:.2f} p_page_perm={p_val:.5f}")

    # i-stroke family check across sections and hands
    istroke_summary = {
        "by_section": {s: {w: int(c[w]) for w in istroke_words} for s, c in sorted(istroke_by_sec.items())},
        "by_hand": {h: {w: int(c[w]) for w in istroke_words} for h, c in sorted(istroke_by_hand.items())},
        "daiin_gt_dain_in_all_sections": all(c["daiin"] > c["dain"] for c in istroke_by_sec.values() if c["daiin"] + c["dain"] >= 5),
        "daiin_gt_dain_in_all_hands": all(c["daiin"] > c["dain"] for c in istroke_by_hand.values() if c["daiin"] + c["dain"] >= 5),
    }

    # daiin vs 119 blind herbal plant counts (results59/counts.json)
    c59 = json.load(open(K.MAIN_REPO / "results59" / "counts.json"))
    pages59 = c59["pages"]
    daiin_cnt59 = np.array([pg_stats[p]["daiin"] for p in pages59], dtype=np.float64)
    daiin_rate59 = np.array([100.0 * pg_stats[p]["daiin"] / max(1, pg_stats[p]["tot"]) for p in pages59], dtype=np.float64)
    plant_corrs = {}
    fnames, p_cnt_l, p_rate_l = [], [], []
    for feat, vals in sorted(c59["primary"].items()):
        v = np.asarray(vals, dtype=np.float64)
        mask = np.isfinite(v)
        rc, pc = spearmanr(daiin_cnt59[mask], v[mask])
        rr, pr = spearmanr(daiin_rate59[mask], v[mask])
        plant_corrs[feat] = {
            "n": int(mask.sum()),
            "count_rho": round(float(rc), 4), "count_p": round(float(pc), 5),
            "rate_rho": round(float(rr), 4), "rate_p": round(float(pr), 5),
        }
        fnames.append(feat); p_cnt_l.append(float(pc)); p_rate_l.append(float(pr))
    for fn, hc, hr in zip(fnames, K.holm_pvals(p_cnt_l), K.holm_pvals(p_rate_l)):
        plant_corrs[fn]["count_p_holm"] = round(hc, 5)
        plant_corrs[fn]["rate_p_holm"] = round(hr, 5)
    print("  daiin vs 119 blind plant counts:", {k: (v["rate_rho"], v["rate_p_holm"]) for k, v in plant_corrs.items()})

    # =========================================================================
    # ARM 3: Zodiac 30-Figure Ring Labels as Incrementing Day Numbers (1..30)
    # =========================================================================
    print("\n=== ARM 3: Zodiac 30-Figure Ring Labels as Incrementing Day Numbers ===", flush=True)
    zod_by_pg = collections.defaultdict(list)
    for r in recs:
        lt = r.get("locus_type") or ""
        if r.get("section") == "zodiac" and len(lt) >= 2 and lt[1] == "L":
            zod_by_pg[r["page_id"]].append(r["word"])
    all12 = [zod_by_pg[pg] for pg in sorted(zod_by_pg)]
    full6 = [zod_by_pg[pg] for pg in ("f72r2", "f72v1", "f72v2", "f72v3", "f73r", "f73v")]

    arm3 = {}
    for label, wheels in [("all_12_zodiac", all12), ("full_6_zodiac_30", full6)]:
        obs = K.wheel_sequence_metrics(wheels)
        n_perm = 2000
        na = np.empty(n_perm); n10 = np.empty(n_perm); n5 = np.empty(n_perm)
        for i in range(n_perm):
            shw = [[w[int(j)] for j in rng.permutation(len(w))] for w in wheels]
            m = K.wheel_sequence_metrics(shw)
            na[i], n10[i], n5[i] = m["adj_edit"], m["lag10_suf"], m["lag5_suf"]
        p_adj = float((1 + np.sum(na <= obs["adj_edit"] + 1e-12)) / (n_perm + 1))
        p_l10 = float((1 + np.sum(n10 >= obs["lag10_suf"] - 1e-12)) / (n_perm + 1))
        p_l5 = float((1 + np.sum(n5 >= obs["lag5_suf"] - 1e-12)) / (n_perm + 1))
        arm3[label] = {
            "n_folios": len(wheels),
            "adj_edit": {"obs": round(obs["adj_edit"], 4), "null_mean": round(float(na.mean()), 4), "z": round(float((obs["adj_edit"] - na.mean()) / (na.std() + 1e-12)), 2), "p_le": round(p_adj, 5)},
            "lag10_suf": {"obs": round(obs["lag10_suf"], 4), "null_mean": round(float(n10.mean()), 4), "z": round(float((obs["lag10_suf"] - n10.mean()) / (n10.std() + 1e-12)), 2), "p_ge": round(p_l10, 5)},
            "lag5_suf": {"obs": round(obs["lag5_suf"], 4), "null_mean": round(float(n5.mean()), 4), "z": round(float((obs["lag5_suf"] - n5.mean()) / (n5.std() + 1e-12)), 2), "p_ge": round(p_l5, 5)},
        }
        print(f"  {label:18s}: adj_edit={obs['adj_edit']:.4f}(null {na.mean():.4f}, p={p_adj:.4f}) | lag10={obs['lag10_suf']:.4f}(null {n10.mean():.4f}, p={p_l10:.4f}) | lag5={obs['lag5_suf']:.4f}(null {n5.mean():.4f}, p={p_l5:.4f})")

    # Cross-folio rotational 2-char prefix/suffix alignment on the 6 full ~30-label folios
    def cross_rot_score(wheels):
        vals = []
        for a, b in itertools.combinations(wheels, 2):
            m = min(len(a), len(b))
            a_s, b_s = a[:m], b[:m]
            best = 0.0
            for rot in range(m):
                br = b_s[rot:] + b_s[:rot]
                sc = sum((x[:2] == y[:2]) + (x[-2:] == y[-2:]) for x, y in zip(a_s, br)) / (2.0 * m)
                if sc > best:
                    best = sc
            vals.append(best)
        return float(np.mean(vals))

    obs_cr = cross_rot_score(full6)
    n_cr = np.array([cross_rot_score([[w[int(j)] for j in rng.permutation(len(w))] for w in full6]) for _ in range(500)])
    p_cr = float((1 + np.sum(n_cr >= obs_cr - 1e-12)) / 501)
    arm3["cross_folio_rot_full6"] = {
        "obs": round(obs_cr, 4), "null_mean": round(float(n_cr.mean()), 4),
        "z": round(float((obs_cr - n_cr.mean()) / (n_cr.std() + 1e-12)), 2), "p_ge": round(p_cr, 5),
    }
    print(f"  cross_folio_rot_6 : obs={obs_cr:.4f} (null {n_cr.mean():.4f}, z={arm3['cross_folio_rot_full6']['z']:+.2f}, p={p_cr:.4f})")

    # =========================================================================
    # ARM 4: Margin Sequences (f49v, f66r, f75v, f76r) & Facing-Page Alignment
    # =========================================================================
    print("\n=== ARM 4: Margin Sequences (f49v, f66r, f75v, f76r) & Line Alignment ===", flush=True)
    # Build ordered loci per page
    loci_by_pg = collections.defaultdict(list)
    seen_l = set()
    line_words = collections.defaultdict(list)
    line_meta = {}
    for r in recs:
        lid = r["line_id"]
        line_words[lid].append(r["word"])
        if lid not in seen_l:
            seen_l.add(lid)
            loci_by_pg[r["page_id"]].append(lid)
            line_meta[lid] = (r.get("locus_type") or "", r.get("paragraph_initial", False))

    def get_l0_seq(pg, start_idx=0):
        out = []
        for lid in loci_by_pg[pg]:
            lt, _ = line_meta[lid]
            if lt.endswith("L0"):
                out.extend(line_words[lid])
        return out[start_idx:]

    seqs_m = {
        "f49v": get_l0_seq("f49v"),
        "f66r_syms": get_l0_seq("f66r", 15),
        "f75v": get_l0_seq("f75v"),
        "f76r": get_l0_seq("f76r"),
    }
    # 4a) Pairwise LCS across all 6 pairs (focus: facing f75v vs f76r!)
    pair_lcs = {}
    for a, b in itertools.combinations(sorted(seqs_m.keys()), 2):
        sa, sb = seqs_m[a], seqs_m[b]
        obs_l = K.lcs_length(sa, sb)
        n_p = 5000
        nl = np.array([K.lcs_length(sa, [sb[int(j)] for j in rng.permutation(len(sb))]) for _ in range(n_p)])
        p = float((1 + np.sum(nl >= obs_l - 1e-12)) / (n_p + 1))
        pair_lcs[f"{a}|{b}"] = {"len_a": len(sa), "len_b": len(sb), "obs_lcs": int(obs_l), "null_mean": round(float(nl.mean()), 3), "p_ge": round(p, 5)}
    print("  Pairwise margin LCS:", {k: (v["obs_lcs"], v["null_mean"], v["p_ge"]) for k, v in pair_lcs.items()})

    # 4b) f49v 1-to-1 margin mark -> adjacent paragraph line correspondence
    f49v_pairs = []
    lids49 = loci_by_pg["f49v"]
    for i, lid in enumerate(lids49[:-1]):
        lt, _ = line_meta[lid]
        nxt_lt, _ = line_meta[lids49[i + 1]]
        if lt.endswith("L0") and len(nxt_lt) >= 2 and nxt_lt[1] == "P":
            mk = line_words[lid][0]
            pw = line_words[lids49[i + 1]]
            f49v_pairs.append((mk, pw[0], pw[-1]))
    f49v_m = [x[0] for x in f49v_pairs]
    f49v_w0 = [x[1] for x in f49v_pairs]
    obs_first_match = sum(1 for m, w in zip(f49v_m, f49v_w0) if w.startswith(m))
    obs_in_w0 = sum(1 for m, w in zip(f49v_m, f49v_w0) if m in w)
    obs_mi49 = K.mutual_info_pairs([list(zip(f49v_m, [w[0] for w in f49v_w0]))], lag=0) if False else None
    # Exact MI between mark and adjacent line's first char
    def mi_pair_lists(xs, ys):
        cx, cy, cxy = collections.Counter(xs), collections.Counter(ys), collections.Counter(zip(xs, ys))
        tot = len(xs)
        return sum((c / tot) * np.log2((c / tot) / ((cx[x] / tot) * (cy[y] / tot))) for (x, y), c in cxy.items())
    w0_ch = [w[0] for w in f49v_w0]
    obs_mi_49 = mi_pair_lists(f49v_m, w0_ch)
    n_p = 5000
    n_fm = np.empty(n_p); n_in = np.empty(n_p); n_mi = np.empty(n_p)
    for i in range(n_p):
        pm = [f49v_m[int(j)] for j in rng.permutation(len(f49v_m))]
        n_fm[i] = sum(1 for m, w in zip(pm, f49v_w0) if w.startswith(m))
        n_in[i] = sum(1 for m, w in zip(pm, f49v_w0) if m in w)
        n_mi[i] = mi_pair_lists(pm, w0_ch)
    f49v_align = {
        "n_pairs": len(f49v_pairs),
        "mark_eq_line_first_glyph": {"obs": obs_first_match, "null_mean": round(float(n_fm.mean()), 3), "p": round(float((1 + np.sum(n_fm >= obs_first_match)) / (n_p + 1)), 5)},
        "mark_in_line_first_word": {"obs": obs_in_w0, "null_mean": round(float(n_in.mean()), 3), "p": round(float((1 + np.sum(n_in >= obs_in_w0)) / (n_p + 1)), 5)},
        "mark_first_char_mi": {"obs": round(float(obs_mi_49), 4), "null_mean": round(float(n_mi.mean()), 4), "p": round(float((1 + np.sum(n_mi >= obs_mi_49 - 1e-12)) / (n_p + 1)), 5)},
    }
    print("  f49v mark->line alignment:", f49v_align)

    # 4c) f76r & f75v marked-line spacing regularity & paragraph-start enrichment
    sparse_align = {}
    for pg in ("f76r", "f75v"):
        lids = loci_by_pg[pg]
        p_idx = 0
        marked_p_idxs = []
        p_is_para_start = []
        pending_mark = None
        marked_pairs = []
        for lid in lids:
            lt, is_pi = line_meta[lid]
            if lt.endswith("L0"):
                pending_mark = line_words[lid][0]
            elif len(lt) >= 2 and lt[1] == "P":
                p_is_para_start.append(bool(is_pi))
                if pending_mark is not None:
                    marked_p_idxs.append(p_idx)
                    marked_pairs.append((pending_mark, line_words[lid][0]))
                    pending_mark = None
                p_idx += 1
        gaps = np.diff(marked_p_idxs)
        cv_obs = float(gaps.std() / max(1e-9, gaps.mean())) if len(gaps) >= 2 else 0.0
        n_lines = p_idx
        k_m = len(marked_p_idxs)
        null_cv = np.empty(5000)
        for i in range(5000):
            sub = np.sort(rng.choice(n_lines, size=k_m, replace=False))
            g = np.diff(sub)
            null_cv[i] = g.std() / max(1e-9, g.mean())
        p_reg = float((1 + np.sum(null_cv <= cv_obs + 1e-12)) / 5001)
        para_hits = sum(1 for idx in marked_p_idxs if p_is_para_start[idx])
        sparse_align[pg] = {
            "n_paragraph_lines": n_lines,
            "marked_line_positions": [int(x) for x in marked_p_idxs],
            "gaps": [int(x) for x in gaps],
            "gap_cv_obs": round(cv_obs, 4),
            "gap_cv_null_mean": round(float(null_cv.mean()), 4),
            "p_more_regular": round(p_reg, 5),
            "para_start_hits": para_hits,
            "total_para_starts": sum(p_is_para_start),
            "mark_first_word_pairs": marked_pairs,
        }
        print(f"  {pg} marked-line spacing: pos={marked_p_idxs} gaps={gaps.tolist()} CV={cv_obs:.3f} (null {null_cv.mean():.3f}, p_reg={p_reg:.4f}) para_starts={para_hits}/{sum(p_is_para_start)}")

    # 4d) f66r left-margin 15 short words recurrence in running text
    f66r_words15 = get_l0_seq("f66r", 0)[:15]
    run_w_cnt = collections.Counter(run_all)
    run_w_sec = collections.defaultdict(collections.Counter)
    for r in recs:
        lt = r.get("locus_type") or ""
        if len(lt) >= 2 and lt[1] == "P":
            run_w_sec[r["word"]][r.get("section") or "?"] += 1
    f66r_word_table = [
        {"word": w, "running_count": int(run_w_cnt[w]), "sections": dict(run_w_sec[w])}
        for w in f66r_words15
    ]
    n_found_f66 = sum(1 for x in f66r_word_table if x["running_count"] > 0)
    print(f"  f66r 15 left-margin words: {n_found_f66}/15 occur in main text; counts={[(x['word'], x['running_count']) for x in f66r_word_table]}")

    # =========================================================================
    # ARM 5: Paragraph-Opener Gallows Sequence in Quire Order & Ledger Coupling
    # =========================================================================
    print("\n=== ARM 5: Paragraph-Opener Gallows Sequence (Quire Order) & Ledger Coupling ===", flush=True)
    paras = []
    cur_p = None
    for r in recs:
        lt = r.get("locus_type") or ""
        if len(lt) < 2 or lt[1] != "P":
            continue
        pid = r.get("paragraph_id")
        if cur_p is None or cur_p["pid"] != pid:
            cur_p = {
                "pid": pid, "page": r["page_id"], "quire": r.get("quire") or "?",
                "sec": r.get("section") or "?", "cur": r.get("currier_language") or "?",
                "opener": first_gallows(r["word"]), "words": set(),
            }
            paras.append(cur_p)
        cur_p["words"].add(r["word"])

    by_quire = collections.defaultdict(list)
    for p in paras:
        by_quire[p["quire"]].append(p["opener"])
    quire_seqs = [v for v in by_quire.values() if len(v) >= 4]

    arm5_seq = {}
    for lag in (1, 7, 12):
        obs_mi = K.mutual_info_pairs(quire_seqs, lag=lag)
        null_mi = np.array([
            K.mutual_info_pairs([[q[int(j)] for j in rng.permutation(len(q))] for q in quire_seqs], lag=lag)
            for _ in range(2000)
        ])
        p_val = float((1 + np.sum(null_mi >= obs_mi - 1e-12)) / 2001)
        arm5_seq[f"lag_{lag}"] = {
            "obs_mi": round(obs_mi, 5), "null_mean": round(float(null_mi.mean()), 5),
            "z": round(float((obs_mi - null_mi.mean()) / (null_mi.std() + 1e-12)), 2), "p_ge": round(p_val, 5),
        }
        print(f"  Quire-order opener MI lag={lag:2d}: obs={obs_mi:.5f} (null {null_mi.mean():.5f}, z={arm5_seq[f'lag_{lag}']['z']:+.2f}, p={p_val:.4f})")

    # Ledger vocabulary coupling within each large (section, currier) stratum
    strata = collections.defaultdict(list)
    for p in paras:
        if len(p["words"]) >= 10:
            strata[(p["sec"], p["cur"])].append(p)

    # Precompute pairwise Jaccard per stratum for fast 2,000-perm test
    stratum_data = []
    for key, plist in sorted(strata.items()):
        if len(plist) < 15:
            continue
        m = len(plist)
        J = np.zeros((m, m), dtype=np.float64)
        for i in range(m):
            wi = plist[i]["words"]
            for j in range(i + 1, m):
                wj = plist[j]["words"]
                J[i, j] = len(wi & wj) / max(1, len(wi | wj))
        ops = [p["opener"] for p in plist]
        stratum_data.append((key, J, ops))

    def ledger_diff(ops_list):
        same_s = same_n = diff_s = diff_n = 0.0
        for (_, J, _), ops in zip(stratum_data, ops_list):
            m = len(ops)
            arr = np.asarray(ops)
            eq = (arr[:, None] == arr[None, :])
            tri = np.triu(np.ones((m, m), dtype=bool), k=1)
            sm = tri & eq
            dm = tri & (~eq)
            same_s += J[sm].sum(); same_n += sm.sum()
            diff_s += J[dm].sum(); diff_n += dm.sum()
        return float((same_s / max(1, same_n)) - (diff_s / max(1, diff_n)))

    obs_ops = [x[2] for x in stratum_data]
    obs_ld = ledger_diff(obs_ops)
    null_ld = np.array([
        ledger_diff([[ops[int(j)] for j in rng.permutation(len(ops))] for ops in obs_ops])
        for _ in range(1000)
    ])
    p_ld = float((1 + np.sum(null_ld >= obs_ld - 1e-12)) / 1001)
    arm5_ledger = {
        "n_strata": len(stratum_data),
        "n_paragraphs": sum(len(x[2]) for x in stratum_data),
        "obs_same_minus_diff_jaccard": round(obs_ld, 5),
        "null_mean": round(float(null_ld.mean()), 5),
        "z": round(float((obs_ld - null_ld.mean()) / (null_ld.std() + 1e-12)), 2),
        "p_ge": round(p_ld, 5),
    }
    print(f"  Ledger vocab coupling: diff={obs_ld:+.5f} (null {null_ld.mean():+.5f}, z={arm5_ledger['z']:+.2f}, p={p_ld:.4f})")

    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "arm1_quantity_slot_clusters": arm1,
        "arm2_daiin_profile": {
            "within_currier_section": arm2_dial,
            "istroke_family": istroke_summary,
            "vs_119_blind_plant_counts": plant_corrs,
        },
        "arm3_zodiac_day_numbers": arm3,
        "arm4_margin_sequences": {
            "pairwise_lcs": pair_lcs,
            "f49v_line_alignment": f49v_align,
            "sparse_margin_alignment": sparse_align,
            "f66r_15_words": f66r_word_table,
        },
        "arm5_paragraph_opener_sequence": {
            "quire_order_mi": arm5_seq,
            "ledger_vocab_coupling": arm5_ledger,
        },
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (K.RES / "numerals_and_sequences138.json").write_text(json.dumps(out, indent=2))
    print("\nDONE Round 138 in", out["elapsed_sec"], "s")


if __name__ == "__main__":
    main()
