#!/usr/bin/env python3
"""Review check, round 70. Writes nothing.
1. Rerun S0 and Sc on the full corpus with the published PairTest (300 perms instead of 2,000).
2. Power of W for line-edge words: within-line junctions right after the line-first word (k = 1) and
   right before the line-final word (k = n-1), sampled to the break count per page, scored like the
   break pairs. If edge words are attestable as within-line pairs, a running text would show W > 0 at
   the break; if not, break W = 0 is weak evidence.
3. Same for G (glyph MI) at those junctions."""
import os, sys, importlib.util, pathlib, collections
os.environ["OMP_NUM_THREADS"] = "1"
WT = pathlib.Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("es70", WT / "scripts70" / "701_edge_stripped.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
import numpy as np
voy = M.K.with_par(M.K.voynich())
brk = M.break_records(voy)
jun = M.junction_records(voy)
pfx, mrk = M.edge_sets("voynich")
for op in ("S0", "Sc"):
    bp = M.apply_op(brk, op, pfx, mrk)
    att = M.attested_table(M.apply_op(jun, op, pfx, mrk))
    r = M.PairTest(bp, att).run(300, 7001)
    print(op, "break n", r["G"]["n"], {m: round(r[m]["z"], 2) for m in M.MEASURES})
# edge junctions (only from round-51 eligible-type lines: >= 3 words)
att = M.attested_table(M.apply_op(jun, 'S0', pfx, mrk))
need = collections.Counter(r[2] for r in brk)
for name, sel in (("k=1 (after line-first word)", lambda p, n: len(p) == 1 and len(n) >= 2),
                  ("k=n-1 (before line-final word)", lambda p, n: len(n) == 1 and len(p) >= 2),
                  ("interior (both sides >= 2 words)", lambda p, n: len(p) >= 2 and len(n) >= 2)):
    pool = collections.defaultdict(list)
    for r in jun:
        if sel(r[0], r[1]):
            pool[r[2]].append(M.apply_op([r], 'S0', pfx, mrk)[0] if M.apply_op([r], 'S0', pfx, mrk) else None)
    pool = {k: [x for x in v if x] for k, v in pool.items()}
    zs = {m: [] for m in M.MEASURES}
    for d in range(5):
        rng = np.random.default_rng(9100 + d)
        samp = []
        for pg, k in need.items():
            c = pool.get(pg, [])
            if c:
                samp += [c[i] for i in rng.choice(len(c), min(k, len(c)), replace=False)]
        rr = M.PairTest(samp, att).run(300, 9200 + d)
        for m in M.MEASURES:
            zs[m].append(rr[m]["z"])
    print(name, "n~", len(samp), {m: round(float(np.mean(zs[m])), 1) for m in M.MEASURES})
