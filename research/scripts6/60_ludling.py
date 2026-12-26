#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 6: ludling transforms (Pig Latin and kin) under a substitution.

Owner's question: [project hypothesis, see Research Questions in the ledger] Take the Latin (Bede) and Italian (Dante) plaintexts,
mangle each with a ludling transform, then apply ONE fixed seeded
monoalphabetic substitution (the "made-up symbols" layer), and measure with
the rounds 1-3 metric definitions. Round 2 proved the behavioral metrics are
substitution-invariant, so the cipher layer cannot rescue a transform whose
length/ending profile is wrong; we apply it anyway and assert the invariance
numerically as a machinery check.

Transforms:
  identity       baseline (cipher only)
  pig_latin      initial consonant cluster -> end, + "ay" (vowel-initial: +"ay")
  suffix_only    + "ay" to every word, no onset move
  onset_only     initial consonant cluster -> end, no suffix
  rev_glyphs     reverse each word's letters

Blocks/streams/metrics copied from scripts3/20_streams.py (round 3) so the
numbers are directly comparable: latin blocks = fixed 10 sentence-lines,
italian blocks = stanza (pi-split), adjacency within blocks only.
Length is measured in glyph units len(u) (letters for Latin/Italian).
"""
import json, math, random, collections, pathlib, sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts"))
from vstats import unigram_entropy, bigram_conditional_entropy  # round 1 defs

corpora = json.load(open(BASE / "data" / "corpora2.json"))
MINTOK = 5
CIPHER_SEED = 20261117
VOWELS = set("aeiou")

# ---------------- block / line construction (round 3, verbatim) ----------------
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

def stream_row(blocks):
    return [(b, i) for b, blk in enumerate(blocks) for seg in blk for i in seg]

# ---------------- metrics (round 3 definitions + length/endings) ----------------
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
    units = [tokens[i]["u"] for _, i in stream]
    glyphs = [g for u in units for g in u]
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
    oe = sum(1 for a, b in pairs if one_edit(tokens[a]["u"], tokens[b]["u"])) / max(1, len(pairs))
    # length + endings (glyph units)
    lens = [len(u) for u in units]
    len_dist = dict(sorted(collections.Counter(lens).items()))
    fin = collections.Counter(u[-1] for u in units if u)
    fin_top = fin.most_common(5)
    n_fin = sum(fin.values())
    fin2 = collections.Counter(tuple(u[-2:]) for u in units if len(u) >= 2)
    n_fin2 = sum(fin2.values())
    return {
        "tokens": len(words),
        "glyphs": len(glyphs),
        "H1": round(unigram_entropy(glyphs), 4),
        "H2": round(bigram_conditional_entropy(glyphs), 4),
        "neighbor_div_median": round(med, 4),
        "one_edit_rate_pct": round(100 * oe, 3),
        "mean_word_len": round(sum(lens) / len(lens), 3),
        "median_word_len": sorted(lens)[len(lens) // 2],
        "pct_len_le5": round(100 * sum(1 for x in lens if x <= 5) / len(lens), 1),
        "word_length_dist": {str(k): v for k, v in len_dist.items()},
        "final_glyph_top1_share": round(fin_top[0][1] / n_fin, 4),
        "final_glyph_top1": fin_top[0][0],
        "final_glyph_top5_share": round(sum(v for _, v in fin_top) / n_fin, 4),
        "final_glyph_top5": [[g, v] for g, v in fin_top],
        "final_bigram_top1_share": round(fin2.most_common(1)[0][1] / n_fin2, 4) if n_fin2 else None,
        "n_pairs": len(pw),
    }

# ---------------- ludling transforms ----------------
def onset_cluster(w):
    i = 0
    while i < len(w) and w[i] not in VOWELS:
        i += 1
    return w[:i], w[i:]

def t_identity(w):
    return w

def t_pig_latin(w):
    if not w:
        return w
    if w[0] in VOWELS:
        return w + "ay"
    cl, rest = onset_cluster(w)
    return rest + cl + "ay"

def t_suffix_only(w):
    return w + "ay"

def t_onset_only(w):
    if not w or w[0] in VOWELS:
        return w
    cl, rest = onset_cluster(w)
    return rest + cl

def t_rev_glyphs(w):
    return w[::-1]

TRANSFORMS = {
    "identity": t_identity,
    "pig_latin": t_pig_latin,
    "suffix_only": t_suffix_only,
    "onset_only": t_onset_only,
    "rev_glyphs": t_rev_glyphs,
}

def build_tokens(tokens, fn):
    out = []
    for t in tokens:
        w2 = fn(t["w"])
        nt = dict(t)
        nt["w"] = w2
        nt["u"] = list(w2)
        out.append(nt)
    return out

def apply_cipher(tokens, cipher):
    out = []
    for t in tokens:
        w2 = "".join(cipher[ch] for ch in t["w"])
        nt = dict(t)
        nt["w"] = w2
        nt["u"] = list(w2)
        out.append(nt)
    return out

# ---------------- cipher: one fixed seeded permutation for everything ----------------
alphabet = sorted({ch for name in ("latin", "italian")
                   for t in corpora[name]["tokens"] for ch in t["w"]})
rng = random.Random(CIPHER_SEED)
perm = alphabet[:]
rng.shuffle(perm)
CIPHER = dict(zip(alphabet, perm))
assert set(CIPHER.values()) == set(alphabet) and len(CIPHER) == len(alphabet)
print("alphabet:", "".join(alphabet), "| cipher seed:", CIPHER_SEED)

# ---------------- run ----------------
PLAN = {"latin": "fixed10", "italian": "para"}
results = {"cipher_seed": CIPHER_SEED, "cipher": CIPHER, "corpora": {}}

for name, kind in PLAN.items():
    toks = corpora[name]["tokens"]
    blocks = blocks_fixed_lines(toks, 10) if kind == "fixed10" else blocks_by_para(toks)
    stream = stream_row(blocks)
    entry = {"block_kind": kind, "n_blocks": len(blocks), "transforms": {}}
    for tname, fn in TRANSFORMS.items():
        tt = build_tokens(toks, fn)
        assert len(tt) == len(toks)
        m_pre = metrics(tt, stream)
        tc = apply_cipher(tt, CIPHER)
        m = metrics(tc, stream)
        # substitution invariance check: every reported metric must be identical
        for k in ("H1", "H2", "neighbor_div_median", "one_edit_rate_pct",
                  "mean_word_len", "final_glyph_top1_share", "final_glyph_top5_share"):
            assert m[k] == m_pre[k], (name, tname, k, m[k], m_pre[k])
        entry["transforms"][tname] = m
        print(f"{name:8s} {tname:12s} len {m['mean_word_len']:.2f} H1 {m['H1']:.3f} "
              f"H2 {m['H2']:.3f} div {m['neighbor_div_median']:.3f} "
              f"oneedit {m['one_edit_rate_pct']:.2f}% finTop1 {m['final_glyph_top1_share']:.3f} "
              f"finTop5 {m['final_glyph_top5_share']:.3f}")
    results["corpora"][name] = entry

# Voynich actuals through the same machinery (page blocks, no transform)
vtoks = corpora["voynich"]["tokens"]
vblocks = blocks_by_page(vtoks)
vm = metrics(vtoks, stream_row(vblocks))
results["voynich_actual"] = vm
print(f"{'voynich':8s} {'ACTUAL':12s} len {vm['mean_word_len']:.2f} H1 {vm['H1']:.3f} "
      f"H2 {vm['H2']:.3f} div {vm['neighbor_div_median']:.3f} "
      f"oneedit {vm['one_edit_rate_pct']:.2f}% finTop1 {vm['final_glyph_top1_share']:.3f} "
      f"finTop5 {vm['final_glyph_top5_share']:.3f}")

out = BASE / "results6" / "ludling.json"
out.parent.mkdir(exist_ok=True)
json.dump(results, open(out, "w"), indent=1)
print("wrote", out)
