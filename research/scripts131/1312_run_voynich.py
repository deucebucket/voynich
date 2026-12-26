#!/usr/bin/env python3
"""Round 131 Step 2: Run real Voynich within-page label o-register variant-pair analysis (#332).

Requires controls_pilot131.json to exist with all_controls_pass == True.
Writes results131/label_o_register131.json.
"""
import collections
import json
import pathlib
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import importlib.util
_spec = importlib.util.spec_from_file_location("p131", HERE / "1311_controls_pilot.py")
P131 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P131)

RES = P131.RES
T0 = time.time()


def list_matched_pairs(data):
    """Collect every concrete within-page (label o-X, paragraph qo-X / ch-X) pair for inspection."""
    pairs = []
    for p in data["pages"]:
        sec, cur, hand = data["p_meta"][p]
        par_set = set(data["p_par"][p])
        for w in sorted(set(data["p_lab"][p])):
            if w.startswith("o") and len(w) >= 3:
                stem = w[1:]
                has_qo = ("qo" + stem) in par_set
                has_ch = ("ch" + stem) in par_set
                has_sh = ("sh" + stem) in par_set
                has_ex = w in par_set
                if has_qo or has_ch:
                    pairs.append({
                        "page": p, "section": sec, "currier": cur, "hand": hand,
                        "label": w,
                        "par_qo": ("qo" + stem) if has_qo else None,
                        "par_ch": ("ch" + stem) if has_ch else None,
                        "par_sh": ("sh" + stem) if has_sh else None,
                        "label_also_verbatim_in_par": has_ex,
                    })
    return pairs


def run_subset(data, subset_pages, label, n_draws=2000, seed=131900, use_types=True):
    # Restrict data dict to subset_pages
    sub_strata = collections.defaultdict(list)
    for p in subset_pages:
        sub_strata[data["page_stratum"][p]].append(p)
    # Merge any singleton stratum
    final_st = collections.defaultdict(list)
    for k, ps in sub_strata.items():
        key = k if len(ps) >= 2 else ("SUB", "ANY")
        final_st[key].extend(ps)
    p_st = {p: k for k, ps in final_st.items() for p in ps}
    sub_data = dict(data, pages=subset_pages, strata=dict(final_st), page_stratum=p_st)

    obs = P131.eval_variant_pairs(subset_pages, data["p_lab"], data["p_par"], use_types=use_types)
    nulls = P131.run_nulls(sub_data, data["p_lab"], n_draws=n_draws, seed=seed, use_types=use_types)
    scored = P131.score_against_nulls(obs, nulls)
    return {
        "label": label,
        "n_pages": len(subset_pages),
        "n_o": obs["n_o"],
        "n_o_nonverb": obs["n_o_nonverb"],
        "n_par_qo": obs["n_par_qo"],
        "P_exact_share": round(obs["P_exact_share"], 5),
        "P_ch": round(obs["P_ch"], 5),
        "scores": scored,
    }


def main():
    pilot = json.loads((RES / "controls_pilot131.json").read_text())
    assert pilot["all_controls_pass"], "Controls pilot did not pass!"

    data = P131.load_pages()
    primary_types = run_subset(data, data["pages"], "primary_all40_types", n_draws=2000, seed=131901, use_types=True)
    secondary_tokens = run_subset(data, data["pages"], "secondary_all40_tokens", n_draws=2000, seed=131902, use_types=False)

    # Major section strata
    pharma_pages = [p for p in data["pages"] if data["p_meta"][p][0] == "pharmaceutical"]
    bio_pages = [p for p in data["pages"] if data["p_meta"][p][0] == "biological"]
    herbal_pages = [p for p in data["pages"] if data["p_meta"][p][0] == "herbal"]

    stratum_pharma = run_subset(data, pharma_pages, "stratum_pharmaceutical_15", n_draws=2000, seed=131903, use_types=True)
    stratum_bio = run_subset(data, bio_pages, "stratum_biological_11", n_draws=2000, seed=131904, use_types=True)
    stratum_herbal = run_subset(data, herbal_pages, "stratum_herbal_5", n_draws=2000, seed=131905, use_types=True)

    # Also compute overall o-initial rates on labels vs paragraphs (confirming C9)
    tot_lab = sum(len(data["p_lab"][p]) for p in data["pages"])
    tot_lab_o = sum(1 for p in data["pages"] for w in data["p_lab"][p] if w.startswith("o"))
    tot_par = sum(len(data["p_par"][p]) for p in data["pages"])
    tot_par_o = sum(1 for p in data["pages"] for w in data["p_par"][p] if w.startswith("o"))
    tot_par_qo = sum(1 for p in data["pages"] for w in data["p_par"][p] if w.startswith("qo"))

    # Preregistered verdict on primary_all40_types
    cp = primary_types["scores"]["cross_page"]
    fl = primary_types["scores"]["freq_len"]
    nc_para = pilot["NC_PARA_SPLIT"]

    sig_both_qo = (cp["P_qo"]["p_holm"] < 0.05 and fl["P_qo"]["p_holm"] < 0.05)
    sig_both_qoch = (cp["P_qo_or_ch"]["p_holm"] < 0.05 and fl["P_qo_or_ch"]["p_holm"] < 0.05)
    sig_any = sig_both_qo or sig_both_qoch or (cp["P_rev_qo"]["p_holm"] < 0.05)

    obs_qo = cp["P_qo"]["obs"]
    obs_qoch = cp["P_qo_or_ch"]["obs"]
    obs_qonv = cp["P_qo_excl_verbatim"]["obs"]
    obs_qochnv = cp["P_qoch_excl_verbatim"]["obs"]

    if (sig_both_qo and cp["P_qo"]["diff"] >= 0.10 and obs_qo > nc_para["P_qo_mean"] + 2 * nc_para["P_qo_sd"]) or \
       (sig_both_qoch and cp["P_qo_or_ch"]["diff"] >= 0.10 and obs_qoch > nc_para["P_qo_or_ch_mean"] + 2 * nc_para["P_qo_or_ch_sd"]):
        verdict = "LAYOUT_SPELLING_RULE"
    elif sig_any:
        verdict = "SAME_PAGE_STEM_SHARING_ONLY"
    else:
        verdict = "DISTINCT_WORD_CLASS_NULL"

    pairs = list_matched_pairs(data)
    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "verdict": verdict,
        "corpus_summary": {
            "n_pages": len(data["pages"]),
            "total_label_tokens": tot_lab,
            "label_o_rate": round(tot_lab_o / max(1, tot_lab), 4),
            "total_par_tokens": tot_par,
            "par_o_rate": round(tot_par_o / max(1, tot_par), 4),
            "par_qo_rate": round(tot_par_qo / max(1, tot_par), 4),
        },
        "nc_para_split_baseline": nc_para,
        "primary_all40_types": primary_types,
        "secondary_all40_tokens": secondary_tokens,
        "strata": {
            "pharmaceutical": stratum_pharma,
            "biological": stratum_bio,
            "herbal": stratum_herbal,
        },
        "n_matched_pairs": len(pairs),
        "n_matched_pairs_nonverbatim": sum(1 for x in pairs if not x["label_also_verbatim_in_par"]),
        "matched_pairs": pairs,
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (RES / "label_o_register131.json").write_text(json.dumps(out, indent=2))
    print("VERDICT:", verdict)
    for k in ("primary_all40_types", "secondary_all40_tokens"):
        s = out[k]["scores"]
        print(f"=== {k} (n_o={out[k]['n_o']}, exact_share={out[k]['P_exact_share']}) ===")
        for nn in ("cross_page", "freq_len"):
            print(f"  [{nn}]")
            for mk, mv in s[nn].items():
                print(f"    {mk:22s}: obs={mv['obs']:.4f} null={mv['null_mean']:.4f}+/-{mv['null_sd']:.4f} diff={mv['diff']:+.4f} z={mv['z']:+.2f} p={mv['p']:.4f} p_holm={mv.get('p_holm')}")
    print("NC_PARA_SPLIT baseline: P_qo=%.4f+/-%.4f P_qo_or_ch=%.4f+/-%.4f P_exact=%.4f P_qo_nv=%.4f P_qoch_nv=%.4f" % (
        nc_para["P_qo_mean"], nc_para["P_qo_sd"], nc_para["P_qo_or_ch_mean"], nc_para["P_qo_or_ch_sd"],
        nc_para["P_exact_share_mean"], nc_para["P_qo_excl_verbatim_mean"], nc_para["P_qoch_excl_verbatim_mean"]
    ))
    print("Strata summary:")
    for sk, sv in out["strata"].items():
        cp_s = sv["scores"]["cross_page"]
        print(f"  {sk:16s} (n_p={sv['n_pages']:2d}, n_o={sv['n_o']:3d}): P_qo={cp_s['P_qo']['obs']:.3f}(null {cp_s['P_qo']['null_mean']:.3f}, p={cp_s['P_qo']['p']:.3f}) P_qoch={cp_s['P_qo_or_ch']['obs']:.3f}(null {cp_s['P_qo_or_ch']['null_mean']:.3f}, p={cp_s['P_qo_or_ch']['p']:.3f})")


if __name__ == "__main__":
    main()
