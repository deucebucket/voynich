#!/usr/bin/env python3
"""Review check, round 49. Writes nothing under results*/.
1) reproduce Voynich nwce ratio (orig) and best-E ratio (paragraph key 31270645)
2) position-preserving within-page null: how much of the 0.971 is line position?
3) weak-regime positive control: encipher Voynich itself (structure 0.029) by page columnar
   key length 5 and 7 and run the round-49 search (does it recover the key?)."""
import os, sys, pathlib, random
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[v]="1"
import numpy as np
BASE = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(BASE/"scripts49"))
import common49 as M
L = M.L
V = M.voynich()
C = M.Corpus(V)
nm_mean = 4.5300  # reported null mean (results49/voynich_null_means.json)
import json
nm = json.load(open(BASE/"results49"/"voynich_null_means.json"))
den = nm["nwce_null_mean"]
print("orig nwce ratio", C.nwce()/den)
p = M.columnar_perm(C, "paragraph", [3,1,2,7,0,6,4,5])
print("best E ratio", C.nwce(p)/den)
# 2) position-preserving shuffle within page: slots line-first / line-last / interior
def pos_shuffle(tokens, seed):
    rng = random.Random(seed)
    out = [dict(t) for t in tokens]
    pages = L.groups(tokens, "pg")
    for pg in pages:
        cls = {"f":[], "l":[], "m":[]}
        for i in pg:
            t = tokens[i]
            k = "f" if t["li"] else ("l" if t["lf"] else "m")
            cls[k].append(i)
        for k, idx in cls.items():
            src = idx[:]; rng.shuffle(src)
            for a, b in zip(idx, src):
                out[a]["w"] = tokens[b]["w"]; out[a]["u"] = tokens[b]["u"]
    return out
real = L.next_word_cond_entropy(V)
vals = [L.next_word_cond_entropy(pos_shuffle(V, s)) for s in range(30)]
print("nwce real", real, "plain-shuffle mean", den)
print("pos-preserving null mean %.4f sd %.4f ratio %.4f z %.1f" % (np.mean(vals), np.std(vals, ddof=1), real/np.mean(vals), (real-np.mean(vals))/np.std(vals, ddof=1)))
print("share of the shuffle gap explained by line position: %.2f" % ((den-np.mean(vals))/(den-real)))
# 3) weak-regime PC
for n in (5, 7):
    for s in range(3):
        key = list(range(n)); random.Random(f"rev49|{n}|{s}").shuffle(key)
        Cc = M.Corpus(C.apply(M.inverse(M.columnar_perm(C, "page", key))))
        r = M.columnar_search(Cc, 77 + s)
        print("weak PC n=%d seed=%d true=%s best=%s %s ok=%s cipher ratio %.4f best ratio %.4f" % (
            n, s, key, r["best"], r["best_key"], r["best"] == f"page|{n}" and r["best_key"] == key,
            Cc.nwce()/den, r["best_nwce"]/den))
