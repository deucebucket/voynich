#!/usr/bin/env python3
"""Steps 2+3: controls and the single-layer substitution solver.

Controls:
 (a) Bede medieval Latin, monoalphabetic substitution (known key -> solver must find it)
 (b) Voynich with word order shuffled (negative control)
Solver: simulated annealing over glyph->letter assignments (many-to-one allowed),
scored by trigram log-probability of the decoded letter stream (numpy-vectorized).
Trained separately on Latin (Caesar+Bede) and medieval Italian (Dante).
"""
import json, math, random, pathlib, sys, collections
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from vstats import summarize

random.seed(1234)
np.random.seed(1234)
DATA = pathlib.Path(__file__).resolve().parent.parent / "data"
OUT = pathlib.Path(__file__).resolve().parent.parent / "results"
OUT.mkdir(exist_ok=True)

# ---------------- corpora ----------------
corpus = json.load(open(DATA / "corpus.json"))
voy_words = [r["glyphs"] for r in corpus]
voy_stream = [g for w in voy_words for g in w]

bede = json.load(open(DATA / "bede_words.json"))
caesar = json.load(open(DATA / "caesar_words.json"))
dante = json.load(open(DATA / "dante_words.json"))

# Bede chunk matched to Voynich glyph count
target = len(voy_stream)
bede_chunk, n = [], 0
for w in bede:
    bede_chunk.append(list(w))
    n += len(w)
    if n >= target:
        break
bede_letters = [c for w in bede_chunk for c in w]
print(f"bede control chunk: {len(bede_chunk)} words, {len(bede_letters)} letters (voynich {target} glyphs)")

# ---------------- control (a): substitution on Bede ----------------
latin_alphabet = sorted(set(bede_letters) | set(c for w in caesar for c in w))
print("latin alphabet:", "".join(latin_alphabet), len(latin_alphabet))
perm = latin_alphabet[:]
random.shuffle(perm)
sub_key = dict(zip(latin_alphabet, perm))          # plaintext letter -> cipher symbol id
sym_id = {s: i for i, s in enumerate(perm)}
controlA_words = [[sym_id[sub_key[c]] for c in w] for w in bede_chunk]
controlA_stream = [s for w in controlA_words for s in w]
true_assign = {sym_id[sub_key[c]]: c for c in latin_alphabet}  # cipher id -> true letter

# ---------------- control (b): shuffled Voynich ----------------
shuf = voy_words[:]
random.shuffle(shuf)
shuf_stream = [g for w in shuf for g in w]

statsA = summarize("controlA_bede_substitution", controlA_stream, controlA_words)
statsB = summarize("controlB_voynich_wordshuffled", shuf_stream, shuf)
print("control A H1/H2:", statsA["H1_unigram_bits"], statsA["H2_cond_bigram_bits"])
print("control B H1/H2:", statsB["H1_unigram_bits"], statsB["H2_cond_bigram_bits"])

# ---------------- n-gram models ----------------
def build_trigram_table(word_lists, alphabet):
    idx = {c: i for i, c in enumerate(alphabet)}
    A = len(alphabet)
    counts = np.ones((A, A, A), dtype=np.float64) * 0.1  # smoothing
    for ws in word_lists:
        stream = [idx[c] for w in ws for c in w if c in idx]
        for a, b, c in zip(stream, stream[1:], stream[2:]):
            counts[a, b, c] += 1
    probs = counts / counts.sum(axis=2, keepdims=True)
    return np.log(probs).reshape(-1), idx

latin_table, latin_idx = build_trigram_table([caesar, bede], latin_alphabet)
ital_alphabet = sorted(set(c for w in dante for c in w))
ital_table, ital_idx = build_trigram_table([dante], ital_alphabet)
print("italian alphabet:", "".join(ital_alphabet), len(ital_alphabet))

def stream_score(cipher_ids, assign, table, A):
    """assign: array cipher_id -> letter index. Returns total trigram logprob."""
    dec = assign[np.asarray(cipher_ids, dtype=np.int64)]
    if len(dec) < 3:
        return -1e18
    tri = (dec[:-2] * A + dec[1:-1]) * A + dec[2:]
    return float(table[tri].sum())

def solve(cipher_ids, alphabet, table, restarts=6, steps=25000, sample=9000, seed=7):
    rng = random.Random(seed)
    A = len(alphabet)
    sample_ids = cipher_ids[:sample]
    cipher_syms = sorted(set(cipher_ids))
    # frequency-matched init
    freq = collections.Counter(cipher_ids)
    lang_freq = collections.Counter()
    return_data = (cipher_syms, freq)
    best_global = None
    for r in range(restarts):
        # init: assign by frequency rank to random-ish letter order perturbed
        letters_by_freq = list(range(A))
        rng.shuffle(letters_by_freq)
        assign = np.zeros(max(cipher_syms) + 1, dtype=np.int64)
        syms_by_freq = sorted(cipher_syms, key=lambda s: -freq[s])
        for i, s in enumerate(syms_by_freq):
            assign[s] = letters_by_freq[i % A]
        cur = stream_score(sample_ids, assign, table, A)
        T0, T1 = 30.0, 0.5
        for step in range(steps):
            T = T0 * (T1 / T0) ** (step / steps)
            s = rng.choice(cipher_syms)
            old = assign[s]
            new = rng.randrange(A)
            if new == old:
                continue
            assign[s] = new
            sc = stream_score(sample_ids, assign, table, A)
            if sc >= cur or rng.random() < math.exp((sc - cur) / max(T, 1e-9)):
                cur = sc
            else:
                assign[s] = old
        if best_global is None or cur > best_global[0]:
            best_global = (cur, assign.copy())
    return best_global, return_data

def encode_symbols(words):
    syms = sorted(set(g for w in words for g in w))
    idx = {g: i for i, g in enumerate(syms)}
    return [[idx[g] for g in w] for w in words], syms

results = {}

# ---- solve control A against Latin ----
A_ids = controlA_stream
bestA, _ = solve(A_ids, latin_alphabet, latin_table, seed=11)
assignA = bestA[1]
recovered = sum(1 for sid, letter in true_assign.items() if latin_alphabet[assignA[sid]] == letter)
decA = [latin_alphabet[assignA[s]] for s in A_ids[:300]]
trueA = bede_letters[:300]
results["controlA"] = {
    "solver_score_per_char_sample": round(bestA[0] / 9000, 3),
    "key_recovery": f"{recovered}/{len(true_assign)} cipher symbols mapped to their true letter",
    "decoded_snippet_SOLVER_OUTPUT": "".join(decA[:200]),
    "true_plaintext_snippet": "".join(trueA[:200]),
}
print("control A key recovery:", results["controlA"]["key_recovery"], "score/char:", results["controlA"]["solver_score_per_char_sample"])

# ---- solve Voynich against Latin ----
voy_ids_words, voy_syms = encode_symbols(voy_words)
voy_ids = [s for w in voy_ids_words for s in w]
bestV, _ = solve(voy_ids, latin_alphabet, latin_table, seed=13)
assignV = bestV[1]
decV = [latin_alphabet[assignV[s]] for s in voy_ids[:300]]
results["voynich_latin"] = {
    "solver_score_per_char_sample": round(bestV[0] / 9000, 3),
    "decoded_snippet_SOLVER_OUTPUT": "".join(decV[:200]),
}
print("voynich vs latin score/char:", results["voynich_latin"]["solver_score_per_char_sample"])

# ---- solve Voynich against medieval Italian ----
bestI, _ = solve(voy_ids, ital_alphabet, ital_table, seed=17)
assignI = bestI[1]
decI = [ital_alphabet[assignI[s]] for s in voy_ids[:300]]
results["voynich_italian"] = {
    "solver_score_per_char_sample": round(bestI[0] / 9000, 3),
    "decoded_snippet_SOLVER_OUTPUT": "".join(decI[:200]),
}
print("voynich vs italian score/char:", results["voynich_italian"]["solver_score_per_char_sample"])

# ---- reference scores: real text under its own model, and random-key baselines ----
def ref_score(word_lists, alphabet, table, n=9000):
    idx = {c: i for i, c in enumerate(alphabet)}
    stream = [idx[c] for ws in word_lists for w in ws for c in w if c in idx][:n]
    A = len(alphabet)
    tri = (np.array(stream[:-2]) * A + np.array(stream[1:-1])) * A + np.array(stream[2:])
    return round(float(table[tri].sum()) / n, 3)

results["reference_scores_per_char"] = {
    "real_latin_under_latin_model": ref_score([caesar], latin_alphabet, latin_table),
    "real_italian_under_italian_model": ref_score([dante], ital_alphabet, ital_table),
    "controlA_solved": results["controlA"]["solver_score_per_char_sample"],
    "voynich_best_latin": results["voynich_latin"]["solver_score_per_char_sample"],
    "voynich_best_italian": results["voynich_italian"]["solver_score_per_char_sample"],
}
# random assignment baseline on voynich
rng = random.Random(99)
rand_assign = np.array([rng.randrange(len(latin_alphabet)) for _ in range(max(voy_ids) + 1)])
results["reference_scores_per_char"]["voynich_random_key_latin"] = round(
    stream_score(voy_ids[:9000], rand_assign, latin_table, len(latin_alphabet)) / 9000, 3)

results["controlA_stats"] = {k: statsA[k] for k in ("H1_unigram_bits", "H2_cond_bigram_bits", "H3_cond_trigram_bits", "mean_word_len", "word_types", "hapax_rate", "adjacent_identical_word_rate")}
results["controlB_stats"] = {k: statsB[k] for k in ("H1_unigram_bits", "H2_cond_bigram_bits", "H3_cond_trigram_bits", "mean_word_len", "word_types", "hapax_rate", "adjacent_identical_word_rate")}

with open(OUT / "solver_results.json", "w") as f:
    json.dump(results, f, indent=1, ensure_ascii=False)
print(json.dumps(results["reference_scores_per_char"], indent=1))
print("wrote results/solver_results.json")
