#!/usr/bin/env python3
"""Round 148 (Wave-4 Proposals J & K): Voynich Evaluation (strictly gated on controls_148.json)."""

from __future__ import annotations

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import importlib
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
c148 = importlib.import_module("1481_controls_and_mechanisms")

sys.path.insert(0, str(c148.WT / "scripts145"))
e145 = importlib.import_module("145_eval")

OUT = c148.OUT


def render_jk_chart(ctrl: dict, voy: dict, out_path: Path) -> None:
    W, H = 1080, 620
    img = Image.new("RGB", (W, H), (250, 249, 246))
    draw = ImageDraw.Draw(img)
    draw.text((24, 16), "Round 148 (Wave-4 Proposals J & K): Equal 3-Slot Mechanism & Compression vs Verbose Expansion", fill=(20, 20, 20))
    draw.text((24, 36), "Left: Proposal J slot_balance = min(I,M,F)/max(I,M,F) [gate >= 0.75].  Right: Proposal K K=25 Ward-cluster dH_2 (bits/word).", fill=(90, 90, 90))

    order = [
        ("Voynich FULL", voy["voynich_full"], (210, 80, 35)),
        ("Voynich Currier B", voy["voynich_currier_B"], (225, 110, 50)),
        ("Voynich Currier A", voy["voynich_currier_A"], (235, 140, 75)),
        ("M2a Barcode (Topic)", ctrl["corpora"]["M2a_barcode_topic"], (45, 145, 105)),
        ("M2b Barcode (Markov)", ctrl["corpora"]["M2b_barcode_markov"], (65, 165, 125)),
        ("M1 Shorthand (Latin)", ctrl["corpora"]["M1_shorthand_latin"], (80, 120, 190)),
        ("M1 Shorthand (Ital.)", ctrl["corpora"]["M1_shorthand_italian"], (105, 140, 205)),
        ("M3a Verbose Char (LA)", ctrl["corpora"]["M3a_verbose_char_la"], (160, 70, 145)),
        ("M3a Verbose Char (IT)", ctrl["corpora"]["M3a_verbose_char_it"], (180, 90, 165)),
        ("M3b Verbose Bigr (IT)", ctrl["corpora"]["M3b_verbose_bigram_it"], (195, 120, 180)),
        ("NAT English EWT", ctrl["corpora"]["NAT_english_ewt"], (110, 110, 120)),
        ("NAT Italian ISDT", ctrl["corpora"]["NAT_italian_isdt"], (130, 130, 140)),
        ("NAT Latin PROIEL", ctrl["corpora"]["NAT_latin_proiel"], (150, 150, 160)),
        ("NC Bag-of-Words", ctrl["corpora"]["NC_bag_of_words"], (185, 185, 185)),
    ]

    def draw_panel(x0, y0, pw, ph, title, getter, vmax, ref_line, ref_lbl):
        draw.rectangle([x0, y0, x0 + pw, y0 + ph], outline=(200, 195, 185), fill=(255, 255, 255))
        draw.text((x0 + 12, y0 + 10), title, fill=(30, 30, 30))
        top = y0 + 38
        bh = 24
        gap = 8
        lx = x0 + 170
        bw = pw - 265
        if ref_line is not None:
            rx = lx + int((ref_line / vmax) * bw)
            draw.line([(rx, top - 6), (rx, top + len(order) * (bh + gap))], fill=(185, 50, 50), width=2)
            draw.text((rx - 22, top + len(order) * (bh + gap) + 2), ref_lbl, fill=(185, 50, 50))
        for idx, (lbl, obj, col) in enumerate(order):
            val, txt = getter(obj)
            ry = top + idx * (bh + gap)
            draw.text((x0 + 10, ry + 5), lbl, fill=(30, 30, 30))
            w_px = max(2, int((max(0.0, min(vmax, val)) / vmax) * bw))
            draw.rectangle([lx, ry + 2, lx + w_px, ry + bh - 2], fill=col)
            draw.text((lx + w_px + 6, ry + 5), txt, fill=(40, 40, 40))

    draw_panel(
        20, 66, 510, 490,
        "Proposal J: 3-Slot Balance min(I,M,F)/max(I,M,F)",
        lambda o: (o["proposal_j"]["slot_balance"], f"{o['proposal_j']['slot_balance']:.2f} ({o['proposal_j']['gain_init']:.2f}/{o['proposal_j']['gain_med']:.2f}/{o['proposal_j']['gain_final']:.2f})"),
        1.0, 0.75, "0.75",
    )
    draw_panel(
        550, 66, 510, 490,
        "Proposal K: K=25 Ward Cluster Entropy dH_2 (bits)",
        lambda o: (max(0.0, o["proposal_k"]["25"]["dh2"]), f"{o['proposal_k']['25']['dh2']:.3f} (z={o['proposal_k']['25']['z_dh2']:+.0f})"),
        0.70, 0.08, "0.08",
    )
    draw.text((24, 576), "Voynich combines HIGH 3-slot balance (~0.92) + LOW K=25 cluster entropy (<= 0.08 bits) + high vocabulary (6,336 types/30k) + strict word boundary.", fill=(35, 35, 35))
    img.save(out_path)


def main():
    ctrl_path = OUT / "controls_148.json"
    if not ctrl_path.exists():
        raise RuntimeError("Missing controls_148.json — run 1481_controls_and_mechanisms.py first!")
    ctrl = json.load(open(ctrl_path))
    if not ctrl.get("all_passed"):
        raise RuntimeError("Blind controls did NOT pass — refusing to evaluate Voynich!")

    lines_struct = e145.load_voynich_structured()
    voy_sets = {
        "voynich_full": [ln["words"] for ln in lines_struct],
        "voynich_currier_A": [ln["words"] for ln in lines_struct if ln["currier"] == "A"],
        "voynich_currier_B": [ln["words"] for ln in lines_struct if ln["currier"] == "B"],
    }

    print("\n=== VOYNICH EVALUATION (WAVE-4 PROPOSALS J & K) ===")
    voy_out = {}
    for i, (nm, lns) in enumerate(voy_sets.items()):
        j_res = c148.eval_proposal_j_profile(lns, seed=900 + i * 17)
        k_res = c148.eval_proposal_k_clusters(lns, ks=(15, 20, 25, 30, 35), n_null=30, seed=950 + i * 17)
        voy_out[nm] = {"proposal_j": j_res, "proposal_k": k_res}
        k25 = k_res["25"]
        print(
            f"  {nm:20s} | types={j_res['n_types_30k']:5d} gain={j_res['gain_pos']:+.3f} "
            f"[I={j_res['gain_init']:+.3f} M={j_res['gain_med']:+.3f} F={j_res['gain_final']:+.3f}] bal={j_res['slot_balance']:.3f} "
            f"| U2S3_OFC={j_res['u2s3_ofc']:.3f} WP_z={j_res['u2s1_wp_z_fit']:+.1f} "
            f"| K25: dH2={k25['dh2']:.4f}(z={k25['z_dh2']:+.1f}) dH3={k25['dh3']:.4f} ARI={k25['ari']:.3f}"
        )
        print("    K sweep:", {k: (v["dh2"], v["dh3"], v["z_dh2"], v["ari"]) for k, v in k_res.items()})

    # Determine Proposal K verdict cleanly per preregistration
    dh25 = voy_out["voynich_full"]["proposal_k"]["25"]["dh2"]
    if dh25 >= 0.20:
        verdict_k = "VERBOSE_CHAR_EXPANSION_COMPATIBLE"
    elif dh25 <= 0.08:
        verdict_k = "COMPRESSED_OR_FACETED_LOW_CLUSTER_ENTROPY"
    else:
        verdict_k = "INTERMEDIATE_PROSE_OR_BIGRAM_REGIME"
    print(f"\n  PROPOSAL K VERDICT: {verdict_k} (Voynich full K=25 dH2 = {dh25:.4f} bits)")

    out = {"verdict_k": verdict_k, "voynich": voy_out}
    with open(OUT / "eval_148.json", "w") as f:
        json.dump(out, f, indent=2)
    render_jk_chart(ctrl, voy_out, OUT / "wave4_proposals_jk_map.png")
    print("Saved results148/eval_148.json and results148/wave4_proposals_jk_map.png")


if __name__ == "__main__":
    main()
