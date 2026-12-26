#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 146 (#123b): Voynich Evaluation vs f116v, Cappelli, Gothic, Neumes, Marks & Coherent World Scripts.

Strictly gated on results146/controls_146.json all_passed == True.
Read-only on results95/font_v3/glyphs/VoynichWorkshop/.
"""

from __future__ import annotations
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root, code_root  # noqa: E402  (portability: no hard-coded paths)

import json
import pickle
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common146 as C146  # noqa: E402
import common130 as C130  # noqa: E402

ROOT = main_root()
WT = code_root()
OUT = WT / "results146"

CORE_22 = [
    "a", "d", "e", "f", "g", "i", "k", "l",
    "lig_ch", "lig_ckh", "lig_cph", "lig_cth", "lig_sh",
    "m", "n", "o", "p", "q", "r", "s", "t", "y",
]


def load_voynich_medoid_crops() -> list[tuple[str, dict]]:
    """Medoid clean real manuscript ink crop for each of the 22 core EVA classes (zero tracing bias)."""
    d = pickle.load(open(ROOT / "var/r130/crops_r130.pkl", "rb"))
    out = []
    for cls in CORE_22:
        members = d["classes"][cls]["members"][:20]
        reps = []
        for item in members:
            if isinstance(item, dict):
                if "ori_unit" in item:
                    reps.append(item)
                else:
                    m = item.get("mask") if "mask" in item else item.get("can")
                    reps.append(C130.make_rep(np.asarray(m) > 0))
            elif isinstance(item, (tuple, list)):
                m = next(x for x in item if isinstance(x, np.ndarray) or (isinstance(x, dict) and ("mask" in x or "ori_unit" in x)))
                if isinstance(m, dict):
                    reps.append(m if "ori_unit" in m else C130.make_rep(np.asarray(m["mask"]) > 0))
                else:
                    reps.append(C130.make_rep(m > 0))
            else:
                reps.append(C130.make_rep(np.asarray(item) > 0))
        # Pick medoid minimizing mean D_reg to peers
        best_i = 0
        best_s = 1e9
        for i in range(len(reps)):
            s = sum(C130.d_reg_pair(reps[i], reps[j]) for j in range(len(reps)) if j != i)
            if s < best_s:
                best_s = s
                best_i = i
        out.append((cls, reps[best_i]))
    return out


def load_voynich_fontv3_22() -> list[tuple[str, dict]]:
    """Read-only Font v3 clean masters for the 22 core EVA classes."""
    v3_dir = WT / "results95/font_v3/glyphs/VoynichWorkshop"
    out = []
    for cls in CORE_22:
        p = v3_dir / f"{cls}.svg"
        if not p.exists():
            continue
        m = C146.load_svg_mask(p, size=128)
        out.append((cls, C130.make_rep(m)))
    return out


def load_voynich_r30_60() -> list[tuple[str, dict]]:
    """All 60 traced glyphs from results30/glyphs (matches Round 45's traced query set)."""
    gt = json.load(open(WT / "results30/glyph_table.json"))
    gdir = WT / "results30/glyphs"
    out = []
    for g in gt["glyphs"]:
        if g.get("status") == "untraced":
            continue
        p = gdir / f"{g['name']}.svg"
        if not p.exists():
            continue
        m = C146.load_svg_mask(p, size=128)
        if m.sum() < 8:
            continue
        out.append((g["name"], C130.make_rep(m)))
    return out


def holm_adjust(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = np.argsort(pvals)
    adj = np.zeros(m, dtype=float)
    running = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, pvals[idx] * (m - rank))
        running = max(running, val)
        adj[idx] = running
    return [round(float(x), 5) for x in adj]


def evaluate_query_set(
    qname: str,
    q_reps: list[tuple[str, dict]],
    all_sets: dict[str, list[tuple[str, dict]]],
    world_null_names: list[str],
) -> tuple[dict, dict[str, np.ndarray]]:
    rows = []
    mats = {}
    for tname, treps in sorted(all_sets.items()):
        M = C146.pairwise_dreg_matrix(q_reps, treps)
        mats[tname] = M
        mu, sd = C146.size_matched_m_k(M, k=20, n_draws=50, seed=146)
        rows.append({"target": tname, "n_target": len(treps), "m20": round(mu, 4), "m20_sd": round(sd, 4)})
    rows.sort(key=lambda r: r["m20"])
    for idx, r in enumerate(rows):
        r["rank"] = idx + 1

    world_vals = np.array([r["m20"] for r in rows if r["target"] in world_null_names], dtype=float)
    w_mu, w_sd = float(world_vals.mean()), float(world_vals.std())

    target_rows = []
    raw_ps = []
    for r in rows:
        z = (r["m20"] - w_mu) / max(w_sd, 1e-6)
        p_emp = float((np.sum(world_vals <= r["m20"]) + 1) / (len(world_vals) + 1))
        r["z_world"] = round(z, 2)
        r["p_emp"] = round(p_emp, 4)
        if r["target"] in C146.EUROPEAN_TARGETS or r["target"] == "latin_lower":
            target_rows.append(r)
            if r["target"] in C146.EUROPEAN_TARGETS:
                raw_ps.append(p_emp)

    # Holm across the 10 EUROPEAN_TARGETS
    euro_only = [r for r in target_rows if r["target"] in C146.EUROPEAN_TARGETS]
    holm_ps = holm_adjust([r["p_emp"] for r in euro_only])
    for r, ph in zip(euro_only, holm_ps):
        r["p_holm"] = ph

    print(f"\n=== {qname} (n={len(q_reps)}) | Unrelated world null (n={len(world_vals)}): {w_mu:.4f} ± {w_sd:.4f} ===")
    print("  Top 8 closest coherent sets (matched k=20):")
    for r in rows[:8]:
        print(f"    #{r['rank']:2d}/{len(rows)} {r['target']:26s}: M20={r['m20']:.4f} z={r['z_world']:+.2f} p_emp={r['p_emp']:.4f}")
    print("  #123 Target Sets Summary:")
    for r in target_rows:
        ph_s = f"p_holm={r['p_holm']:.4f}" if "p_holm" in r else "(baseline)"
        print(f"    #{r['rank']:2d}/{len(rows)} {r['target']:26s}: M20={r['m20']:.4f} z={r['z_world']:+.2f} p_emp={r['p_emp']:.4f} {ph_s}")

    return {
        "n_queries": len(q_reps),
        "world_mean": round(w_mu, 4),
        "world_sd": round(w_sd, 4),
        "n_world": len(world_vals),
        "all_ranked": rows,
        "targets_123": target_rows,
    }, mats


def build_contact_sheet(
    voy_crops: list[tuple[str, dict]],
    voy_v3: list[tuple[str, dict]],
    all_sets: dict[str, list[tuple[str, dict]]],
    mats_crops: dict[str, np.ndarray],
    out_path: Path,
) -> list[dict]:
    """Visual verification sheet: 22 core Voynich glyphs vs #1 match in f116v, Cappelli, Gothic textura, Adiastematic & Square neumes."""
    cols_targets = [
        ("f116v (15c)", "f116v_letters_only"),
        ("Cappelli", "cappelli_abbrev_signs"),
        ("Gothic Text.", "gothic_textura_fonts"),
        ("Adiast. Neume", "neumes_adiastematic"),
        ("Square Neume", "neumes_square_greciliae"),
        ("Latin Lower", "latin_lower"),
    ]
    v3_by_name = dict(voy_v3)
    cell_w, cell_h = 92, 92
    n_cols = 2 + len(cols_targets)  # Voy crop, Voy v3, + 6 targets
    W = n_cols * cell_w + 16
    H = 44 + len(voy_crops) * cell_h + 10
    sheet = Image.new("RGB", (W, H), (250, 248, 244))
    draw = ImageDraw.Draw(sheet)

    headers = ["Voy Crop", "Voy V3"] + [lbl for lbl, _ in cols_targets]
    for ci, h in enumerate(headers):
        draw.text((12 + ci * cell_w, 12), h, fill=(20, 20, 20))

    def paste_rep(rep: dict, x: int, y: int, color=(20, 20, 20)):
        can = rep["can"]
        rgb = np.full((64, 64, 3), 255, dtype=np.uint8)
        rgb[can] = color
        sheet.paste(Image.fromarray(rgb), (x, y))

    per_glyph = []
    for ri, (cls, rq) in enumerate(voy_crops):
        y0 = 40 + ri * cell_h
        paste_rep(rq, 12, y0 + 18, color=(20, 20, 20))
        draw.text((12, y0 + 2), f"{cls}", fill=(180, 40, 20))
        if cls in v3_by_name:
            paste_rep(v3_by_name[cls], 12 + cell_w, y0 + 18, color=(50, 50, 120))
        row_rec = {"glyph": cls, "matches": {}}
        for ti, (lbl, tkey) in enumerate(cols_targets):
            M = mats_crops[tkey]
            best_j = int(np.argmin(M[ri]))
            best_d = float(M[ri, best_j])
            tid, trep = all_sets[tkey][best_j]
            x0 = 12 + (2 + ti) * cell_w
            paste_rep(trep, x0, y0 + 18, color=(30, 80, 40) if tkey == "f116v_letters_only" else (30, 30, 30))
            short_id = tid.replace("f116v_", "").replace("latin_lower_", "")[:11]
            draw.text((x0, y0 + 2), f"{best_d:.2f} {short_id}", fill=(40, 40, 40))
            row_rec["matches"][tkey] = {"id": tid, "d_reg": round(best_d, 4)}
        draw.line([(8, y0 + cell_h - 4), (W - 8, y0 + cell_h - 4)], fill=(220, 215, 205), width=1)
        per_glyph.append(row_rec)

    sheet.save(out_path, quality=92)
    return per_glyph


def main():
    ctrl_path = OUT / "controls_146.json"
    if not ctrl_path.exists():
        raise RuntimeError("Missing controls_146.json — run 1461_controls_pilot.py first!")
    ctrl = json.load(open(ctrl_path))
    if not ctrl.get("all_passed"):
        raise RuntimeError("Blind controls did NOT pass — refusing to evaluate Voynich!")

    all_sets = C146.build_all_reference_sets(max_per_set=160, seed=146)
    world_null_names = [s for s in sorted(all_sets) if s not in C146.EURO_EXCLUDE_FROM_NULL]

    voy_crops = load_voynich_medoid_crops()
    voy_v3 = load_voynich_fontv3_22()
    voy_r30 = load_voynich_r30_60()
    print(f"Loaded Voynich sets: crops={len(voy_crops)}, font_v3={len(voy_v3)}, r30_60={len(voy_r30)}")

    res_crops, mats_crops = evaluate_query_set("voynich_crops_22 (real ink medoids)", voy_crops, all_sets, world_null_names)
    res_v3, _ = evaluate_query_set("voynich_fontv3_22 (Font v3 masters)", voy_v3, all_sets, world_null_names)
    res_r30, _ = evaluate_query_set("voynich_r30_60 (60 traced glyphs)", voy_r30, all_sets, world_null_names)

    per_glyph = build_contact_sheet(voy_crops, voy_v3, all_sets, mats_crops, OUT / "voynich_vs_f116v_cappelli_gothic_neumes.jpg")

    out = {
        "voynich_crops_22": res_crops,
        "voynich_fontv3_22": res_v3,
        "voynich_r30_60": res_r30,
        "per_glyph_crops_nn": per_glyph,
    }
    with open(OUT / "eval_146.json", "w") as f:
        json.dump(out, f, indent=2)
    print("\nSaved results146/eval_146.json and results146/voynich_vs_f116v_cappelli_gothic_neumes.jpg")


if __name__ == "__main__":
    main()
