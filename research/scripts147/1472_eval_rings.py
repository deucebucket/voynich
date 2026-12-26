#!/usr/bin/env python3
"""Round 147 (#333 / 78b): Voynich Ring Start Points Evaluation (strictly gated on controls_147.json)."""

from __future__ import annotations

import importlib
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
c147 = importlib.import_module("1471_controls_pilot")

OUT = c147.OUT


def exact_rotation_test(ring_word_lists: list[list[str]], chosen_words: list[str], n_mc: int = 10000, seed: int = 147) -> dict:
    """Exact within-ring cyclic rotation test for ot/ok opener enrichment."""
    N = len(chosen_words)
    if N == 0:
        return {"N": 0, "O": 0, "E": 0.0, "rate": 0.0, "exp_rate": 0.0, "z": 0.0, "p": 1.0}
    O = sum(1 for w in chosen_words if w.startswith(("ot", "ok")))
    probs = [sum(1 for w in ws if w.startswith(("ot", "ok"))) / len(ws) for ws in ring_word_lists]
    E = float(sum(probs))
    V = float(sum(p * (1.0 - p) for p in probs))
    z = (O - E) / max(math.sqrt(V), 1e-6)
    rng = np.random.default_rng(seed)
    # Exact Monte Carlo over independent uniform cyclic rotations (equivalent to Bernoulli(p_r) draws)
    draws = (rng.random((n_mc, N)) < np.array(probs)[None, :]).sum(axis=1)
    p_ge = float((np.sum(draws >= O) + 1) / (n_mc + 1))
    return {
        "N": int(N),
        "O": int(O),
        "E": round(E, 2),
        "rate": round(O / N, 4),
        "exp_rate": round(E / N, 4),
        "z": round(z, 2),
        "p_ge": round(p_ge, 5),
    }


def rayleigh_test(angles_deg: list[float]) -> dict:
    """Circular Rayleigh concentration test for clock-angle clustering (0 deg = 12 o'clock)."""
    n = len(angles_deg)
    if n < 3:
        return {"n": n, "R": 0.0, "mean_deg": 0.0, "p": 1.0}
    rad = np.deg2rad(angles_deg)
    C = float(np.mean(np.cos(rad)))
    S = float(np.mean(np.sin(rad)))
    R = math.hypot(C, S)
    mean_deg = math.degrees(math.atan2(S, C)) % 360.0
    Z = n * R * R
    # Standard Rayleigh approximation (accurate for n >= 10)
    p = math.exp(-Z) * (1 + (2 * Z - Z * Z) / (4 * n) - (24 * Z - 132 * Z * Z + 76 * Z ** 3 - 9 * Z ** 4) / (288 * n * n))
    p = max(0.0, min(1.0, p))
    return {"n": int(n), "R": round(R, 4), "mean_deg": round(mean_deg, 1), "Z": round(Z, 2), "p": round(p, 5)}


def render_verification_sheet(rows_info: list[dict], bands: dict, out_path: Path) -> None:
    """Visual verification sheet showing up to 16 stably locked rings with physical gap (red) & ZL start (blue)."""
    show = rows_info[:16]
    if not show:
        return
    W_strip = 960
    H_strip = 56
    row_h = H_strip + 26
    sheet = Image.new("RGB", (W_strip + 260, 40 + len(show) * row_h), (250, 248, 244))
    draw = ImageDraw.Draw(sheet)
    draw.text((12, 12), "Round 147 (78b / #333) Visual Verification - Stably Locked Rings | RED = Physical Gap Start (w_gap) | BLUE = ZL Start (w_0)", fill=(20, 20, 20))

    for idx, rec in enumerate(show):
        ln = rec["ln"]
        b = bands[ln]
        B = b["P"][b["rows"]]
        B_n = np.nan_to_num(B, nan=float(np.nanmedian(B)))
        lo, hi = np.percentile(B_n, [2, 98])
        u8 = np.clip((B_n - lo) / max(hi - lo, 1.0) * 255.0, 0, 255).astype(np.uint8)
        rz = cv2.resize(u8, (W_strip, H_strip), interpolation=cv2.INTER_AREA)
        rgb = cv2.cvtColor(rz, cv2.COLOR_GRAY2RGB)

        # Draw word start ticks (subtle green)
        spans = rec["s1_spans"]
        for c0, _ in spans:
            x = int(round(c0 * W_strip / 1440.0)) % W_strip
            cv2.line(rgb, (x, 0), (x, 10), (40, 170, 60), 1)
        # Draw ZL start (blue)
        x_zl = int(round(rec["mean_theta_zl_deg"] * W_strip / 360.0)) % W_strip
        cv2.line(rgb, (x_zl, 0), (x_zl, H_strip - 1), (30, 80, 230), 2)
        # Draw physical gap start (red)
        kg = rec["consensus_k"]
        x_gap = int(round(spans[kg][0] * W_strip / 1440.0)) % W_strip
        cv2.line(rgb, (x_gap, 0), (x_gap, H_strip - 1), (225, 40, 40), 2)

        y0 = 38 + idx * row_h
        sheet.paste(Image.fromarray(rgb), (12, y0 + 18))
        agree = "SAME" if kg == 0 else f"DIFF(k={kg})"
        ot_g = "ot/ok" if rec["consensus_word"].startswith(("ot", "ok")) else "other"
        ot_z = "ot/ok" if rec["zl_start_word"].startswith(("ot", "ok")) else "other"
        draw.text((12, y0 + 2), f"{ln} ({rec['n_settings_locked']}/4, gap_ratio={rec['mean_gap_ratio']}x) | {agree} | w_gap={rec['consensus_word']} [{ot_g}] | w_ZL={rec['zl_start_word']} [{ot_z}] @ {rec['mean_theta_zl_deg']:.0f}deg", fill=(25, 25, 25))
        draw.text((W_strip + 24, y0 + 30), f"r1={rec['r_s1']:.2f} z={rec['z_s1']:.1f}", fill=(60, 60, 60))
    sheet.save(out_path, quality=92)


def main():
    ctrl_path = OUT / "controls_147.json"
    if not ctrl_path.exists():
        raise RuntimeError("Missing controls_147.json — run 1471_controls_pilot.py first!")
    ctrl = json.load(open(ctrl_path))
    if not ctrl.get("all_passed"):
        raise RuntimeError("Blind controls did NOT pass — refusing to evaluate Voynich rings!")

    rings = c147.load_ring_corpus()
    bands = c147.build_or_load_flat_bands()
    elig = sorted(bands.keys())
    print(f"Evaluating all {len(elig)} eligible Voynich rings (primary + word0-masked ablation)...")

    # Baseline: all 79 eligible rings in ZL order
    all_ws = [rings[ln]["w"] for ln in elig]
    all_zl0 = [rings[ln]["w"][0] for ln in elig]
    zl_all_stats = exact_rotation_test(all_ws, all_zl0, seed=147)
    print(f"  ALL {len(elig)} eligible rings (ZL order): O={zl_all_stats['O']}/{zl_all_stats['N']} ({zl_all_stats['rate']:.3f}) vs E={zl_all_stats['E']:.1f} ({zl_all_stats['exp_rate']:.3f}), z={zl_all_stats['z']:+.2f}, p={zl_all_stats['p_ge']:.5f}")

    results_by_mode = {}
    for mode, mask0 in [("primary", False), ("blind_mask_w0", True)]:
        ring_recs = []
        stable_start_recs = []
        align_stable_recs = []
        for i, ln in enumerate(elig):
            b = bands[ln]
            ws = rings[ln]["w"]
            r = c147.eval_ring_4settings(b["P"], b["rows"], ws, reverse=b["reverse"], mask_word0_gallows=mask0, seed=6000 + i)
            s1 = r["per_setting"]["S1_default"]
            # Also check alignment-only stability (>=3/4 settings lock with shift within +-8 deg, regardless of whether 2 equal gaps tie)
            locked_s = [k for k, v in r["per_setting"].items() if v["locked"]]
            align_stable = False
            mean_deg_al = None
            if len(locked_s) >= 3:
                shifts = [r["per_setting"][k]["shift_col"] for k in locked_s]
                ang = np.deg2rad(np.array(shifts) * 0.25)
                md = math.degrees(math.atan2(float(np.sin(ang).mean()), float(np.cos(ang).mean())) % (2 * math.pi))
                mdev = max(min(abs(s * 0.25 - md), 360.0 - abs(s * 0.25 - md)) for s in shifts)
                if mdev <= 8.0:
                    align_stable = True
                    mean_deg_al = round(md, 2)

            rec = {
                "ln": ln,
                "page": b["page"],
                "n_words": len(ws),
                "stable_locked": r["stable_locked"],
                "align_stable": align_stable,
                "n_settings_locked": r["n_settings_locked"],
                "consensus_k": r["consensus_k"],
                "consensus_word": r["consensus_word"],
                "zl_start_word": ws[0],
                "mean_theta_zl_deg": r["mean_theta_zl_deg"] if r["stable_locked"] else mean_deg_al,
                "mean_gap_ratio": r["mean_gap_ratio"] if r["stable_locked"] else round(float(s1["gap_ratio"]), 2),
                "r_s1": s1["r_best"],
                "z_s1": s1["z_perm"],
                "s1_spans": r["s1_spans"],
            }
            ring_recs.append(rec)
            if r["stable_locked"]:
                stable_start_recs.append(rec)
            if align_stable:
                align_stable_recs.append(rec)

        # Opener tests on stable_start_recs (primary #333 gate: N >= 30!)
        st_ws = [rings[x["ln"]]["w"] for x in stable_start_recs]
        st_gap = [x["consensus_word"] for x in stable_start_recs]
        st_zl = [x["zl_start_word"] for x in stable_start_recs]
        gap_stats = exact_rotation_test(st_ws, st_gap, seed=7000)
        zl_on_st_stats = exact_rotation_test(st_ws, st_zl, seed=7001)
        agree_zl = sum(1 for x in stable_start_recs if x["consensus_k"] == 0)

        # Stratified by physical break (gap_ratio >= 2.2) vs continuous (< 2.2)
        broken = [x for x in stable_start_recs if (x["mean_gap_ratio"] or 0.0) >= 2.2]
        cont = [x for x in stable_start_recs if (x["mean_gap_ratio"] or 0.0) < 2.2]
        broken_gap_stats = exact_rotation_test([rings[x["ln"]]["w"] for x in broken], [x["consensus_word"] for x in broken], seed=7002)
        broken_zl_stats = exact_rotation_test([rings[x["ln"]]["w"] for x in broken], [x["zl_start_word"] for x in broken], seed=7003)
        cont_gap_stats = exact_rotation_test([rings[x["ln"]]["w"] for x in cont], [x["consensus_word"] for x in cont], seed=7004)
        cont_zl_stats = exact_rotation_test([rings[x["ln"]]["w"] for x in cont], [x["zl_start_word"] for x in cont], seed=7005)

        # Clock-angle Rayleigh concentration of ZL starts on alignment-stable rings!
        ray_all = rayleigh_test([x["mean_theta_zl_deg"] for x in align_stable_recs if x["mean_theta_zl_deg"] is not None])
        ray_broken = rayleigh_test([x["mean_theta_zl_deg"] for x in align_stable_recs if x["mean_theta_zl_deg"] is not None and (x["mean_gap_ratio"] or 0) >= 2.2])
        ray_cont = rayleigh_test([x["mean_theta_zl_deg"] for x in align_stable_recs if x["mean_theta_zl_deg"] is not None and (x["mean_gap_ratio"] or 0) < 2.2])

        # Determine verdict strictly per #333 rules
        if len(stable_start_recs) < 30:
            verdict = "UNTESTABLE_BELOW_30_LOCKS"
        elif gap_stats["rate"] >= 0.45 and gap_stats["p_ge"] <= 0.01:
            verdict = "OPENER_EFFECT_REAL"
        elif gap_stats["rate"] <= 0.38 and gap_stats["p_ge"] > 0.05:
            verdict = "TRANSCRIBER_ARTIFACT_AT_PHYSICAL_STARTS"
        else:
            verdict = "INTERMEDIATE_OR_AMBIGUOUS"

        print(f"\n=== MODE: {mode} ===")
        print(f"  N_stable_start = {len(stable_start_recs)}/{len(elig)} (gate >= 30) | N_align_stable = {len(align_stable_recs)}/{len(elig)} | verdict = {verdict}")
        print(f"  Image-locked w_gap ot/ok: O={gap_stats['O']}/{gap_stats['N']} ({gap_stats['rate']:.3f}) vs E={gap_stats['E']:.1f} ({gap_stats['exp_rate']:.3f}), z={gap_stats['z']:+.2f}, p={gap_stats['p_ge']:.5f}")
        print(f"  ZL w_0 on same locked:    O={zl_on_st_stats['O']}/{zl_on_st_stats['N']} ({zl_on_st_stats['rate']:.3f}) vs E={zl_on_st_stats['E']:.1f}, z={zl_on_st_stats['z']:+.2f}, p={zl_on_st_stats['p_ge']:.5f} | w_gap==w_ZL: {agree_zl}/{len(stable_start_recs)}")
        print(f"  Physically gapped (>=2.2x, n={len(broken)}): w_gap={broken_gap_stats['O']}/{broken_gap_stats['N']} ({broken_gap_stats['rate']:.3f}, E={broken_gap_stats['E']:.1f}, p={broken_gap_stats['p_ge']:.4f}) | w_ZL={broken_zl_stats['O']}/{broken_zl_stats['N']} ({broken_zl_stats['rate']:.3f}) | agree={sum(1 for x in broken if x['consensus_k']==0)}/{len(broken)}")
        print(f"  Continuous (<2.2x, n={len(cont)}):        w_gap={cont_gap_stats['O']}/{cont_gap_stats['N']} ({cont_gap_stats['rate']:.3f}, E={cont_gap_stats['E']:.1f}, p={cont_gap_stats['p_ge']:.4f}) | w_ZL={cont_zl_stats['O']}/{cont_zl_stats['N']} ({cont_zl_stats['rate']:.3f}) | agree={sum(1 for x in cont if x['consensus_k']==0)}/{len(cont)}")
        print(f"  ZL clock-angle Rayleigh: all={ray_all} | broken={ray_broken} | continuous={ray_cont}")

        if mode == "primary":
            # Sort by gap_ratio desc for clear visual verification
            vis_order = sorted(stable_start_recs, key=lambda x: (x["mean_gap_ratio"] or 0.0), reverse=True)
            render_verification_sheet(vis_order, bands, OUT / "locked_rings_verification.jpg")

        results_by_mode[mode] = {
            "verdict": verdict,
            "n_stable_start": len(stable_start_recs),
            "n_align_stable": len(align_stable_recs),
            "agree_w_gap_eq_w_zl": agree_zl,
            "gap_opener_stats": gap_stats,
            "zl_on_locked_stats": zl_on_st_stats,
            "broken_ge2_2": {"n": len(broken), "gap": broken_gap_stats, "zl": broken_zl_stats, "agree": sum(1 for x in broken if x["consensus_k"] == 0)},
            "continuous_lt2_2": {"n": len(cont), "gap": cont_gap_stats, "zl": cont_zl_stats, "agree": sum(1 for x in cont if x["consensus_k"] == 0)},
            "rayleigh_zl_angle": {"all_align_stable": ray_all, "broken": ray_broken, "continuous": ray_cont},
            "rings": [{k: v for k, v in rec.items() if k != "s1_spans"} for rec in ring_recs],
        }

    out = {"zl_all_79": zl_all_stats, "modes": results_by_mode}
    with open(OUT / "eval_147.json", "w") as f:
        json.dump(out, f, indent=2)
    print("\nSaved results147/eval_147.json and results147/locked_rings_verification.jpg")


if __name__ == "__main__":
    main()
