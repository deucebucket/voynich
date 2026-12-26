#!/usr/bin/env python3
"""Round 133 Step 2: Real Voynich Gallows as Additive Strokes (k < t, f < p, diff(p-f) vs diff(t-k)) (#296).

Evaluates BOTH:
  - Track A: Real clean Round-22/95 crops per hand (from var/r130/crops_r130.pkl, read-only)
  - Track B: Curated Font v3 per-hand & unified masters (results95/font_v3/glyphs/, read-only)
  - Also tests the transposed pairing: diff(p - t) vs diff(f - k) (is the shared addition the vertical loop/plume rather than the second leg?!)
Requires results133/controls_pilot133.json with all_controls_pass == True.
Writes results133/gallows_additive133.json.
"""
import collections
import importlib.util
import json
import pathlib
import pickle
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
WT = HERE.parent
RES = WT / "results133"
T0 = time.time()

sys.path.insert(0, str(WT / "scripts130"))
import common130 as C130  # noqa: E402

_spec = importlib.util.spec_from_file_location("p133", HERE / "1331_controls_pilot.py")
P133 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P133)


def eval_quad(masks_dict, nc_ious, label):
    """Evaluate k<t, f<p, diff(p-f) vs diff(t-k), AND transposed diff(p-t) vs diff(f-k)."""
    k, t, f, p = masks_dict["k"], masks_dict["t"], masks_dict["f"], masks_dict["p"]
    # Primary (#296): k -> t and f -> p (adding the second leg / crossbar loop)
    r_kt = P133.register_sub_and_diff(k, t)
    r_fp = P133.register_sub_and_diff(f, p)
    m_prim = P133.register_diff_iou(r_fp["diff_sk"], r_kt["diff_sk"])

    # Also test reverse & transposed: k -> f and t -> p (adding the left plume/loop!)
    r_kf = P133.register_sub_and_diff(k, f)
    r_tp = P133.register_sub_and_diff(t, p)
    m_trans = P133.register_diff_iou(r_tp["diff_sk"], r_kf["diff_sk"])

    nc = np.asarray(nc_ious, dtype=np.float64)
    p_prim = float((np.sum(nc >= m_prim["iou"] - 1e-12) + 1) / (len(nc) + 1))
    p_trans = float((np.sum(nc >= m_trans["iou"] - 1e-12) + 1) / (len(nc) + 1))

    return {
        "label": label,
        "skel_lengths": {"k": r_kt["len_a"], "t": r_kt["len_b"], "f": r_fp["len_a"], "p": r_fp["len_b"]},
        "ink_areas": {"k": r_kt["area_a"], "t": r_kt["area_b"], "f": r_fp["area_a"], "p": r_fp["area_b"]},
        "order_k_lt_t_skel": bool(r_kt["len_a"] < r_kt["len_b"]),
        "order_f_lt_p_skel": bool(r_fp["len_a"] < r_fp["len_b"]),
        "order_k_lt_t_area": bool(r_kt["area_a"] < r_kt["area_b"]),
        "order_f_lt_p_area": bool(r_fp["area_a"] < r_fp["area_b"]),
        "primary_pf_vs_tk": {
            "contain_k_in_t": round(r_kt["contain"], 4),
            "contain_f_in_p": round(r_fp["contain"], 4),
            "diff_len_tk": r_kt["len_diff"],
            "diff_len_pf": r_fp["len_diff"],
            "iou_diff": round(m_prim["iou"], 4),
            "soft_f1_diff": round(m_prim["soft_f1"], 4),
            "ori_cos_diff": round(m_prim["ori_cos"], 4),
            "p_vs_nc": round(p_prim, 5),
        },
        "transposed_pt_vs_fk": {
            "contain_k_in_f": round(r_kf["contain"], 4),
            "contain_t_in_p": round(r_tp["contain"], 4),
            "diff_len_fk": r_kf["len_diff"],
            "diff_len_pt": r_tp["len_diff"],
            "iou_diff": round(m_trans["iou"], 4),
            "soft_f1_diff": round(m_trans["soft_f1"], 4),
            "ori_cos_diff": round(m_trans["ori_cos"], 4),
            "p_vs_nc": round(p_trans, 5),
        },
    }


def main():
    pilot = json.loads((RES / "controls_pilot133.json").read_text())
    assert pilot["all_controls_pass"], "Controls pilot did not pass!"
    nc_ious = pilot["NC_RAND_PAIRS"]["all_ious"]

    # ---- Track A: Real clean per-hand crops from var/r130/crops_r130.pkl
    payload = pickle.load(open(C130.CROP_CACHE, "rb"))
    by_hand = collections.defaultdict(lambda: collections.defaultdict(list))
    all_crops = {}
    for g in ("k", "t", "f", "p"):
        items = payload["classes"][g]["members"] + payload["classes"][g]["held"]
        all_crops[g] = [m for m, _ in items]
        for m, meta in items:
            by_hand[str(meta["hand"])][g].append(m)

    track_a = {}
    # Pooled across all hands at native XH=48 px scale!
    pooled_meds = {g: P133.registered_median(all_crops[g], grid=P133.GRID, scale_px=None) for g in ("k", "t", "f", "p")}
    track_a["pooled_all_hands"] = eval_quad(pooled_meds, nc_ious, "crops_pooled")
    track_a["pooled_all_hands"]["n_crops"] = {g: len(all_crops[g]) for g in ("k", "t", "f", "p")}

    # Per-hand (Hands 1 & 2 have >= 8 crops for all 4; Hand 3 has f=3, p=9; Hand 5 has f=1, p=2)
    for h in ("1", "2", "3", "5"):
        counts = {g: len(by_hand[h][g]) for g in ("k", "t", "f", "p")}
        if min(counts.values()) >= 1:
            meds = {g: P133.registered_median(by_hand[h][g], grid=P133.GRID, scale_px=None) for g in ("k", "t", "f", "p")}
            res = eval_quad(meds, nc_ious, f"crops_hand{h}")
            res["n_crops"] = counts
            res["adequate_n"] = bool(min(counts.values()) >= 8)
            track_a[f"hand{h}"] = res

    # ---- Track B: Curated Font v3 per-hand & unified masters (read-only)
    ph, _ = C130._load_helper_modules()
    v3_root = WT / "results95" / "font_v3" / "glyphs"
    track_b = {}
    for folder in ["VoynichWorkshop"] + [f"VoynichWorkshop-Hand{h}" for h in (1, 2, 3, 4, 5)]:
        d = v3_root / folder
        if not all((d / f"{g}.svg").exists() for g in ("k", "t", "f", "p")):
            continue
        # Render all 4 SVGs at identical 320-px em-box (matching native XH~48-55 px scale, zero per-glyph rescaling!)
        masks = {}
        for g in ("k", "t", "f", "p"):
            raw = ph.T.svg_mask(d / f"{g}.svg", 320)
            masks[g] = P133.to_grid(raw, grid=P133.GRID, scale_px=None)
        track_b[folder] = eval_quad(masks, nc_ious, folder)

    # Preregistered verdict on Track A (Hands 1 & 2 adequate_n + pooled) & Track B (unified + Hands 1-5)
    a_ok = [track_a[k] for k in ("hand1", "hand2") if k in track_a]
    ord_ok = all(r["order_k_lt_t_skel"] and r["order_f_lt_p_skel"] for r in a_ok)
    mean_iou_a = float(np.mean([r["primary_pf_vs_tk"]["iou_diff"] for r in a_ok]))
    mean_iou_b = float(np.mean([track_b[f"VoynichWorkshop-Hand{h}"]["primary_pf_vs_tk"]["iou_diff"] for h in (1, 2, 3, 4, 5)]))
    if ord_ok and mean_iou_a >= 0.50 and mean_iou_b >= 0.50:
        verdict = "ADDITIVE_STROKE_SUPPORTED"
    elif mean_iou_a > 0.25 or mean_iou_b > 0.25:
        verdict = "PARTIAL_SHARED_BASE_DIFFERENT_ADDITION"
    else:
        verdict = "NOT_SINGLE_ADDITIVE_STROKE_FALSIFIED"

    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "verdict": verdict,
        "nc_baseline_iou_mean": pilot["NC_RAND_PAIRS"]["mean_iou"],
        "nc_baseline_iou_p95": pilot["NC_RAND_PAIRS"]["p95_iou"],
        "track_a_real_crops": track_a,
        "track_b_v3_masters": track_b,
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (RES / "gallows_additive133.json").write_text(json.dumps(out, indent=2))
    print("VERDICT:", verdict, f"(NC mean={pilot['NC_RAND_PAIRS']['mean_iou']:.3f}, p95={pilot['NC_RAND_PAIRS']['p95_iou']:.3f})")
    print("=== TRACK A (Real Clean Crops) ===")
    for k, r in track_a.items():
        pr = r["primary_pf_vs_tk"]
        tr = r["transposed_pt_vs_fk"]
        L = r["skel_lengths"]
        print(f"  {k:18s} L(k,t,f,p)=({L['k']:3d},{L['t']:3d},{L['f']:3d},{L['p']:3d}) ord=({r['order_k_lt_t_skel']},{r['order_f_lt_p_skel']}) | p-f vs t-k: cont=({pr['contain_k_in_t']:.2f},{pr['contain_f_in_p']:.2f}) IoU={pr['iou_diff']:.3f} F1={pr['soft_f1_diff']:.3f} p={pr['p_vs_nc']:.4f} | p-t vs f-k: IoU={tr['iou_diff']:.3f} p={tr['p_vs_nc']:.4f}")
    print("=== TRACK B (Curated Font v3 Masters) ===")
    for k, r in track_b.items():
        pr = r["primary_pf_vs_tk"]
        tr = r["transposed_pt_vs_fk"]
        L = r["skel_lengths"]
        print(f"  {k:22s} L(k,t,f,p)=({L['k']:3d},{L['t']:3d},{L['f']:3d},{L['p']:3d}) ord=({r['order_k_lt_t_skel']},{r['order_f_lt_p_skel']}) | p-f vs t-k: cont=({pr['contain_k_in_t']:.2f},{pr['contain_f_in_p']:.2f}) IoU={pr['iou_diff']:.3f} F1={pr['soft_f1_diff']:.3f} p={pr['p_vs_nc']:.4f} | p-t vs f-k: IoU={tr['iou_diff']:.3f} p={tr['p_vs_nc']:.4f}")


if __name__ == "__main__":
    main()
