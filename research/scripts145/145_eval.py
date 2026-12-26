#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 145 (#158 / 23b): Voynich Multi-Way Evaluation (strictly gated on certified cells in controls_145.json)."""

from __future__ import annotations
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root, code_root  # noqa: E402  (portability: no hard-coded paths)

import importlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
c145 = importlib.import_module("145_controls")

ROOT = main_root()
WT = code_root()
OUT = WT / "results145"

ATOMIC_RE = re.compile(r"cth|ckh|cph|cfh|ch|sh|qo|.")


def load_voynich_structured() -> list[dict]:
    """Load Voynich running-text paragraph lines with page/section/currier/hand metadata."""
    lines_by_id: dict[str, dict] = {}
    order = []
    with open(WT / "data/eva_words.jsonl") as f:
        for raw in f:
            row = json.loads(raw)
            if row.get("line_type") != "paragraph":
                continue
            w = re.sub(r"[^a-z]", "", row.get("word", ""))
            if not w or "?" in row.get("word", "") or "*" in row.get("word", ""):
                continue
            lid = row["line_id"]
            if lid not in lines_by_id:
                order.append(lid)
                lines_by_id[lid] = {
                    "line_id": lid,
                    "page_id": row["page_id"],
                    "paragraph_id": row["paragraph_id"],
                    "section": row.get("section", ""),
                    "currier": row.get("currier_language", ""),
                    "hand": str(row.get("hand", "")),
                    "words": [],
                }
            lines_by_id[lid]["words"].append(w)
    return [lines_by_id[k] for k in order if lines_by_id[k]["words"]]


def lines_to_paragraphs(lines: list[dict]) -> list[list[str]]:
    paras: dict[str, list[str]] = {}
    order = []
    for ln in lines:
        pid = ln["paragraph_id"]
        if pid not in paras:
            order.append(pid)
            paras[pid] = []
        paras[pid].extend(ln["words"])
    return [paras[k] for k in order if paras[k]]


def make_voynich_splits(lines: list[dict]) -> dict[str, tuple[list[dict], list[dict]]]:
    pages = sorted(set(ln["page_id"] for ln in lines))
    even_pages = set(pages[0::2])
    return {
        "H1_odd_even": ([ln for ln in lines if ln["page_id"] in even_pages], [ln for ln in lines if ln["page_id"] not in even_pages]),
        "H2_herbal_to_other": ([ln for ln in lines if ln["section"] == "herbal"], [ln for ln in lines if ln["section"] in ("stars", "biological", "pharmaceutical")]),
        "H3_A_to_B": ([ln for ln in lines if ln["currier"] == "A"], [ln for ln in lines if ln["currier"] == "B"]),
        "H4_hand2_to_hand3": ([ln for ln in lines if ln["hand"] == "2"], [ln for ln in lines if ln["hand"] == "3"]),
    }


def eval_atomic_s3(fit_words: list[list[str]], eval_words: list[list[str]], n_null: int = 30, seed: int = 145) -> dict:
    """Atomic 22-unit EVA U2+S3 evaluation (each atomic unit = word, each Voynich word = sentence)."""
    fit_u = [ATOMIC_RE.findall(w) for s in fit_words for w in s]
    fit_u = [u for u in fit_u if len(u) >= 3]
    eval_u = [ATOMIC_RE.findall(w) for s in eval_words for w in s]
    eval_u = [u for u in eval_u if len(u) >= 3]
    obs = c145.fit_and_score_pair(fit_u, eval_u, K=7, min_freq=20, v_max=60, min_ofc_len=3, seed=seed)
    rng = np.random.default_rng(seed + 1000)
    ndh, nofc, nari = [], [], []
    for k in range(n_null):
        r = c145.fit_and_score_pair(
            c145.shuffle_within_seqs(fit_u, rng),
            c145.shuffle_within_seqs(eval_u, rng),
            K=7, min_freq=20, v_max=60, min_ofc_len=3, seed=seed + 2000 + k,
        )
        ndh.append(r["dh_role"]); nofc.append(r["ofc"]); nari.append(r["ari_split"])

    def zsc(v, arr):
        mu, sd = float(np.mean(arr)), float(np.std(arr))
        return round((v - mu) / max(sd, 1e-5), 2), round(mu, 4)

    zf, mf = zsc(obs["dh_role"], ndh)
    zo, mo = zsc(obs["ofc"], nofc)
    za, ma = zsc(obs["ari_split"], nari)
    return {
        "obs": obs,
        "null_unit": {"dh_mean": mf, "ofc_mean": mo, "ari_mean": ma},
        "z_unit": {"fit": zf, "ofc": zo, "ari": za},
    }


def inspect_top_roles(seqs: list[list[str]], K: int = 7, min_freq: int = 5, v_max: int = 300) -> dict[str, list[str]]:
    wf = Counter(u for s in seqs for u in s)
    roles = c145.induce_roles_ward(seqs, K=K, min_freq=min_freq, v_max=v_max)
    by_r: dict[int, list[tuple[int, str]]] = {}
    for u, r in roles.items():
        by_r.setdefault(r, []).append((wf[u], u))
    out = {}
    for r in sorted(by_r):
        items = sorted(by_r[r], reverse=True)
        out[f"R{r} (n={len(items)})"] = [f"{u}({c})" for c, u in items[:10]]
    return out


def make_summary_chart(ctrl: dict, voy_res: dict, out_path: Path) -> None:
    """Clean visual comparison chart of OFC & Delta-H across certified cells (Languages vs Nulls vs Voynich)."""
    W, H = 1040, 560
    img = Image.new("RGB", (W, H), (250, 249, 246))
    draw = ImageDraw.Draw(img)
    draw.text((24, 16), "Round 145 (23b / #158): Certified Sentence-Frame Grammar - Order-Sensitive Completeness (OFC) & Fit (dH)", fill=(20, 20, 20))
    draw.text((24, 36), "OFC = fraction of within-sentence role permutations beaten by written order (0.50 = chance). Certified cells only.", fill=(90, 90, 90))

    # Panel 1 (left): U1+S1 (Words in Lines) — Languages, Nulls, Voynich H1-H4
    def draw_bar_panel(x0, y0, pw, ph, title, rows, metric_key, vmax, chance_line=None):
        draw.rectangle([x0, y0, x0 + pw, y0 + ph], outline=(200, 195, 185), fill=(255, 255, 255))
        draw.text((x0 + 12, y0 + 8), title, fill=(30, 30, 30))
        top = y0 + 36
        bar_h = 24
        gap = 8
        lx = x0 + 175
        bw = pw - 245
        if chance_line is not None:
            cx = lx + int((chance_line / vmax) * bw)
            draw.line([(cx, top - 6), (cx, top + len(rows) * (bar_h + gap))], fill=(180, 70, 70), width=2)
            draw.text((cx - 18, top + len(rows) * (bar_h + gap) + 2), f"{chance_line:.2f}", fill=(180, 70, 70))
        for idx, (label, val, ztxt, col) in enumerate(rows):
            ry = top + idx * (bar_h + gap)
            draw.text((x0 + 10, ry + 5), label, fill=(35, 35, 35))
            w_px = max(2, int((max(0.0, min(vmax, val)) / vmax) * bw))
            draw.rectangle([lx, ry + 2, lx + w_px, ry + bar_h - 2], fill=col)
            draw.text((lx + w_px + 6, ry + 5), f"{val:.3f} ({ztxt})", fill=(40, 40, 40))

    c_u1s1 = ctrl["cells"]["U1+S1"]
    rows_u1 = [
        ("English EWT", c_u1s1["langs"]["english_ewt"]["obs"]["ofc"], f"z={c_u1s1['langs']['english_ewt']['z_unit']['ofc']:+.0f}", (50, 110, 185)),
        ("Italian ISDT", c_u1s1["langs"]["italian_isdt"]["obs"]["ofc"], f"z={c_u1s1['langs']['italian_isdt']['z_unit']['ofc']:+.0f}", (60, 130, 195)),
        ("Latin PROIEL", c_u1s1["langs"]["latin_proiel"]["obs"]["ofc"], f"z={c_u1s1['langs']['latin_proiel']['z_unit']['ofc']:+.0f}", (85, 145, 205)),
        ("NC-BAG-WORDS", c_u1s1["nc_bow"]["obs"]["ofc"], f"z={c_u1s1['nc_bow']['z_unit']['ofc']:+.1f}", (160, 160, 160)),
        ("NC-TIMM-COPY", ctrl["nc_timm_U1S1"]["obs"]["ofc"], f"z={ctrl['nc_timm_U1S1']['z_unit']['ofc']:+.1f}", (140, 140, 140)),
    ]
    if "U1+S1" in voy_res:
        for hlbl, hkey in [("Voynich H1 (odd/ev)", "H1_odd_even"), ("Voynich H2 (herb->oth)", "H2_herbal_to_other"), ("Voynich H3 (A->B)", "H3_A_to_B"), ("Voynich H4 (h2->h3)", "H4_hand2_to_hand3")]:
            vr = voy_res["U1+S1"][hkey]
            rows_u1.append((hlbl, vr["obs"]["ofc"], f"z={vr['z_unit']['ofc']:+.1f}", (205, 95, 45)))
    draw_bar_panel(20, 68, 490, 355, "U1+S1 (Whole Words in Lines) - OFC", rows_u1, "ofc", 1.0, chance_line=0.50)

    # Panel 2 (right): U2+S3 (Glyphs in Single Word = "symbol as word, word as sentence")
    rows_u2 = []
    if "U2+S3" in ctrl["cells"]:
        c_u2s3 = ctrl["cells"]["U2+S3"]
        for lnm, lk in [("English EWT", "english_ewt"), ("Italian ISDT", "italian_isdt"), ("Latin PROIEL", "latin_proiel")]:
            rows_u2.append((lnm, c_u2s3["langs"][lk]["obs"]["ofc"], f"dH={c_u2s3['langs'][lk]['obs']['dh_role']:.2f}", (50, 145, 110)))
    if "U2+S3" in voy_res:
        for hlbl, hkey in [("Voy raw H1", "H1_odd_even"), ("Voy raw H2 (sec)", "H2_herbal_to_other"), ("Voy raw H3 (A->B)", "H3_A_to_B"), ("Voy raw H4 (h2->h3)", "H4_hand2_to_hand3")]:
            vr = voy_res["U2+S3"][hkey]
            rows_u2.append((hlbl, vr["obs"]["ofc"], f"dH={vr['obs']['dh_role']:.2f}", (205, 95, 45)))
    if "U2_atomic+S3" in voy_res:
        vr = voy_res["U2_atomic+S3"]["H1_odd_even"]
        rows_u2.append(("Voy atomic H1", vr["obs"]["ofc"], f"dH={vr['obs']['dh_role']:.2f}", (175, 55, 110)))
    draw_bar_panel(530, 68, 490, 355, "U2+S3 (Glyphs in Single Word) - OFC & dH", rows_u2, "ofc", 1.0, chance_line=0.50)

    # Footer box: key summary
    draw.rectangle([20, 440, W - 20, H - 16], outline=(190, 185, 175), fill=(245, 243, 238))
    if "U1+S1" in voy_res and "U2+S3" in voy_res:
        v1 = voy_res["U1+S1"]["H1_odd_even"]
        v2 = voy_res["U2+S3"]["H1_odd_even"]
        draw.text((34, 454), f"Word-in-Line (U1+S1, H1): Voynich OFC={v1['obs']['ofc']:.3f} (z={v1['z_unit']['ofc']:+.1f}), dH={v1['obs']['dh_role']:.4f} (z={v1['z_unit']['fit']:+.1f}), ARI={v1['obs']['ari_split']:.3f}  vs  English/Italian OFC=0.78-0.80, dH=0.13-0.15.", fill=(30, 30, 30))
        draw.text((34, 480), f"Glyph-in-Word (U2+S3, H1): Voynich OFC={v2['obs']['ofc']:.3f} (z={v2['z_unit']['ofc']:+.1f}), dH={v2['obs']['dh_role']:.4f} (z={v2['z_unit']['fit']:+.1f}), ARI={v2['obs']['ari_split']:.3f}  vs  Latin/Italian/English dH={ctrl['cells']['U2+S3']['langs']['latin_proiel']['obs']['dh_role']:.3f}-{ctrl['cells']['U2+S3']['langs']['english_ewt']['obs']['dh_role']:.3f}.", fill=(30, 30, 30))
        draw.text((34, 506), "Compatibility Matrix: U1+S3 excluded (single word cannot be split into whole words). All evaluated cells passed blind controls (>=2/3 UD languages + zero NC-BAG-WORDS FP).", fill=(80, 80, 80))

    img.save(out_path)


def main():
    ctrl_path = OUT / "controls_145.json"
    if not ctrl_path.exists():
        raise RuntimeError("Missing controls_145.json — run 145_controls.py first!")
    ctrl = json.load(open(ctrl_path))
    certified = [c for c in ctrl["certified_cells"] if c != "U1+S_nat"]
    if not certified:
        raise RuntimeError("No Voynich-applicable cells certified!")
    print(f"Evaluating certified cells on Voynich: {certified}")

    lines = load_voynich_structured()
    splits = make_voynich_splits(lines)
    for sk, (a, b) in splits.items():
        print(f"  Split {sk:20s}: FIT={len(a):4d} lines ({sum(len(x['words']) for x in a):5d} w) | EVAL={len(b):4d} lines ({sum(len(x['words']) for x in b):5d} w)")

    voy_results: dict = {}
    for cid in certified:
        um, sm = cid.split("+")
        print(f"\n=== VOYNICH CELL {cid} ===")
        voy_results[cid] = {}
        for si, (sk, (fit_lns, eval_lns)) in enumerate(splits.items()):
            if sm == "S2":
                fw = lines_to_paragraphs(fit_lns)
                ew = lines_to_paragraphs(eval_lns)
            else:
                fw = [ln["words"] for ln in fit_lns]
                ew = [ln["words"] for ln in eval_lns]
            r = c145.eval_cell_with_null(fw, ew, um, sm, gold_map=None, n_null=30, seed=400 + si * 31)
            voy_results[cid][sk] = r
            obs, zu = r["obs"], r["z_unit"]
            wp_str = ""
            if "word_preserving_null" in r:
                wp = r["word_preserving_null"]
                wp_str = f" | WP_null: z_fit={wp['z_fit']:+.1f} z_ofc={wp['z_ofc']:+.1f}"
            print(f"  {sk:20s}: dH={obs['dh_role']:.4f}(z={zu['fit']:+.1f}) OFC={obs['ofc']:.3f}(z={zu['ofc']:+.1f}) ARI={obs['ari_split']:.3f}(z={zu['ari']:+.1f}, n_sh={obs['n_shared']}){wp_str}")

    # Also run EVA-atomic U2+S3 if U2+S3 is certified
    if "U2+S3" in certified:
        print("\n=== VOYNICH CELL U2_atomic+S3 (22-unit EVA) ===")
        voy_results["U2_atomic+S3"] = {}
        for si, (sk, (fit_lns, eval_lns)) in enumerate(splits.items()):
            fw = [ln["words"] for ln in fit_lns]
            ew = [ln["words"] for ln in eval_lns]
            r = eval_atomic_s3(fw, ew, n_null=30, seed=600 + si * 31)
            voy_results["U2_atomic+S3"][sk] = r
            obs, zu = r["obs"], r["z_unit"]
            print(f"  {sk:20s}: dH={obs['dh_role']:.4f}(z={zu['fit']:+.1f}) OFC={obs['ofc']:.3f}(z={zu['ofc']:+.1f}) ARI={obs['ari_split']:.3f}(z={zu['ari']:+.1f}, n_sh={obs['n_shared']})")

    # Block-split (HB: first half -> second half) reference on Italian ISDT & English EWT for U1+S1
    hb_ref = {}
    if "U1+S1" in certified:
        line_lens, _ = c145.get_voynich_skeleton_lengths()
        for nm, fname in [("italian_isdt", "UD_Italian-ISDT/it_isdt-ud-train.conllu"), ("english_ewt", "UD_English-EWT/en_ewt-ud-train.conllu"), ("latin_proiel", "UD_Latin-PROIEL/la_proiel-ud-train.conllu")]:
            sw, _ = c145.load_conllu(ROOT / "data11/raw" / fname, max_words=35000)
            lns = c145.pour_onto_lengths([w for s in sw for w in s][:35000], line_lens)
            mid = len(lns) // 2
            hb_ref[nm] = c145.eval_cell_with_null(lns[:mid], lns[mid:], "U1", "S1", n_null=30, seed=900)
            o, z = hb_ref[nm]["obs"], hb_ref[nm]["z_unit"]
            print(f"  [HB block-split ref {nm:12s} U1+S1]: dH={o['dh_role']:.4f}(z={z['fit']:+.1f}) OFC={o['ofc']:.3f}(z={z['ofc']:+.1f}) ARI={o['ari_split']:.3f}(z={z['ari']:+.1f})")

    # Inspect induced blind roles on H1 (U1+S1 and U2+S3)
    fit_h1 = [ln["words"] for ln in splits["H1_odd_even"][0]]
    roles_u1 = inspect_top_roles(fit_h1, K=7, min_freq=5, v_max=300)
    roles_u2_raw = inspect_top_roles([list(w) for s in fit_h1 for w in s if len(w) >= 3], K=7, min_freq=20, v_max=60)
    roles_u2_atom = inspect_top_roles([ATOMIC_RE.findall(w) for s in fit_h1 for w in s if len(ATOMIC_RE.findall(w)) >= 3], K=7, min_freq=20, v_max=60)
    print("\nTop blind roles (U1+S1, Voynich H1 FIT):")
    for k, v in roles_u1.items():
        print(f"  {k}: {', '.join(v)}")
    print("\nTop blind roles (U2_atomic+S3, Voynich H1 FIT):")
    for k, v in roles_u2_atom.items():
        print(f"  {k}: {', '.join(v)}")

    out_obj = {
        "certified_cells_evaluated": certified,
        "voynich": voy_results,
        "hb_block_ref_U1S1": hb_ref,
        "induced_roles_H1": {"U1_S1": roles_u1, "U2_raw_S3": roles_u2_raw, "U2_atomic_S3": roles_u2_atom},
    }
    with open(OUT / "eval_145.json", "w") as f:
        json.dump(out_obj, f, indent=2)
    make_summary_chart(ctrl, voy_results, OUT / "sentence_frames_matrix_145.png")
    print("\nSaved results145/eval_145.json and results145/sentence_frames_matrix_145.png")


if __name__ == "__main__":
    main()
