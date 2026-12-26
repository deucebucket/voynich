#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 144 (#181): Voynich & Pre-1450 Hudd Evaluation (gated on controls_144.json all_passed == True)."""

from __future__ import annotations
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root, code_root  # noqa: E402  (portability: no hard-coded paths)

import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import importlib
c144 = importlib.import_module("144_controls")

ROOT = main_root()
WT = code_root()
OUT = WT / "results144"
DATA31 = ROOT / "data31/merchant_marks"

# Standard EVA 22-unit atomic tokenizer (matches Round 142 atomic tokenization)
ATOMIC_RE = re.compile(r"cth|ckh|cph|cfh|ch|sh|qo|.")


def load_voynich_tokens(mode: str = "raw", currier: str | None = None, limit: int | None = None) -> list[list[str]]:
    path = WT / "data/eva_words.jsonl"
    out = []
    with open(path) as f:
        for line in f:
            row = json.loads(line)
            if row.get("line_type") != "paragraph":
                continue
            if currier is not None and row.get("currier_language") != currier:
                continue
            w = row.get("word", "")
            if not w or "?" in w or "*" in w:
                continue
            w = re.sub(r"[^a-z]", "", w)
            if not w:
                continue
            if mode == "atomic":
                toks = ATOMIC_RE.findall(w)
            else:
                toks = list(w)
            out.append(toks)
            if limit is not None and len(out) >= limit:
                break
    return out


# =============================================================================
# ARM 1 — Voynich vs Composite Blocks / Decomposed Words / Syllabaries / Alphabets
# =============================================================================

def run_arm1_eval() -> dict:
    print("\n=== ARM 1 EVALUATION (N = 30,000) ===")
    groups = {
        "A_single_block": {
            "hangul_block_jamo": c144.build_hangul_blocks(shared=False, limit=30000),
            "hangul_block_shared": c144.build_hangul_blocks(shared=True, limit=30000),
            "geez_block_cv": c144.build_geez_blocks(limit=30000),
            "chinese_pinyin_tone": c144.load_data15("chinese_classical", 30000),
            "vietnamese_syll": c144.load_data15("vietnamese_bible", 30000),
            "tibetan_syll": c144.load_data15("tibetan_classical", 30000),
            "cistercian_4slot": c144.build_cistercian_stream(30000, seed=144),
        },
        "B_multi_block_decomp": {
            "korean_word_jamo": c144.load_data15("korean_bible", 30000),
            "geez_word_cv": c144.load_data15("geez", 30000),
            "hindi_word_cv": c144.load_data15("hindi_bible", 30000),
            "sanskrit_word_cv": c144.load_data15("sanskrit_vedic", 30000),
            "kannada_word_cv": c144.load_data15("kannada_bible", 30000),
        },
        "C_whole_sign": {
            "korean_syllable_blocks": c144.load_data15("korean_bible__syllable", 30000),
            "geez_fidel_blocks": c144.load_data15("geez__fidel", 30000),
            "chinese_hanzi": c144.load_data15("chinese_classical__hanzi", 30000),
        },
        "D_alphabetic": {
            nm: c144.load_data15(nm, 30000) for nm in [
                "latin_bede", "latin_caesar", "italian_dante", "italian_prose",
                "german_luther", "old_french", "greek_nt", "czech_kralice",
                "armenian_classical", "hebrew_biblical", "arabic_quran",
            ]
        },
    }

    feats_by_group = {}
    all_ref = {}
    for gname, corpora in groups.items():
        feats_by_group[gname] = {}
        for nm, toks in corpora.items():
            ft = c144.compute_arm1_features(toks, seed=144)
            feats_by_group[gname][nm] = ft
            all_ref[nm] = (gname, ft)

    voy = {
        "voynich_raw_30k": load_voynich_tokens("raw", None, 30000),
        "voynich_atomic_30k": load_voynich_tokens("atomic", None, 30000),
    }
    voy_feats = {nm: c144.compute_arm1_features(toks, seed=144) for nm, toks in voy.items()}

    fkeys_all = ["h1_minus_h2", "slot_rigidity", "order_dag_consistency", "repeat_ratio", "log10_types_30k", "edge_nmi"]
    fkeys_int = ["h1_minus_h2", "slot_rigidity", "order_dag_consistency", "repeat_ratio"]

    # Standardize on Group A U Group D (matching preregistered axis)
    ad_names = list(feats_by_group["A_single_block"]) + list(feats_by_group["D_alphabetic"])

    def analyze_space(fkeys: list[str]) -> dict:
        X_ad = np.array([[all_ref[nm][1][k] for k in fkeys] for nm in ad_names], dtype=float)
        mu = X_ad.mean(axis=0)
        sd = np.maximum(X_ad.std(axis=0), 1e-6)
        centroids = {}
        radii95 = {}
        for gname, gdict in feats_by_group.items():
            Xg = np.array([[ft[k] for k in fkeys] for ft in gdict.values()], dtype=float)
            Zg = (Xg - mu) / sd
            c = Zg.mean(axis=0)
            centroids[gname] = c
            dists = np.linalg.norm(Zg - c, axis=1)
            radii95[gname] = round(float(np.quantile(dists, 0.95)), 3)

        out_v = {}
        for vname, vft in voy_feats.items():
            zv = (np.array([vft[k] for k in fkeys]) - mu) / sd
            g_dists = {g: round(float(np.linalg.norm(zv - c)), 3) for g, c in centroids.items()}
            # Nearest individual corpora
            indiv = []
            for rname, (rg, rft) in all_ref.items():
                zr = (np.array([rft[k] for k in fkeys]) - mu) / sd
                indiv.append((round(float(np.linalg.norm(zv - zr)), 3), rname, rg))
            indiv.sort()
            out_v[vname] = {
                "group_dists": g_dists,
                "nearest_group": min(g_dists, key=g_dists.get),
                "nearest_5": [{"dist": d, "corpus": rn, "group": rg} for d, rn, rg in indiv[:5]],
            }
        return {"group_radii95": radii95, "voynich": out_v}

    sp_all6 = analyze_space(fkeys_all)
    sp_int4 = analyze_space(fkeys_int)

    # Per-feature comparison vs Group A and Group D mean±sd
    feat_table = {}
    for k in fkeys_all + ["mean_len", "n_types"]:
        va = [ft[k] for ft in feats_by_group["A_single_block"].values()]
        vb = [ft[k] for ft in feats_by_group["B_multi_block_decomp"].values()]
        vd = [ft[k] for ft in feats_by_group["D_alphabetic"].values()]
        feat_table[k] = {
            "groupA_mean": round(float(np.mean(va)), 4),
            "groupA_sd": round(float(np.std(va)), 4),
            "groupB_mean": round(float(np.mean(vb)), 4),
            "groupD_mean": round(float(np.mean(vd)), 4),
            "groupD_sd": round(float(np.std(vd)), 4),
            "voy_raw": voy_feats["voynich_raw_30k"][k],
            "voy_atomic": voy_feats["voynich_atomic_30k"][k],
        }

    # Matched N=10,000 check for Currier A and Currier B
    voy_ab = {
        "voynich_currier_A_10k": c144.compute_arm1_features(load_voynich_tokens("raw", "A", 10000), seed=144),
        "voynich_currier_B_10k": c144.compute_arm1_features(load_voynich_tokens("raw", "B", 10000), seed=144),
        "voynich_currier_A_atomic_10k": c144.compute_arm1_features(load_voynich_tokens("atomic", "A", 10000), seed=144),
        "voynich_currier_B_atomic_10k": c144.compute_arm1_features(load_voynich_tokens("atomic", "B", 10000), seed=144),
    }

    for vnm in ("voynich_raw_30k", "voynich_atomic_30k"):
        print(f"  {vnm}: {voy_feats[vnm]}")
        print(f"    6D group dists: {sp_all6['voynich'][vnm]['group_dists']} -> nearest={sp_all6['voynich'][vnm]['nearest_group']}")
        print(f"    4D internal-order dists: {sp_int4['voynich'][vnm]['group_dists']} -> nearest={sp_int4['voynich'][vnm]['nearest_group']}")
        print(f"    4D top-3 corpora: {sp_int4['voynich'][vnm]['nearest_5'][:3]}")
    print("  Per-feature Group A vs Group D vs Voynich:")
    for k, row in feat_table.items():
        print(f"    {k:22s}: A={row['groupA_mean']}±{row['groupA_sd']} | B={row['groupB_mean']} | D={row['groupD_mean']}±{row['groupD_sd']} | V_raw={row['voy_raw']} | V_atom={row['voy_atomic']}")

    return {
        "voy_feats": voy_feats,
        "voy_ab_10k": voy_ab,
        "group_feats": feats_by_group,
        "space_all6": sp_all6,
        "space_int4": sp_int4,
        "feature_table": feat_table,
    }


# =============================================================================
# ARM 2 — Voynich & Reference Positional-Composition Semantics
# =============================================================================

def run_arm2_eval() -> dict:
    print("\n=== ARM 2 EVALUATION (Positional-Composition Semantics) ===")
    corpora = {
        "voynich_raw": load_voynich_tokens("raw", None, None),
        "voynich_atomic": load_voynich_tokens("atomic", None, None),
        "voynich_currier_A": load_voynich_tokens("raw", "A", None),
        "voynich_currier_B": load_voynich_tokens("raw", "B", None),
        "hangul_block_jamo": c144.build_hangul_blocks(shared=False, limit=34873),
        "korean_word_jamo": c144.load_data15("korean_bible", 34873),
        "geez_word_cv": c144.load_data15("geez", 34873),
        "chinese_pinyin_tone": c144.load_data15("chinese_classical", 34873),
        "latin_bede": c144.load_data15("latin_bede", 34873),
        "italian_dante": c144.load_data15("italian_dante", 34873),
        "german_luther": c144.load_data15("german_luther", 34873),
    }
    res = {}
    for i, (nm, toks) in enumerate(corpora.items()):
        r = c144.eval_positional_semantics(toks, min_freq=5, n_perm=200, seed=300 + i)
        res[nm] = r
        print(f"  {nm:22s}: V={r['n_types_eval']:4d} len={r['cos_len']:.4f} pos={r['cos_pos']:.4f} gain={r['gain_pos']:+.4f} (z={r['z_gain']:+.2f}, p={r['p_gain']:.4f}) delta={r['delta_slot']:+.4f} (z={r['z_delta']:+.2f}) [init={r['gain_init']:+.3f} med={r['gain_med']:+.3f} fin={r['gain_final']:+.3f}]")
    return res


# =============================================================================
# ARM 3 — Pre-1450 Hudd Merchant Marks: Zodiac + Ruling-Planet Co-Occurrence
# =============================================================================

def run_arm3_eval() -> dict:
    print("\n=== ARM 3 EVALUATION (Pre-1450 Hudd Merchant Marks) ===")
    idx = json.load(open(DATA31 / "index.json"))
    pre_marks = [m for m in idx["marks"] if m.get("pre1450") is True]
    print(f"  Pre-1450 Hudd marks: {len(pre_marks)}")

    # Pre-load canvases
    canvases = []
    meta = []
    for m in pre_marks:
        p = DATA31 / m["files"]["png"]
        if not p.exists():
            continue
        canvases.append(c144.resize_into_canvas(c144.load_alpha_mask(p), size=64, margin=6))
        meta.append({"hudd_no": str(m["hudd_no"]), "year": m.get("year"), "owner": m.get("owner"), "png": str(p)})

    out = {}
    scales = [16, 22, 28]
    for variant, use_j4 in [("standard_jupiter", False), ("medieval_jupiter4", True)]:
        z_masks, p_masks = c144.build_template_bank(use_jupiter4=use_j4)
        z_bank = c144.precompute_scaled_templates(z_masks, scales)
        p_bank = c144.precompute_scaled_templates(p_masks, scales)

        N = len(canvases)
        Z = np.zeros((N, 12))
        P = np.zeros((N, 7))
        z_boxes_all = []
        p_boxes_all = []
        for i, c in enumerate(canvases):
            zs, zb = c144.score_mark_against_bank(c, z_bank)
            ps, pb = c144.score_mark_against_bank(c, p_bank)
            for j, zn in enumerate(c144.ZODIAC_LIST):
                Z[i, j] = zs[zn]
            for j, pn in enumerate(c144.PLANET_LIST):
                P[i, j] = ps[pn]
            z_boxes_all.append(zb)
            p_boxes_all.append(pb)

        stats = c144.evaluate_rulership_matrix(Z, P, n_perm=5000, seed=144)

        # Double-standardized scores for per-mark inspection & Hudd #211 check
        Z1 = (Z - Z.mean(axis=1, keepdims=True)) / np.maximum(Z.std(axis=1, keepdims=True), 1e-6)
        P1 = (P - P.mean(axis=1, keepdims=True)) / np.maximum(P.std(axis=1, keepdims=True), 1e-6)
        Z2 = (Z1 - Z1.mean(axis=0, keepdims=True)) / np.maximum(Z1.std(axis=0, keepdims=True), 1e-6)
        P2 = (P1 - P1.mean(axis=0, keepdims=True)) / np.maximum(P1.std(axis=0, keepdims=True), 1e-6)

        # Named check: Hudd #211
        h211_info = None
        for i, m in enumerate(meta):
            if m["hudd_no"] == "211":
                z_order = [c144.ZODIAC_LIST[j] for j in np.argsort(-Z2[i])]
                p_order = [c144.PLANET_LIST[j] for j in np.argsort(-P2[i])]
                h211_info = {
                    "hudd_no": "211",
                    "year": m["year"],
                    "owner": m["owner"],
                    "top3_zodiac": [(z_order[k], round(float(Z2[i, c144.ZODIAC_LIST.index(z_order[k])]), 2), round(float(Z[i, c144.ZODIAC_LIST.index(z_order[k])]), 3)) for k in range(3)],
                    "top3_planet": [(p_order[k], round(float(P2[i, c144.PLANET_LIST.index(p_order[k])]), 2), round(float(P[i, c144.PLANET_LIST.index(p_order[k])]), 3)) for k in range(3)],
                    "pisces_rank": z_order.index("Pisces") + 1,
                    "jupiter_rank": p_order.index("Jupiter") + 1,
                    "sun_rank": p_order.index("Sun") + 1,
                }
                break

        # Build visual verification contact sheet for medieval_jupiter4 (includes Hudd #211 + top-11 ruling-pair hits)
        if use_j4:
            ruling_hits = []
            for i in range(N):
                zi = int(np.argmax(Z2[i]))
                pi = int(np.argmax(P2[i]))
                zn = c144.ZODIAC_LIST[zi]
                pn = c144.PLANET_LIST[pi]
                is_rule = (c144.ZODIAC_RULER[zn] == pn)
                comb = float(Z2[i, zi] + P2[i, pi])
                ruling_hits.append((is_rule, comb, i, zn, pn, float(Z[i, zi]), float(P[i, pi])))
            ruling_hits.sort(key=lambda t: (t[0], t[1]), reverse=True)
            # Ensure Hudd #211 is slot 0, then top 11 ruling-pair hits
            idx211 = next((i for i, m in enumerate(meta) if m["hudd_no"] == "211"), None)
            chosen = []
            if idx211 is not None:
                zi = int(np.argmax(Z2[idx211]))
                pi = int(np.argmax(P2[idx211]))
                chosen.append((idx211, c144.ZODIAC_LIST[zi], c144.PLANET_LIST[pi], float(Z[idx211, zi]), float(P[idx211, pi]), True))
            for is_r, comb, i, zn, pn, zs, ps in ruling_hits:
                if i == idx211:
                    continue
                chosen.append((i, zn, pn, zs, ps, is_r))
                if len(chosen) >= 12:
                    break

            tile_w, tile_h = 260, 170
            cols, rows_n = 4, 3
            sheet = Image.new("RGB", (cols * tile_w, rows_n * tile_h), (250, 248, 244))
            draw = ImageDraw.Draw(sheet)
            for ti, (i, zn, pn, zs, ps, is_r) in enumerate(chosen):
                r_idx, c_idx = divmod(ti, cols)
                x0, y0 = c_idx * tile_w, r_idx * tile_h
                # Render 64x64 canvas scaled 2x -> 128x128 with red (zodiac) & blue (planet) match boxes
                c_img = np.full((64, 64, 3), 255, dtype=np.uint8)
                c_img[canvases[i] > 0] = (30, 30, 30)
                c_big = cv2.resize(c_img, (128, 128), interpolation=cv2.INTER_NEAREST)
                zx, zy, zw, zh = z_boxes_all[i][zn]
                px, py, pw, ph = p_boxes_all[i][pn]
                cv2.rectangle(c_big, (zx * 2, zy * 2), ((zx + zw) * 2, (zy + zh) * 2), (220, 40, 40), 2)
                cv2.rectangle(c_big, (px * 2, py * 2), ((px + pw) * 2, (py + ph) * 2), (40, 80, 220), 2)
                sheet.paste(Image.fromarray(c_big), (x0 + 8, y0 + 30))
                # Render matched zodiac & planet icons on the right
                zm = c144.resize_into_canvas(z_masks[zn], size=48, margin=4)
                pm = c144.resize_into_canvas(p_masks[pn], size=48, margin=4)
                z_rgb = np.full((48, 48, 3), 255, dtype=np.uint8); z_rgb[zm > 0] = (200, 30, 30)
                p_rgb = np.full((48, 48, 3), 255, dtype=np.uint8); p_rgb[pm > 0] = (30, 60, 200)
                sheet.paste(Image.fromarray(z_rgb), (x0 + 148, y0 + 36))
                sheet.paste(Image.fromarray(p_rgb), (x0 + 148, y0 + 102))
                tag = "RULER" if c144.ZODIAC_RULER[zn] == pn else "non-r"
                draw.text((x0 + 8, y0 + 6), f"Hudd #{meta[i]['hudd_no']} ({meta[i]['year']}) [{tag}]", fill=(20, 20, 20))
                draw.text((x0 + 200, y0 + 48), f"{zn[:5]}\n{zs:.2f}", fill=(180, 20, 20))
                draw.text((x0 + 200, y0 + 114), f"{pn[:5]}\n{ps:.2f}", fill=(20, 50, 180))
                draw.rectangle([x0 + 2, y0 + 2, x0 + tile_w - 3, y0 + tile_h - 3], outline=(190, 185, 175))
            sheet.save(OUT / "hudd_top_zodiac_planet_matches.jpg", quality=92)

        print(f"  [{variant}] n={stats['n_marks']} r_rule={stats['r_rule_mean']:+.4f} r_non={stats['r_nonrule_mean']:+.4f} diff={stats['r_diff']:+.4f} (z={stats['z_diff']:+.2f}, p={stats['p_diff']:.4f}) top1={stats['top1_rule_rate']:.4f} vs {stats['top1_chance']:.4f} (z={stats['z_top1']:+.2f}, p={stats['p_top1']:.4f})")
        print(f"    Hudd #211: {h211_info}")
        out[variant] = {"stats": stats, "hudd_211": h211_info}
    return out


def main():
    ctrl_path = OUT / "controls_144.json"
    if not ctrl_path.exists():
        raise RuntimeError("Missing controls_144.json — run 144_controls.py first!")
    ctrl = json.load(open(ctrl_path))
    if not ctrl.get("all_passed"):
        raise RuntimeError("Blind controls did NOT pass — refusing to run Voynich/Hudd evaluation!")

    a1 = run_arm1_eval()
    a2 = run_arm2_eval()
    a3 = run_arm3_eval()
    summary = {"arm1": a1, "arm2": a2, "arm3": a3}
    with open(OUT / "eval_144.json", "w") as f:
        json.dump(summary, f, indent=2)
    print("\nSaved results144/eval_144.json")


if __name__ == "__main__":
    main()
