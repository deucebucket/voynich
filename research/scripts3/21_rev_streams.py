#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 3 addendum: reversal streams (Owner's page-direction hypothesis:
[project hypothesis, see Research Questions in the ledger]).

  REV-WORD: each line's word order reversed (line read right-to-left),
            lines kept top-to-bottom, blocks unchanged.
  REV-ALL:  the entire token stream reversed end to end. Adjacency still
            counts within-block pairs only (same metric convention), so its
            pairs are exactly ROW's pairs traversed backwards.

Same metrics and corpora as scripts3/20_streams.py; helper code duplicated so
this script is self-contained. Sanity: token multiset per stream asserted
identical to the corpus; H1 asserted identical to the corpus ROW H1 from
results3/streams.json.
"""
import json, collections, pathlib, sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts"))
from vstats import unigram_entropy, bigram_conditional_entropy

corpora = json.load(open(BASE / "data" / "corpora2.json"))
prev = json.load(open(BASE / "results3" / "streams.json"))
MINTOK = 5

def line_segments(tokens):
    segs, cur, curid = [], [], None
    for i, t in enumerate(tokens):
        if t["ln"] != curid:
            if cur:
                segs.append((curid, cur))
            cur, curid = [], t["ln"]
        cur.append(i)
    if cur:
        segs.append((curid, cur))
    return segs

def blocks_by_page(tokens):
    segs = line_segments(tokens)
    blocks, cur, curpg = [], [], None
    for ln, idxs in segs:
        pg = tokens[idxs[0]]["pg"]
        if pg != curpg:
            if cur:
                blocks.append(cur)
            cur, curpg = [], pg
        cur.append(idxs)
    if cur:
        blocks.append(cur)
    return blocks

def blocks_by_para(tokens):
    para_of, p = [], -1
    for t in tokens:
        if t["pi"]:
            p += 1
        para_of.append(max(p, 0))
    segs, cur, curkey = [], [], None
    for i, t in enumerate(tokens):
        key = (para_of[i], t["ln"])
        if key != curkey:
            if cur:
                segs.append((curkey, cur))
            cur, curkey = [], key
        cur.append(i)
    if cur:
        segs.append((curkey, cur))
    blocks, cur, curp = [], [], None
    for (p, ln), idxs in segs:
        if p != curp:
            if cur:
                blocks.append(cur)
            cur, curp = [], p
        cur.append(idxs)
    if cur:
        blocks.append(cur)
    return blocks

def blocks_fixed_lines(tokens, nlines):
    segs = line_segments(tokens)
    return [[idxs for _, idxs in segs[i:i + nlines]]
            for i in range(0, len(segs), nlines)]

def stream_rev_word(blocks):
    out = []
    for b, blk in enumerate(blocks):
        for seg in blk:
            for i in reversed(seg):
                out.append((b, i))
    return out

def stream_rev_all(blocks):
    flat = [(b, i) for b, blk in enumerate(blocks) for seg in blk for i in seg]
    return flat[::-1]

def one_edit(a, b):
    if a == b:
        return False
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return False
    if la == lb:
        return sum(1 for x, y in zip(a, b) if x != y) == 1
    if la > lb:
        a, b = b, a
        la, lb = lb, la
    i = j = edits = 0
    while i < la and j < lb:
        if a[i] == b[j]:
            i += 1; j += 1
        else:
            j += 1; edits += 1
            if edits > 1:
                return False
    return True

def metrics(tokens, stream):
    words = [tokens[i]["w"] for _, i in stream]
    glyphs = [g for _, i in stream for g in tokens[i]["u"]]
    pairs = [(stream[j][1], stream[j + 1][1]) for j in range(len(stream) - 1)
             if stream[j][0] == stream[j + 1][0]]
    pw = [(tokens[a]["w"], tokens[b]["w"]) for a, b in pairs]
    counts = collections.Counter(t["w"] for t in tokens)
    left_obs, right_obs = collections.Counter(), collections.Counter()
    left_set, right_set = collections.defaultdict(set), collections.defaultdict(set)
    for a, b in pw:
        right_obs[a] += 1; right_set[a].add(b)
        left_obs[b] += 1; left_set[b].add(a)
    divs = []
    for w, c in counts.items():
        if c < MINTOK:
            continue
        ld = len(left_set[w]) / left_obs[w] if left_obs[w] else 0.0
        rd = len(right_set[w]) / right_obs[w] if right_obs[w] else 0.0
        divs.append((ld + rd) / 2)
    divs.sort()
    med = divs[len(divs) // 2] if len(divs) % 2 else (divs[len(divs) // 2 - 1] + divs[len(divs) // 2]) / 2
    bg = collections.Counter(pw)
    rep = sum(v for v in bg.values() if v > 1) / max(1, len(pw))
    oe = sum(1 for a, b in pairs if one_edit(tokens[a]["u"], tokens[b]["u"])) / max(1, len(pairs))
    return {
        "tokens": len(words), "glyphs": len(glyphs),
        "H1": round(unigram_entropy(glyphs), 4),
        "H2": round(bigram_conditional_entropy(glyphs), 4),
        "neighbor_div_median": round(med, 4),
        "repeated_bigram_rate": round(rep, 4),
        "one_edit_rate_pct": round(100 * oe, 3),
        "n_pairs": len(pw),
    }

PLAN = {"voynich": "page", "generated": "page", "italian": "para", "latin": "fixed10"}
results = {}
for name, kind in PLAN.items():
    toks = corpora[name]["tokens"]
    if kind == "page":
        blocks = blocks_by_page(toks)
    elif kind == "para":
        blocks = blocks_by_para(toks)
    else:
        blocks = blocks_fixed_lines(toks, 10)
    ref = collections.Counter(t["w"] for t in toks)
    row_h1 = prev[name]["streams"]["ROW"]["H1"]
    entry = {}
    for sname, st in {"REV-WORD": stream_rev_word(blocks),
                      "REV-ALL": stream_rev_all(blocks)}.items():
        assert len(st) == len(toks)
        assert collections.Counter(toks[i]["w"] for _, i in st) == ref
        m = metrics(toks, st)
        assert m["H1"] == row_h1, (name, sname, m["H1"], row_h1)
        entry[sname] = m
        row = prev[name]["streams"]["ROW"]
        print(f"{name:10s} {sname:9s} H1 {m['H1']:.3f} H2 {m['H2']:.3f} "
              f"div {m['neighbor_div_median']:.3f} (ROW {row['neighbor_div_median']:.3f}) "
              f"repbg {m['repeated_bigram_rate']:.3f} (ROW {row['repeated_bigram_rate']:.3f}) "
              f"oneedit {m['one_edit_rate_pct']:.2f}% (ROW {row['one_edit_rate_pct']:.2f}%) "
              f"pairs {m['n_pairs']}")
    results[name] = entry

out = BASE / "results3" / "rev_streams.json"
json.dump(results, open(out, "w"), indent=1)
print("wrote", out)
