#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 152 (Wave-4 Proposal I): Real 1400s Medieval Scribal Shorthand / Cappelli Medical & Treatise Benchmark.

Evaluates authentic, unexpanded 14th-15th century diplomatic Latin & Italian manuscript transcriptions
from CATMuS/medieval (including medical treatises Philadelphia College of Physicians 10a 135 & Paris BIU
Sante Medecine 5119, plus Sorbonne/Mazarine 70%-abbreviated treatises and Documents of Practice) across
ALL FOUR certified dossier batteries: R119 (R107_v2 14 constraints / 26 metrics), R144 (3-slot context),
R145 (U1+S1 vs U2+S3 sentence frames), and R148 (K=25 word-cluster entropy).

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
import re
import sys
import time
import unicodedata

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = main_root()
WT = code_root()
OUT = WT / "results152"
OUT.mkdir(parents=True, exist_ok=True)
CATMUS_PATH = ROOT / "var/r152/catmus_diplomatic_14_15c.jsonl"

for sub in (
    "scripts119", "scripts107", "scripts10", "scripts23", "scripts42", "scripts44",
    "scripts47", "scripts51", "scripts53", "scripts37", "scripts63", "scripts73",
    "scripts74", "scripts76", "scripts78", "scripts80", "scripts83", "scripts98",
    "scripts104", "scripts106", "scripts144", "scripts145", "scripts148",
):
    p = str(WT / sub)
    if p not in sys.path:
        sys.path.append(p)

import lib107 as L107  # noqa: E402
import lib10 as L10    # noqa: E402

L10.CORPORA_FILES["10"] = ROOT / "data10" / "corpora10.json"
L10.CORPORA_FILES["10b"] = ROOT / "data10" / "corpora10b.json"
if hasattr(L10, "CORPORA_PATH"):
    L10.CORPORA_PATH = ROOT / "data10" / "corpora10.json"

R119 = importlib.import_module("1191_r107v2_wave3_ac")
C144 = importlib.import_module("144_controls")
C145 = importlib.import_module("145_controls")
M148 = importlib.import_module("1481_controls_and_mechanisms")

SEED = 11901


# =============================================================================
# 1. Diplomatic Medieval Tokenization (Atomic Grapheme vs Separate Mark vs Stripped)
# =============================================================================

PUNCT_STRIP = ".,;:!?\"'()[]{}«»¶§/\\-–—·•†‡+*°=#0123456789"


def tokenize_diplomatic_word(raw_w: str, mode: str = "atomic") -> list[str]:
    """Convert a diplomatic CATMuS word (NFD Unicode with MUFI/Cappelli marks) into symbol units:
    - 'atomic': fuse each base char + its following combining mark(s) into ONE atomic scribal sign
      (e.g., p + macron -> 'p\\u0303', preserving standalone MUFI signs like ꝑ, ꝓ, ꝗ, ꝯ, ꝝ, ꝰ, ⁊).
    - 'sepmark': keep combining abbreviation marks as separate trailing symbol units (EVA-like decomposition).
    - 'stripped': strip all combining marks & fold to ASCII lowercase (control for effect of abbreviation marks).
    """
    w = raw_w.strip(PUNCT_STRIP).lower()
    if not w:
        return []
    # Normalize to NFD so base + combining diacritics are explicit
    nfd = unicodedata.normalize("NFD", w)
    # Remove stray punctuation inside word (keep letters, combining marks, and MUFI PUA/Latin Ext/Tironian signs!)
    chars = []
    for ch in nfd:
        cat = unicodedata.category(ch)
        if cat[0] in ("L", "M") or cat == "Co" or ch in ("&", "⁊"):
            chars.append(ch)
    if not chars:
        return []

    if mode == "stripped":
        out = [ch for ch in chars if unicodedata.category(ch)[0] != "M" and ord(ch) < 128 and ch.isalpha()]
        return out
    elif mode == "sepmark":
        return chars
    else:  # atomic: attach combining marks (category M*) to preceding base glyph!
        units = []
        for ch in chars:
            if unicodedata.category(ch)[0] == "M":
                if units:
                    units[-1] = units[-1] + ch
                else:
                    units.append(ch)
            else:
                units.append(ch)
        return units


def load_catmus_corpora() -> dict[str, dict]:
    """Load authentic CATMuS 14th-15th c. Latin & Italian diplomatic sub-corpora."""
    by_ms = collections.defaultdict(list)
    ms_meta = {}
    with open(CATMUS_PATH) as f:
        for raw in f:
            r = json.loads(raw)
            key = r["file"]
            by_ms[key].append(r["text"])
            ms_meta[key] = (r["language"], r["century"], r["genre"], r["shelfmark"], r["script_type"])

    # Compute per-MS abbreviation density
    ms_abbr = {}
    for k, lines in by_ms.items():
        ws = [w for ln in lines for w in ln.split()]
        ab = sum(1 for w in ws if any(ord(c) > 127 for c in w))
        ms_abbr[k] = ab / max(1, len(ws))

    def collect_lines(pred_fn, mode="atomic"):
        out_lines = []
        n_ms = 0
        n_abbr_w = 0
        n_tot_w = 0
        ms_names = []
        for k in sorted(by_ms.keys(), key=lambda x: -ms_abbr[x]):
            lang, cent, genre, shelf, sc = ms_meta[k]
            if not pred_fn(lang, cent, genre, shelf, ms_abbr[k]):
                continue
            n_ms += 1
            ms_names.append(f"{shelf} ({ms_abbr[k]:.0%})")
            for ln in by_ms[k]:
                w_units = []
                for rw in ln.split():
                    u = tokenize_diplomatic_word(rw, mode=mode)
                    if u:
                        w_units.append(u)
                        n_tot_w += 1
                        if any(ord(c) > 127 for sym in u for c in sym):
                            n_abbr_w += 1
                if len(w_units) >= 2:
                    out_lines.append(w_units)
        return {
            "lines_units": out_lines,
            "n_ms": n_ms,
            "n_lines": len(out_lines),
            "n_words": n_tot_w,
            "abbr_word_rate": round(n_abbr_w / max(1, n_tot_w), 4),
            "top_mss": ms_names[:8],
        }

    # 1. Heavily abbreviated 14th-15th c. Latin Treatises & Medical MSS (abbr >= 40%)
    lat_heavy_pred = lambda lang, cent, genre, shelf, abr: (lang == "Latin" and genre == "Treatises" and abr >= 0.40)
    # 2. Pure Medical MSS only (Philadelphia College of Physicians 10a 135 + Paris BIU Sante Medecine 5119)
    lat_med_pred = lambda lang, cent, genre, shelf, abr: ("Physicians" in shelf or "Médecine" in shelf or "Medecine" in shelf)
    # 3. 14th-15th c. Latin Documents of Practice (registers/charters, abbr >= 35%)
    lat_docs_pred = lambda lang, cent, genre, shelf, abr: (lang == "Latin" and genre == "Documents of practice" and abr >= 0.35)
    # 4. 14th-15th c. Diplomatic Italian (all C14-15 Italian MSS)
    ita_dip_pred = lambda lang, cent, genre, shelf, abr: (lang == "Italian")

    return {
        "CATMUS_LAT_HEAVY_ATOMIC": collect_lines(lat_heavy_pred, mode="atomic"),
        "CATMUS_LAT_HEAVY_SEPMARK": collect_lines(lat_heavy_pred, mode="sepmark"),
        "CATMUS_LAT_STRIPPED_CTRL": collect_lines(lat_heavy_pred, mode="stripped"),
        "CATMUS_LAT_DOCS_ATOMIC": collect_lines(lat_docs_pred, mode="atomic"),
        "CATMUS_ITA_DIPLOMATIC": collect_lines(ita_dip_pred, mode="atomic"),
        "CATMUS_LAT_MEDICAL_ONLY": collect_lines(lat_med_pred, mode="atomic"),
    }


def compute_h1_h2_units(flat_units: list[list[str]]) -> tuple[float, float, float, int]:
    """Compute unigram H1, conditional bigram H2 (within-word with ^/$ boundaries), H1-H2, and n_sym99."""
    c1 = collections.Counter()
    c2 = collections.Counter()
    c2_ctx = collections.Counter()
    for u in flat_units:
        for s in u:
            c1[s] += 1
        seq = ["^"] + list(u) + ["$"]
        for a, b in zip(seq[:-1], seq[1:]):
            c2[(a, b)] += 1
            c2_ctx[a] += 1
    tot1 = max(1, sum(c1.values()))
    h1 = -sum((v / tot1) * math.log2(v / tot1) for v in c1.values())
    tot2 = max(1, sum(c2.values()))
    h2 = -sum((v / tot2) * math.log2(v / c2_ctx[a]) for (a, b), v in c2.items())
    # Effective alphabet size covering 99% of symbol tokens
    acc = 0
    n99 = 0
    for _, v in c1.most_common():
        acc += v
        n99 += 1
        if acc >= 0.99 * tot1:
            break
    return round(h1, 4), round(h2, 4), round(h1 - h2, 4), n99


def encode_units_to_single_chars(lines_units: list[list[list[str]]]) -> tuple[list[list[str]], list[list[str]]]:
    """Map every distinct atomic symbol (including multi-codepoint base+macron like 'p\\u0303') to a unique
    single Unicode codepoint for R144/R145 character-level APIs while keeping exact unit boundaries!"""
    sym_to_ch = {}
    nxt = 0xE000  # Private Use Area BMP codepoints (1 char each!)
    lines_str = []
    flat_units = []
    for ln in lines_units:
        s_ln = []
        for u in ln:
            flat_units.append(u)
            cs = []
            for sym in u:
                if len(sym) == 1 and sym.isascii() and sym.isalpha():
                    cs.append(sym)
                else:
                    if sym not in sym_to_ch:
                        sym_to_ch[sym] = chr(nxt)
                        nxt += 1
                    cs.append(sym_to_ch[sym])
            s_ln.append("".join(cs))
        if s_ln:
            lines_str.append(s_ln)
    return lines_str, flat_units


def eval_full_suite(name: str, lines_units: list[list[list[str]]], er, eval_bat, sd_half, run_r107: bool = True, seed: int = 152) -> dict:
    """Evaluate a corpus across R119 (R107_v2), R144 (3-slot), R145 (U1+S1 / U2+S3 / WP_null), and R148 (K=25)."""
    lines_str, flat_units = encode_units_to_single_chars(lines_units)
    h1, h2_unit, h1_m_h2, n99 = compute_h1_h2_units(flat_units[:30000])
    mean_wl = float(np.mean([len(u) for u in flat_units[:30000]]))

    # 1. R119 R107_v2 14-constraint / 26-metric scorecard (mapped to single-char units on exact EVAL skeleton!)
    r107_res = None
    if run_r107:
        flat_1ch = [list(w) for ln in lines_str for w in ln]
        seq = [flat_1ch[k % len(flat_1ch)] for k in range(len(er))]
        rr = L107.lay_text(er, seq)
        b = L107.battery(rr, [])
        ev = R119.eval_against_target(b, eval_bat, sd_half)
        r107_res = {
            "n_constraints_met": ev["n_constraints_met"],
            "n_metrics_met": ev["n_metrics_met"],
            "D": ev["D"],
            "viable_3sd": ev["viable_3sd"],
            "key_metrics": ev["key_metrics"],
            "c10plus_met": ev["constraints_met"]["C10+"],
        }

    # 2. R144 (Arm 1 & Arm 2 3-slot context) + R145 (U1+S1, U2+S3, WP_null) + R148 (K=25)
    # Pour onto Voynich EVAL line lengths up to 30,000 tokens (matching R145/R148!)
    flat_w = [w for ln in lines_str for w in ln][:30000]
    if len(flat_w) >= 8000:
        line_lens, _ = C145.get_voynich_skeleton_lengths()
        poured = C145.pour_onto_lengths(flat_w, line_lens)
        prof_j = M148.eval_proposal_j_profile(poured, seed=seed)
        r_u1s1 = C145.eval_cell_with_null(poured[0::2], poured[1::2], "U1", "S1", n_null=15, seed=seed + 5)
        k25 = M148.eval_proposal_k_clusters(poured, ks=(25,), n_null=15, seed=seed + 10)["25"]
        cross = {
            "n_tokens_eval": len(flat_w),
            "n_types_30k": prof_j["n_types_30k"],
            "order_dag": prof_j["order_dag"],
            "slot_rigidity": prof_j["slot_rigidity"],
            "edge_nmi": prof_j["edge_nmi"],
            "gain_pos": prof_j["gain_pos"],
            "gain_init": prof_j["gain_init"],
            "gain_med": prof_j["gain_med"],
            "gain_final": prof_j["gain_final"],
            "slot_balance": prof_j["slot_balance"],
            "u1s1_dh": r_u1s1["obs"]["dh_role"],
            "u1s1_ofc": r_u1s1["obs"]["ofc"],
            "u1s1_ari": r_u1s1["obs"].get("ari", 0.0),
            "u2s3_dh": prof_j["u2s3_dh"],
            "u2s3_ofc": prof_j["u2s3_ofc"],
            "u2s1_wp_z": prof_j["u2s1_wp_z_fit"],
            "k25_dh2": k25["dh2"],
            "k25_dh3": k25["dh3"],
            "k25_ari": k25["ari"],
        }
    else:
        # Small pure-medical subcorpus (~3,553 words): compute size-insensitive R144 Arm 1 + R145 U2+S3 + F1!
        toks_char = [list(w) for w in flat_w]
        a1 = C144.compute_arm1_features(toks_char, seed=seed)
        r_u2s3 = C145.eval_cell_with_null(lines_str[0::2], lines_str[1::2], "U2", "S3", n_null=15, seed=seed)
        # Quick F1 via C76
        seq = [toks_char[k % len(toks_char)] for k in range(len(er))]
        rr = L107.lay_text(er, seq)
        m76 = R119.C76.metrics(R119.C76.text_from_tokens(rr), R119.C76.Skel(rr))
        cross = {
            "n_tokens_eval": len(flat_w),
            "order_dag": a1["order_dag_consistency"],
            "slot_rigidity": a1["slot_rigidity"],
            "edge_nmi": a1["edge_nmi"],
            "u2s3_dh": r_u2s3["obs"]["dh_role"],
            "u2s3_ofc": r_u2s3["obs"]["ofc"],
            "F1_tiled": round(float(m76["F1"]), 4),
            "h2_tiled": round(float(m76["h2"]), 4),
        }

    return {
        "name": name,
        "h1_unit": h1,
        "h2_unit": h2_unit,
        "h1_minus_h2_unit": h1_m_h2,
        "n_sym99": n99,
        "mean_wl_units": round(mean_wl, 3),
        "r107v2": r107_res,
        "cross": cross,
    }


def main():
    t0 = time.time()
    print("=== ROUND 152 (WAVE-4 PROPOSAL I): REAL 1400s MEDIEVAL SCRIBAL SHORTHAND BENCHMARK ===")

    r119_json = json.load(open(WT / "results119/r107v2_wave3_ac.json"))
    sd_half = r119_json["split_design"]["sd_half"]
    canon_side, _, _ = R119.build_equal_token_bifolium_split(seed=SEED)
    R119.install_split(canon_side)
    er, el = L107.half("eval")
    eval_bat = L107.battery(er, el)

    catmus = load_catmus_corpora()
    for k, v in catmus.items():
        print(f"  Loaded {k:26s}: {v['n_ms']:2d} MSS, {v['n_lines']:5d} lines, {v['n_words']:6d} words, abbr_word_rate={v['abbr_word_rate']:.1%}")

    # Load plain baselines (latin_bede, italian_dante) & Voynich reference
    voy_full = L107.voynich()
    voy_lines_u = [[t["u"] for t in [voy_full[i] for i in ix]] for ix in L107.lines_of(voy_full)]
    la_run, _ = L107.control("latin_bede", 0, "eval")
    la_lines_u = [[list("".join(la_run[i]["u"])) for i in ix] for ix in L107.lines_of(la_run)]
    it_run, _ = L107.control("italian_dante", 0, "eval")
    it_lines_u = [[list("".join(it_run[i]["u"])) for i in ix] for ix in L107.lines_of(it_run)]

    # Shuffled negative control of CATMUS_LAT_HEAVY_ATOMIC
    rng = np.random.default_rng(1520)
    shuf_catmus_lines = []
    for ln in catmus["CATMUS_LAT_HEAVY_ATOMIC"]["lines_units"]:
        ln2 = list(ln)
        rng.shuffle(ln2)
        shuf_catmus_lines.append(ln2)

    # -------------------------------------------------------------------------
    # STEP 1: BLIND CONTROLS (STRIPPED VS ABBREVIATED + SHUFFLED NEGATIVE)
    # -------------------------------------------------------------------------
    print("\n--- STEP 1: BLIND CONTROLS & PLAIN BASELINES ---")
    res_all = collections.OrderedDict()
    for cname, l_u, do_107 in [
        ("VOYNICH_TARGET", voy_lines_u, False),
        ("CTRL_LAT_PLAIN", la_lines_u, True),
        ("CTRL_ITA_PLAIN", it_lines_u, True),
        ("CATMUS_LAT_STRIPPED_CTRL", catmus["CATMUS_LAT_STRIPPED_CTRL"]["lines_units"], True),
        ("NC_SHUFFLED_CATMUS", shuf_catmus_lines, True),
        ("CATMUS_LAT_HEAVY_ATOMIC", catmus["CATMUS_LAT_HEAVY_ATOMIC"]["lines_units"], True),
        ("CATMUS_LAT_HEAVY_SEPMARK", catmus["CATMUS_LAT_HEAVY_SEPMARK"]["lines_units"], True),
        ("CATMUS_LAT_DOCS_ATOMIC", catmus["CATMUS_LAT_DOCS_ATOMIC"]["lines_units"], True),
        ("CATMUS_ITA_DIPLOMATIC", catmus["CATMUS_ITA_DIPLOMATIC"]["lines_units"], True),
        ("CATMUS_LAT_MEDICAL_ONLY", catmus["CATMUS_LAT_MEDICAL_ONLY"]["lines_units"], False),
    ]:
        r = eval_full_suite(cname, l_u, er, eval_bat, sd_half, run_r107=do_107, seed=1520 + len(res_all) * 7)
        if cname in catmus:
            r["corpus_meta"] = {k: catmus[cname][k] for k in ("n_ms", "n_lines", "n_words", "abbr_word_rate", "top_mss")}
        res_all[cname] = r
        r107 = r["r107v2"]
        cr = r["cross"]
        d_s = f"D={r107['D']:.2f}({r107['n_constraints_met']}/14) F1={r107['key_metrics']['F1']:.3f} h2={r107['key_metrics']['h2']:.3f} wo1={r107['key_metrics']['wo_res1']:.3f}" if r107 else f"F1={cr.get('F1_tiled', 0):.3f} h2_u={r['h2_unit']:.3f}"
        print(
            f"  {cname:26s} | n99={r['n_sym99']:2d} wl={r['mean_wl_units']:.2f} h1-h2={r['h1_minus_h2_unit']:.3f} | "
            f"{d_s} | U1S1={cr.get('u1s1_dh', float('nan')):.3f} U2S3_OFC={cr.get('u2s3_ofc', float('nan')):.3f} "
            f"bal={cr.get('slot_balance', float('nan')):.3f} dH2(25)={cr.get('k25_dh2', float('nan')):.3f}"
        )

    # Verify blind control gates
    pc_abbr_ok = bool(
        res_all["CATMUS_LAT_HEAVY_SEPMARK"]["mean_wl_units"] > res_all["CATMUS_LAT_STRIPPED_CTRL"]["mean_wl_units"] + 0.3
        and res_all["CATMUS_LAT_HEAVY_ATOMIC"]["n_sym99"] > res_all["CATMUS_LAT_STRIPPED_CTRL"]["n_sym99"] + 8
    )
    nc_shuf_ok = bool(
        abs(res_all["NC_SHUFFLED_CATMUS"]["cross"]["u1s1_dh"]) < 0.025
        and res_all["NC_SHUFFLED_CATMUS"]["cross"]["k25_dh2"] < 0.02
    )
    print(f"\n  BLIND CONTROL CHECKS: PC_ABBR_SENSITIVITY={'PASS' if pc_abbr_ok else 'FAIL'} | NC_SHUFFLED_CATMUS={'PASS' if nc_shuf_ok else 'FAIL'}")

    # Evaluate Proposal I Pass/Falsification Gate across ALL 4 full-size diplomatic shorthand corpora!
    gate_hits = {}
    for cname in ("CATMUS_LAT_HEAVY_ATOMIC", "CATMUS_LAT_HEAVY_SEPMARK", "CATMUS_LAT_DOCS_ATOMIC", "CATMUS_ITA_DIPLOMATIC"):
        r = res_all[cname]
        km = r["r107v2"]["key_metrics"]
        cr = r["cross"]
        checks = {
            "h2_le_2.95": bool(km["h2"] <= 2.95),
            "h1_m_h2_ge_1.0": bool(r["h1_minus_h2_unit"] >= 1.00),
            "u2s3_ofc_gt_0.906": bool(cr["u2s3_ofc"] > 0.906),
            "u1s1_dh_le_0.060": bool(cr["u1s1_dh"] <= 0.060),
            "F1_ge_0.60": bool(km["F1"] >= 0.60),
            "D_lt_6.50": bool(r["r107v2"]["D"] < 6.50),
        }
        gate_hits[cname] = {"checks": checks, "n_passed": sum(checks.values()), "all_passed": all(checks.values())}

    any_pass = any(v["all_passed"] for v in gate_hits.values())
    verdict = "SHORTHAND_MOVES_INTO_SURVIVING_REGION" if any_pass else "SHORTHAND_FALSIFIED_AS_DIRECT_VOYNICH_MODEL"
    print("\n  PROPOSAL I GATE SUMMARY:")
    for k, v in gate_hits.items():
        print(f"    {k:26s}: {v['n_passed']}/6 checks -> {v['checks']}")
    print(f"\nVERDICT: {verdict}")

    # Generate crisp 2-panel comparison figure
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.4), dpi=150)

    order_plot = [
        ("VOYNICH_TARGET", "Voynich\n(target)", "#1a365d"),
        ("CATMUS_LAT_HEAVY_ATOMIC", "C14-15 Lat\nHeavy (atom)", "#2b6cb0"),
        ("CATMUS_LAT_HEAVY_SEPMARK", "C14-15 Lat\nHeavy (sep)", "#3182ce"),
        ("CATMUS_LAT_DOCS_ATOMIC", "C14-15 Lat\nDocs (atom)", "#4299e1"),
        ("CATMUS_ITA_DIPLOMATIC", "C14-15 Ita\nDiplomatic", "#38a169"),
        ("CATMUS_LAT_STRIPPED_CTRL", "Lat Heavy\n(stripped)", "#a0aec0"),
        ("CTRL_LAT_PLAIN", "Plain Latin\n(Bede)", "#718096"),
        ("CTRL_ITA_PLAIN", "Plain Italian\n(Dante)", "#4a5568"),
    ]
    xs = np.arange(len(order_plot))
    h2s = [eval_bat["h2"] if k == "VOYNICH_TARGET" else res_all[k]["r107v2"]["key_metrics"]["h2"] for k, _, _ in order_plot]
    f1s = [eval_bat["F1"] if k == "VOYNICH_TARGET" else res_all[k]["r107v2"]["key_metrics"]["F1"] for k, _, _ in order_plot]
    w = 0.38
    ax1.bar(xs - w/2, h2s, w, label="h2 (bits, Voynich=2.61)", color="#dd6b20")
    ax1.bar(xs + w/2, [f * 4.0 for f in f1s], w, label="Space F1 x4 (Voynich=0.854)", color="#2b6cb0")
    ax1.axhline(eval_bat["h2"], color="#dd6b20", ls="--", lw=1.0, alpha=0.8)
    ax1.axhline(eval_bat["F1"] * 4.0, color="#2b6cb0", ls=":", lw=1.0, alpha=0.8)
    for i, (h2v, f1v) in enumerate(zip(h2s, f1s)):
        ax1.text(i - w/2, h2v + 0.06, f"{h2v:.2f}", ha="center", va="bottom", fontsize=7.5, color="#9c4221", fontweight="bold")
        ax1.text(i + w/2, f1v * 4.0 + 0.06, f"{f1v:.2f}", ha="center", va="bottom", fontsize=7.5, color="#1a365d", fontweight="bold")
    ax1.set_xticks(xs)
    ax1.set_xticklabels([lbl for _, lbl, _ in order_plot], fontsize=7.8)
    ax1.set_ylabel("Entropy h2 (bits) / Scaled Space F1 (x4)")
    ax1.set_title("Proposal I: Real 1400s Diplomatic Shorthand vs Voynich\n(C5 h2 & C2 Space-Prediction F1)")
    ax1.set_ylim(0, 4.7)
    ax1.legend(loc="upper right", fontsize=8.0)
    ax1.grid(axis="y", alpha=0.25)

    # Panel B: R144 slot_balance vs R145 U2+S3 OFC & U1+S1 dH
    for k, lbl, col in order_plot:
        cr = res_all[k]["cross"]
        x_ofc = cr["u2s3_ofc"]
        y_bal = cr["slot_balance"]
        mk = "*" if k == "VOYNICH_TARGET" else ("o" if "CATMUS" in k and "STRIPPED" not in k else "s")
        sz = 200 if k == "VOYNICH_TARGET" else 85
        ax2.scatter([x_ofc], [y_bal], c=col, marker=mk, s=sz, edgecolors="black", linewidths=0.7, zorder=4)
        short = lbl.replace("\n", " ")
        dy = 7 if k != "CATMUS_LAT_HEAVY_SEPMARK" else -12
        dx = -85 if x_ofc > 0.92 else 6
        ax2.annotate(f"{short} (U1={cr['u1s1_dh']:.2f})", (x_ofc, y_bal), xytext=(dx, dy), textcoords="offset points", fontsize=7.6, color=col, fontweight="bold" if k == "VOYNICH_TARGET" else "normal")
    ax2.set_xlabel("R145 Inside-Word Role Order (U2+S3 OFC) [higher = tighter slots]")
    ax2.set_ylabel("R144 3-Slot Balance min/max(I, M, F) [1 = equal slots]")
    ax2.set_title("Proposal I: Real 1400s Diplomatic Shorthand vs Voynich\n(R145 Inside-Word Slots vs R144 Equal 3-Slot Balance)")
    ax2.set_xlim(0.75, 0.99)
    ax2.set_ylim(-0.05, 1.02)
    ax2.grid(alpha=0.25)

    plt.tight_layout()
    fig_p = OUT / "proposal_i_medieval_shorthand_152.png"
    plt.savefig(fig_p)
    plt.close(fig)
    print(f"Saved figure -> {fig_p}")

    out = {
        "round": "152_wave4_proposal_i_medieval_shorthand",
        "verdict": verdict,
        "controls_passed": bool(pc_abbr_ok and nc_shuf_ok),
        "pc_abbr_sensitivity": pc_abbr_ok,
        "nc_shuffled_catmus": nc_shuf_ok,
        "gate_hits": gate_hits,
        "corpora": res_all,
        "elapsed_sec": round(time.time() - t0, 2),
    }
    (OUT / "eval_152.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    print(f"Done in {out['elapsed_sec']}s -> {OUT / 'eval_152.json'}")


if __name__ == "__main__":
    main()
