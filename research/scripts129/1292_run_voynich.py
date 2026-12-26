#!/usr/bin/env python3
"""Round 129: Real Voynich evaluation for pharma label -> matched herbal page at glyph-fragment level (#297).

Preregistration: scripts129/PREREG129_PHARMA_FRAGMENTS.md
MUST only be run AFTER scripts129/1291_controls_pilot.py passes ALL control gates.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import importlib.util
import json
import pathlib
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("p129", str(HERE / "1291_controls_pilot.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def run_mode(links, herbal, meta, para, ntok, split_dts_flag=False, min_k=4, label="primary_10b"):
    tok_fn = (lambda u: P.split_dts(u)) if split_dts_flag else (lambda u: tuple(u))
    pg_u = {p: [tok_fn(t["u"]) for t in para[p]] for p in herbal}
    pg_ng, idf = P.build_page_ngrams(pg_u, min_k=min_k)

    rng = np.random.default_rng(129700)
    links_u = [[tok_fn(P.L.tokenize(w, version="10b")) for w in l["label_words"]] for l in links]
    tgts = [l["herbal_page"] for l in links]
    comps = [P.comparison_pages(t, herbal, meta, ntok, rng=rng) for t in tgts]

    ev = P.eval_links(links_u, tgts, comps, pg_ng, idf, n_draw=20000, seed=129701, min_k=min_k)
    # Per-link detail
    details = []
    for l, lu, tgt, cp in zip(links, links_u, tgts, comps):
        a0, c0, i0, l0, r0 = P.link_score(lu, tgt, pg_ng, idf, min_k=min_k)
        # Find exact shared >= min_k n-grams on matched herbal page
        p_set = pg_ng[tgt]
        shared_strs = []
        for w, u in zip(l["label_words"], lu):
            sh = sorted((P.ngrams_ge(u, min_k=min_k) & p_set), key=lambda g: (-len(g), g))
            if sh:
                shared_strs.append(f"{w}:{'|'.join('.'.join(g) for g in sh[:2])}")
        details.append({
            "pharma": l["pharma_page"], "fragment": l["fragment"], "herbal": tgt, "tier": l["tier"],
            "label_words": l["label_words"], "any4": a0, "core4": c0, "rare4": r0,
            "max_len": l0, "idf_score": round(i0, 3), "shared": shared_strs,
        })

    any_sig = any(ev[k]["p_holm"] < 0.05 for k in ("F4_any4", "F4_core4", "F4_idf"))
    verdict = "FRAGMENT_LINK_SUPPORTED" if any_sig else "NOT_SHOWN_NULL"
    print(f"\n=== {label} (n={len(links)}, min_k={min_k}) -> {verdict} ===", flush=True)
    print(f"  F4_any4  : {ev['F4_any4']['hits']}/{len(links)} (null {ev['F4_any4']['null_mean']:.2f}, p={ev['F4_any4']['p']:.4f}, pH={ev['F4_any4']['p_holm']:.4f})", flush=True)
    print(f"  F4_core4 : {ev['F4_core4']['hits']}/{len(links)} (null {ev['F4_core4']['null_mean']:.2f}, p={ev['F4_core4']['p']:.4f}, pH={ev['F4_core4']['p_holm']:.4f})", flush=True)
    print(f"  F4_idf   : mean_pct={ev['F4_idf']['mean_pct']:.3f} (null {ev['F4_idf']['null_mean']:.3f}, z={ev['F4_idf']['z']:+.2f}, p={ev['F4_idf']['p']:.4f}, pH={ev['F4_idf']['p_holm']:.4f})", flush=True)
    print(f"  F4_rare4 : {ev['F4_rare4']['hits']}/{len(links)} (null {ev['F4_rare4']['null_mean']:.2f}, p={ev['F4_rare4']['p']:.4f})", flush=True)
    print(f"  F4_maxlen: mean_pct={ev['F4_maxlen']['mean_pct']:.3f} (z={ev['F4_maxlen']['z']:+.2f}, p={ev['F4_maxlen']['p']:.4f})", flush=True)
    return {"label": label, "verdict": verdict, "metrics": ev, "details": details}


def main():
    t0 = time.time()
    pilot_path = P.RES / "controls_pilot129.json"
    if not pilot_path.exists():
        raise SystemExit("ERROR: Run scripts129/1291_controls_pilot.py BEFORE Voynich!")
    pilot = json.loads(pilot_path.read_text())
    if not pilot.get("all_controls_pass"):
        raise SystemExit("ERROR: Controls pilot failed! Inspect results129/controls_pilot129.json.")

    rep = json.loads((P.C48.RES / "repeats.json").read_text())
    pages, meta, para, _ = P.C48.page_data()
    herbal = [p for p in pages if meta[p]["se"] == "herbal" and len(para[p]) >= P.C48.MIN_TOK and meta[p]["cu"] in ("A", "B")]
    ntok = {p: len(para[p]) for p in pages}
    links = [l for l in rep["links"] if l["label_words"] and l["herbal_page"] in herbal]
    strict = [l for l in links if l["label_assigned_by"] == ["zl_comment"] or
              (l["label_assigned_by"] == ["order_assigned"] and l["pharma_page"] in ("f88r", "f88v", "f89r1"))]
    same_tier = [l for l in links if l["tier"] == "same"]

    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "primary_all20_10b": run_mode(links, herbal, meta, para, ntok, split_dts_flag=False, min_k=4, label="primary_all20_10b"),
        "sensitivity_dts_split": run_mode(links, herbal, meta, para, ntok, split_dts_flag=True, min_k=4, label="sensitivity_dts_split"),
        "sensitivity_min3": run_mode(links, herbal, meta, para, ntok, split_dts_flag=False, min_k=3, label="sensitivity_min3"),
        "strict_assignment": run_mode(strict, herbal, meta, para, ntok, split_dts_flag=False, min_k=4, label="strict_assignment"),
        "same_tier_only": run_mode(same_tier, herbal, meta, para, ntok, split_dts_flag=False, min_k=4, label="same_tier_only"),
        "elapsed_sec": round(time.time() - t0, 2),
    }
    out_path = P.RES / "pharma_fragments129.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"\nSaved {out_path} in {out['elapsed_sec']}s", flush=True)


if __name__ == "__main__":
    main()
