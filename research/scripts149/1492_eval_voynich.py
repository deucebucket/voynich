#!/usr/bin/env python3
"""Round 149 (Wave-3 Proposals F & G): Voynich Evaluation (strictly gated on controls_149.json)."""

from __future__ import annotations

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import importlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
c149 = importlib.import_module("1491_controls_pilot")

WT = c149.WT
OUT = c149.OUT


def load_voynich_rows() -> list[dict]:
    rows = []
    with open(WT / "data/eva_words.jsonl") as f:
        for raw in f:
            r = json.loads(raw)
            if r.get("line_type") != "paragraph":
                continue
            w0 = r.get("word", "")
            if not w0 or "?" in w0 or "*" in w0:
                continue
            w = re.sub(r"[^a-z]", "", w0)
            if not w:
                continue
            r["clean_w"] = w
            rows.append(r)
    return rows


def extract_gallows_events(rows: list[dict], bench: bool = False, unit_mode: str = "atomic") -> dict[str, list[tuple[str, str, str]]]:
    strata: dict[str, list[tuple[str, str, str]]] = {
        "ALL": [],
        "LINE1_ALL": [],
        "LINE2PLUS": [],
        "PARA_INIT_TOK": [],
        "NON_PARA_INIT": [],
        "LINE2PLUS_CURRIER_A": [],
        "LINE2PLUS_CURRIER_B": [],
    }
    targets = set(c149.BENCH_G) if bench else set(c149.GALLOWS)
    for r in rows:
        w = r["clean_w"]
        toks = c149.ATOMIC_RE.findall(w) if unit_mode == "atomic" else list(w)
        if bench and unit_mode != "atomic":
            toks = c149.ATOMIC_RE.findall(w)
        pg = r["page_id"]
        l1 = (r.get("line_in_paragraph") == 1)
        pi = bool(r.get("paragraph_initial"))
        cur = r.get("currier_language")
        for i, u in enumerate(toks):
            if u not in targets:
                continue
            # For raw single-char mode, exclude bench gallows cGh (preceded by c and followed by h)
            if not bench and unit_mode == "char":
                if i > 0 and toks[i - 1] == "c" and i + 1 < len(toks) and toks[i + 1] == "h":
                    continue
            nxt = toks[i + 1] if i + 1 < len(toks) else "$"
            ev = (u, nxt, pg)
            strata["ALL"].append(ev)
            if l1:
                strata["LINE1_ALL"].append(ev)
            else:
                strata["LINE2PLUS"].append(ev)
                if cur == "A":
                    strata["LINE2PLUS_CURRIER_A"].append(ev)
                elif cur == "B":
                    strata["LINE2PLUS_CURRIER_B"].append(ev)
            if pi:
                strata["PARA_INIT_TOK"].append(ev)
            else:
                strata["NON_PARA_INIT"].append(ev)
    return strata


def build_paragraphs(rows: list[dict]) -> list[dict]:
    by_p: dict[str, dict] = {}
    order = []
    for r in rows:
        pid = r["paragraph_id"]
        if pid not in by_p:
            order.append(pid)
            by_p[pid] = {
                "paragraph_id": pid,
                "page_id": r["page_id"],
                "section": r.get("section", ""),
                "currier": r.get("currier_language", ""),
                "hand": str(r.get("hand", "")),
                "words": [],
            }
        by_p[pid]["words"].append(r["clean_w"])
    return [by_p[k] for k in order if len(by_p[k]["words"]) >= 10]


def main():
    ctrl_path = OUT / "controls_149.json"
    if not ctrl_path.exists():
        raise RuntimeError("Missing controls_149.json — run 1491_controls_pilot.py first!")
    ctrl = json.load(open(ctrl_path))
    if not ctrl.get("all_passed"):
        raise RuntimeError("Blind controls did NOT pass — refusing to evaluate Voynich!")

    rows = load_voynich_rows()
    print(f"Loaded {len(rows)} clean paragraph tokens.")

    # =========================================================================
    # ARM 1 (Proposal F): Line-1-Stratified Gallows 2x2 Residual Test
    # =========================================================================
    print("\n=== PROPOSAL F: LINE-1-STRATIFIED GALLOWS 2x2 RESIDUAL TEST ===")
    f_out = {}
    for variant, bench, umode, keys in [
        ("bare_next_atomic", False, "atomic", c149.GALLOWS),
        ("bare_next_char", False, "char", c149.GALLOWS),
        ("bench_next_atomic", True, "atomic", c149.BENCH_G),
    ]:
        print(f"\n--- {variant} ---")
        strata = extract_gallows_events(rows, bench=bench, unit_mode=umode)
        f_out[variant] = {}
        for si, (sname, evs) in enumerate(strata.items()):
            res = c149.compute_2x2_from_events(evs, keys=keys, n_perm=500, n_boot=500, seed=700 + si * 13)
            f_out[variant][sname] = res
            if res.get("skipped"):
                print(f"  {sname:22s}: SKIPPED (counts={res['counts']})")
            else:
                print(
                    f"  {sname:22s}: n={res['counts']} | kt={res['cos_kt']:.3f} pf={res['cos_pf']:.3f} | "
                    f"kf={res['cos_kf']:.3f} tp={res['cos_tp']:.3f} vs kp={res['cos_kp']:.3f} tf={res['cos_tf']:.3f} | "
                    f"dCos={res['delta_cos']:+.4f}(z={res['z_cos']:+.2f}, p={res['p_cos']:.4f}, boot={res['boot_p_pos_cos']:.3f}) "
                    f"dJSD={res['delta_jsd']:+.4f}(p={res['p_jsd']:.4f})"
                )

    # =========================================================================
    # ARM 2 (Proposal G): Department-Blind -e Density Paragraph Split
    # =========================================================================
    print("\n=== PROPOSAL G: DEPARTMENT-BLIND -e DENSITY PARAGRAPH SPLIT ===")
    paras = build_paragraphs(rows)
    print(f"Eligible paragraphs (>=10 tokens): {len(paras)}")

    # Diagnostic reproduction of the reported <20% vs >=20% breakdown by Currier & Section
    for lbl, sub in [
        ("ALL_PARAS", paras),
        ("CURRIER_A", [p for p in paras if p["currier"] == "A"]),
        ("CURRIER_B", [p for p in paras if p["currier"] == "B"]),
        ("HERBAL_A", [p for p in paras if p["currier"] == "A" and p["section"] == "herbal"]),
        ("PHARMA_A", [p for p in paras if p["currier"] == "A" and p["section"] == "pharmaceutical"]),
    ]:
        e_r = [sum(1 for w in p["words"] if "e" in w) / len(p["words"]) for p in sub]
        hi = sum(1 for x in e_r if x >= 0.20)
        print(f"  [{lbl:10s}] n={len(sub):3d} | High-e (>=20% raw)={hi:3d} ({hi/max(1,len(sub)):.1%}) | median_e={np.median(e_r) if e_r else 0:.3f}")

    # Held-out odd->even page classification of Currier B using >=20% e_frac_clean
    pages_all = sorted(set(p["page_id"] for p in paras))
    even_pgs = set(pages_all[0::2])
    te_paras = [p for p in paras if p["page_id"] not in even_pgs and p["currier"] in ("A", "B")]
    te_b = [p for p in te_paras if p["currier"] == "B"]
    te_a = [p for p in te_paras if p["currier"] == "A"]
    def clean_e(p):
        cws = [w for i, w in enumerate(p["words"]) if i > 0 and not w.startswith("qo") and not w.endswith("iin")]
        return sum(1 for w in cws if "e" in w) / max(1, len(cws))
    b_hi_rec = sum(1 for p in te_b if clean_e(p) >= 0.20) / max(1, len(te_b))
    a_lo_rec = sum(1 for p in te_a if clean_e(p) < 0.20) / max(1, len(te_a))
    heldout_b = {"n_test_B": len(te_b), "n_test_A": len(te_a), "B_in_high_e": round(b_hi_rec, 4), "A_in_low_e": round(a_lo_rec, 4)}
    print(f"  Held-out even-page check: {heldout_b}")

    g_strata = {
        "ALL_PARAS": paras,
        "CURRIER_A_ALL": [p for p in paras if p["currier"] == "A"],
        "HERBAL_A_ONLY": [p for p in paras if p["currier"] == "A" and p["section"] == "herbal"],
        "CURRIER_B_ALL": [p for p in paras if p["currier"] == "B"],
        "STARS_B_ONLY": [p for p in paras if p["currier"] == "B" and p["section"] == "stars"],
    }
    g_out = {"heldout_ab": heldout_b, "strata": {}}
    for si, (sname, sub) in enumerate(g_strata.items()):
        rg = c149.eval_proposal_g_stratum(sub, n_perm=1000, seed=900 + si * 19)
        g_out["strata"][sname] = rg
        print(f"\n  --- {sname} (n={rg['n_paras']}, hi_cln={rg.get('n_hi_clean')}, lo_cln={rg.get('n_lo_clean')}) ---")
        if not rg.get("skipped"):
            for cname, cv in rg["covariates"].items():
                print(
                    f"    {cname:16s}: rho_cln={cv['rho_clean']:+.3f} (raw={cv['rho_raw']:+.3f}) | "
                    f"hi={cv['hi_mean_clean']:.3f} vs lo={cv['lo_mean_clean']:.3f} (diff={cv['diff_clean']:+.3f}) | "
                    f"z_tok={cv['z_tok_shuf']:+.2f} p_holm_tok={cv['p_holm_tok']:.4f} | p_holm_page={cv['p_holm_page']:.4f}"
                )

    out = {"proposal_f": f_out, "proposal_g": g_out}
    with open(OUT / "eval_149.json", "w") as f:
        json.dump(out, f, indent=2)
    print("\nSaved results149/eval_149.json")


if __name__ == "__main__":
    main()
