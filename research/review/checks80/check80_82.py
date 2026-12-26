#!/usr/bin/env python3
"""Review 3 spot check, rounds 80 and 82 (1 thread, 60 null seeds instead of 200).
80: Voynich full LEX/ED1/RHY lag-1,2 z against the position-stratified page null.
    Extra: raw obs/null ratios by lag (z shrinks with pair count, the ratio does not).
82: DIR (share of one-edit lag-1 pairs whose later form is the rarer), no null needed.
"""
import os, sys, pathlib, json
os.environ["OMP_NUM_THREADS"] = "1"
BASE = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "scripts80")); sys.path.insert(0, str(BASE / "scripts82"))
import common80 as C
sys.path.insert(0, str(BASE / "scripts10"))
import lib10 as L
voy = C.add_bifolia(C.lines_from_tokens(L.load_corpus("voynich_running", version="10b")), C.voynich_bifolia())
r = C.analyze(voy, "pg", True, n_null=60, seed=8001)
out = {"n_lines": r["n_lines"], "pairs": r["pairs"][:4]}
for m in ("LEX", "ED1", "RHY", "FST"):
    pr = r["measures"][m]["profile"]
    out[m] = [{"k": p["k"], "z": round(p["z"], 2), "ratio": round(p["obs"] / p["null"], 3) if p["null"] else None} for p in pr[:4]]
    out[m + "_NM_z"] = round(r["measures"][m]["stats"]["NM"]["z"], 2)
import common82 as C2, collections
freq = collections.Counter(tuple(w) for l in voy for w in l["words"])
stop = {w for w, _ in freq.most_common(10)}
try:
    dc = C2.direction_counts(voy, freq, stop)
    out["dir_counts_type"] = str(type(dc))
    if isinstance(dc, dict):
        later = sum(v[0] for v in dc.values()); earlier = sum(v[1] for v in dc.values())
    else:
        later, earlier = dc[0], dc[1]
    out["DIR"] = {"later_rarer": int(later), "earlier_rarer": int(earlier), "share": round(later / (later + earlier), 4)}
except Exception as e:
    out["DIR_error"] = repr(e)
print(json.dumps(out, indent=1))
