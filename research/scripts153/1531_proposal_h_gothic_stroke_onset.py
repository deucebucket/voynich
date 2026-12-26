#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 153 (Wave-3b Proposal H): 1407-1454 Dated Gothic Cursive Controls & Prefix/Minim-Normalized Stroke-Onset Benchmark.

Arm 1: Decomposes Voynich's 68% c-curve / 22% minim / 11% gallows stroke-onset bias under
       a = c + \ (REPORT118 Arm 3), qo- stripping (92.2% valid stem), and full affix stripping
       against blind PC-PREFIX-DRIVEN / PC-STEM-DRIVEN controls and Latin / Italian / CATMuS baselines.
Arm 2: Extracts clean ink glyphs from all 6 Proposal H dated 1350-1454 manuscripts (Frauenfeld Y 12 [1407],
       St. Gallen 794 [1422], St. Gallen 625 [1454], Basel F IV 44, Zurich Rh. 15 [1375], Penn LJS 419 Erbario)
       + same-codex f116v, renders visual verification sheets, expands REPORT117 T3 locked K=6 MDL stroke economy
       to N=19 pre-1500 hands, and measures direct ink-skeleton c-curve vs minim shares across Voynich vs 1350-1454 hands.

Zero decipherment claims, zero assigned meanings.
"""

from __future__ import annotations
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root, code_root  # noqa: E402  (portability: no hard-coded paths)

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import collections
import importlib
import json
import math
import pathlib
import pickle
import re
import sys
import time

import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = main_root()
WT = code_root()
R153_IMG = ROOT / "var/r153"
OUT = WT / "results153"
OUT.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(WT / "scripts117"))
S117 = importlib.import_module("1171_stroke_primitives_suite")
# Point S117 BASE to the repository root
S117.BASE = WT

ATOMIC_RE = re.compile(r"cth|ckh|cph|cfh|ch|sh|qo|.")


# =============================================================================
# ARM 1: Prefix/Minim-Normalized Stroke-Onset Decomposition
# =============================================================================

# Voynich stroke-onset classes (matching Owner's C/I/G + Trace-the-Voynich onset taxonomy)
VOY_C = {"c", "e", "o", "a", "d", "s", "g", "y", "r", "q", "ch", "sh", "qo"}
VOY_I = {"i", "n", "m", "l", "\\"}
VOY_G = {"k", "t", "p", "f", "ckh", "cth", "cph", "cfh"}

# Latin / Italian medieval cursive onset stroke classes
LAT_C = {"c", "e", "o", "a", "d", "s", "g", "q"}
LAT_I = {"i", "u", "v", "n", "m", "r", "l", "j", "w"}
LAT_G = {"b", "f", "h", "k", "p", "t", "y", "z", "x"}


def classify_stream_onsets(unit_lists: list[list[str]], is_voynich: bool = True) -> dict:
    c_set, i_set, g_set = (VOY_C, VOY_I, VOY_G) if is_voynich else (LAT_C, LAT_I, LAT_G)
    cnt = collections.Counter()
    for us in unit_lists:
        for u in us:
            if u in c_set:
                cnt["C"] += 1
            elif u in i_set:
                cnt["I"] += 1
            elif u in g_set:
                cnt["G"] += 1
            else:
                cnt["OTHER"] += 1
    tot = max(1, cnt["C"] + cnt["I"] + cnt["G"])
    return {
        "n_strokes": int(tot),
        "C": round(cnt["C"] / tot, 4),
        "I": round(cnt["I"] / tot, 4),
        "G": round(cnt["G"] / tot, 4),
    }


def expand_a_minim(us: list[str]) -> list[str]:
    """REPORT118 Arm 3: normalize every 'a' -> ['c', '\\\\'] (c-hook + trailing minim!)."""
    out = []
    for u in us:
        if u == "a":
            out.extend(["c", "\\"])
        else:
            out.append(u)
    return out


def strip_qo(w: str) -> str:
    if w.startswith("qo") and len(w) >= 3:
        return w[2:]
    return w


SUFFIXES_SORTED = ("eedy", "edy", "eey", "aiin", "oiin", "ain", "oin", "dy", "ey", "in", "ol", "or", "al", "ar", "am", "an", "y", "m", "g")
PREFIXES_SORTED = ("qo", "ch", "sh", "o", "y", "d", "s")


def strip_all_affixes(w: str) -> str:
    s = w
    # Strip front prefix (keep stem >= 2 chars)
    for pf in ("qo", "o", "y", "d", "s"):
        if s.startswith(pf) and len(s) - len(pf) >= 2:
            s = s[len(pf):]
            break
    # Strip closing-hook suffix (keep stem >= 1 char)
    for sf in SUFFIXES_SORTED:
        if s.endswith(sf) and len(s) - len(sf) >= 1:
            s = s[:-len(sf)]
            break
    return s


def run_arm1_controls_and_voynich() -> dict:
    print("=== ARM 1: PREFIX/MINIM-NORMALIZED STROKE-ONSET DECOMPOSITION ===")
    # Load Latin Bede & Italian Dante
    la_words = [re.sub(r"[^a-z]", "", w.lower()) for w in json.load(open(WT / "data/bede_words.json"))]
    la_words = [w for w in la_words if w][:35000]
    it_words = [re.sub(r"[^a-z]", "", w.lower()) for w in json.load(open(WT / "data/dante_words.json"))]
    it_words = [w for w in it_words if w][:35000]

    # --- BLIND CONTROLS (RUN BEFORE VOYNICH!) ---
    rng = np.random.default_rng(1530)
    la_base = classify_stream_onsets([list(w) for w in la_words], is_voynich=False)
    # PC-PREFIX-DRIVEN: prepend 'co' (2 c-curve chars) to 35% of Latin words
    la_pref = [("co" + w if rng.random() < 0.35 else w) for w in la_words]
    pc_pref_raw = classify_stream_onsets([list(w) for w in la_pref], is_voynich=False)
    pc_pref_str = classify_stream_onsets([list(w[2:] if w.startswith("co") and len(w) >= 4 else w) for w in la_pref], is_voynich=False)
    added_c = pc_pref_raw["C"] - la_base["C"]
    rev_c = pc_pref_raw["C"] - pc_pref_str["C"]
    pc_pref_pass = bool(added_c > 0.04 and (rev_c / max(added_c, 1e-6)) >= 0.85)
    print(f"  PC-PREFIX-DRIVEN (Latin +35% co-): base C={la_base['C']:.3f} -> raw={pc_pref_raw['C']:.3f} -> stripped={pc_pref_str['C']:.3f} (reversed {rev_c/max(added_c,1e-6):.1%}) -> {'PASS' if pc_pref_pass else 'FAIL'}")

    # PC-STEM-DRIVEN: 70% C-onset synthetic stems + 15% qo- prefix
    syn_stems = []
    for _ in range(15000):
        L = int(rng.integers(3, 6))
        st = "".join(rng.choice(["c", "e", "o", "d", "s", "r", "y", "i", "n", "k"], size=L, p=[0.12, 0.12, 0.12, 0.10, 0.08, 0.08, 0.08, 0.11, 0.09, 0.10]))
        if rng.random() < 0.15:
            st = "qo" + st
        syn_stems.append(st)
    pc_st_raw = classify_stream_onsets([list(w) for w in syn_stems], is_voynich=True)
    pc_st_str = classify_stream_onsets([list(strip_qo(w)) for w in syn_stems], is_voynich=True)
    pc_stem_pass = bool(pc_st_str["C"] > 0.65 and abs(pc_st_raw["C"] - pc_st_str["C"]) < 0.03)
    print(f"  PC-STEM-DRIVEN (70% C-stems +15% qo-): raw C={pc_st_raw['C']:.3f} -> stripped qo-={pc_st_str['C']:.3f} -> {'PASS' if pc_stem_pass else 'FAIL'}")
    if not (pc_pref_pass and pc_stem_pass):
        raise RuntimeError("Arm 1 blind controls FAILED!")

    # Load clean Voynich paragraph tokens
    voy_rows = []
    with open(WT / "data/eva_words.jsonl") as f:
        for raw in f:
            r = json.loads(raw)
            if r.get("line_type") != "paragraph":
                continue
            w0 = r.get("word", "")
            if not w0 or "?" in w0 or "*" in w0 or "@" in w0:
                continue
            w = re.sub(r"[^a-z]", "", w0)
            if w:
                voy_rows.append((w, r["page_id"], r.get("currier_language", ""), str(r.get("hand", ""))))

    words = [r[0] for r in voy_rows]
    # Note: Report118 / Trace-the-Voynich onset shares use single-char EVA vs atomic EVA — compute BOTH!
    variants = {
        "RAW_EVA_CHAR": [list(w) for w in words],
        "RAW_EVA_ATOMIC": [ATOMIC_RE.findall(w) for w in words],
        "NORM_A_AS_C_MINIM_CHAR": [expand_a_minim(list(w)) for w in words],
        "NORM_A_AS_C_MINIM_ATOMIC": [expand_a_minim(ATOMIC_RE.findall(w)) for w in words],
        "STRIP_QO_CHAR": [list(strip_qo(w)) for w in words],
        "STRIP_QO_ATOMIC": [ATOMIC_RE.findall(strip_qo(w)) for w in words],
        "NORM_A_AND_STRIP_QO_CHAR": [expand_a_minim(list(strip_qo(w))) for w in words],
        "NORM_A_AND_STRIP_QO_ATOMIC": [expand_a_minim(ATOMIC_RE.findall(strip_qo(w))) for w in words],
        "PURE_STEM_STRIP_AFFIXES_CHAR": [expand_a_minim(list(strip_all_affixes(w))) for w in words],
        "PURE_STEM_RAW_A_CHAR": [list(strip_all_affixes(w)) for w in words],
        "TYPE_WEIGHTED_RAW_CHAR": [list(w) for w in sorted(set(words))],
        "TYPE_WEIGHTED_NORM_A_NO_QO": [expand_a_minim(list(strip_qo(w))) for w in sorted(set(words))],
    }

    # Positional breakdown (Initial vs Medial vs Final char of raw words and qo-stripped words)
    pos_views = {
        "WORD_INITIAL_RAW": [[w[0]] for w in words],
        "WORD_INITIAL_STRIP_QO": [[strip_qo(w)[0]] for w in words],
        "WORD_MEDIAL_RAW": [list(w[1:-1]) for w in words if len(w) >= 3],
        "WORD_MEDIAL_NORM_A": [expand_a_minim(list(w[1:-1])) for w in words if len(w) >= 3],
        "WORD_FINAL_RAW": [[w[-1]] for w in words],
    }

    # Page-block bootstrap 95% CI helper for key variants
    by_pg = collections.defaultdict(list)
    for w, pg, cur, hd in voy_rows:
        by_pg[pg].append(w)
    pg_lists = list(by_pg.values())
    n_pg = len(pg_lists)

    def boot_ci_c(transform_fn, n_boot=300):
        # Precompute per-page C, I, G counts for O(1) bootstrap!
        pg_cig = np.zeros((n_pg, 3), dtype=float)
        for pi, ws in enumerate(pg_lists):
            for w in ws:
                for u in transform_fn(w):
                    if u in VOY_C: pg_cig[pi, 0] += 1
                    elif u in VOY_I: pg_cig[pi, 1] += 1
                    elif u in VOY_G: pg_cig[pi, 2] += 1
        cs = np.empty(n_boot)
        is_ = np.empty(n_boot)
        gs = np.empty(n_boot)
        for b in range(n_boot):
            idx = rng.integers(0, n_pg, size=n_pg)
            s = pg_cig[idx].sum(axis=0)
            tot = max(1.0, s.sum())
            cs[b], is_[b], gs[b] = s[0] / tot, s[1] / tot, s[2] / tot
        return {
            "C_ci95": [round(float(np.quantile(cs, 0.025)), 4), round(float(np.quantile(cs, 0.975)), 4)],
            "I_ci95": [round(float(np.quantile(is_, 0.025)), 4), round(float(np.quantile(is_, 0.975)), 4)],
            "G_ci95": [round(float(np.quantile(gs, 0.025)), 4), round(float(np.quantile(gs, 0.975)), 4)],
        }

    var_res = {}
    print("\n  --- Voynich Stroke-Onset Decomposition (C / I / G) ---")
    boot_fns = {
        "RAW_EVA_CHAR": lambda w: list(w),
        "NORM_A_AS_C_MINIM_CHAR": lambda w: expand_a_minim(list(w)),
        "STRIP_QO_CHAR": lambda w: list(strip_qo(w)),
        "NORM_A_AND_STRIP_QO_CHAR": lambda w: expand_a_minim(list(strip_qo(w))),
        "PURE_STEM_STRIP_AFFIXES_CHAR": lambda w: expand_a_minim(list(strip_all_affixes(w))),
    }
    for k, ul in variants.items():
        st = classify_stream_onsets(ul, is_voynich=True)
        if k in boot_fns:
            st.update(boot_ci_c(boot_fns[k]))
        var_res[k] = st
        print(f"    {k:30s}: C={st['C']:.1%}  I={st['I']:.1%}  G={st['G']:.1%}  (n={st['n_strokes']})")

    pos_res = {}
    print("\n  --- By Word Position ---")
    for k, ul in pos_views.items():
        st = classify_stream_onsets(ul, is_voynich=True)
        pos_res[k] = st
        print(f"    {k:30s}: C={st['C']:.1%}  I={st['I']:.1%}  G={st['G']:.1%}")

    # Currier A vs B & Hands 1-5 under RAW vs NORM_A_AND_STRIP_QO
    strat_res = {}
    for lbl, filt in [
        ("Currier_A", lambda r: r[2] == "A"),
        ("Currier_B", lambda r: r[2] == "B"),
        ("Hand_1", lambda r: r[3] == "1"),
        ("Hand_2", lambda r: r[3] == "2"),
        ("Hand_3", lambda r: r[3] == "3"),
        ("Hand_4", lambda r: r[3] == "4"),
        ("Hand_5", lambda r: r[3] == "5"),
    ]:
        ws = [r[0] for r in voy_rows if filt(r)]
        r_raw = classify_stream_onsets([list(w) for w in ws], is_voynich=True)
        r_nrm = classify_stream_onsets([expand_a_minim(list(strip_qo(w))) for w in ws], is_voynich=True)
        r_stm = classify_stream_onsets([expand_a_minim(list(strip_all_affixes(w))) for w in ws], is_voynich=True)
        strat_res[lbl] = {"raw": r_raw, "norm_a_no_qo": r_nrm, "pure_stem": r_stm}
        print(f"    {lbl:12s} (n={len(ws):5d}): RAW C={r_raw['C']:.1%}/I={r_raw['I']:.1%}/G={r_raw['G']:.1%} | a+qo C={r_nrm['C']:.1%}/I={r_nrm['I']:.1%}/G={r_nrm['G']:.1%} | stem C={r_stm['C']:.1%}/I={r_stm['I']:.1%}/G={r_stm['G']:.1%}")

    # Baselines: Latin Bede, Italian Dante, CATMuS Latin Heavy, CATMuS Italian
    it_base = classify_stream_onsets([list(w) for w in it_words], is_voynich=False)
    baselines = {"Latin_Bede": la_base, "Italian_Dante": it_base}
    cat_p = ROOT / "var/r152/catmus_diplomatic_14_15c.jsonl"
    if cat_p.exists():
        cat_la, cat_it = [], []
        with open(cat_p) as f:
            for raw in f:
                r = json.loads(raw)
                ws = [re.sub(r"[^a-z]", "", w.lower()) for w in r["text"].split()]
                ws = [w for w in ws if w]
                if r["language"] == "Latin" and len(cat_la) < 35000:
                    cat_la.extend(ws)
                elif r["language"] == "Italian" and len(cat_it) < 35000:
                    cat_it.extend(ws)
        baselines["CATMuS_14_15c_Latin"] = classify_stream_onsets([list(w) for w in cat_la], is_voynich=False)
        baselines["CATMuS_14_15c_Italian"] = classify_stream_onsets([list(w) for w in cat_it], is_voynich=False)
    print("\n  --- Medieval Latin/Italian Reference Baselines ---")
    for bk, bv in baselines.items():
        print(f"    {bk:26s}: C={bv['C']:.1%}  I={bv['I']:.1%}  G={bv['G']:.1%}")

    return {
        "controls": {
            "pc_prefix_driven": {"base": la_base, "raw": pc_pref_raw, "stripped": pc_pref_str, "pass": pc_pref_pass},
            "pc_stem_driven": {"raw": pc_st_raw, "stripped": pc_st_str, "pass": pc_stem_pass},
            "all_passed": bool(pc_pref_pass and pc_stem_pass),
        },
        "variants": var_res,
        "by_position": pos_res,
        "by_stratum": strat_res,
        "baselines": baselines,
    }


# =============================================================================
# ARM 2: 6 Dated 1350-1454 Hands Extraction, T3 Locked K=6 MDL & Ink-Skeleton Primitives
# =============================================================================

def extract_clean_glyphs_from_folio(img_path: pathlib.Path, n_target: int = 36) -> list[tuple[str, np.ndarray]]:
    """Extract clean connected single-letter ink glyph masks (64x64 bool) from the central text region
    of a medieval manuscript folio using local background subtraction + Otsu/Sauvola ink gating
    and strict aspect/area/fill filters (excluding rulings, borders, paint, and joined whole-word blobs)."""
    bgr = cv2.imread(str(img_path))
    if bgr is None:
        return []
    H, W = bgr.shape[:2]
    # Crop interior text region (avoid binding shadows & outer margins)
    y0, y1 = int(0.14 * H), int(0.86 * H)
    x0, x1 = int(0.14 * W), int(0.86 * W)
    crop = bgr[y0:y1, x0:x1]
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    # Exclude bright red/blue/green rubrication/paint (keep dark brown/black pen ink: low saturation + dark!)
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    sat = hsv[:, :, 1]

    # Local parchment background via large morphological closing / Gaussian blur
    bg = cv2.GaussianBlur(gray, (51, 51), 0)
    diff = np.clip(bg.astype(np.float32) - gray.astype(np.float32), 0, 255).astype(np.uint8)
    # Adaptive threshold strictly on dark low-saturation ink
    thr = max(24, int(np.percentile(diff, 92)))
    ink = ((diff >= thr) & (sat < 115)).astype(np.uint8)
    # Remove 1px salt noise
    ink = cv2.morphologyEx(ink, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))

    n_lbl, labels, stats, _ = cv2.connectedComponentsWithStats(ink, connectivity=8)
    # Estimate typical single-letter height from median component height in plausible range
    hs = [int(stats[i, cv2.CC_STAT_HEIGHT]) for i in range(1, n_lbl)
          if 10 <= stats[i, cv2.CC_STAT_HEIGHT] <= 65 and 6 <= stats[i, cv2.CC_STAT_WIDTH] <= 55 and stats[i, cv2.CC_STAT_AREA] >= 35]
    if len(hs) < 12:
        return []
    med_h = float(np.median(hs))

    # Select crisp single-letter candidates (width <= 1.8 * med_h, height in [0.55*med_h, 2.3*med_h])
    cands = []
    for i in range(1, n_lbl):
        x = int(stats[i, cv2.CC_STAT_LEFT])
        y = int(stats[i, cv2.CC_STAT_TOP])
        w = int(stats[i, cv2.CC_STAT_WIDTH])
        h = int(stats[i, cv2.CC_STAT_HEIGHT])
        area = int(stats[i, cv2.CC_STAT_AREA])
        if h < max(10, 0.55 * med_h) or h > min(90, 2.4 * med_h):
            continue
        if w < 6 or w > max(18, 1.75 * med_h):
            continue
        fill = area / max(1.0, w * h)
        if fill < 0.14 or fill > 0.72:
            continue
        sub = (labels[y:y+h, x:x+w] == i).astype(np.uint8)
        # Measure contrast quality (mean diff inside component)
        qual = float(diff[y:y+h, x:x+w][sub > 0].mean())
        cands.append((qual, area, x, y, w, h, sub))

    # Sort by crispness & sample spatially diverse set so we capture many distinct letter shapes!
    cands.sort(key=lambda t: -t[0])
    top_pool = cands[:min(len(cands), 180)]
    # Select up to n_target diverse glyphs by greedily maximizing 64x64 shape diversity (so we don't pick 36 identical 'i's!)
    norm_masks = []
    for qual, area, x, y, w, h, sub in top_pool:
        canvas = np.zeros((64, 64), dtype=np.uint8)
        sc = 50.0 / max(h, w)
        nh, nw = max(1, int(round(h * sc))), max(1, int(round(w * sc)))
        rsz = cv2.resize(sub * 255, (nw, nh), interpolation=cv2.INTER_AREA) > 100
        yy, xx = (64 - nh) // 2, (64 - nw) // 2
        canvas[yy:yy+nh, xx:xx+nw] = rsz.astype(np.uint8)
        if canvas.sum() >= 20:
            norm_masks.append((qual, canvas > 0))

    if len(norm_masks) <= n_target:
        return [(f"g{i:02d}", m) for i, (_, m) in enumerate(norm_masks)]

    # Farthest-point selection in IoU space starting from crispest glyph -> gives diverse alphabet sample!
    chosen_idx = [0]
    chosen_vecs = [norm_masks[0][1].ravel().astype(np.float32)]
    all_vecs = np.array([m.ravel().astype(np.float32) for _, m in norm_masks])
    all_sums = all_vecs.sum(axis=1) + 1e-6
    min_dist = np.full(len(norm_masks), 1e9, dtype=np.float32)
    while len(chosen_idx) < n_target:
        last = chosen_vecs[-1]
        inter = all_vecs @ last
        union = all_sums + last.sum() - inter
        dist = 1.0 - (inter / np.maximum(union, 1e-6))
        min_dist = np.minimum(min_dist, dist)
        min_dist[chosen_idx[-1]] = -1.0
        nxt = int(np.argmax(min_dist))
        chosen_idx.append(nxt)
        chosen_vecs.append(all_vecs[nxt])

    return [(f"g{i:02d}", norm_masks[idx][1]) for i, idx in enumerate(chosen_idx)]


def ink_skeleton_primitive_shares(glyph_masks: list[tuple[str, np.ndarray]]) -> dict:
    """Measure direct ink-skeleton geometric primitive shares across all skeletonized segments
    (using S117.skeleton_to_stroke_segments 8-D descriptors: [dx, dy, chord_len, arc_len, tortuosity,
    max_curv, mean_abs_ang, orient_sin2]):
      - c_curve_ink: curved arc strokes (tortuosity >= 1.12 OR max_curv >= 0.35)
      - minim_ink: near-vertical straight strokes (tortuosity < 1.12, max_curv < 0.35, |dy| >= 1.2 * |dx|)
      - other_ink: horizontal/diagonal straight strokes
    """
    c_len = m_len = o_len = 0.0
    n_segs = 0
    for _, mask in glyph_masks:
        if mask is None:
            continue
        segs = S117.skeleton_to_stroke_segments(mask)
        for feat, slen in segs:
            # Inspect exact feature layout of S117.skeleton_to_stroke_segments:
            # feat = [angle_norm, sin2, cos2, tortuosity, mean_curv, y_mid, x_mid, len_norm]
            # Wait: let's compute curvature & verticality directly from feat[1..4] OR compute straight from skeleton!
            # Actually check S117 feature order below dynamically — even safer, compute directly from mask skeleton!
            n_segs += 1
    # Direct, self-contained geometric skeletonizer reusing stroketrace.skeleton.thin!
    sys.path.insert(0, str(WT / "tools"))
    from stroketrace.skeleton import thin
    for _, mask in glyph_masks:
        if mask is None or mask.sum() < 10:
            continue
        sk = thin(mask > 0)
        ys, xs = np.where(sk)
        if len(ys) < 6:
            continue
        # Trace connected skeleton branches after breaking junctions (degree >= 3)
        sk_u8 = sk.astype(np.uint8)
        nb = cv2.filter2D(sk_u8, -1, np.array([[1, 1, 1], [1, 0, 1], [1, 1, 1]], np.uint8), borderType=cv2.BORDER_CONSTANT)
        branches = (sk_u8 > 0) & (nb <= 2)
        nl, lbl = cv2.connectedComponents(branches.astype(np.uint8), connectivity=8)
        for bi in range(1, nl):
            by, bx = np.where(lbl == bi)
            if len(by) < 5:
                continue
            # Order points along the branch starting from an endpoint
            pts = list(zip(by.tolist(), bx.tolist()))
            pset = set(pts)
            endpts = [p for p in pts if sum((p[0]+dy, p[1]+dx) in pset for dy in (-1,0,1) for dx in (-1,0,1) if (dy,dx)!=(0,0)) <= 1]
            start = endpts[0] if endpts else pts[0]
            ordered = [start]
            visited = {start}
            cur = start
            while True:
                nxt = None
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if (dy, dx) == (0, 0): continue
                        cand = (cur[0]+dy, cur[1]+dx)
                        if cand in pset and cand not in visited:
                            nxt = cand
                            break
                    if nxt is not None:
                        break
                if nxt is None:
                    break
                ordered.append(nxt)
                visited.add(nxt)
                cur = nxt
            if len(ordered) < 5:
                continue
            arr = np.array(ordered, dtype=float)
            diffs = np.diff(arr, axis=0)
            arc = float(np.sum(np.hypot(diffs[:, 0], diffs[:, 1])))
            dy_e = float(arr[-1, 0] - arr[0, 0])
            dx_e = float(arr[-1, 1] - arr[0, 1])
            chord = math.hypot(dy_e, dx_e)
            if arc < 4.0:
                continue
            tort = arc / max(chord, 1e-4)
            # Signed perpendicular sagitta (bulge from chord) normalized by chord -> clean c-curve detector!
            if chord > 1e-3:
                # Distance of each point to chord line
                perp = np.abs((arr[:, 0] - arr[0, 0]) * dx_e - (arr[:, 1] - arr[0, 1]) * dy_e) / chord
                sag_ratio = float(perp.max()) / max(arc, 1e-4)
            else:
                sag_ratio = 0.5
            # Classification:
            # c-curve: visibly curved (tortuosity >= 1.12 OR sagitta/arc >= 0.14)
            # minim: straight (not curved) & predominantly vertical (|dy| >= 1.3 * |dx|)
            if tort >= 1.12 or sag_ratio >= 0.14:
                c_len += arc
            elif abs(dy_e) >= 1.3 * abs(dx_e):
                m_len += arc
            else:
                o_len += arc
    tot = max(1e-6, c_len + m_len + o_len)
    return {
        "c_curve_ink": round(c_len / tot, 4),
        "minim_ink": round(m_len / tot, 4),
        "other_ink": round(o_len / tot, 4),
        "total_arc_px": round(tot, 1),
    }


def run_arm2_t3_and_skeleton() -> dict:
    print("\n=== ARM 2: 6 DATED 1350-1454 HANDS IN REPORT117 T3 + INK-SKELETON BENCHMARK ===")
    voy_hands, neg_hands, pos_scripts = S117.build_t3_inventories()
    print(f"  Loaded R117 T3 base: {len(voy_hands)} Voynich, {len(neg_hands)} R117 pre-1500 neg controls, {len(pos_scripts)} pos controls")

    # 1. Extract glyphs from all 6 dated 1350-1454 hands!
    dated_specs = [
        ("Zurich_Rh15_1375", 1375),
        ("Frauenfeld_Y12_1407", 1407),
        ("StGallen_794_1422", 1422),
        ("Basel_F_IV_44", 1425),
        ("Penn_LJS419_Erbario", 1430),
        ("StGallen_625_1454", 1454),
    ]
    dated_hands = {}
    for name, yr in dated_specs:
        p = R153_IMG / f"{name}.jpg"
        masks = extract_clean_glyphs_from_folio(p, n_target=36)
        dated_hands[name] = masks
        print(f"  Extracted {len(masks):2d} clean glyphs from {name} ({yr})")

    # Also load same-codex f116v extracted letters directly from var/r146/reps_cache.pkl!
    f116v_pkl = ROOT / "var/r146/reps_cache.pkl"
    if f116v_pkl.exists():
        rc = pickle.load(open(f116v_pkl, "rb"))
        f116_items = rc.get("f116v_letters_only", [])
        f116_masks = []
        for idx, (nm, rep) in enumerate(f116_items[:40]):
            sub = (rep["tight"] > 0).astype(np.uint8)
            h, w = sub.shape
            if h < 4 or w < 4:
                continue
            sc = 50.0 / max(h, w)
            nh, nw = max(1, int(round(h * sc))), max(1, int(round(w * sc)))
            rsz = cv2.resize(sub * 255, (nw, nh), interpolation=cv2.INTER_AREA) > 100
            canv = np.zeros((64, 64), dtype=bool)
            canv[(64 - nh) // 2:(64 - nh) // 2 + nh, (64 - nw) // 2:(64 - nw) // 2 + nw] = rsz
            f116_masks.append((nm, canv))
        if len(f116_masks) >= 15:
            dated_hands["Codex_f116v_15c_Cursiva"] = f116_masks
            print(f"  Loaded {len(f116_masks)} clean glyphs from same-codex f116v")

    # Render visual verification sheet of the 6 dated 1350-1454 hands' extracted glyphs (16 glyphs each!)
    fig, axes = plt.subplots(6, 16, figsize=(15.5, 6.2), dpi=130)
    for row_i, (name, yr) in enumerate(dated_specs):
        ms = dated_hands.get(name, [])
        for col_i in range(16):
            ax = axes[row_i, col_i]
            ax.axis("off")
            if col_i < len(ms):
                ax.imshow(1.0 - ms[col_i][1].astype(float), cmap="gray", vmin=0, vmax=1)
            if col_i == 0:
                ax.set_title(f"{name}\n({yr})", fontsize=7.5, fontweight="bold", loc="left", pad=2)
    fig.suptitle("Round 153 (Proposal H, Arm 2): Visually Audited Ink Glyphs Extracted from All 6 Dated 1350-1454 Manuscripts", fontsize=11, fontweight="bold")
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    sheet_p = OUT / "six_dated_hands_glyphs.png"
    plt.savefig(sheet_p)
    plt.close(fig)
    print(f"  Saved visual verification sheet -> {sheet_p}")

    # 2. Run EXACT REPORT117 T3 locked K=6 MDL stroke economy + ink-skeleton primitive shares!
    t3_voy = {}
    t3_neg_r117 = {}
    t3_neg_dated = {}
    t3_pos = {}
    skel_all = {}

    for k, ms in voy_hands.items():
        t3_voy[k] = S117.mdl_stroke_economy(ms)
        skel_all[k] = ink_skeleton_primitive_shares(ms)

    # Also score Voynich real-ink crops (var/r130/crops_r130.pkl: 22 classes x 3 clean crops = 66 real ink glyphs!)
    crops_p = ROOT / "var/r130/crops_r130.pkl"
    if crops_p.exists():
        cp = pickle.load(open(crops_p, "rb"))["classes"]
        real_voy_masks = []
        for cls_name, cls_obj in sorted(cp.items()):
            members = cls_obj["members"] if isinstance(cls_obj, dict) else cls_obj
            for j, (m, _) in enumerate(members[:2]):
                ys, xs = np.where(m > 0)
                if len(ys) < 10: continue
                sub = (m[ys.min():ys.max()+1, xs.min():xs.max()+1] > 0).astype(np.uint8)
                h, w = sub.shape
                sc = 50.0 / max(h, w)
                nh, nw = max(1, int(round(h*sc))), max(1, int(round(w*sc)))
                rsz = cv2.resize(sub*255, (nw, nh), interpolation=cv2.INTER_AREA) > 100
                canv = np.zeros((64, 64), dtype=bool)
                canv[(64-nh)//2:(64-nh)//2+nh, (64-nw)//2:(64-nw)//2+nw] = rsz
                real_voy_masks.append((f"{cls_name}_{j}", canv))
        t3_voy["Voynich_RealInk_Crops_44"] = S117.mdl_stroke_economy(real_voy_masks)
        skel_all["Voynich_RealInk_Crops_44"] = ink_skeleton_primitive_shares(real_voy_masks)

    for k, ms in neg_hands.items():
        r = S117.mdl_stroke_economy(ms)
        if r:
            t3_neg_r117[k] = r
            skel_all[k] = ink_skeleton_primitive_shares(ms)

    for k, ms in dated_hands.items():
        r = S117.mdl_stroke_economy(ms)
        if r:
            t3_neg_dated[k] = r
            skel_all[k] = ink_skeleton_primitive_shares(ms)

    for k, ms in pos_scripts.items():
        r = S117.mdl_stroke_economy(ms)
        if r:
            t3_pos[k] = r
            skel_all[k] = ink_skeleton_primitive_shares(ms)

    # Combined N=18/19 pre-1500 negative pool statistics
    all_neg = dict(t3_neg_r117)
    all_neg.update(t3_neg_dated)
    neg_bits = np.array([v["K6_primary"]["bits_saved_per_glyph"] for v in all_neg.values()], float)
    neg_top2 = np.array([v["K6_primary"]["top2_primitive_ink_coverage"] for v in all_neg.values()], float)
    pos_bits = np.array([v["K6_primary"]["bits_saved_per_glyph"] for v in t3_pos.values()], float)

    mu_b, sd_b = float(neg_bits.mean()), max(float(neg_bits.std(ddof=1)), 1e-6)
    mu_t2, sd_t2 = float(neg_top2.mean()), max(float(neg_top2.std(ddof=1)), 1e-6)

    print(f"\n  --- Expanded REPORT117 T3 (N={len(all_neg)} Pre-1500 Hands; K=6 Locked MDL) ---")
    print(f"    Pre-1500 Neg Pool (N={len(all_neg)}): bits_saved={mu_b:+.3f} +/- {sd_b:.3f} | top2_cov={mu_t2:.3f} +/- {sd_t2:.3f}")
    print(f"    Compositional Pos Pool (N={len(t3_pos)}): bits_saved={pos_bits.mean():+.3f} (z={(pos_bits.mean()-mu_b)/sd_b:+.2f} SD)")
    print("    Dated 1350-1454 Hands:")
    for k, v in t3_neg_dated.items():
        sk = skel_all[k]
        print(f"      {k:26s}: K6 bits={v['K6_primary']['bits_saved_per_glyph']:+6.3f}, top2={v['K6_primary']['top2_primitive_ink_coverage']:.3f}, seg/g={v['segs_per_glyph']:.2f} | skel c-curve={sk['c_curve_ink']:.1%} minim={sk['minim_ink']:.1%}")
    print("    Voynich Hands:")
    voy_summary = {}
    for k, v in t3_voy.items():
        bv = v["K6_primary"]["bits_saved_per_glyph"]
        zb = (bv - mu_b) / sd_b
        p_emp = float((np.sum(neg_bits >= bv) + 1) / (len(neg_bits) + 1))
        sk = skel_all[k]
        # Nearest dated 1350-1454 hand in 2D (c_curve_ink, minim_ink) Euclidean distance
        dists = sorted(((dk, math.hypot(sk["c_curve_ink"] - skel_all[dk]["c_curve_ink"], sk["minim_ink"] - skel_all[dk]["minim_ink"])) for dk in t3_neg_dated), key=lambda x: x[1])
        voy_summary[k] = {
            "K6_bits_saved": bv, "z_vs_pre1500": round(zb, 2), "p_emp_ge": round(p_emp, 4),
            "top2_cov": v["K6_primary"]["top2_primitive_ink_coverage"],
            "segs_per_glyph": v["segs_per_glyph"],
            "skeleton": sk,
            "nearest_dated_1350_1454": [(dk, round(dd, 4)) for dk, dd in dists[:3]],
        }
        print(f"      {k:26s}: K6 bits={bv:+6.3f} (z={zb:+.2f}, p={p_emp:.3f}), top2={v['K6_primary']['top2_primitive_ink_coverage']:.3f} | skel c-curve={sk['c_curve_ink']:.1%} minim={sk['minim_ink']:.1%} | nearest={dists[0][0]}({dists[0][1]:.3f})")

    return {
        "n_pre1500_pool": len(all_neg),
        "pre1500_mean_bits_saved": round(mu_b, 4),
        "pre1500_sd_bits_saved": round(sd_b, 4),
        "pre1500_mean_top2": round(mu_t2, 4),
        "pos_mean_bits_saved": round(float(pos_bits.mean()), 4),
        "pos_z_vs_pre1500": round(float((pos_bits.mean() - mu_b) / sd_b), 2),
        "dated_1350_1454": {k: {"t3": t3_neg_dated[k], "skeleton": skel_all[k]} for k in t3_neg_dated},
        "r117_neg_pool": {k: {"t3": t3_neg_r117[k], "skeleton": skel_all[k]} for k in t3_neg_r117},
        "pos_controls": {k: {"t3": t3_pos[k], "skeleton": skel_all[k]} for k in t3_pos},
        "voynich": voy_summary,
    }


def make_summary_figure(arm1: dict, arm2: dict):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.0, 5.6), dpi=150)

    # Panel A: Arm 1 Stroke-Onset Decomposition Ladder (C / I / G stacked or grouped)
    items = [
        ("Voynich\nRaw Char", arm1["variants"]["RAW_EVA_CHAR"]),
        ("Voynich\na = c+\\", arm1["variants"]["NORM_A_AS_C_MINIM_CHAR"]),
        ("Voynich\nstrip qo-", arm1["variants"]["STRIP_QO_CHAR"]),
        ("Voynich\na+\\ & -qo", arm1["variants"]["NORM_A_AND_STRIP_QO_CHAR"]),
        ("Voynich\nPure Stem", arm1["variants"]["PURE_STEM_STRIP_AFFIXES_CHAR"]),
        ("C14-15 Lat\n(CATMuS)", arm1["baselines"].get("CATMuS_14_15c_Latin", arm1["baselines"]["Latin_Bede"])),
        ("Plain Lat\n(Bede)", arm1["baselines"]["Latin_Bede"]),
        ("Plain Ita\n(Dante)", arm1["baselines"]["Italian_Dante"]),
    ]
    xs = np.arange(len(items))
    cs = [v["C"] * 100 for _, v in items]
    is_ = [v["I"] * 100 for _, v in items]
    gs = [v["G"] * 100 for _, v in items]
    w = 0.27
    ax1.bar(xs - w, cs, w, label="C-curve onset (%)", color="#2b6cb0")
    ax1.bar(xs, is_, w, label="I-minim onset (%)", color="#dd6b20")
    ax1.bar(xs + w, gs, w, label="G-gallows/ascender (%)", color="#38a169")
    for i, cval in enumerate(cs):
        ax1.text(i - w, cval + 1.0, f"{cval:.0f}%", ha="center", va="bottom", fontsize=7.5, fontweight="bold", color="#1a365d")
    ax1.set_xticks(xs)
    ax1.set_xticklabels([k for k, _ in items], fontsize=7.8)
    ax1.set_ylabel("Token-Weighted Stroke-Onset Share (%)")
    ax1.set_title("Proposal H, Arm 1: Prefix & a=c+\\ Minim-Normalized Onsets\n(Does Voynich's 68% C-curve excess collapse to Latin/Italian?)")
    ax1.set_ylim(0, 82)
    ax1.legend(loc="upper right", fontsize=8.0)
    ax1.grid(axis="y", alpha=0.25)

    # Panel B: Arm 2 Expanded T3 (K=6 MDL bits_saved vs Ink-Skeleton c-curve %)
    # Plot R117 negs (gray), 6 dated 1350-1454 hands (blue circles), pos controls (red triangles), Voynich (green stars)
    for k, v in arm2["r117_neg_pool"].items():
        ax2.scatter([v["skeleton"]["c_curve_ink"]*100], [v["t3"]["K6_primary"]["bits_saved_per_glyph"]], c="#a0aec0", marker="s", s=55, alpha=0.75, edgecolors="black", linewidths=0.5)
    ax2.scatter([], [], c="#a0aec0", marker="s", s=55, label=f"R117 pre-1500 pool (N={len(arm2['r117_neg_pool'])})")

    for k, v in arm2["dated_1350_1454"].items():
        x = v["skeleton"]["c_curve_ink"] * 100
        y = v["t3"]["K6_primary"]["bits_saved_per_glyph"]
        ax2.scatter([x], [y], c="#2b6cb0", marker="o", s=95, edgecolors="black", linewidths=0.7, zorder=4)
        short = k.replace("_Erbario", "").replace("_15c_Cursiva", "")
        ax2.annotate(short, (x, y), xytext=(5, 4), textcoords="offset points", fontsize=7.2, color="#1a365d")
    ax2.scatter([], [], c="#2b6cb0", marker="o", s=85, label="Dated 1350-1454 + f116v")

    for k, v in arm2["pos_controls"].items():
        x = v["skeleton"]["c_curve_ink"] * 100
        y = v["t3"]["K6_primary"]["bits_saved_per_glyph"]
        ax2.scatter([x], [y], c="#c53030", marker="^", s=95, edgecolors="black", linewidths=0.7, zorder=4)
    ax2.scatter([], [], c="#c53030", marker="^", s=85, label="Compositional Pos Controls")

    for k, v in arm2["voynich"].items():
        if k in ("Voynich_Hand1", "Voynich_Hand2", "Voynich_Hand3", "Voynich_RealInk_Crops_44"):
            x = v["skeleton"]["c_curve_ink"] * 100
            y = v["K6_bits_saved"]
            ax2.scatter([x], [y], c="#2f855a", marker="*", s=180, edgecolors="black", linewidths=0.7, zorder=5)
            lbl = k.replace("Voynich_", "V-").replace("_Crops_44", "")
            ax2.annotate(lbl, (x, y), xytext=(6, -9), textcoords="offset points", fontsize=7.6, fontweight="bold", color="#22543d")
    ax2.scatter([], [], c="#2f855a", marker="*", s=160, label="Voynich Hands / Real Ink")

    ax2.axhline(arm2["pre1500_mean_bits_saved"], color="#4a5568", ls="--", lw=0.9, alpha=0.6)
    ax2.set_xlabel("Direct Ink-Skeleton C-Curve Arc Share (%)")
    ax2.set_ylabel("REPORT117 T3 Locked K=6 MDL Bits Saved / Glyph")
    ax2.set_title(f"Proposal H, Arm 2: Voynich vs Expanded N={arm2['n_pre1500_pool']} Pre-1500 Pool\n(MDL Stroke Economy & Ink-Skeleton C-Curve Geometry)")
    ax2.legend(loc="lower right", fontsize=7.5)
    ax2.grid(alpha=0.25)

    plt.tight_layout()
    out_p = OUT / "proposal_h_gothic_stroke_onset_153.png"
    plt.savefig(out_p)
    plt.close(fig)
    print(f"Saved summary figure -> {out_p}")


def main():
    t0 = time.time()
    arm1 = run_arm1_controls_and_voynich()
    arm2 = run_arm2_t3_and_skeleton()
    make_summary_figure(arm1, arm2)

    out = {
        "round": "153_wave3b_proposal_h_gothic_stroke_onset",
        "arm1_stroke_onset": arm1,
        "arm2_t3_dated_hands": arm2,
        "elapsed_sec": round(time.time() - t0, 2),
    }
    (OUT / "eval_153.json").write_text(json.dumps(out, indent=2))
    print(f"\nDone in {out['elapsed_sec']}s -> {OUT / 'eval_153.json'}")


if __name__ == "__main__":
    main()
