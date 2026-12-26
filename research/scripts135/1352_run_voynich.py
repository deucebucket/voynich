#!/usr/bin/env python3
"""Round 135 Step 2: Real Voynich Gallows Substitutability Test (p/f vs t/k, cph/cfh vs cth/ckh, qo/o) (#169).

Requires results135/controls_pilot135.json with all_controls_pass == True.
Writes results135/gallows_substitutability135.json.
"""
import collections
import importlib.util
import json
import pathlib
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("p135", HERE / "1351_controls_pilot.py")
P135 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P135)

RES = P135.RES
T0 = time.time()


def score_mode(l1_words, body_words, u_p, u_f, t_ref, k_ref, cands, pos_mode, seed=135900):
    cp = P135.frame_counter(l1_words, u_p, pos_mode)
    cf = P135.frame_counter(l1_words, u_f, pos_mode)
    body_set = set(body_words)
    bc = {x: P135.frame_counter(body_words, x, pos_mode) for x in cands}

    # Raw & normalized metrics for every candidate replacement
    def table_for(src_counter, src_name):
        tot_toks = sum(src_counter.values())
        rows = {}
        for x in cands:
            hits_tok = sum(cnt for (l, r), cnt in src_counter.items() if (l + x + r) in body_set)
            hits_type = sum(1 for (l, r) in src_counter if (l + x + r) in body_set)
            rows[x] = {
                "body_frames_n": sum(bc[x].values()),
                "body_frame_types": len(bc[x]),
                "raw_tok_hit_rate": round(hits_tok / max(1, tot_toks), 4),
                "raw_type_hit_rate": round(hits_type / max(1, len(src_counter)), 4),
                "cos_raw": round(P135.cos_sim(src_counter, bc[x], False), 4),
                "cos_log": round(P135.cos_sim(src_counter, bc[x], True), 4),
                "js_sim": round(P135.js_sim(src_counter, bc[x]), 4),
            }
        ranked_log = sorted(cands, key=lambda x: -rows[x]["cos_log"])
        ranked_js = sorted(cands, key=lambda x: -rows[x]["js_sim"])
        return {
            "src": src_name,
            "n_tokens": tot_toks,
            "n_types": len(src_counter),
            "ranked_by_cos_log": ranked_log,
            "ranked_by_js_sim": ranked_js,
            "candidates": rows,
        }

    # Build token-level frame lists for exact permutation test of diagonal specificity
    fp_p = [k for k, cnt in cp.items() for _ in range(cnt)]
    fp_f = [k for k, cnt in cf.items() for _ in range(cnt)]
    diag = P135.diag_perm_test(fp_p, fp_f, bc[t_ref], bc[k_ref], n_perm=2000, seed=seed)
    return {
        "p_table": table_for(cp, u_p),
        "f_table": table_for(cf, u_f),
        "diag_specificity": diag,
    }


def same_page_coupling(lines, cands=("t", "k", "qo", "qot", "o", "ot"), n_perm=1000, seed=135950):
    """For first-line p-words (and f-words) on page P, how often does the X-substituted word appear
    in page P's OWN body lines vs a within-(section, currier) cross-page permutation null?"""
    rng = np.random.default_rng(seed)
    l1_by_p = collections.defaultdict(list)
    body_by_p = collections.defaultdict(set)
    p_stratum = {}
    for _, pg, sec, cur, hand, lip, ws in lines:
        p_stratum[pg] = (sec, cur)
        if lip == 1:
            l1_by_p[pg].extend(ws)
        else:
            body_by_p[pg].update(ws)
    pages = sorted(set(l1_by_p) & set(body_by_p))
    strata = collections.defaultdict(list)
    for pg in pages:
        strata[p_stratum[pg]].append(pg)
    # Merge singleton strata
    fin_st = collections.defaultdict(list)
    for k, ps in strata.items():
        fin_st[k if len(ps) >= 2 else ("OTHER", "ANY")].extend(ps)

    out = {}
    for src in ("p", "f"):
        src_frames = {pg: [w[1:] for w in l1_by_p[pg] if w.startswith(src) and len(w) > 1] for pg in pages}
        tot = sum(len(v) for v in src_frames.values())
        sub = {}
        for x in cands:
            obs_hits = sum(1 for pg in pages for st in src_frames[pg] if (x + st) in body_by_p[pg]) / max(1, tot)
            null_vals = np.empty(n_perm)
            for r in range(n_perm):
                h = 0
                for _, ps in fin_st.items():
                    perm = rng.permutation(len(ps))
                    for i, pg in enumerate(ps):
                        bset = body_by_p[ps[int(perm[i])]]
                        for st in src_frames[pg]:
                            if (x + st) in bset:
                                h += 1
                null_vals[r] = h / max(1, tot)
            mu, sd = float(null_vals.mean()), float(null_vals.std())
            p_val = float((1 + np.sum(null_vals >= obs_hits - 1e-12)) / (n_perm + 1))
            sub[x] = {
                "n_src_toks": tot,
                "obs": round(obs_hits, 4),
                "null_mean": round(mu, 4),
                "null_sd": round(sd, 4),
                "excess": round(obs_hits - mu, 4),
                "z": round((obs_hits - mu) / (sd + 1e-12), 2),
                "p": round(p_val, 5),
            }
        out[src] = sub
    return out


def main():
    pilot = json.loads((RES / "controls_pilot135.json").read_text())
    assert pilot["all_controls_pass"], "Controls pilot failed!"

    lines = P135.load_voynich_para_lines()
    l1_words = [w for _, _, _, _, _, lip, ws in lines if lip == 1 for w in ws]
    body_words = [w for _, _, _, _, _, lip, ws in lines if lip > 1 for w in ws]

    cands_init = ["t", "k", "qo", "qot", "qok", "o", "ot", "ok", "ch", "sh", "d", "s", "l", "r"]
    cands_bench = ["cth", "ckh", "ch", "sh", "t", "k"]

    res_init = score_mode(l1_words, body_words, "p", "f", "t", "k", cands_init, "initial", seed=135901)
    res_all = score_mode(l1_words, body_words, "p", "f", "t", "k", cands_init, "all", seed=135902)
    res_bench = score_mode(l1_words, body_words, "cph", "cfh", "cth", "ckh", cands_bench, "bench", seed=135903)

    # Currier A and Currier B separately (standalone initial)
    l1_A = [w for _, _, _, cur, _, lip, ws in lines if lip == 1 and cur == "A" for w in ws]
    bd_A = [w for _, _, _, cur, _, lip, ws in lines if lip > 1 and cur == "A" for w in ws]
    l1_B = [w for _, _, _, cur, _, lip, ws in lines if lip == 1 and cur == "B" for w in ws]
    bd_B = [w for _, _, _, cur, _, lip, ws in lines if lip > 1 and cur == "B" for w in ws]
    res_init_A = score_mode(l1_A, bd_A, "p", "f", "t", "k", cands_init, "initial", seed=135904)
    res_init_B = score_mode(l1_B, bd_B, "p", "f", "t", "k", cands_init, "initial", seed=135905)

    # Within-page coupling
    page_cpl = same_page_coupling(lines)

    # First-line vs body rate inventory (confirming #169 counts cleanly)
    n_l1, n_bd = len(l1_words), len(body_words)
    rates = {}
    for u in ("p", "f", "t", "k", "cph", "cfh", "cth", "ckh", "qo"):
        if len(u) == 1:
            c1 = sum(1 for w in l1_words if u in w and f"c{u}h" not in w)
            c2 = sum(1 for w in body_words if u in w and f"c{u}h" not in w)
        else:
            c1 = sum(1 for w in l1_words if u in w)
            c2 = sum(1 for w in body_words if u in w)
        rates[u] = {
            "l1_count": c1, "l1_per_1k": round(1000 * c1 / max(1, n_l1), 2),
            "body_count": c2, "body_per_1k": round(1000 * c2 / max(1, n_bd), 2),
            "l1_share": round(c1 / max(1, c1 + c2), 4),
        }

    # Verdict on certified primary mode (standalone_all_positions)
    p_top = res_all["p_table"]["ranked_by_js_sim"][0]
    f_top = res_all["f_table"]["ranked_by_js_sim"][0]
    dg = res_all["diag_specificity"]
    if p_top == "t" and f_top == "k" and dg["js_sim"]["obs"] > 0 and dg["js_sim"]["p"] < 0.01:
        verdict = "DECORATED_1TO1_PAIR_p_eq_t_f_eq_k"
    elif p_top in ("t", "k") and f_top in ("t", "k"):
        verdict = "SHARED_GALLOWS_CLASS_NO_1TO1_SPLIT"
    elif p_top in ("qo", "qot", "o", "ot"):
        verdict = "QO_OR_O_LIGATURE"
    else:
        verdict = "DISTINCT_FIRSTLINE_CLASS_OR_MIXED"

    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "verdict": verdict,
        "rates_per_1k": rates,
        "standalone_initial": res_init,
        "standalone_all_positions": res_all,
        "bench_gallows": res_bench,
        "currier_A_initial": res_init_A,
        "currier_B_initial": res_init_B,
        "same_page_coupling": page_cpl,
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (RES / "gallows_substitutability135.json").write_text(json.dumps(out, indent=2))
    print("VERDICT:", verdict)
    for label, block in [("INITIAL", res_init), ("ALL_POS", res_all), ("BENCH", res_bench), ("CURRIER_A", res_init_A), ("CURRIER_B", res_init_B)]:
        pt, ft, d = block["p_table"], block["f_table"], block["diag_specificity"]
        print(f"=== {label} ===")
        print("  p top5 (cos_log):", [(x, pt["candidates"][x]["cos_log"], pt["candidates"][x]["js_sim"], pt["candidates"][x]["raw_tok_hit_rate"]) for x in pt["ranked_by_cos_log"][:5]])
        print("  f top5 (cos_log):", [(x, ft["candidates"][x]["cos_log"], ft["candidates"][x]["js_sim"], ft["candidates"][x]["raw_tok_hit_rate"]) for x in ft["ranked_by_cos_log"][:5]])
        print("  DIAG specificity:", d)
    print("=== SAME-PAGE COUPLING ===")
    for src, sub in page_cpl.items():
        print(f"  {src}:", {x: (v["obs"], v["null_mean"], v["z"], v["p"]) for x, v in sub.items()})


if __name__ == "__main__":
    main()
