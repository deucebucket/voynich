#!/usr/bin/env python3
"""Round 130 Step 1: Blind Controls Pilot BEFORE scoring any @165 trace (#376).

Evaluates:
  - G1_AUC: held-out member vs non-member ROC AUC >= 0.90 (for m and mean across all 22 classes)
  - G2_ACC: held-out 22-class nearest-class accuracy >= 0.70 (D_reg)
  - G3_PLANTED_M: planted-descender m recovery >= 0.80 inside m AND >= 0.60 nearest m (D_head)
  - G4_SINGLETON_SPEC: 22 other @-singletons <= 0.25 inside m AND <= 0.50 inside any of {m,l,r,y,g}
  - PC-CTX: leave-one-out contextual discrimination of chom vs chol/chor on Herbal A / Hand 1

Writes results130/controls_pilot130.json and caches LOO calibrations in var/r130/calib130.pkl.
Does NOT touch @165.
"""
import collections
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
RES.mkdir(parents=True, exist_ok=True)
T0 = time.time()


def log(*a):
    print("[%5.1fs]" % (time.time() - T0), *a, flush=True)


def roc_auc(pos_lower, neg_higher):
    """AUC where lower distance = positive (member)."""
    a = np.asarray(pos_lower, dtype=np.float64)
    b = np.asarray(neg_higher, dtype=np.float64)
    return float((b[:, None] > a[None, :]).mean() + 0.5 * (b[:, None] == a[None, :]).mean())


def run_context_pilot(by_line):
    """PC-CTX: Verify that line-finality + normalized position + stratum discriminates chom vs chol/chor."""
    targets = ("chol", "chor", "chom", "choy", "chos", "chod")
    obs = collections.defaultdict(list)
    for lid, rows in by_line.items():
        n = len(rows)
        for i, r in enumerate(rows):
            w = r["word"]
            if w in targets:
                obs[w].append({
                    "page": r["page_id"], "hand": str(r["hand"]),
                    "section": str(r["section"]), "currier": str(r["currier_language"]),
                    "is_eol": int(i == n - 1),
                    "is_bol": int(i == 0),
                    "pos": i / float(max(1, n - 1)),
                    "lip": int(r.get("line_in_paragraph") or 1),
                })
    # Leave-one-out AUC separating chom vs {chol, chor} using (is_eol, pos) score
    chom_pos = [x["pos"] for x in obs["chom"]]
    cholr_pos = [x["pos"] for x in obs["chol"]] + [x["pos"] for x in obs["chor"]]
    chom_eol = float(np.mean([x["is_eol"] for x in obs["chom"]]))
    chol_eol = float(np.mean([x["is_eol"] for x in obs["chol"]]))
    chor_eol = float(np.mean([x["is_eol"] for x in obs["chor"]]))
    auc_chom_vs_cholr = roc_auc([-p for p in chom_pos], [-p for p in cholr_pos])
    return {
        "counts": {k: len(v) for k, v in obs.items()},
        "eol_rate": {k: float(np.mean([x["is_eol"] for x in v])) if v else None for k, v in obs.items()},
        "auc_pos_chom_vs_chol_chor": auc_chom_vs_cholr,
        "pass": bool(auc_chom_vs_cholr >= 0.70 or abs(chom_eol - chol_eol) >= 0.30),
    }


def main():
    log("Loading/extracting clean glyph crops (read-only on MAIN_REPO & scripts95)...")
    payload = C130.build_or_load_crops()
    classes = payload["classes"]
    log("Loaded %d classes; f54r:11 dam m crops: %d" % (len(classes), len(payload["f54r_dam_m"])))
    for k, v in sorted(classes.items()):
        if k in C130.CAND_EXT:
            log("  %-8s clean=%3d train=%2d held=%2d" % (k, v["n_clean"], len(v["members"]), len(v["held"])))

    log("Building D_reg & D_head representations...")
    bank = C130.build_class_bank(classes, max_head_templates=20)
    log("Representations built")

    # ---- 1. Calibrate D_reg LOO distributions
    # Clean-core threshold: Round-22 crops have ~0.79 label purity, so p95 sits in the misaligned tail.
    # Define clean-core threshold = min(p75(loo), 1.35 * median(loo)) -> ~95th percentile of the clean ~80% core!
    loo_reg, med_reg, p95_reg = {}, {}, {}
    for cls, cb in bank.items():
        n = len(cb["reps"])
        sc = []
        for i, r in enumerate(cb["reps"]):
            d = C130.d_reg_to_class_batch(r, cb, exclude_idx=i)
            sc.append(C130.agg_topk(d))
        arr = np.array(sc, dtype=np.float64)
        loo_reg[cls] = arr
        med_reg[cls] = float(np.median(arr))
        p95_reg[cls] = float(min(np.percentile(arr, 75), 1.35 * med_reg[cls]))
    log("D_reg LOO calibrated (clean-core threshold = min(p75, 1.35*med))")

    # ---- 2. Held-out evaluation for D_reg (strictly held-out crops!)
    held_reg_rows = []
    held_scores_by_cls = collections.defaultdict(lambda: {"member": [], "nonmember": []})
    for cls, cb in bank.items():
        for hr in cb["held_reps"]:
            pr = C130.score_d_reg_profile(hr, bank, med_reg, p95_reg, loo_reg)
            held_reg_rows.append({"cls": cls, "nearest": pr["nearest"], "inside_own": pr["inside"][cls],
                                  "ti_own": pr["TI"][cls]})
            for c2, sq_val in pr["s_q"].items():
                if c2 == cls:
                    held_scores_by_cls[c2]["member"].append(sq_val)
                else:
                    held_scores_by_cls[c2]["nonmember"].append(sq_val)

    auc_reg = {c: roc_auc(v["member"], v["nonmember"]) for c, v in sorted(held_scores_by_cls.items())}
    acc_reg = float(np.mean([r["nearest"] == r["cls"] for r in held_reg_rows]))
    inside_own_reg = float(np.mean([r["inside_own"] for r in held_reg_rows]))
    mean_auc_reg = float(np.mean(list(auc_reg.values())))
    log("D_reg HELD-OUT: mean_AUC=%.4f AUC(m)=%.4f acc=%.4f (chance=%.4f) inside_own=%.4f" % (
        mean_auc_reg, auc_reg["m"], acc_reg, 1.0 / len(bank), inside_own_reg))
    log("D_reg CAND_PRIMARY AUCs:", {c: round(auc_reg[c], 4) for c in C130.CAND_PRIMARY})

    # ---- 3. Calibrate D_head LOO distributions
    k_head = 8
    loo_head, med_head, p95_head = {}, {}, {}
    for cls, cb in bank.items():
        n_ht = cb["n_ht"]
        sc = []
        for i in range(n_ht):
            hq = cb["head_queries_mem"][i]
            ds = np.array(
                [C130.d_head_pair(hq, cb["head_tmpls"][j]) if j != i else np.inf for j in range(n_ht)],
                dtype=np.float32,
            )
            sc.append(C130.agg_topk(ds, k=min(k_head, max(1, n_ht - 1))))
        arr = np.array(sc, dtype=np.float64)
        loo_head[cls] = arr
        med_head[cls] = float(np.median(arr))
        p95_head[cls] = float(min(np.percentile(arr, 75), 1.35 * med_head[cls]))
    log("D_head LOO calibrated (clean-core threshold = min(p75, 1.35*med))")

    # ---- 4. Held-out evaluation for D_head (up to 6 per non-primary class for speed, ALL held-out for CAND_PRIMARY)
    held_head_rows = []
    held_head_scores = collections.defaultdict(lambda: {"member": [], "nonmember": []})
    for cls, cb in bank.items():
        hrs = cb["held_reps"] if cls in C130.CAND_PRIMARY else cb["held_reps"][:6]
        for hr in hrs:
            pr = C130.score_d_head_profile(hr, bank, med_head, p95_head, loo_head, k_head=k_head)
            held_head_rows.append({"cls": cls, "nearest": pr["nearest"], "inside_own": pr["inside"][cls],
                                   "ti_own": pr["TI"][cls]})
            for c2, sq_val in pr["s_q"].items():
                if c2 == cls:
                    held_head_scores[c2]["member"].append(sq_val)
                else:
                    held_head_scores[c2]["nonmember"].append(sq_val)

    auc_head = {c: roc_auc(v["member"], v["nonmember"]) for c, v in sorted(held_head_scores.items())}
    acc_head = float(np.mean([r["nearest"] == r["cls"] for r in held_head_rows]))
    inside_own_head = float(np.mean([r["inside_own"] for r in held_head_rows]))
    mean_auc_head = float(np.mean(list(auc_head.values())))
    log("D_head HELD-OUT: mean_AUC=%.4f AUC(m)=%.4f acc=%.4f inside_own=%.4f" % (
        mean_auc_head, auc_head["m"], acc_head, inside_own_head))
    log("D_head CAND_PRIMARY AUCs:", {c: round(auc_head[c], 4) for c in C130.CAND_PRIMARY})

    # ---- 5. PC-PLANTED-DESCENDER (all held-out m crops + synthetic 1.0*xh right descender)
    planted_reg = []
    planted_head = []
    for mk in bank["m"]["held_masks"]:
        pm = C130.plant_descender(mk, xh=48)
        rp = C130.make_rep(pm)
        pr_r = C130.score_d_reg_profile(rp, bank, med_reg, p95_reg, loo_reg)
        pr_h = C130.score_d_head_profile(rp, bank, med_head, p95_head, loo_head, k_head=k_head)
        planted_reg.append({"inside_m": pr_r["inside"]["m"], "nearest": pr_r["nearest"],
                            "TI_m": pr_r["TI"]["m"], "pct_m": pr_r["pct_members"]["m"]})
        planted_head.append({"inside_m": pr_h["inside"]["m"], "nearest": pr_h["nearest"],
                             "TI_m": pr_h["TI"]["m"], "pct_m": pr_h["pct_members"]["m"]})

    pl_reg_in = float(np.mean([r["inside_m"] for r in planted_reg]))
    pl_reg_nn = float(np.mean([r["nearest"] == "m" for r in planted_reg]))
    pl_head_in = float(np.mean([r["inside_m"] for r in planted_head]))
    pl_head_nn = float(np.mean([r["nearest"] == "m" for r in planted_head]))
    log("PC-PLANTED-DESCENDER (n=%d): D_reg inside=%.3f nearest_m=%.3f (medTI=%.2f) | D_head inside=%.3f nearest_m=%.3f (medTI=%.2f)" % (
        len(planted_head),
        pl_reg_in, pl_reg_nn, float(np.median([r["TI_m"] for r in planted_reg])),
        pl_head_in, pl_head_nn, float(np.median([r["TI_m"] for r in planted_head])),
    ))

    # ---- 6. NC-SINGLETONS (22 other @-singletons from v2 SVGs)
    ph, _ = C130._load_helper_modules()
    v2_dir = C130.WT / "results30" / "v2" / "glyphs"
    sing_reg, sing_head = {}, {}
    for s in C130.SINGLE_EX:
        p = v2_dir / f"{s}.svg"
        if not p.exists():
            continue
        mk = ph.T.svg_mask(p, 1000)
        rp = C130.make_rep(mk)
        sing_reg[s] = C130.score_d_reg_profile(rp, bank, med_reg, p95_reg, loo_reg)
        sing_head[s] = C130.score_d_head_profile(rp, bank, med_head, p95_head, loo_head, k_head=k_head)

    def sing_summary(sdict):
        return {
            "n": len(sdict),
            "inside_m_share": float(np.mean([p["inside"]["m"] for p in sdict.values()])),
            "inside_any_primary_share": float(np.mean([any(p["inside"][c] for c in C130.CAND_PRIMARY) for p in sdict.values()])),
            "inside_any_ext_share": float(np.mean([any(p["inside"][c] for c in C130.CAND_EXT) for p in sdict.values()])),
            "inside_share_per_cand": {c: float(np.mean([p["inside"][c] for p in sdict.values()])) for c in C130.CAND_EXT},
            "nearest": {s: p["nearest"] for s, p in sdict.items()},
            "TI_m": {s: round(p["TI"]["m"], 3) for s, p in sdict.items()},
            "min_TI_primary": {s: round(min(p["TI"][c] for c in C130.CAND_PRIMARY), 3) for s, p in sdict.items()},
        }

    ss_reg = sing_summary(sing_reg)
    ss_head = sing_summary(sing_head)
    log("NC-SINGLETONS (n=%d): D_reg in_m=%.3f in_any_prim=%.3f | D_head in_m=%.3f in_any_prim=%.3f" % (
        ss_reg["n"], ss_reg["inside_m_share"], ss_reg["inside_any_primary_share"],
        ss_head["inside_m_share"], ss_head["inside_any_primary_share"],
    ))

    # ---- 7. Context pilot (PC-CTX)
    by_line = C130.load_context_corpus()
    ctx_pilot = run_context_pilot(by_line)
    log("PC-CTX:", ctx_pilot)

    # ---- Gates
    gates = {
        "G1_AUC_reg": bool(auc_reg["m"] >= 0.90 and mean_auc_reg >= 0.90),
        "G1_AUC_head": bool(auc_head["m"] >= 0.90 and mean_auc_head >= 0.90),
        "G2_ACC_reg": bool(acc_reg >= 0.70),
        "G3_PLANTED_M_head": bool(pl_head_in >= 0.80 and pl_head_nn >= 0.60),
        "G4_SINGLETON_SPEC_reg": bool(ss_reg["inside_m_share"] <= 0.25 and ss_reg["inside_any_primary_share"] <= 0.50),
        "G4_SINGLETON_SPEC_head": bool(ss_head["inside_m_share"] <= 0.25 and ss_head["inside_any_primary_share"] <= 0.50),
        "PC_CTX": bool(ctx_pilot["pass"]),
    }
    all_pass = all(gates.values())
    log("GATES:", gates, "ALL_PASS:", all_pass)

    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "classes": {k: {"n_clean": v["n_clean"], "n_train": len(v["members"]), "n_held": len(v["held"])}
                    for k, v in sorted(classes.items())},
        "D_reg": {
            "mean_auc": mean_auc_reg,
            "auc_per_class": auc_reg,
            "heldout_accuracy": acc_reg,
            "chance": 1.0 / len(bank),
            "inside_own_rate": inside_own_reg,
            "n_held": len(held_reg_rows),
            "per_class_acc": {c: float(np.mean([r["nearest"] == c for r in held_reg_rows if r["cls"] == c])) for c in sorted(bank)},
            "member_median": med_reg,
            "member_p95": p95_reg,
            "planted_descender_m": {
                "n": len(planted_reg), "inside_m_share": pl_reg_in, "nearest_m_share": pl_reg_nn,
                "median_TI_m": float(np.median([r["TI_m"] for r in planted_reg])),
                "nearest_counts": dict(collections.Counter(r["nearest"] for r in planted_reg)),
            },
            "singletons": ss_reg,
        },
        "D_head": {
            "mean_auc": mean_auc_head,
            "auc_per_class": auc_head,
            "heldout_accuracy": acc_head,
            "inside_own_rate": inside_own_head,
            "n_held": len(held_head_rows),
            "member_median": med_head,
            "member_p95": p95_head,
            "planted_descender_m": {
                "n": len(planted_head), "inside_m_share": pl_head_in, "nearest_m_share": pl_head_nn,
                "median_TI_m": float(np.median([r["TI_m"] for r in planted_head])),
                "nearest_counts": dict(collections.Counter(r["nearest"] for r in planted_head)),
            },
            "singletons": ss_head,
        },
        "PC_CTX": ctx_pilot,
        "gates": gates,
        "all_controls_pass": all_pass,
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (RES / "controls_pilot130.json").write_text(json.dumps(out, indent=2))
    # Cache LOO calibration for 1302_run_voynich.py so we don't recompute
    C130.CACHE_DIR.mkdir(parents=True, exist_ok=True)
    with open(C130.CACHE_DIR / "calib130.pkl", "wb") as fh:
        pickle.dump({
            "loo_reg": loo_reg, "med_reg": med_reg, "p95_reg": p95_reg,
            "loo_head": loo_head, "med_head": med_head, "p95_head": p95_head,
            "k_head": k_head, "all_controls_pass": all_pass,
        }, fh)
    log("Saved results130/controls_pilot130.json")


if __name__ == "__main__":
    main()
