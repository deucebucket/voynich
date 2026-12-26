#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 3 addendum 2: mirrored-writing streams (Owner's explicit request).

  GLYPH-REV:   glyph order reversed inside each word; word and line order
               unchanged. The letter-order part of reading mirrored writing.
  MIRROR-FULL: the stream read off a physically mirrored page read normally:
               within each block, lines bottom-to-top, within each line words
               right-to-left, within each word glyphs reversed.

CAVEAT (also in REPORT3): true glyph mirroring flips glyph SHAPES; flipped
shapes mostly have no EVA equivalent. These streams test letter-ORDER
reversal only, the part of mirroring a transliteration can express.

Math note: glyph reversal is a bijective relabeling of word types and
preserves one-edit distance, so GLYPH-REV's word-level metrics (diversity,
rep-bigram, one-edit) must equal ROW exactly; the script asserts this as a
theorem check. The only metric free to move is glyph H2. MIRROR-FULL word
metrics inherit the near-invariance of REV-ALL/REV-WORD up to line-junction
pairs.

Same metrics/corpora/blocks as scripts3/20_streams.py; helpers duplicated.
Word identity for transformed tokens is the separator-joined reversed glyph
tuple, which is injective by construction.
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

def glyph_reverse(tokens):
    out = []
    for t in tokens:
        u = list(reversed(t["u"]))
        out.append({**t, "u": u, "w": "|".join(u)})
    return out

def stream_row(blocks):
    return [(b, i) for b, blk in enumerate(blocks) for seg in blk for i in seg]

def stream_mirror_full(blocks):
    out = []
    for b, blk in enumerate(blocks):
        for seg in reversed(blk):
            for i in reversed(seg):
                out.append((b, i))
    return out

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
    rtoks = glyph_reverse(toks)
    # sanity: same token count, same glyph multiset, same type-frequency profile
    assert len(rtoks) == len(toks)
    assert collections.Counter(g for t in rtoks for g in t["u"]) == \
           collections.Counter(g for t in toks for g in t["u"])
    assert sorted(collections.Counter(t["w"] for t in rtoks).values()) == \
           sorted(collections.Counter(t["w"] for t in toks).values())
    if kind == "page":
        blocks = blocks_by_page(rtoks)
    elif kind == "para":
        blocks = blocks_by_para(rtoks)
    else:
        blocks = blocks_fixed_lines(rtoks, 10)
    row = prev[name]["streams"]["ROW"]
    entry = {}
    for sname, st in {"GLYPH-REV": stream_row(blocks),
                      "MIRROR-FULL": stream_mirror_full(blocks)}.items():
        assert len(st) == len(rtoks)
        m = metrics(rtoks, st)
        assert m["H1"] == row["H1"], (name, sname, m["H1"], row["H1"])
        entry[sname] = m
        print(f"{name:10s} {sname:12s} H1 {m['H1']:.3f} H2 {m['H2']:.3f} (ROW {row['H2']:.3f}) "
              f"div {m['neighbor_div_median']:.3f} (ROW {row['neighbor_div_median']:.3f}) "
              f"repbg {m['repeated_bigram_rate']:.3f} (ROW {row['repeated_bigram_rate']:.3f}) "
              f"oneedit {m['one_edit_rate_pct']:.2f}% (ROW {row['one_edit_rate_pct']:.2f}%) "
              f"pairs {m['n_pairs']}")
    # theorem check: GLYPH-REV word metrics must equal ROW exactly
    g = entry["GLYPH-REV"]
    for k in ("neighbor_div_median", "repeated_bigram_rate", "one_edit_rate_pct"):
        assert g[k] == row[k], (name, k, g[k], row[k])
    print(f"{name:10s} theorem check PASS: GLYPH-REV word metrics == ROW")
    results[name] = entry

out = BASE / "results3" / "mirror_streams.json"
json.dump(results, open(out, "w"), indent=1)
print("wrote", out)
