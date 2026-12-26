#!/usr/bin/env python3
"""Round 5 (addendum): boustrophedon reading orders.

Boustrophedon ("as the ox plows"): line 1 left-to-right, line 2
right-to-left, alternating. Round 3 reversed ALL lines (REV-WORD) or all
glyphs (GLYPH-REV / MIRROR-FULL); boustrophedon reverses every OTHER
line, a different stream, never tested until now.

Streams per corpus (blocks and metrics identical to scripts3/20_streams.py):
  ROW              sanity baseline, must reproduce results3/streams.json
  BOUSTRO-WORD-A   odd lines (1st, 3rd, ... within each block) normal,
                   even lines word-order reversed
  BOUSTRO-WORD-B   the other phase
  BOUSTRO-FULL-A   phase A + glyph order reversed inside words on the
                   reversed lines (physical boustrophedon: the hand turns,
                   letter sequences on even lines run the other way)
  BOUSTRO-FULL-B   phase B of FULL

Alternation restarts at each block (page for voynich/generated/shuffled,
stanza for Dante, artificial 10-sentence run for Bede), matching how the
round-3 column test treated blocks.

Sanity: every stream must emit each source token exactly once (asserted
via source-index multiset); glyph multiset identical across streams of a
corpus, so H1 must be identical; ROW must reproduce round 3 exactly.
For FULL streams, word identity on reversed lines is the separator-joined
reversed glyph tuple (injective), as in scripts3/22_mirror_streams.py.
"""
import json, collections, pathlib, sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts"))
from vstats import unigram_entropy, bigram_conditional_entropy  # round 1 defs

corpora = json.load(open(BASE / "data" / "corpora2.json"))
prev = json.load(open(BASE / "results3" / "streams.json"))
MINTOK = 5

# ---------------- block / line construction (copied from round 3) ----------------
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

# ---------------- stream builders ----------------
# An emitted item is (block_index, source_index, glyph_reversed_flag).
def stream_row(blocks):
    return [(b, i, False) for b, blk in enumerate(blocks) for seg in blk for i in seg]

def stream_boustro(blocks, phase, full):
    """phase 'A': lines at even 0-based positions (1st, 3rd, ...) normal,
    odd positions reversed. phase 'B': opposite. full=True also reverses
    glyph order inside words on the reversed lines."""
    out = []
    for b, blk in enumerate(blocks):
        for pos, seg in enumerate(blk):
            rev = (pos % 2 == 1) if phase == "A" else (pos % 2 == 0)
            if rev:
                for i in reversed(seg):
                    out.append((b, i, full))
            else:
                for i in seg:
                    out.append((b, i, False))
    return out

# ---------------- metrics (round 3 definitions) ----------------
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

def resolve(tokens, item):
    """Return (word_identity, glyph_list) for an emitted item."""
    _, i, grev = item
    t = tokens[i]
    if not grev:
        return t["w"], t["u"]
    u = list(reversed(t["u"]))
    return "|".join(u), u

def metrics(tokens, stream):
    res = [resolve(tokens, it) for it in stream]
    words = [w for w, _ in res]
    glyphs = [g for _, u in res for g in u]
    pairs = [(j, j + 1) for j in range(len(stream) - 1)
             if stream[j][0] == stream[j + 1][0]]
    pw = [(words[a], words[b]) for a, b in pairs]
    counts = collections.Counter(words)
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
    oe = sum(1 for a, b in pairs if one_edit(res[a][1], res[b][1])) / max(1, len(pairs))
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
    "voynich":  "page",
    "generated": "page",
    "italian":  "para",
    "latin":    "fixed10",
    "shuffled": "page",
}

results = {}
for name, kind in PLAN.items():
    toks = corpora[name]["tokens"]
    if kind == "page":
        blocks = blocks_by_page(toks)
    elif kind == "para":
        blocks = blocks_by_para(toks)
    else:
        blocks = blocks_fixed_lines(toks, 10)
    streams = {
        "ROW": stream_row(blocks),
        "BOUSTRO-WORD-A": stream_boustro(blocks, "A", False),
        "BOUSTRO-WORD-B": stream_boustro(blocks, "B", False),
        "BOUSTRO-FULL-A": stream_boustro(blocks, "A", True),
        "BOUSTRO-FULL-B": stream_boustro(blocks, "B", True),
    }
    entry = {"block_kind": kind, "n_blocks": len(blocks), "streams": {}}
    ref_src = collections.Counter(range(len(toks)))
    ref_glyph = collections.Counter(g for t in toks for g in t["u"])
    base_h1 = None
    for sname, st in streams.items():
        # token multiset: each source token emitted exactly once
        assert collections.Counter(i for _, i, _ in st) == ref_src, (name, sname, "src multiset")
        assert len(st) == len(toks)
        # glyph multiset identical
        gm = collections.Counter()
        for it in st:
            _, u = resolve(toks, it)
            gm.update(u)
        assert gm == ref_glyph, (name, sname, "glyph multiset")
        m = metrics(toks, st)
        if base_h1 is None:
            base_h1 = m["H1"]
        assert m["H1"] == base_h1, (name, sname, "H1 drift")
        entry["streams"][sname] = m
    # ROW must reproduce round 3 exactly
    ref = prev["shuffled_ref"]["streams"]["ROW"] if name == "shuffled" else prev[name]["streams"]["ROW"]
    got = entry["streams"]["ROW"]
    for k in ("H1", "H2", "neighbor_div_median", "repeated_bigram_rate", "one_edit_rate_pct", "n_pairs"):
        assert got[k] == ref[k], (name, "ROW mismatch", k, got[k], ref[k])
    results[name] = entry
    print(f"== {name} (blocks: {kind}, n={len(blocks)}) ROW reproduces round 3 ==")
    for sname, m in entry["streams"].items():
        print(f"  {sname:16s} H1 {m['H1']:.3f} H2 {m['H2']:.3f} "
              f"div {m['neighbor_div_median']:.3f} repbg {m['repeated_bigram_rate']:.3f} "
              f"oneedit {m['one_edit_rate_pct']:.2f}% pairs {m['n_pairs']}")

out = BASE / "results5" / "boustro_streams.json"
out.parent.mkdir(exist_ok=True)
json.dump(results, open(out, "w"), indent=1)
print("wrote", out)
