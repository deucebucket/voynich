"""Round 4 shared helpers: units, metrics (round 1/3 definitions)."""
import json, collections, pathlib, sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts"))
from vstats import unigram_entropy, bigram_conditional_entropy  # round 1 defs

def load_corpora():
    return json.load(open(BASE / "data" / "corpora2.json"))

def line_units(tokens):
    """Maximal runs sharing a line id, in stream order -> list of token-index lists."""
    segs, cur, curid = [], [], None
    for i, t in enumerate(tokens):
        if t["ln"] != curid:
            if cur: segs.append(cur)
            cur, curid = [], t["ln"]
        cur.append(i)
    if cur: segs.append(cur)
    return segs

def paragraph_units(tokens):
    """Paragraph = run of lines between paragraph-initial (pi) tokens.
    Returns list of paragraphs, each a list of line-index lists (into line_units)."""
    lines = line_units(tokens)
    paras, cur = [], []
    for li, seg in enumerate(lines):
        if tokens[seg[0]]["pi"] and cur:
            paras.append(cur); cur = []
        cur.append(li)
    if cur: paras.append(cur)
    return lines, paras

def signature(words_units):
    """(word count, word-length sequence); length = unit count (glyphs for
    Voynich-family, letters for Latin/Italian, per rounds 1-3 convention)."""
    return (len(words_units), tuple(len(u) for u in words_units))

def one_edit(a, b):
    """Copied verbatim from scripts3/20_streams.py (vstats near-duplicate def)."""
    if a == b: return False
    la, lb = len(a), len(b)
    if abs(la - lb) > 1: return False
    if la == lb:
        return sum(1 for x, y in zip(a, b) if x != y) == 1
    if la > lb:
        a, b = b, a; la, lb = lb, la
    i = j = edits = 0
    while i < la and j < lb:
        if a[i] == b[j]: i += 1; j += 1
        else:
            j += 1; edits += 1
            if edits > 1: return False
    return True

def stream_metrics(tokens, blocks):
    """Round 3 metrics(): blocks = list of blocks, each a list of lines,
    each line a list of token indices into `tokens`. Adjacency within blocks."""
    stream = [(b, i) for b, blk in enumerate(blocks) for seg in blk for i in seg]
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
        if c < 5: continue
        ld = len(left_set[w]) / left_obs[w] if left_obs[w] else 0.0
        rd = len(right_set[w]) / right_obs[w] if right_obs[w] else 0.0
        divs.append((ld + rd) / 2)
    divs.sort()
    med = divs[len(divs) // 2] if len(divs) % 2 else (divs[len(divs) // 2 - 1] + divs[len(divs) // 2]) / 2
    bg = collections.Counter(pw)
    rep = sum(v for v in bg.values() if v > 1) / max(1, len(pw))
    oe = sum(1 for a, b in pairs if one_edit(tokens[a]["u"], tokens[b]["u"])) / max(1, len(pairs))
    return {"H1": round(unigram_entropy(glyphs), 4),
            "H2": round(bigram_conditional_entropy(glyphs), 4),
            "neighbor_div_median": round(med, 4),
            "repeated_bigram_rate": round(rep, 4),
            "one_edit_rate_pct": round(100 * oe, 3),
            "n_pairs": len(pw)}

def blocks_by_page(tokens):
    segs = line_units(tokens)
    blocks, cur, curpg = [], [], None
    for seg in segs:
        pg = tokens[seg[0]]["pg"]
        if pg != curpg:
            if cur: blocks.append(cur)
            cur, curpg = [], pg
        cur.append(seg)
    if cur: blocks.append(cur)
    return blocks

def blocks_by_para(tokens):
    lines, paras = paragraph_units(tokens)
    return [[lines[li] for li in para] for para in paras]
