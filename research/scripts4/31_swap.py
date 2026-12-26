#!/usr/bin/env python3
"""Round 4, part 2: THE SWAP TEST.

PRE-REGISTERED PREDICTION (from the brief): if the frame+slot model captures
the text's structure, synthetic lines built by swapping slot-class members
into real frames should be statistically indistinguishable from real lines
(glyph H2, one-edit adjacency, neighbor diversity). Real grammar should
resist naive swapping more than a template system, because agreement and
government constrain real slots.

STRICT GATE: slot classes from minimal pairs in lines with >=3 words
(30b_filtered.py). Voynich and the generated fake have ZERO such classes,
Dante's only classes come from canto-heading lines, Latin has 7 tiny ones.
For Voynich the strict swap test therefore cannot run: there are no slots.
That is itself the strict result, recorded below.

LENIENT RUN (for completeness, artifact-flagged): classes from ALL lines
including 1-2 word lines (30_frames.py raw classes). These classes are
dominated by the empty-frame artifact (1-word label lines), so a lenient
'pass' would prove little; a lenient FAIL is informative. Procedure per
corpus: every token whose word sits in a class of size>=2 is replaced by a
uniformly random other member of its class (seed 20261119), skeleton and
line/page structure unchanged. Metrics: round 3 stream metrics, full stream
and paired subset (only lines with >=1 swap, real vs synthetic versions).
"""
import json, random, collections, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common4 import load_corpora, line_units, stream_metrics, blocks_by_page, blocks_by_para, BASE

corpora = load_corpora()
raw_classes = json.load(open(BASE / "results4" / "slot_classes.json"))
len3 = json.load(open(BASE / "results4" / "frames_filtered.json"))

results = {"strict_gate": {}, "lenient": {}}
for name in ["voynich", "italian", "latin", "generated", "shuffled"]:
    results["strict_gate"][name] = {
        "n_classes_len_ge3": len3["corpora"][name]["minlen3"]["n_classes"] if name in len3["corpora"] else None,
        "n_minimal_pairs_len_ge3": len3["corpora"][name]["minlen3"]["n_minimal_pairs"],
    }

rng = random.Random(20261119)
for name in ["voynich", "italian", "latin", "generated", "shuffled"]:
    toks = corpora[name]["tokens"]
    units_of = {}
    for t in toks: units_of.setdefault(t["w"], t["u"])
    cls_of = {}
    for ci, c in enumerate(raw_classes[name]):
        if len(c) >= 2:
            for w in c: cls_of[w] = c
    new_toks = []
    swaps = 0
    swapped_lines = set()
    segs = line_units(toks)
    line_of = {}
    for li, seg in enumerate(segs):
        for i in seg: line_of[i] = li
    for i, t in enumerate(toks):
        nt = dict(t)
        if t["w"] in cls_of:
            others = [w for w in cls_of[t["w"]] if w != t["w"]]
            if others:
                nw = rng.choice(others)
                nt["w"] = nw; nt["u"] = units_of[nw]
                swaps += 1; swapped_lines.add(line_of[i])
        new_toks.append(nt)
    blocks_fn = blocks_by_page if name in ("voynich", "generated", "shuffled") else blocks_by_para
    real_m = stream_metrics(toks, blocks_fn(toks))
    syn_m = stream_metrics(new_toks, blocks_fn(new_toks))
    # paired subset: only blocks' lines that had >=1 swap
    def subset_metrics(tokens):
        lines = line_units(tokens)
        keep = [lines[li] for li in sorted(swapped_lines)]
        return stream_metrics(tokens, [keep]) if keep else None
    results["lenient"][name] = {
        "n_classes_used": len({id(c) for c in cls_of.values()}),
        "tokens_swapped": swaps, "frac_tokens_swapped": round(swaps / len(toks), 4),
        "lines_with_swaps": len(swapped_lines), "n_lines": len(segs),
        "real_full": real_m, "synthetic_full": syn_m,
        "delta_full": {k: round(syn_m[k] - real_m[k], 4) for k in ["H2", "neighbor_div_median", "repeated_bigram_rate", "one_edit_rate_pct"]},
        "real_subset": subset_metrics(toks), "synthetic_subset": subset_metrics(new_toks),
    }
    r = results["lenient"][name]
    print(f"{name}: swapped {swaps} ({r['frac_tokens_swapped']}) dH2 {r['delta_full']['H2']} "
          f"dDiv {r['delta_full']['neighbor_div_median']} dOneEdit {r['delta_full']['one_edit_rate_pct']}")

json.dump(results, open(BASE / "results4" / "swap.json", "w"), indent=1)
print("wrote results4/swap.json")
