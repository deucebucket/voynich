#!/usr/bin/env python3
"""Step 3 (corrected): bijective substitution solver.

Fix vs 03: assignments are PERMUTATIONS (swap moves), scored with quadgram
log-probabilities, optimized on one sample and EVALUATED on a held-out sample.
Control A (Bede + known substitution) must come back ~fully recovered or the
whole test is void.
Voynich cipher alphabet = the N most frequent glyphs (N = plaintext alphabet
size); rarer glyphs are dropped from the scored stream and coverage is reported.
"""
import json, math, random, pathlib, sys, collections
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

random.seed(4242)
DATA = pathlib.Path(__file__).resolve().parent.parent / "data"
OUT = pathlib.Path(__file__).resolve().parent.parent / "results"

corpus = json.load(open(DATA / "corpus.json"))
voy_words = [r["glyphs"] for r in corpus]
voy_stream = [g for w in voy_words for g in w]
bede = json.load(open(DATA / "bede_words.json"))
caesar = json.load(open(DATA / "caesar_words.json"))
dante = json.load(open(DATA / "dante_words.json"))

latin_alphabet = sorted(set(c for w in bede for c in w) | set(c for w in caesar for c in w))
ital_alphabet = sorted(set(c for w in dante for c in w))

def quad_table(word_lists, alphabet):
    idx = {c: i for i, c in enumerate(alphabet)}
    A = len(alphabet)
    counts = np.full(A ** 4, 0.05)
    for ws in word_lists:
        s = np.array([idx[c] for w in ws for c in w if c in idx], dtype=np.int64)
        q = ((s[:-3] * A + s[1:-2]) * A + s[2:-1]) * A + s[3:]
        np.add.at(counts, q, 1.0)
    # conditional log P(d | a,b,c)
    c3 = counts.reshape(A, A, A, A).sum(axis=3, keepdims=True)
    return np.log((counts.reshape(A, A, A, A) / c3).reshape(-1)), idx

latin_tab, latin_idx = quad_table([caesar, bede], latin_alphabet)
ital_tab, ital_idx = quad_table([dante], ital_alphabet)

def freq_order(word_lists, idx):
    c = collections.Counter(c for ws in word_lists for w in ws for c in w if c in idx)
    return [idx[c] for c, _ in c.most_common()]

latin_freq_order = freq_order([caesar, bede], latin_idx)
ital_freq_order = freq_order([dante], ital_idx)

def qscore(ids_arr, assign, table, A):
    dec = assign[ids_arr]
    if len(dec) < 4:
        return -1e18
    q = ((dec[:-3] * A + dec[1:-2]) * A + dec[2:-1]) * A + dec[3:]
    return float(table[q].sum())

def solve_bijective(ids, alphabet, table, opt_slice, eval_slice, lang_freq_order, rounds=14, seed=3):
    """Greedy hill-climbing with basin hopping (v3; annealing kept destroying the
    frequency-matched start, greedy alone recovered the control key 22/24 in tests).
    Start: frequency-matched. Then perturb best by a few swaps and re-climb."""
    rng = random.Random(seed)
    A = len(alphabet)
    opt = np.asarray(ids[opt_slice], dtype=np.int64)
    ev = np.asarray(ids[eval_slice], dtype=np.int64)
    n = len(opt)
    freq = collections.Counter(ids[opt_slice])
    syms_by_freq = sorted(range(A), key=lambda s: -freq.get(s, 0))
    base = np.zeros(A, dtype=np.int64)
    for rank, s in enumerate(syms_by_freq):
        base[s] = lang_freq_order[rank]

    def greedy(assign):
        cur = qscore(opt, assign, table, A) / n
        stale = 0
        while stale < 4000:
            i, j = rng.randrange(A), rng.randrange(A)
            if i == j:
                continue
            assign[i], assign[j] = assign[j], assign[i]
            sc = qscore(opt, assign, table, A) / n
            if sc > cur:
                cur = sc; stale = 0
            else:
                assign[i], assign[j] = assign[j], assign[i]
                stale += 1
        return cur

    best_assign = base.copy()
    best_score = greedy(best_assign)
    for r in range(rounds):
        cand = best_assign.copy()
        for _ in range(rng.randrange(2, 7)):
            i, j = rng.randrange(A), rng.randrange(A)
            cand[i], cand[j] = cand[j], cand[i]
        sc = greedy(cand)
        if sc > best_score:
            best_score, best_assign = sc, cand
    ev_score = qscore(ev, best_assign, table, A)
    return ev_score, best_assign, best_score  # (held-out total, assign, opt per-char)

OPT = slice(0, 9000)
EVAL = slice(30000, 39000)
NE = 9000

# ---------- control A: Bede substitution, bijection ----------
bede_chunk, n = [], 0
for w in bede:
    bede_chunk.append(list(w)); n += len(w)
    if n >= len(voy_stream): break
bede_letters = [c for w in bede_chunk for c in w]
perm = latin_alphabet[:]
random.Random(77).shuffle(perm)
enc = {c: i for i, c in enumerate(perm)}          # letter -> cipher id
true_assign = np.zeros(len(latin_alphabet), dtype=np.int64)
for c, i in enc.items():
    true_assign[i] = latin_idx[c]
controlA_ids = [enc[c] for c in bede_letters]
evA, assignA, optA = solve_bijective(controlA_ids, latin_alphabet, latin_tab, OPT, EVAL, latin_freq_order, seed=5)
recovered = int(sum(1 for i in range(len(latin_alphabet)) if assignA[i] == true_assign[i]))
decA = "".join(latin_alphabet[assignA[s]] for s in controlA_ids[:240])
print(f"CONTROL A: key recovery {recovered}/{len(latin_alphabet)}, held-out score/char {evA/NE:.3f}")
print("decoded:", decA[:160])
print("true   :", "".join(bede_letters[:160]))

# ---------- Voynich vs Latin ----------
def top_glyph_ids(alphabet_size):
    freq = collections.Counter(voy_stream)
    top = [g for g, _ in freq.most_common(alphabet_size)]
    cov = sum(freq[g] for g in top) / len(voy_stream)
    gid = {g: i for i, g in enumerate(top)}
    ids = [gid[g] for g in voy_stream if g in gid]
    return ids, cov

voy_ids_L, covL = top_glyph_ids(len(latin_alphabet))
evL, assignL, optL = solve_bijective(voy_ids_L, latin_alphabet, latin_tab, OPT, EVAL, latin_freq_order, seed=6)
decL = "".join(latin_alphabet[assignL[s]] for s in voy_ids_L[:240])
print(f"VOYNICH vs LATIN: glyph coverage {covL:.3f}, held-out score/char {evL/NE:.3f}")
print("solver output:", decL[:160])

# ---------- Voynich vs Italian ----------
voy_ids_I, covI = top_glyph_ids(len(ital_alphabet))
evI, assignI, optI = solve_bijective(voy_ids_I, ital_alphabet, ital_tab, OPT, EVAL, ital_freq_order, seed=7)
decI = "".join(ital_alphabet[assignI[s]] for s in voy_ids_I[:240])
print(f"VOYNICH vs ITALIAN: glyph coverage {covI:.3f}, held-out score/char {evI/NE:.3f}")
print("solver output:", decI[:160])

# ---------- references on the same held-out footing ----------
def ref_heldout(word_lists, alphabet, table, idx):
    s = [idx[c] for ws in word_lists for w in ws for c in w if c in idx]
    ev = s[30000:39000]
    A = len(alphabet)
    q = ((np.array(ev[:-3]) * A + np.array(ev[1:-2])) * A + np.array(ev[2:-1])) * A + np.array(ev[3:])
    return round(float(table[q].sum()) / len(ev), 3)

res = {
    "method": "bijective simulated annealing, quadgram conditional logprob, optimize chars 0-9000, evaluate held-out chars 30000-39000",
    "controlA_bede_substitution": {
        "key_recovery": f"{recovered}/{len(latin_alphabet)}",
        "heldout_score_per_char": round(evA / NE, 3),
        "decoded_snippet_SOLVER_OUTPUT": decA[:200],
        "true_plaintext_snippet": "".join(bede_letters[:200]),
    },
    "voynich_vs_latin": {
        "glyph_coverage": round(covL, 4),
        "heldout_score_per_char": round(evL / NE, 3),
        "decoded_snippet_SOLVER_OUTPUT": decL[:200],
    },
    "voynich_vs_italian": {
        "glyph_coverage": round(covI, 4),
        "heldout_score_per_char": round(evI / NE, 3),
        "decoded_snippet_SOLVER_OUTPUT": decI[:200],
    },
    "reference_heldout_scores_per_char": {
        "real_latin_under_latin_model": ref_heldout([caesar], latin_alphabet, latin_tab, latin_idx),
        "real_italian_under_italian_model": ref_heldout([dante], ital_alphabet, ital_tab, ital_idx),
    },
}
# carry over control stats from the earlier run
old = json.load(open(OUT / "solver_results.json"))
res["controlA_stats"] = old["controlA_stats"]
res["controlB_wordshuffled_stats"] = old["controlB_stats"]
with open(OUT / "solver_results.json", "w") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print(json.dumps(res["reference_heldout_scores_per_char"], indent=1))
print("wrote results/solver_results.json")
