#!/usr/bin/env python3
"""Positive control: the pipeline on clean printed pages with a known text.

Pages: the left (Quechua) column of four pages of Tschudi's Ollanta (1875), as prepared in round
15 (data15/raw/americas_scans/ollanta_1875/qc/prepNNNN_0.png).  Reference: the round-15 Tesseract
OCR of the same column (ocr/pNNNN.txt, text before =====COL=====).  The OCR is itself imperfect
(diacritics, some letters), so the error measured here is an upper bound on the pipeline's error.

Image lines are matched to OCR lines monotonically by length; nothing else is told to the
pipeline.  Writes results22/control_print.json and results22/work/control_print/.
"""
import collections
import multiprocessing as mp
import re
import common22 as C
from glyphs import pipeline, align

SRC = C.BASE / "data15" / "raw" / "americas_scans" / "ollanta_1875"
PAGES = ["0090", "0114", "0120", "0130"]
EXTRA_K = [60, 100, 140, 200]


def ocr_lines(page):
    txt = (SRC / "ocr" / f"p{page}.txt").read_text().split("=====COL=====")[0]
    out = []
    for ln in txt.splitlines():
        ln = ln.strip()
        if ln:
            out.append([list(w) for w in ln.split()])
    return out


def reference(run):
    """{(page, line): words} by monotone length matching of image lines to OCR lines."""
    auto = align.auto_lines(dict(pages=run["transcription"]))
    ref, stats = {}, {}
    for page in PAGES:
        keys = sorted((k for k in auto if k[0] == page), key=lambda k: int(k[1]))
        ol = ocr_lines(page)
        m = C.match_lines([sum(len(w) for w in auto[k]) for k in keys], [sum(len(w) for w in l) for l in ol])
        for i, j in m:
            ref[keys[i]] = ol[j]
        stats[page] = dict(image_lines=len(keys), ocr_lines=len(ol), matched=len(m))
    return auto, ref, stats


def main():
    man = dict(name="Control Print", pages=[dict(id=p, image=str(SRC / "qc" / f"prep{p}_0.png")) for p in PAGES],
               params=dict(segment=dict(thr_rel=0.5, thr_max=0.6), seed=C.SEED, font_file="control_print.ttf", extra_k=EXTRA_K))
    run = pipeline.run(man, C.WORK / "control_print")
    auto, ref, stats = reference(run)
    with mp.Pool(C.N_WORKERS) as pool:
        res = align.evaluate(auto, ref, folds=4, seed=C.SEED, null_seeds=C.NULL_SEEDS, pool=pool)
    res["line_matching"] = stats
    res["cluster"] = {k: run["report"][k] for k in ("n_glyphs", "k", "k_auto", "stability", "hdbscan", "resegment", "n_candidates_pass1")}
    import json
    res["sensitivity_k"] = {}
    for k2 in EXTRA_K:                         # the same fit cut at other k: summary only
        a2 = align.auto_lines(json.loads((C.WORK / "control_print" / f"transcription_auto_k{k2}.json").read_text()))
        res["sensitivity_k"][k2] = align.evaluate(a2, ref, folds=4, seed=C.SEED)["summary"]
    print("sensitivity", {k2: (round(v["purity_1to1"], 3), round(v["heldout"]["cer"], 3)) for k2, v in res["sensitivity_k"].items()})
    C.dump(C.RESULTS / "control_print.json", res)
    s = res["summary"]
    print("lines", s["n_lines"], "k", run["report"]["k"], "purity", round(s["purity_1to1"], 4), "heldout", s["heldout"])
    print("null", {k: (round(v["real"], 3), round(v["null_mean"], 3), round(v["null_sd"], 4)) for k, v in res["null"].items() if isinstance(v, dict)})
    for c, d in sorted(res["classes"].items(), key=lambda t: -t[1]["n"])[:60]:
        print(c, d["n"], d["label"], round(d["share"], 2), d["top"][1:3])


if __name__ == "__main__":
    main()
