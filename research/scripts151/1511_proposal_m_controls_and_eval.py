#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 151 (Wave-4 Proposal M): Controversial Glyph-Identity (a/o/y, ch/ee, ch/sh, ir/in)
& Remaining Rare @-Singleton Audit (Arm 1: R140 PPMI + Positional JSD; Arm 2: R130 D_reg/D_head).

Strict control gate: blind controls MUST pass BEFORE scoring Voynich!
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

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = main_root()
WT = code_root()
OUT = WT / "results151"
OUT.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(WT / "scripts140"))
sys.path.insert(0, str(WT / "scripts130"))
sys.path.insert(0, str(WT / "scripts145"))
C140 = importlib.import_module("common140")
C130 = importlib.import_module("common130")
C145 = importlib.import_module("145_controls")


# =============================================================================
# Arm 1 Helpers: Minimal-Pair PPMI + Internal Positional/Flanking JSD
# =============================================================================

def find_minimal_pairs(cnt: collections.Counter, sym_a: str, sym_b: str, min_freq: int = 8) -> list[tuple[str, str]]:
    """Find all attested unordered word pairs (w_a, w_b) with freq >= min_freq differing by exactly ONE
    occurrence of sym_a replaced by sym_b (matching substring at the same offset)."""
    vocab = {w for w, c in cnt.items() if c >= min_freq}
    pairs = set()
    la = len(sym_a)
    for w in sorted(vocab):
        start = 0
        while True:
            idx = w.find(sym_a, start)
            if idx == -1:
                break
            # Avoid overlapping with bench gallows / ch/sh when testing single 'e'/'a'/'o'/'y' if needed:
            cand = w[:idx] + sym_b + w[idx + la:]
            if cand != w and cand in vocab:
                # Canonical order (a-form, b-form)
                pairs.add((w, cand))
            start = idx + 1
    return sorted(pairs)


def unit_internal_divergence(words: list[str], sym_a: str, sym_b: str) -> dict:
    """Compute word-internal position [init, med, fin] JSD and left/right neighbor-char JSD between sym_a and sym_b."""
    pos_a = np.zeros(3, dtype=float)
    pos_b = np.zeros(3, dtype=float)
    la_c, ra_c = collections.Counter(), collections.Counter()
    lb_c, rb_c = collections.Counter(), collections.Counter()

    def scan(w: str, sym: str, pos_arr, lc, rc):
        L = len(sym)
        st = 0
        while True:
            i = w.find(sym, st)
            if i == -1:
                break
            if i == 0:
                pos_arr[0] += 1
            elif i + L == len(w):
                pos_arr[2] += 1
            else:
                pos_arr[1] += 1
            lc["<BOS>" if i == 0 else w[i - 1]] += 1
            rc["<EOS>" if i + L == len(w) else w[i + L]] += 1
            st = i + L

    for w in words:
        if sym_a in w:
            scan(w, sym_a, pos_a, la_c, ra_c)
        if sym_b in w:
            scan(w, sym_b, pos_b, lb_c, rb_c)

    jsd_pos = C140.jsd_vec_bits(pos_a + 0.5, pos_b + 0.5)
    jsd_l = C140.jsd_bits(la_c, lb_c)
    jsd_r = C140.jsd_bits(ra_c, rb_c)
    pa = pos_a / max(pos_a.sum(), 1.0)
    pb = pos_b / max(pos_b.sum(), 1.0)
    return {
        "n_a": int(pos_a.sum()),
        "n_b": int(pos_b.sum()),
        "pos_a_imf": [round(float(x), 3) for x in pa],
        "pos_b_imf": [round(float(x), 3) for x in pb],
        "jsd_pos": round(jsd_pos, 4),
        "jsd_L": round(jsd_l, 4),
        "jsd_R": round(jsd_r, 4),
        "jsd_LR_mean": round(0.5 * (jsd_l + jsd_r), 4),
    }


def classify_pair(ppmi_z: float, p_holm: float, jsd_pos: float, jsd_lr: float) -> str:
    if p_holm <= 0.01 and ppmi_z >= 3.0:
        if jsd_pos < 0.05 and jsd_lr < 0.12:
            return "TRUE_ALLOGRAPH_CANDIDATE"
        return "PARADIGM_SLOT_PARTNERS_DISTINCT_POS"
    if jsd_pos < 0.05 and jsd_lr < 0.12:
        return "SIMILAR_POS_WEAK_CONTEXT"
    return "DISTINCT_ORTHOGRAPHIC_UNITS"


# =============================================================================
# Step 1: Blind Controls Pilot (Runs BEFORE Voynich!)
# =============================================================================

def run_blind_controls() -> dict:
    print("=== STEP 1: PROPOSAL M BLIND CONTROLS PILOT ===")
    sw_la, _ = C145.load_conllu(ROOT / "data11/raw/UD_Latin-PROIEL/la_proiel-ud-train.conllu", max_words=45000)
    flat_la = [w for s in sw_la for w in s if w.isalpha()][:40000]
    rng = np.random.default_rng(1510)

    # PC-ALLOGRAPH-SPLIT: randomly split 'e' -> 'E'/'Q' (50/50 per token occurrence!)
    split_la = []
    for w in flat_la:
        if "e" in w:
            out_w = "".join(("E" if rng.random() < 0.5 else "Q") if ch == "e" else ch for ch in w)
            split_la.append(out_w)
        else:
            split_la.append(w)
    v_sp, cnt_sp, ppmi_sp = C140.build_ppmi_word_context(split_la, min_freq=6, top_ctx=500)
    pairs_sp = find_minimal_pairs(cnt_sp, "E", "Q", min_freq=6)
    res_pc_allo = C140.freq_matched_pair_null(pairs_sp[:60], v_sp, cnt_sp, ppmi_sp, n_perm=1000, seed=1511)
    div_pc_allo = unit_internal_divergence(split_la, "E", "Q")
    pc_allo_pass = bool(res_pc_allo["z"] >= 6.0 and res_pc_allo["p_ge"] <= 0.002 and div_pc_allo["jsd_pos"] < 0.02 and div_pc_allo["jsd_LR_mean"] < 0.02)
    print(
        f"  PC-ALLOGRAPH-SPLIT (Latin e->E/Q, n={res_pc_allo['n_pairs']}): "
        f"cos={res_pc_allo['obs_mean']:.4f} vs null {res_pc_allo['null_mean']:.4f} (z={res_pc_allo['z']:+.2f}, p={res_pc_allo['p_ge']:.5f}) | "
        f"jsd_pos={div_pc_allo['jsd_pos']:.4f} jsd_LR={div_pc_allo['jsd_LR_mean']:.4f} -> {'PASS' if pc_allo_pass else 'FAIL'}"
    )

    # PC-LATIN-MINPAIR: real Latin morphological minimal pairs ('us' <-> 'um', plus distinct-vowel 'a' <-> 'o' reference!)
    v_la, cnt_la, ppmi_la = C140.build_ppmi_word_context(flat_la, min_freq=6, top_ctx=500)
    pairs_us_um = [(w, w[:-2] + "um") for w, c in cnt_la.items() if c >= 6 and w.endswith("us") and (w[:-2] + "um") in v_la]
    res_pc_lat = C140.freq_matched_pair_null(pairs_us_um, v_la, cnt_la, ppmi_la, n_perm=1000, seed=1512)
    div_pc_lat = unit_internal_divergence(flat_la, "us", "um")
    pc_lat_pass = bool(res_pc_lat["z"] >= 4.0 and res_pc_lat["p_ge"] <= 0.005)
    print(
        f"  PC-LATIN-MINPAIR (us<->um, n={res_pc_lat['n_pairs']}): "
        f"cos={res_pc_lat['obs_mean']:.4f} vs null {res_pc_lat['null_mean']:.4f} (z={res_pc_lat['z']:+.2f}, p={res_pc_lat['p_ge']:.5f}) | "
        f"jsd_pos={div_pc_lat['jsd_pos']:.4f} jsd_LR={div_pc_lat['jsd_LR_mean']:.4f} -> {'PASS' if pc_lat_pass else 'FAIL'}"
    )

    # Natural distinct-vowel calibration benchmark (Latin a <-> o)
    pairs_ao_la = find_minimal_pairs(cnt_la, "a", "o", min_freq=6)
    res_la_ao = C140.freq_matched_pair_null(pairs_ao_la, v_la, cnt_la, ppmi_la, n_perm=1000, seed=1513)
    div_la_ao = unit_internal_divergence(flat_la, "a", "o")
    print(
        f"  [Benchmark] Latin distinct vowels a<->o (n={res_la_ao['n_pairs']}): "
        f"cos={res_la_ao['obs_mean']:.4f} vs null {res_la_ao['null_mean']:.4f} (z={res_la_ao['z']:+.2f}, p={res_la_ao['p_ge']:.4f}) | "
        f"jsd_pos={div_la_ao['jsd_pos']:.4f} jsd_LR={div_la_ao['jsd_LR_mean']:.4f}"
    )

    # NC-RANDOM-PAIRS: 20 random unrelated frequency-matched 20-pair sets in Latin
    vocab_la = list(v_la.keys())
    nc_fp = 0
    for s in range(20):
        r_pairs = []
        for _ in range(20):
            a, b = vocab_la[int(rng.integers(0, len(vocab_la)))], vocab_la[int(rng.integers(0, len(vocab_la)))]
            while b == a:
                b = vocab_la[int(rng.integers(0, len(vocab_la)))]
            r_pairs.append((a, b))
        rr = C140.freq_matched_pair_null(r_pairs, v_la, cnt_la, ppmi_la, n_perm=400, seed=1600 + s)
        if rr["p_ge"] < 0.05:
            nc_fp += 1
    nc_pass = bool(nc_fp <= 2)
    print(f"  NC-RANDOM-PAIRS (20 seeds): fp={nc_fp}/20 -> {'PASS' if nc_pass else 'FAIL'}")

    # Verify R130 certified gates for Arm 2
    r130_pilot = json.loads((WT / "results130/controls_pilot130.json").read_text())
    r130_pass = bool(r130_pilot.get("all_controls_pass"))
    print(f"  ARM 2 R130 Certified Shape Gates (7/7): all_controls_pass={r130_pass} -> {'PASS' if r130_pass else 'FAIL'}")

    all_pass = bool(pc_allo_pass and pc_lat_pass and nc_pass and r130_pass)
    ctrl = {
        "all_passed": all_pass,
        "pc_allograph_split": {"ppmi": res_pc_allo, "div": div_pc_allo, "pass": pc_allo_pass},
        "pc_latin_minpair": {"ppmi": res_pc_lat, "div": div_pc_lat, "pass": pc_lat_pass},
        "benchmark_latin_ao": {"ppmi": res_la_ao, "div": div_la_ao},
        "nc_random_pairs": {"fp": nc_fp, "n_seeds": 20, "pass": nc_pass},
        "arm2_r130_gates_pass": r130_pass,
    }
    (OUT / "controls_151.json").write_text(json.dumps(ctrl, indent=2))
    print(f"=== ALL ROUND 151 BLIND CONTROLS: {'PASS' if all_pass else 'FAIL'} ===\n")
    if not all_pass:
        raise RuntimeError("Round 151 blind controls FAILED — refusing to score Voynich!")
    return ctrl


# =============================================================================
# Step 2: Arm 1 — Voynich Controversial Glyph-Identity Audit
# =============================================================================

def run_arm1_voynich() -> dict:
    print("=== STEP 2: ARM 1 — VOYNICH CONTROVERSIAL GLYPH-IDENTITY AUDIT ===")
    rows = []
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
                rows.append((w, r.get("currier_language", "")))

    strata = {
        "FULL": ([w for w, _ in rows], 8),
        "CURRIER_A": ([w for w, c in rows if c == "A"], 5),
        "CURRIER_B": ([w for w, c in rows if c == "B"], 5),
    }

    target_pairs = [
        ("a", "o", "primary"),
        ("o", "y", "primary"),
        ("a", "y", "primary"),
        ("ch", "ee", "primary"),
        ("ch", "sh", "primary"),
        ("ir", "in", "primary"),
        ("in", "iin", "benchmark_R140"),
        ("k", "t", "benchmark_gallows"),
        ("l", "r", "benchmark_final"),
    ]

    out = {}
    for sname, (toks, min_f) in strata.items():
        print(f"\n--- {sname} (n_tokens={len(toks)}, min_freq={min_f}) ---")
        v_idx, cnt, ppmi_n = C140.build_ppmi_word_context(toks, min_freq=min_f, top_ctx=600)
        raw_res = []
        pvals = []
        for idx, (sa, sb, grp) in enumerate(target_pairs):
            pairs = find_minimal_pairs(cnt, sa, sb, min_freq=min_f)
            if len(pairs) >= 3:
                pp = C140.freq_matched_pair_null(pairs, v_idx, cnt, ppmi_n, n_perm=2000, seed=15100 + idx * 17)
            else:
                pp = {"n_pairs": len(pairs), "obs_mean": 0.0, "null_mean": 0.0, "null_sd": 0.0, "z": 0.0, "p_ge": 1.0, "per_pair": []}
            div = unit_internal_divergence(toks, sa, sb)
            raw_res.append((f"{sa}<->{sb}", grp, pp, div))
            pvals.append(pp["p_ge"])

        # Holm adjust across the 6 primary pairs (and separately report all)
        prim_idx = [i for i, x in enumerate(raw_res) if x[1] == "primary"]
        prim_holm = C140.holm_pvals([pvals[i] for i in prim_idx])
        all_holm = C140.holm_pvals(pvals)
        ph_map = {prim_idx[k]: prim_holm[k] for k in range(len(prim_idx))}

        s_out = {}
        for i, (label, grp, pp, div) in enumerate(raw_res):
            ph = round(ph_map.get(i, all_holm[i]), 5)
            verdict = classify_pair(pp["z"], ph, div["jsd_pos"], div["jsd_LR_mean"])
            top_ex = sorted(pp["per_pair"], key=lambda x: -(x["freq_a"] + x["freq_b"]))[:5]
            s_out[label] = {
                "group": grp,
                "n_pairs": pp["n_pairs"],
                "obs_ppmi_cos": pp["obs_mean"],
                "null_ppmi_cos": pp["null_mean"],
                "z_ppmi": pp["z"],
                "p_raw": pp["p_ge"],
                "p_holm": ph,
                "internal_div": div,
                "classification": verdict,
                "top_examples": top_ex,
            }
            print(
                f"  {label:10s} [{grp:17s}] n={pp['n_pairs']:3d} | cos={pp['obs_mean']:.4f}(null {pp['null_mean']:.4f}) "
                f"z={pp['z']:+6.2f} p_holm={ph:.4f} | JSD_pos={div['jsd_pos']:.3f} JSD_LR={div['jsd_LR_mean']:.3f} "
                f"| posA={div['pos_a_imf']} posB={div['pos_b_imf']} -> {verdict}"
            )
        out[sname] = s_out
    return out


# =============================================================================
# Step 3: Arm 2 — Remaining Rare @-Singleton Visual (R130 D_reg/D_head) & Context Audit
# =============================================================================

def run_arm2_rare_singletons() -> dict:
    print("\n=== STEP 3: ARM 2 — REMAINING RARE @-SINGLETON AUDIT (R130 D_reg / D_head + CONTEXT) ===")
    # 1. Gather exact occurrence & positional stats for ALL @-codes from eva_words.jsonl
    at_records: dict[str, list[dict]] = collections.defaultdict(list)
    with open(WT / "data/eva_words.jsonl") as f:
        for raw in f:
            r = json.loads(raw)
            w = r.get("word", "")
            if "@" not in w:
                continue
            toks = C140.tokenize_voy_word(w)
            for idx, u in enumerate(toks):
                if u.startswith("@") and u.endswith(";"):
                    pos = "solo" if len(toks) == 1 else ("init" if idx == 0 else ("fin" if idx == len(toks) - 1 else "med"))
                    at_records[u].append({
                        "page": r.get("page_id", ""),
                        "section": r.get("section", ""),
                        "currier": str(r.get("currier_language", "")),
                        "hand": str(r.get("hand", "")),
                        "word": w,
                        "pos": pos,
                    })

    # Target: all 20 @-codes with >= 3 occurrences + @165; as certified positive anchor!
    targets = [k for k, v in sorted(at_records.items(), key=lambda kv: (-len(kv[1]), kv[0])) if len(v) >= 3]
    if "@165;" not in targets:
        targets.append("@165;")
    print(f"Scoring {len(targets)} rare @-codes ({len(targets)-1} with n>=3 + @165; certified anchor)...")

    # Load R130 certified bank & calibration
    with open(C130.CACHE_DIR / "calib130.pkl", "rb") as fh:
        calib = pickle.load(fh)
    payload = C130.build_or_load_crops()
    classes = payload["classes"]
    bank = C130.build_class_bank(classes, max_head_templates=20)
    ph, _ = C130._load_helper_modules()

    loo_reg, med_reg, p95_reg = calib["loo_reg"], calib["med_reg"], calib["p95_reg"]
    loo_head, med_head, p95_head, k_head = calib["loo_head"], calib["med_head"], calib["p95_head"], calib["k_head"]

    # Read-only Font v3 unified masters for direct visual distance comparison + contact sheet!
    v3_dir = WT / "results95/font_v3/glyphs/VoynichWorkshop"
    v3_masks = {}
    v3_reps = {}
    for c in sorted(bank):
        p = v3_dir / f"{c}.svg"
        if p.exists():
            m = ph.T.svg_mask(p, 1000)
            v3_masks[c] = m
            v3_reps[c] = C130.make_rep(m)

    svg_dir = WT / "results30/v2/glyphs"
    results = {}
    sheet_items = []
    counts_cls = collections.Counter()

    for code in targets:
        num = code[1:-1]
        svg_p = svg_dir / f"at{num}.svg"
        recs = at_records[code]
        pos_c = collections.Counter(r["pos"] for r in recs)
        pg_c = collections.Counter(r["page"] for r in recs)
        sec_c = collections.Counter(r["section"] for r in recs)
        hnd_c = collections.Counter(r["hand"] for r in recs)
        dial_n = sum(1 for r in recs if r["page"] in ("f57v", "f66r"))

        ctx_info = {
            "n_occ": len(recs),
            "pos_counts": dict(pos_c),
            "top_pages": pg_c.most_common(4),
            "sections": dict(sec_c),
            "hands": dict(hnd_c),
            "in_f57v_or_f66r": dial_n,
            "sample_words": [r["word"] for r in recs[:5]],
        }

        if not svg_p.exists():
            results[code] = {"missing_svg": True, "context": ctx_info, "classification": "NO_SVG_AVAILABLE"}
            print(f"  {code:7s} (n={len(recs):2d}): MISSING SVG ({svg_p.name})")
            continue

        qm = ph.T.svg_mask(svg_p, 1000)
        rq = C130.make_rep(qm)
        pr_reg = C130.score_d_reg_profile(rq, bank, med_reg, p95_reg, loo_reg)
        pr_head = C130.score_d_head_profile(rq, bank, med_head, p95_head, loo_head, k_head=k_head)

        near_r = pr_reg["nearest"]
        ti_r = float(pr_reg["TI"][near_r])
        in_r = bool(pr_reg["inside"][near_r])
        near_h = pr_head["nearest"]
        ti_h = float(pr_head["TI"][near_h])
        in_h = bool(pr_head["inside"][near_h])

        # Font v3 top-3 nearest
        d_v3 = sorted(((c, round(C130.d_reg_pair(rq, mr), 4)) for c, mr in v3_reps.items()), key=lambda kv: kv[1])[:3]

        if in_r:
            cls = "STANDARD_GLYPH_VARIANT"
        elif in_h:
            cls = "FLOURISHED_HEAD_VARIANT"
        else:
            cls = "GENUINE_DISTINCT_SIGN"
        if code != "@165;":
            counts_cls[cls] += 1

        results[code] = {
            "svg": svg_p.name,
            "classification": cls,
            "D_reg_nearest": near_r,
            "D_reg_TI": round(ti_r, 3),
            "D_reg_inside": in_r,
            "D_reg_top3": sorted(((c, round(float(v), 3)) for c, v in pr_reg["TI"].items()), key=lambda kv: kv[1])[:3],
            "D_head_nearest": near_h,
            "D_head_TI": round(ti_h, 3),
            "D_head_inside": in_h,
            "D_head_top3": sorted(((c, round(float(v), 3)) for c, v in pr_head["TI"].items()), key=lambda kv: kv[1])[:3],
            "v3_master_top3": d_v3,
            "context": ctx_info,
        }
        sheet_items.append((code, len(recs), qm, near_r, ti_r, in_r, near_h, ti_h, in_h, cls, v3_masks.get(near_r)))
        print(
            f"  {code:7s} (n={len(recs):2d}, dial={dial_n}) | D_reg: {near_r:4s} TI={ti_r:.2f}(in={str(in_r):5s}) | "
            f"D_head: {near_h:4s} TI={ti_h:.2f}(in={str(in_h):5s}) | v3={d_v3[0][0]}({d_v3[0][1]:.3f}) -> {cls}"
        )

    # Render clean visual verification contact sheet of all 21 rare @-codes vs nearest Font v3 master!
    n_items = len(sheet_items)
    ncols = 3
    nrows = math.ceil(n_items / ncols)
    fig, axes = plt.subplots(nrows, ncols, figsize=(14.5, 2.25 * nrows), dpi=140)
    axes_flat = np.array(axes).reshape(-1)
    color_map = {
        "STANDARD_GLYPH_VARIANT": "#2f855a",
        "FLOURISHED_HEAD_VARIANT": "#d69e2e",
        "GENUINE_DISTINCT_SIGN": "#c53030",
    }
    for idx, ax in enumerate(axes_flat):
        ax.axis("off")
        if idx >= n_items:
            continue
        code, nocc, qm, nr, tir, inr, nh, tih, inh, cls, nm = sheet_items[idx]
        # Side-by-side composite image: [query @-code | separator | nearest Font v3 master]
        h_t = 96
        def fit_sq(mask):
            ys, xs = np.where(mask > 0)
            if len(ys) == 0:
                return np.ones((h_t, h_t), dtype=float)
            crop = mask[ys.min():ys.max()+1, xs.min():xs.max()+1].astype(float)
            ch, cw = crop.shape
            sc = (h_t - 12) / max(ch, cw)
            nh_, nw_ = max(1, int(round(ch * sc))), max(1, int(round(cw * sc)))
            import cv2
            rsz = cv2.resize(crop, (nw_, nh_), interpolation=cv2.INTER_AREA)
            canvas = np.ones((h_t, h_t), dtype=float)
            y0, x0 = (h_t - nh_) // 2, (h_t - nw_) // 2
            canvas[y0:y0+nh_, x0:x0+nw_] = 1.0 - np.clip(rsz, 0, 1)
            return canvas

        img_q = fit_sq(qm)
        img_n = fit_sq(nm) if nm is not None else np.ones((h_t, h_t), dtype=float)
        sep = np.full((h_t, 8), 0.85, dtype=float)
        pair_img = np.concatenate([img_q, sep, img_n], axis=1)
        ax.imshow(pair_img, cmap="gray", vmin=0, vmax=1)
        short_cls = {"STANDARD_GLYPH_VARIANT": "STD-VAR", "FLOURISHED_HEAD_VARIANT": "HEAD-VAR", "GENUINE_DISTINCT_SIGN": "DISTINCT"}[cls]
        ax.set_title(
            f"{code} (n={nocc}) vs '{nr}' [{short_cls}]\nreg TI={tir:.2f} | head:{nh} TI={tih:.2f}",
            fontsize=8.5, fontweight="bold", color=color_map[cls], pad=3,
        )

    fig.suptitle("Round 151 (Proposal M, Arm 2): All 20 Rare @-Codes (n>=3) + @165; Anchor vs Nearest Standard EVA Glyph", fontsize=11.5, fontweight="bold", y=0.995)
    plt.tight_layout(rect=[0, 0, 1, 0.985])
    sheet_path = OUT / "proposal_m_rare_at_singletons.png"
    plt.savefig(sheet_path)
    plt.close(fig)
    print(f"Saved visual contact sheet -> {sheet_path}")

    return {
        "n_targets_ge3": len(targets) - 1,
        "summary_counts_ge3": dict(counts_cls),
        "at165_anchor_check": results.get("@165;"),
        "by_code": results,
    }


def main():
    t0 = time.time()
    ctrl = run_blind_controls()
    arm1 = run_arm1_voynich()
    arm2 = run_arm2_rare_singletons()

    out = {
        "round": "151_wave4_proposal_m_glyph_identity",
        "controls_passed": ctrl["all_passed"],
        "arm1_glyph_identity": arm1,
        "arm2_rare_singletons": arm2,
        "elapsed_sec": round(time.time() - t0, 2),
    }
    (OUT / "eval_151.json").write_text(json.dumps(out, indent=2))
    print(f"\nDone in {out['elapsed_sec']}s -> {OUT / 'eval_151.json'}")


if __name__ == "__main__":
    main()
