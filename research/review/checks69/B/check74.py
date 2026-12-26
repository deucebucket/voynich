#!/usr/bin/env python3
"""Review check, round 74. Builds a sandbox in the scratchpad so that lm44 / common74 caches are
written there, never under results*/. Usage: python3 check74.py SANDBOX_DIR"""
import os, sys, shutil, pathlib, collections
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
WT = pathlib.Path(__file__).resolve().parents[3]
SB = pathlib.Path(sys.argv[1]); SB.mkdir(parents=True, exist_ok=True)
for d in ("scripts10", "scripts23", "scripts70", "scripts53", "scripts51", "scripts37", "scripts15", "scripts15b", "data10", "data15", "ledger", "data"):
    if not (SB / d).exists() and (WT / d).exists():
        os.symlink(WT / d, SB / d)
for d, f in (("scripts44", "lm44.py"), ("scripts74", "common74.py"), ("scripts74", "743_carving.py")):
    (SB / d).mkdir(exist_ok=True); shutil.copy(WT / d / f, SB / d / f)
sys.path.insert(0, str(SB / "scripts74"))
import common74 as K
import numpy as np
C = K.c44()
for n in ("voynich", "latin_bede"):
    s = K.f1_summary(C[n]); print(n, "F1 10-fold mean %.4f fold0 %.4f" % (s["f1"], s["f1_fold0"]))
# Part B: edge sets + h2 raw/core
I, F, info = K.edge_sets(C["voynich"]); print("I", I, "F", F)
core = K.strip(C["voynich"], I, F)
print("h2_cat raw %.3f core %.3f; h2_in raw %.3f core %.3f" % (K.h2_cat(C["voynich"]), K.h2_cat(core), K.h2_in(C["voynich"]), K.h2_in(core)))
# h2_in restricted to the same pair population: within-core pairs of words that were NOT stripped at all
# vs edge-involving pairs in the raw words
edge_pairs, mid_pairs = collections.Counter(), collections.Counter()
for w in C["voynich"]:
    for j, (a, b) in enumerate(zip(w[:-1], w[1:])):
        e = (j == 0 and w[0] in I) or (j == len(w) - 2 and w[-1] in F)
        (edge_pairs if e else mid_pairs)[(a, b)] += 1
def hc(pc):
    cc = collections.Counter()
    for (a, _), v in pc.items(): cc[a] += v
    return K.L._H_counts(list(pc.values())) - K.L._H_counts(list(cc.values())), sum(pc.values())
print("H(next|prev) over edge-involving pairs %.3f (n=%d); over interior pairs %.3f (n=%d)" % (*hc(edge_pairs), *hc(mid_pairs)))
# Part C: pages and token counts per transliteration; final-unit invariance across carvings
import importlib.util
spec = importlib.util.spec_from_file_location("c743", str(SB / "scripts74" / "743_carving.py"))
c743 = importlib.util.module_from_spec(spec); spec.loader.exec_module(c743)
zl_pages = None
for k in c743.FILES:
    t = c743.transliteration_tokens(k)
    pg = {x["pg"] for x in t}
    if k == "ZL3b": zl_pages = pg
    print("translit %-13s pages %3d tokens %6d  pages shared with ZL3b %s" % (k, len(pg), len(t), len(pg & zl_pages) if zl_pages else "-"))
f1_fsg = K.f1_summary(c743.stream_words(c743.transliteration_tokens("FG2a_FSG")))["f1"]
print("FSG F1 10-fold %.4f" % f1_fsg)
words = [t["w"] for t in K.L.load_corpus("voynich_running", version="10b")]
fin = {c: [tuple(c743.carve(w, m))[-1:] for w in words] for c, m in c743.CARVINGS.items()}
base = fin["E0_round44"]
for c, f in fin.items():
    same = np.mean([a == b for a, b in zip(base, f)])
    print("carving %-12s final unit identical to E0 in %.3f of words" % (c, same))
