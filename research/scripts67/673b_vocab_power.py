#!/usr/bin/env python3
"""Round 67 Test 2, EXPLORATORY (not preregistered): power of V1-V4 with a per-occurrence plant.

The preregistered plant (4 fixed variants per type) makes each variant frequent, so it cannot raise
unique/rare-word shares (its positive control failed, see REPORT67).  Here every replaced occurrence
gets its own fresh one-unit variant (never seen before in the corpus), modelling a writer who spells
a sensitive word differently each time.  Two strengths: all occurrences of the 30 chosen types, and
25% of them.  30 seeds each (6800-6829), 2,000 permutation draws.

  python3 673b_vocab_power.py -> results67/vocab_power.json
"""
import collections
import importlib.util
import json
import random
import sys

import numpy as np

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import lib67 as G  # noqa: E402

spec = importlib.util.spec_from_file_location("v67", G.BASE / "scripts67" / "673_vocab.py")
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
L = V.L


def plant_fresh(all_words, ranges, S, seed, alphabet, frac, types=None):
    rng = random.Random(seed)
    freq = collections.Counter(all_words)
    vocab = set(freq)
    if types is None:
        ranked = [w for w, _ in freq.most_common()]
        types = rng.sample(ranked[19:200], 30)
    ts = set(types)
    words = list(all_words)
    n_rep = n_S = 0
    for idxs, s in zip(ranges, S):
        if not s:
            continue
        n_S += len(idxs)
        for i in idxs:
            w = words[i]
            if w in ts and rng.random() < frac:
                for _ in range(200):
                    j = rng.randrange(len(w))
                    v = w[:j] + (rng.choice(alphabet),) + w[j + 1:]
                    if v not in vocab:
                        break
                vocab.add(v)
                words[i] = v
                n_rep += 1
    return words, n_rep / max(1, n_S)


def run(all_words, ranges, S, alphabet, types=None):
    out = {}
    for label, frac in (("all_occurrences", 1.0), ("quarter_occurrences", 0.25)):
        zs, ps, sh = collections.defaultdict(list), collections.defaultdict(list), []
        for s in range(6800, 6830):
            pw, share = plant_fresh(all_words, ranges, S, s, alphabet, frac, types)
            r = V.test_all([[pw[i] for i in rr] for rr in ranges], S, V.Lex(pw), n=2000, seed=s)
            sh.append(share)
            for m in V.MEAS:
                zs[m].append(r[m]["z"] if r[m]["z"] is not None else 0.0)
                ps[m].append(r[m]["p"])
        out[label] = {"replaced_share_of_S_tokens": float(np.mean(sh)),
                      "median_z": {m: float(np.median(zs[m])) for m in V.MEAS},
                      "n_p01": {m: int(sum(p < 0.01 for p in ps[m])) for m in V.MEAS}}
    return out


def main():
    res = {}
    vt = L.load_corpus("voynich_running", version="10b")
    allw = [tuple(t["u"]) for t in vt]
    pg, sel, S = V.voynich_pages(vt)
    index = {}
    for i, t in enumerate(vt):
        index.setdefault(t["pg"], []).append(i)
    ranges = [index[p] for p in sel]
    top20 = [g for g, _ in collections.Counter(g for w in allw for g in w).most_common(20)]
    res["voynich"] = run(allw, ranges, S, top20)
    print("voynich", res["voynich"], flush=True)
    bt = L.load_corpus("latin_bede", version="10b")
    bw = [tuple(t["u"]) for t in bt]
    sizes = [len(r) for r in ranges]
    _, branges = V.natural_blocks(bw, sizes, 0)
    ltop = [g for g, _ in collections.Counter(g for w in bw for g in w).most_common(20)]
    res["latin_bede"] = run(bw, branges, S, ltop)
    print("bede", res["latin_bede"], flush=True)
    sw, chunks, sS, _ = V.salmon()
    res["salmon_list"] = run(sw, chunks, sS, list("abcdefghijklmnopqrstuvwxyz"), [tuple(x) for x in V.SALMON_LIST])
    print("salmon", res["salmon_list"], flush=True)
    json.dump(res, open(G.RES / "vocab_power.json", "w"), indent=1)


if __name__ == "__main__":
    main()
