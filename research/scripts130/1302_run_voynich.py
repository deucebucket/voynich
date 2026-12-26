#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 130 Step 2: Score all @165 traces + composites + f54r:11 dam-m on calibrated D_reg & D_head,
and run the cho + {l, r, m, y, s, d, g, n} contextual & distributional test (#376).

Requires controls_pilot130.json to exist with all_controls_pass == True (or explicit gate audit).
"""
import collections
import importlib.util
import json
import math
import pathlib
import pickle
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common130 as C130  # noqa: E402

RES = C130.WT / "results130"
T0 = time.time()


def log(*a):
    print("[%5.1fs]" % (time.time() - T0), *a, flush=True)


def render_composites(ph):
    """Render Owner's best Hudd 93 + turned d composite and overall best Hudd 161 + turned d composite."""
    spec_c = importlib.util.spec_from_file_location("comp165", C130.WT / "tools" / "glyphs" / "composite_165.py")
    C165 = importlib.util.module_from_spec(spec_c)
    sys.modules["comp165"] = C165
    spec_c.loader.exec_module(C165)

    cjson = json.loads((C130.WT / "results30" / "canon" / "composite_165" / "composite_165.json").read_text())
    p93 = cjson["primary"]["clean"]["hudd93_params"]

    # Locate Hudd 93 and Hudd 161 SVGs via ref_sets
    refs = {r["key"]: r["path"] for r in ph.T.ref_sets()["merchants_all"]}
    d_mask = ph.T.svg_mask(C130.WT / "results30" / "v2" / "glyphs" / "d.svg", 1000)

    out = {}
    if "hudd.93" in refs:
        b93 = ph.T.svg_mask(refs["hudd.93"], 300)
        out["comp_hudd93_d_clean"] = C165.render(
            b93, d_mask, p93["theta"], p93["s"], p93["dy"], p93["dx"], p93["orient"]
        )
    # Also find hudd.161 params from work/main_165_d.json if present
    main_work = C130.WT / "results30" / "canon" / "composite_165" / "work" / "main_165_d.json"
    if main_work.exists() and "hudd.161" in refs:
        mw = json.loads(main_work.read_text())
        rec161 = mw.get("hudd.161") or (mw.get("results", {}).get("hudd.161") if isinstance(mw, dict) else None)
        if isinstance(rec161, dict):
            p161 = rec161.get("clean_params") or rec161.get("params") or rec161.get("clean", {}).get("params")
            if isinstance(p161, dict) and "theta" in p161:
                b161 = ph.T.svg_mask(refs["hudd.161"], 300)
                out["comp_hudd161_d_clean"] = C165.render(
                    b161, d_mask, p161["theta"], p161["s"], p161["dy"], p161["dx"], p161["orient"]
                )
    return out


def run_context_test(by_line):
    """Pillar B: Positional & neighborhood context test for cho@165 (f54r:11) vs cho+{l,r,m,y,s,d,g,n}
    and vs all words ending in {m,l,r,y,g,d,n,s} in Herbal A / Hand 1."""
    # Locate exact cho@165 occurrence
    target_ctx = None
    cho_obs = collections.defaultdict(list)
    suf_obs = collections.defaultdict(list)
    suffixes = ("l", "r", "m", "y", "s", "d", "g", "n")

    for lid, rows in by_line.items():
        n = len(rows)
        ws = [r["word"] for r in rows]
        for i, r in enumerate(rows):
            w = r["word"]
            rec = {
                "line_id": lid,
                "page": r["page_id"],
                "hand": str(r["hand"]),
                "section": str(r["section"]),
                "currier": str(r["currier_language"]),
                "wi": i,
                "n_words": n,
                "pos": i / float(max(1, n - 1)),
                "is_bol": int(i == 0),
                "is_eol": int(i == n - 1),
                "lip": int(r.get("line_in_paragraph") or 1),
                "prev": ws[i - 1] if i > 0 else "<BOL>",
                "next": ws[i + 1] if i + 1 < n else "<EOL>",
                "line_has_dam": int("dam" in ws),
                "line_has_chor": int("chor" in ws),
            }
            if "165" in w:
                target_ctx = dict(rec, word=w, window=ws[max(0, i - 3):i + 4])
            for s in suffixes:
                if w == "cho" + s:
                    cho_obs["cho" + s].append(rec)
                if len(w) >= 2 and w.endswith(s) and "@" not in w:
                    suf_obs[s].append(rec)

    def summarize(records, label):
        if not records:
            return {"n": 0}
        n_all = len(records)
        in_ha = [r for r in records if r["section"] == "herbal" and r["currier"] == "A"]
        in_h1 = [r for r in records if r["hand"] == "1"]
        poss = np.array([r["pos"] for r in records], dtype=np.float64)
        eol_n = sum(r["is_eol"] for r in records)
        mid_n = sum((not r["is_eol"] and not r["is_bol"]) for r in records)
        lip_gt1 = sum(r["lip"] > 1 for r in records)
        prev_chor = sum(r["prev"] == "chor" for r in records)
        prev_cho = sum(r["prev"].startswith("cho") for r in records)
        next_dam = sum(r["next"] == "dam" for r in records)
        next_d = sum(r["next"].startswith("d") for r in records)
        next_m = sum(r["next"].endswith("m") for r in records)
        # Two-sided empirical p-value for target pos=0.5455
        tpos = target_ctx["pos"] if target_ctx else 6.0 / 11.0
        p_le = float((poss <= tpos).mean())
        p_ge = float((poss >= tpos).mean())
        p_two = min(1.0, 2.0 * min(p_le, p_ge))
        # Also Herbal A subset
        ha_eol = float(np.mean([r["is_eol"] for r in in_ha])) if in_ha else None
        ha_mid = float(np.mean([not r["is_eol"] and not r["is_bol"] for r in in_ha])) if in_ha else None
        ha_pos_med = float(np.median([r["pos"] for r in in_ha])) if in_ha else None
        return {
            "label": label,
            "n_total": n_all,
            "n_herbal_A": len(in_ha),
            "share_herbal_A": len(in_ha) / n_all,
            "n_hand1": len(in_h1),
            "share_hand1": len(in_h1) / n_all,
            "eol_count": eol_n,
            "eol_rate": eol_n / n_all,
            "midline_count": mid_n,
            "midline_rate": mid_n / n_all,
            "non_eol_rate": 1.0 - (eol_n / n_all),
            "pos_median": float(np.median(poss)),
            "pos_q25": float(np.percentile(poss, 25)),
            "pos_q75": float(np.percentile(poss, 75)),
            "target_pos_pct": p_le,
            "target_pos_p_two": p_two,
            "lip_gt1_rate": lip_gt1 / n_all,
            "prev_chor_count": prev_chor,
            "prev_cho_rate": prev_cho / n_all,
            "next_dam_count": next_dam,
            "next_d_init_rate": next_d / n_all,
            "next_m_final_rate": next_m / n_all,
            "herbal_A_eol_rate": ha_eol,
            "herbal_A_midline_rate": ha_mid,
            "herbal_A_pos_median": ha_pos_med,
        }

    cho_summary = {("cho" + s): summarize(cho_obs["cho" + s], "cho" + s) for s in suffixes}
    suf_summary = {("-" + s): summarize(suf_obs[s], "-" + s) for s in suffixes}

    # Naive-Bayes log-likelihood of f54r:11 context under each cho+X (Laplace smoothed alpha=0.5)
    # Features: (is_herbal_A, is_hand1, is_eol==0, is_midline==1, lip>1, prev_cho, next_d_init)
    ctx_ll = {}
    for s in ("l", "r", "m", "y", "s", "d", "g"):
        recs = cho_obs["cho" + s]
        n = len(recs)
        if n == 0:
            continue
        feats = [
            sum(r["section"] == "herbal" and r["currier"] == "A" for r in recs),
            sum(r["hand"] == "1" for r in recs),
            sum(r["is_eol"] == 0 for r in recs),
            sum(r["is_eol"] == 0 and r["is_bol"] == 0 for r in recs),
            sum(r["lip"] > 1 for r in recs),
            sum(r["prev"].startswith("cho") for r in recs),
            sum(r["next"].startswith("d") for r in recs),
        ]
        ll = sum(math.log((k + 0.5) / (n + 1.0)) for k in feats)
        ctx_ll["cho" + s] = round(ll, 4)

    return {
        "target": target_ctx,
        "cho_words": cho_summary,
        "final_glyph_all_words": suf_summary,
        "context_log_likelihood": dict(sorted(ctx_ll.items(), key=lambda kv: -kv[1])),
    }


def main():
    pilot = json.loads((RES / "controls_pilot130.json").read_text())
    with open(C130.CACHE_DIR / "calib130.pkl", "rb") as fh:
        calib = pickle.load(fh)
    log("Pilot gates:", pilot["gates"], "all_controls_pass:", pilot["all_controls_pass"])

    payload = C130.build_or_load_crops()
    classes = payload["classes"]
    bank = C130.build_class_bank(classes, max_head_templates=20)
    ph, _ = C130._load_helper_modules()

    # Load all 5 @165 queries
    a165 = ph.at165_masks()
    queries = {
        f"at165_{k}": a165[k]
        for k in ("corrected_head_stem", "corrected_head_stem_foot", "without_diagonal", "with_diagonal")
    }
    queries["at165_v2_svg"] = ph.T.svg_mask(C130.WT / "results30" / "v2" / "glyphs" / "at165.svg", 1000)

    # Render composites & f54r:11 dam m
    composites = render_composites(ph)
    log("Rendered composites:", list(composites.keys()))

    # Font v3 unified masters (read-only)
    v3_dir = C130.WT / "results95" / "font_v3" / "glyphs" / "VoynichWorkshop"
    v3_master_reps = {}
    for c in sorted(bank):
        p = v3_dir / f"{c}.svg"
        if p.exists():
            v3_master_reps[c] = C130.make_rep(ph.T.svg_mask(p, 1000))

    comp_reps = {k: C130.make_rep(m) for k, m in composites.items()}
    dam_m_reps = [C130.make_rep(m) for m, _ in payload["f54r_dam_m"]]

    loo_reg, med_reg, p95_reg = calib["loo_reg"], calib["med_reg"], calib["p95_reg"]
    loo_head, med_head, p95_head, k_head = calib["loo_head"], calib["med_head"], calib["p95_head"], calib["k_head"]

    # Score every @165 trace
    at165_res = {}
    for qn, qm in queries.items():
        rq = C130.make_rep(qm)
        pr_reg = C130.score_d_reg_profile(rq, bank, med_reg, p95_reg, loo_reg)
        pr_head = C130.score_d_head_profile(rq, bank, med_head, p95_head, loo_head, k_head=k_head)

        # Direct distance to Font v3 masters
        d_v3_master = {c: round(C130.d_reg_pair(rq, mr), 4) for c, mr in v3_master_reps.items()}
        # Direct distance to composites (same D_reg scale + scaled by m intra-class median for TI comparison)
        d_comp = {}
        for ck, cr in comp_reps.items():
            d_val = C130.d_reg_pair(rq, cr)
            d_comp[ck] = {
                "D_reg": round(d_val, 4),
                "TI_vs_m_scale": round(d_val / med_reg["m"], 4),
                "TI_vs_best_ordinary_scale": round(d_val / med_reg[pr_reg["nearest"]], 4),
            }
        # Direct distance to f54r:11 dam m (if cropped)
        d_dam_m = [round(C130.d_reg_pair(rq, dr), 4) for dr in dam_m_reps]

        # Direct D_head to f54r:11 dam m
        hq = C130.prepare_head_query(rq)
        d_head_dam_m = [
            round(C130.d_head_pair(hq, [C130.make_scaled_template(dr["tight"], s) for s in C130.HEAD_SCALES]), 4)
            for dr in dam_m_reps
        ]

        at165_res[qn] = {
            "D_reg": pr_reg,
            "D_head": pr_head,
            "D_reg_to_v3_masters_top6": sorted(d_v3_master.items(), key=lambda kv: kv[1])[:6],
            "D_reg_to_v3_masters_cand": {c: d_v3_master.get(c) for c in C130.CAND_EXT},
            "vs_composites": d_comp,
            "vs_f54r_l11_dam_m": {"D_reg": d_dam_m, "D_head": d_head_dam_m},
        }
        log(
            "%-28s | D_reg: near=%-6s (TI=%.2f, in=%s) TI_m=%.2f(in=%s) | D_head: near=%-6s (TI=%.2f, in=%s) TI_m=%.2f(in=%s) | comp93=%.3f"
            % (
                qn,
                pr_reg["nearest"], pr_reg["TI"][pr_reg["nearest"]], pr_reg["inside"][pr_reg["nearest"]],
                pr_reg["TI"]["m"], pr_reg["inside"]["m"],
                pr_head["nearest"], pr_head["TI"][pr_head["nearest"]], pr_head["inside"][pr_head["nearest"]],
                pr_head["TI"]["m"], pr_head["inside"]["m"],
                d_comp.get("comp_hudd93_d_clean", {}).get("D_reg", float("nan")),
            )
        )

    # Also score f54r:11 dam m itself as a sanity check (should score cleanly inside m!)
    dam_m_profiles = []
    for idx, (dm, meta) in enumerate(payload["f54r_dam_m"]):
        rd = C130.make_rep(dm)
        dam_m_profiles.append({
            "meta": meta,
            "D_reg": C130.score_d_reg_profile(rd, bank, med_reg, p95_reg, loo_reg),
            "D_head": C130.score_d_head_profile(rd, bank, med_head, p95_head, loo_head, k_head=k_head),
        })

    # Pillar B: Context test
    by_line = C130.load_context_corpus()
    ctx_res = run_context_test(by_line)
    log("CONTEXT target:", ctx_res["target"])
    log("CONTEXT cho_words summary:")
    for w, info in ctx_res["cho_words"].items():
        if info.get("n_total", 0) > 0:
            log("  %-6s n=%3d (HA=%3d, H1=%3d) eol=%.3f mid=%.3f med_pos=%.3f p_pos=%.3f next_d=%.3f" % (
                w, info["n_total"], info["n_herbal_A"], info["n_hand1"],
                info["eol_rate"], info["midline_rate"], info["pos_median"], info["target_pos_p_two"],
                info["next_d_init_rate"],
            ))
    log("CONTEXT log_likelihood:", ctx_res["context_log_likelihood"])

    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "pilot_gates": pilot["gates"],
        "all_controls_pass": pilot["all_controls_pass"],
        "at165": at165_res,
        "f54r_l11_dam_m_sanity": dam_m_profiles,
        "context": ctx_res,
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (RES / "at165_sharp130.json").write_text(json.dumps(out, indent=2))
    log("Saved results130/at165_sharp130.json")


if __name__ == "__main__":
    main()
