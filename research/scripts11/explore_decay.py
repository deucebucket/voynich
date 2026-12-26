"""Exploration on GOLD slots, struct split -> dev split (no eval data): does a decaying
influence beyond the adjacent word exist, and at what rate?  (a) mutual information
between slots d apart inside a sentence; (b) shared-matrix kernel vs a two-matrix kernel
(adjacent matrix + a separate 'far' matrix with geometric weights)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from rolecons import blind, structure
from rolecons.slots import K

def mi(z, sent, d):
    a, b = z[:-d], z[d:]
    ok = sent[:-d] == sent[d:]
    c = np.bincount(a[ok] * K + b[ok], minlength=K * K).reshape(K, K).astype(float)
    p = c / c.sum(); px = p.sum(1, keepdims=True); py = p.sum(0, keepdims=True)
    nz = p > 0
    return float((p[nz] * np.log2(p[nz] / (px @ py)[nz])).sum())

for name in sys.argv[1:]:
    s = blind.load(name, "struct"); d = blind.load(name, "dev")
    zs, zd = structure.gold_slots_for_structure(s["slot"]), structure.gold_slots_for_structure(d["slot"])
    m = [mi(zs, s["sent"], k) for k in range(1, 11)]
    print(name, "MI by distance (bits):", np.round(m, 4), "ratios", np.round(np.array(m[1:]) / np.array(m[:-1]), 2))
