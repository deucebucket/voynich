#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 3: transposed reading-order test (Owner's column hypothesis).

Builds alternative reading streams per corpus and measures each with the
round 1/2 metric definitions:
  streams: ROW, COL-DOWN, COL-UP, ROW-REV, LINE-SHUFFLE (+ COL-PARA variant
           for voynich/generated; Dante's COL block IS the stanza; Bede's
           COL block is an artificial run of 10 sentences)
  metrics: glyph H1 (multiset invariant -> sanity), glyph H2 (round 1 method,
           full emitted glyph stream), word neighbor diversity median
           (round 2 definition: types>=5, (left_div+right_div)/2, adjacency
           within blocks only), repeated-bigram rate (within-block pairs),
           adjacent one-edit pair rate (within-block pairs, vstats def).
Sanity: every stream of a corpus must have an identical token multiset.
"""
import json, math, random, collections, pathlib, sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts"))
from vstats import unigram_entropy, bigram_conditional_entropy  # round 1 defs

corpora = json.load(open(BASE / "data" / "corpora2.json"))
SHUFFLE_SEED = 20261118
MINTOK = 5

# ---------------- block / line construction ----------------
def line_segments(tokens):
    """Maximal runs of tokens sharing a line id, in stream order.
    Returns list of (line_id, [token indices])."""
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
    """Voynich/generated: block = page. Returns list of blocks, each a list of
    line segments (each segment = list of token indices)."""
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
    """Block = paragraph: split the token stream at paragraph-initial (pi)
    tokens; line segments are (paragraph, line) runs."""
    # paragraph id per token: increments at each pi token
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
    """Bede: artificial blocks of nlines consecutive sentence-lines."""
    segs = line_segments(tokens)
    return [[idxs for _, idxs in segs[i:i + nlines]]
            for i in range(0, len(segs), nlines)]

# ---------------- stream builders ----------------
# A stream is a list of (block_index, token_index) in emitted order.
def stream_row(blocks):
    return [(b, i) for b, blk in enumerate(blocks) for seg in blk for i in seg]

def stream_col(blocks, bottom_up=False):
    out = []
    for b, blk in enumerate(blocks):
        lines = list(reversed(blk)) if bottom_up else blk
        width = max((len(s) for s in lines), default=0)
        for k in range(width):
            for seg in lines:
                if k < len(seg):
                    out.append((b, seg[k]))
    return out

def stream_row_rev(blocks):
    out = []
    for b, blk in enumerate(blocks):
        for seg in reversed(blk):
            for i in seg:
                out.append((b, i))
    return out

def stream_line_shuffle(blocks, seed=SHUFFLE_SEED):
    rng = random.Random(seed)
    out = []
    for b, blk in enumerate(blocks):
        lines = blk[:]
        rng.shuffle(lines)
        for seg in lines:
            for i in seg:
                out.append((b, i))
    return out

# ---------------- metrics ----------------
def one_edit(a, b):
    """Copied verbatim from scripts/vstats.py near_duplicate_rate."""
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
    # within-block adjacent word pairs
    pairs = [(stream[j][1], stream[j + 1][1]) for j in range(len(stream) - 1)
             if stream[j][0] == stream[j + 1][0]]
    pw = [(tokens[a]["w"], tokens[b]["w"]) for a, b in pairs]
    # neighbor diversity, round 2 definition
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
    # repeated bigram rate
    bg = collections.Counter(pw)
    rep = sum(v for v in bg.values() if v > 1) / max(1, len(pw))
    # one-edit adjacency
    oe = sum(1 for a, b in pairs if one_edit(tokens[a]["u"], tokens[b]["u"])) / max(1, len(pairs))
    return {
        "tokens": len(words),
        "glyphs": len(glyphs),
        "H1": round(unigram_entropy(glyphs), 4),
        "H2": round(bigram_conditional_entropy(glyphs), 4),
        "neighbor_div_median": round(med, 4),
        "repeated_bigram_rate": round(rep, 4),
        "one_edit_rate_pct": round(100 * oe, 3),
        "n_pairs": len(pw),
    }

# ---------------- run ----------------
PLAN = {
    # corpus: (block builder for COL streams, extra COL-PARA?)
    "voynich":  ("page", True),
    "generated": ("page", True),
    "italian":  ("para", False),   # Dante: stanza (pi-split) is the COL block
    "latin":    ("fixed10", False),
}

results = {}
for name, (kind, want_para) in PLAN.items():
    corp = corpora[name]
    toks = corp["tokens"]
    if kind == "page":
        blocks = blocks_by_page(toks)
    elif kind == "para":
        blocks = blocks_by_para(toks)
    else:
        blocks = blocks_fixed_lines(toks, 10)
    streams = {
        "ROW": stream_row(blocks),
        "COL-DOWN": stream_col(blocks, bottom_up=False),
        "COL-UP": stream_col(blocks, bottom_up=True),
        "ROW-REV": stream_row_rev(blocks),
        "LINE-SHUFFLE": stream_line_shuffle(blocks),
    }
    if want_para:
        pblocks = blocks_by_para(toks)
        streams["COL-PARA"] = stream_col(pblocks, bottom_up=False)
        streams["ROW(para-blocks)"] = stream_row(pblocks)  # adjacency control
    base_ms = None
    entry = {"block_kind": kind, "n_blocks": len(blocks), "streams": {}}
    ref_counter = collections.Counter(t["w"] for t in toks)
    for sname, st in streams.items():
        assert len(st) == len(toks), (name, sname, len(st), len(toks))
        assert collections.Counter(toks[i]["w"] for _, i in st) == ref_counter, (name, sname)
        m = metrics(toks, st)
        entry["streams"][sname] = m
        if base_ms is None:
            base_ms = m
        assert m["H1"] == base_ms["H1"], (name, sname, "H1 drift")
    results[name] = entry
    print(f"== {name} (blocks: {kind}, n={len(blocks)}) ==")
    for sname, m in entry["streams"].items():
        print(f"  {sname:16s} H1 {m['H1']:.3f} H2 {m['H2']:.3f} "
              f"div {m['neighbor_div_median']:.3f} repbg {m['repeated_bigram_rate']:.3f} "
              f"oneedit {m['one_edit_rate_pct']:.2f}% pairs {m['n_pairs']}")

# reference: round-2 word-shuffled Voynich, its stored order, page blocks
corp = corpora["shuffled"]
toks = corp["tokens"]
blocks = blocks_by_page(toks)
m = metrics(toks, stream_row(blocks))
results["shuffled_ref"] = {"block_kind": "page", "n_blocks": len(blocks),
                           "streams": {"ROW": m}}
print(f"== shuffled_ref (round-2 word shuffle, stored order) ==")
print(f"  ROW              H1 {m['H1']:.3f} H2 {m['H2']:.3f} "
      f"div {m['neighbor_div_median']:.3f} repbg {m['repeated_bigram_rate']:.3f} "
      f"oneedit {m['one_edit_rate_pct']:.2f}% pairs {m['n_pairs']}")

out = BASE / "results3" / "streams.json"
out.parent.mkdir(exist_ok=True)
json.dump(results, open(out, "w"), indent=1)
print("wrote", out)
