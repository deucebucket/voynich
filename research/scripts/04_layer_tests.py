#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Step 4: cipher-on-cipher tests (Owner's hypothesis).

Builds matched-size encryptions of the same Bede medieval-Latin chunk:
  L1  one monoalphabetic substitution
  L2  two different substitutions composed (mathematically = one substitution; verify)
  L3  substitution + columnar transposition across the whole letter stream
  L4  substitution + fixed within-word anagram (transposition inside each word)
  L5  Vigenere polyalphabetic (a historically real 'second layer' of a different type)
  GEN Timm-style generated text (self-citation null model), seeded from Voynich itself
Compares each against Voynich on the same metric battery.
Note on L3: transposition erases true word boundaries, so the transposed stream is
re-chunked using the original word lengths; its word-length distribution is then
preserved BY CONSTRUCTION and the discriminating stats are the within-word ones.
"""
import json, math, random, pathlib, sys, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from vstats import summarize, near_duplicate_rate

random.seed(2024)
DATA = pathlib.Path(__file__).resolve().parent.parent / "data"
OUT = pathlib.Path(__file__).resolve().parent.parent / "results"
OUT.mkdir(exist_ok=True)

corpus = json.load(open(DATA / "corpus.json"))
voy_words = [r["glyphs"] for r in corpus]
voy_stream = [g for w in voy_words for g in w]

bede = json.load(open(DATA / "bede_words.json"))
caesar = json.load(open(DATA / "caesar_words.json"))
alphabet = sorted(set(c for w in bede for c in w) | set(c for w in caesar for c in w))
bede_chunk, n = [], 0
for w in bede:
    bede_chunk.append(list(w)); n += len(w)
    if n >= len(voy_stream): break
plain_words = bede_chunk
plain_stream = [c for w in plain_words for c in w]
print(f"plain chunk {len(plain_words)} words {len(plain_stream)} letters; alphabet {len(alphabet)}")

def rand_sub(seed):
    rng = random.Random(seed)
    p = alphabet[:]; rng.shuffle(p)
    return dict(zip(alphabet, p))

def apply_sub(words, key):
    return [[key[c] for c in w] for w in words]

def compose(k1, k2):
    return {c: k2[k1[c]] for c in alphabet}

# L1 / L2
L1 = apply_sub(plain_words, rand_sub(1))
L2 = apply_sub(plain_words, compose(rand_sub(2), rand_sub(3)))

# L3: substitution then columnar transposition on the stream, re-chunked to original lengths
sub_stream = [rand_sub(4)[c] for c in plain_stream]
W = 13
key_order = list(range(W)); random.Random(5).shuffle(key_order)
rows = [sub_stream[i:i + W] for i in range(0, len(sub_stream), W)]
transposed = []
for col in key_order:
    for row in rows:
        if col < len(row):
            transposed.append(row[col])
L3, i = [], 0
for w in plain_words:
    L3.append(transposed[i:i + len(w)]); i += len(w)

# L4: substitution + fixed per-length position permutation inside each word
perms = {}
rngp = random.Random(6)
def perm_for(L):
    if L not in perms:
        p = list(range(L)); rngp.shuffle(p); perms[L] = p
    return perms[L]
subbed = apply_sub(plain_words, rand_sub(7))
L4 = [[w[p] for p in perm_for(len(w))] for w in subbed]

# L5: Vigenere, key length 5, over the stream (word boundaries kept)
key = [alphabet.index(c) for c in "lupus"]
aidx = {c: i for i, c in enumerate(alphabet)}
L5, pos = [], 0
for w in plain_words:
    nw = []
    for c in w:
        nw.append(alphabet[(aidx[c] + key[pos % len(key)]) % len(alphabet)])
        pos += 1
    L5.append(nw)

# GEN: Timm-style self-citation generator over the Voynich glyph inventory
glyphs = sorted(set(voy_stream))
gfreq = collections.Counter(voy_stream)
gweighted = [g for g, _ in gfreq.most_common(15)]
gen = [list(w) for w in voy_words[:60]]
rng = random.Random(8)
def edit(word):
    w = list(word)
    for _ in range(rng.choice([0, 1, 1, 1, 2])):
        op = rng.choice(["sub", "ins", "del"])
        if op == "sub" and w:
            w[rng.randrange(len(w))] = rng.choice(gweighted)
        elif op == "ins" and len(w) < 10:
            w.insert(rng.randrange(len(w) + 1), rng.choice(gweighted))
        elif op == "del" and len(w) > 1:
            del w[rng.randrange(len(w))]
    return w
while len(gen) < len(voy_words):
    src = gen[rng.randrange(max(0, len(gen) - 40), len(gen))]
    gen.append(edit(src))
GEN = gen[:len(voy_words)]

corpora = {
    "voynich": voy_words,
    "plain_bede": plain_words,
    "L1_one_substitution": L1,
    "L2_two_substitutions": L2,
    "L3_sub_plus_columnar_transposition": L3,
    "L4_sub_plus_withinword_anagram": L4,
    "L5_vigenere": L5,
    "GEN_timm_generated": GEN,
}

def wordlen_tv(a, b):
    ca, cb = collections.Counter(len(w) for w in a), collections.Counter(len(w) for w in b)
    keys = set(ca) | set(cb)
    return round(0.5 * sum(abs(ca.get(k, 0) / len(a) - cb.get(k, 0) / len(b)) for k in keys), 4)

def end_share(words):
    c = collections.Counter(w[-1] for w in words if w)
    return round(c.most_common(1)[0][1] / len(words), 3)

def start_share(words):
    c = collections.Counter(w[0] for w in words if w)
    return round(c.most_common(1)[0][1] / len(words), 3)

table = {}
for name, ws in corpora.items():
    stream = [g for w in ws for g in w]
    s = summarize(name, stream, ws)
    table[name] = {
        "H1": s["H1_unigram_bits"], "H2": s["H2_cond_bigram_bits"], "H3": s["H3_cond_trigram_bits"],
        "mean_word_len": s["mean_word_len"], "word_types": s["word_types"],
        "hapax_rate": s["hapax_rate"], "adj_identical_rate": s["adjacent_identical_word_rate"],
        "top20_share_pct": round(100 * sum(v for _, v in s["top20_words"]) / len(ws), 2),
        "wordlen_TV_vs_voynich": wordlen_tv(ws, voy_words),
        "top_end_share": end_share(ws), "top_start_share": start_share(ws),
        "near_duplicate_adjacent_rate": round(near_duplicate_rate(ws), 4),
    }
    print(name, table[name])

# simple distance to voynich on the metric vector (components printed in report)
def dist(t):
    v = table["voynich"]
    return round(
        abs(t["H1"] - v["H1"]) + abs(t["H2"] - v["H2"]) + abs(t["H3"] - v["H3"])
        + t["wordlen_TV_vs_voynich"]
        + abs(t["hapax_rate"] - v["hapax_rate"])
        + abs(t["top_end_share"] - v["top_end_share"])
        + abs(t["top_start_share"] - v["top_start_share"])
        + abs(t["near_duplicate_adjacent_rate"] - v["near_duplicate_adjacent_rate"]), 3)

for name in table:
    table[name]["distance_to_voynich"] = dist(table[name])

with open(OUT / "layer_tests.json", "w") as f:
    json.dump(table, f, indent=1, ensure_ascii=False)
print("ranking by distance:", sorted(((v["distance_to_voynich"], k) for k, v in table.items())))
print("wrote results/layer_tests.json")
