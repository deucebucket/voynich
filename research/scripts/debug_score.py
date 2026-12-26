#!/usr/bin/env python3
import json, random, pathlib, collections
import numpy as np

DATA = pathlib.Path(__file__).resolve().parent.parent / "data"
bede = json.load(open(DATA / "bede_words.json"))
caesar = json.load(open(DATA / "caesar_words.json"))
alphabet = sorted(set(c for w in bede for c in w) | set(c for w in caesar for c in w))
idx = {c: i for i, c in enumerate(alphabet)}
A = len(alphabet)
print("alphabet:", "".join(alphabet), A)

# build quad table exactly as in 03b
counts = np.full(A ** 4, 0.05)
for ws in [caesar, bede]:
    s = np.array([idx[c] for w in ws for c in w if c in idx], dtype=np.int64)
    q = ((s[:-3] * A + s[1:-2]) * A + s[2:-1]) * A + s[3:]
    np.add.at(counts, q, 1.0)
c3 = counts.reshape(A, A, A, A).sum(axis=3, keepdims=True)
table = np.log((counts.reshape(A, A, A, A) / c3).reshape(-1))

def qscore(ids_arr, assign):
    dec = assign[ids_arr]
    q = ((dec[:-3] * A + dec[1:-2]) * A + dec[2:-1]) * A + dec[3:]
    return float(table[q].sum()) / len(ids_arr)

# plaintext sample (identity "cipher")
plain = [idx[c] for w in bede for c in w][:9000]
pa = np.array(plain, dtype=np.int64)
print("plaintext under own model /char:", round(qscore(pa, np.arange(A)), 3))

# encrypt with known key
perm = alphabet[:]
random.Random(77).shuffle(perm)
enc = {c: i for i, c in enumerate(perm)}
true_assign = np.zeros(A, dtype=np.int64)
for c, i in enc.items():
    true_assign[i] = idx[c]
cipher = np.array([enc[c] for w in bede for c in w][:9000], dtype=np.int64)
print("ciphertext scored with TRUE key /char:", round(qscore(cipher, true_assign), 3))

# frequency-matched assignment
freq = collections.Counter(cipher.tolist())
syms_by_freq = sorted(range(A), key=lambda s: -freq.get(s, 0))
langc = collections.Counter(c for ws in [caesar, bede] for w in ws for c in w)
lang_order = [idx[c] for c, _ in langc.most_common()]
base = np.zeros(A, dtype=np.int64)
for rank, s in enumerate(syms_by_freq):
    base[s] = lang_order[rank]
print("ciphertext scored with FREQ-MATCH key /char:", round(qscore(cipher, base), 3))
print("freq-match agrees with true on", int(sum(base == true_assign)), "symbols")

rng = np.random.default_rng(0)
ra = rng.permutation(A).astype(np.int64)
print("ciphertext scored with RANDOM key /char:", round(qscore(cipher, ra), 3))
# sanity: most common quadgram in training
top = np.argsort(table)[-5:]
for t in top:
    d = t % A; c_ = (t // A) % A; b = (t // (A * A)) % A; a = (t // (A ** 3)) % A
    print("top quadgram:", alphabet[a] + alphabet[b] + alphabet[c_] + alphabet[d], round(float(table[t]), 3))
