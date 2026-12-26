#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 9: Owner's two-stream hypothesis, statistical form.

Idea: two languages written over each other, one hiding the other; the
receiver removes one layer to read the other. Physical version excluded
by imaging (not tested here). Statistical version: if the token stream
interleaves a cover stream and a real stream, splitting the stream the
right way should make ONE substream suddenly behave like a language
while its complement stays anomalous.

Splits (each applied to voynich, latin/Bede, italian/Dante, generated
fake, shuffled Voynich):
  (a) PARITY        tokens at even line-positions (1st, 3rd, ...) vs odd
  (b) LINEPAR       tokens of even-index lines vs odd-index lines (per block)
  (c) QINIT         word starts with glyph q vs not
      GALLOWS       word contains a gallows glyph (unit containing k/t/p/f,
                    incl. bench units ckh/cth/pch/fch/tch) vs not
  (d) HALF          first half of each line vs second half (by token index)
  (e) GLYPHPAR      exploratory: each word's glyphs split into even-position
                    and odd-position subsequences -> two glyph streams,
                    H1/H2 only

Blocks and metric definitions identical to scripts3/20_streams.py:
adjacency = consecutive retained tokens within the same block (page for
voynich/generated/shuffled, stanza for Dante, fixed 10-sentence runs for
Bede). One change, documented: neighbor-diversity type counts are taken
from the substream itself (substream read as a standalone text); for the
unsplit baseline this coincides with round 3, which is asserted against
results3/streams.json.
"""
import json, math, random, collections, pathlib, sys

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

PLAN = {
    "voynich":  "page",
    "generated": "page",
    "shuffled": "page",
    "italian":  "para",
    "latin":    "fixed10",
}

def build_blocks(name, toks):
    kind = PLAN[name]
    if kind == "page":
        return blocks_by_page(toks)
    if kind == "para":
        return blocks_by_para(toks)
    return blocks_fixed_lines(toks, 10)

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

def metrics(tokens, stream):
    """stream: list of (block_index, token_index) in emitted order."""
    words = [tokens[i]["w"] for _, i in stream]
    glyphs = [g for _, i in stream for g in tokens[i]["u"]]
    pairs = [(stream[j][1], stream[j + 1][1]) for j in range(len(stream) - 1)
             if stream[j][0] == stream[j + 1][0]]
    pw = [(tokens[a]["w"], tokens[b]["w"]) for a, b in pairs]
    counts = collections.Counter(words)  # substream-internal (see docstring)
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
    if divs:
        med = divs[len(divs) // 2] if len(divs) % 2 else (divs[len(divs) // 2 - 1] + divs[len(divs) // 2]) / 2
    else:
        med = None
    bg = collections.Counter(pw)
    rep = sum(v for v in bg.values() if v > 1) / max(1, len(pw))
    oe = sum(1 for a, b in pairs if one_edit(tokens[a]["u"], tokens[b]["u"])) / max(1, len(pairs))
    mwl = sum(len(tokens[i]["u"]) for _, i in stream) / max(1, len(stream))
    return {
        "tokens": len(words),
        "glyphs": len(glyphs),
        "H1": round(unigram_entropy(glyphs), 4) if glyphs else None,
        "H2": round(bigram_conditional_entropy(glyphs), 4) if len(glyphs) > 1 else None,
        "neighbor_div_median": round(med, 4) if med is not None else None,
        "repeated_bigram_rate": round(rep, 4),
        "one_edit_rate_pct": round(100 * oe, 3),
        "mean_word_len": round(mwl, 3),
        "n_pairs": len(pw),
    }

# ---------------- split machinery ----------------
GALLOWS_CHARS = set("ktpf")

def has_gallows(tok):
    return any(any(ch in unit for ch in GALLOWS_CHARS) for unit in tok["u"])

def starts_q(tok):
    return tok["w"][:1] == "q"

def select(blocks, keep):
    """keep(block_idx, line_idx, pos_in_line, line_len, token_index) -> bool.
    Returns stream of (block_idx, token_index) in original order."""
    out = []
    for b, blk in enumerate(blocks):
        for li, seg in enumerate(blk):
            L = len(seg)
            for pos, ti in enumerate(seg):
                if keep(b, li, pos, L, ti):
                    out.append((b, ti))
    return out

def full_stream(blocks):
    return [(b, ti) for b, blk in enumerate(blocks) for seg in blk for ti in seg]

SPLITS = {
    "PARITY": [
        ("pos_even", lambda b, li, pos, L, ti: pos % 2 == 0),
        ("pos_odd",  lambda b, li, pos, L, ti: pos % 2 == 1),
    ],
    "LINEPAR": [
        ("line_even", lambda b, li, pos, L, ti: li % 2 == 0),
        ("line_odd",  lambda b, li, pos, L, ti: li % 2 == 1),
    ],
    "QINIT": [
        ("q_initial", lambda b, li, pos, L, ti: starts_q(TOK[ti])),
        ("non_q",     lambda b, li, pos, L, ti: not starts_q(TOK[ti])),
    ],
    "GALLOWS": [
        ("gallows",     lambda b, li, pos, L, ti: has_gallows(TOK[ti])),
        ("non_gallows", lambda b, li, pos, L, ti: not has_gallows(TOK[ti])),
    ],
    "HALF": [
        ("first_half",  lambda b, li, pos, L, ti: pos * 2 < L),
        ("second_half", lambda b, li, pos, L, ti: pos * 2 >= L),
    ],
}

results = {}
TOK = None
for name in ["voynich", "latin", "italian", "generated", "shuffled"]:
    corp = corpora[name]
    TOK = corp["tokens"]
    blocks = build_blocks(name, TOK)
    entry = {"block_kind": PLAN[name], "n_blocks": len(blocks), "splits": {}}
    base = metrics(TOK, full_stream(blocks))
    entry["BASELINE"] = base
    # assert baseline reproduces round 3 ROW
    ref = prev[name]["streams"]["ROW"] if name in prev else prev["shuffled_ref"]["streams"]["ROW"]
    for k in ["H1", "H2", "neighbor_div_median", "repeated_bigram_rate", "one_edit_rate_pct"]:
        assert abs(base[k] - ref[k]) < 0.0011, (name, k, base[k], ref[k])
    print(f"== {name} BASELINE ok: H2 {base['H2']:.3f} div {base['neighbor_div_median']:.3f} "
          f"repbg {base['repeated_bigram_rate']:.3f} oneedit {base['one_edit_rate_pct']:.2f}% "
          f"mwl {base['mean_word_len']:.2f} n {base['tokens']}")
    for split_name, sides in SPLITS.items():
        entry["splits"][split_name] = {}
        for side_name, keep in sides:
            st = select(blocks, keep)
            m = metrics(TOK, st)
            entry["splits"][split_name][side_name] = m
            print(f"   {split_name:8s} {side_name:12s} n {m['tokens']:6d} H2 {m['H2']:.3f} "
                  f"div {m['neighbor_div_median']} repbg {m['repeated_bigram_rate']:.3f} "
                  f"oneedit {m['one_edit_rate_pct']:.2f}% mwl {m['mean_word_len']:.2f}")
    # (e) glyph parity inside words, exploratory
    even_g, odd_g = [], []
    for t in TOK:
        for j, g in enumerate(t["u"]):
            (even_g if j % 2 == 0 else odd_g).append(g)
    entry["GLYPHPAR"] = {
        "glyphs_even_pos": {"glyphs": len(even_g),
                            "H1": round(unigram_entropy(even_g), 4),
                            "H2": round(bigram_conditional_entropy(even_g), 4)},
        "glyphs_odd_pos": {"glyphs": len(odd_g),
                           "H1": round(unigram_entropy(odd_g), 4),
                           "H2": round(bigram_conditional_entropy(odd_g), 4)},
    }
    print(f"   GLYPHPAR even: n {len(even_g)} H1 {entry['GLYPHPAR']['glyphs_even_pos']['H1']:.3f} "
          f"H2 {entry['GLYPHPAR']['glyphs_even_pos']['H2']:.3f} | odd: n {len(odd_g)} "
          f"H1 {entry['GLYPHPAR']['glyphs_odd_pos']['H1']:.3f} H2 {entry['GLYPHPAR']['glyphs_odd_pos']['H2']:.3f}")
    results[name] = entry

out = BASE / "results9" / "two_stream.json"
out.parent.mkdir(exist_ok=True)
json.dump(results, open(out, "w"), indent=1)
print("wrote", out)
