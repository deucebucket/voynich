#!/usr/bin/env python3
"""Round 39 part 3: f57v quadrants (issue #182). See scripts39/PREREG39_WHEELS.md.
A: ring-3 repeat starts vs the 4 figure angles / quarter boundaries (rotation null).
B: f -> p change lines (junctions R2|R3 and R4|R1) vs figure boundaries.
C: per-slot skeleton scores for splits {R1,R2|R3,R4}, {R1,R3|R2,R4}, {R1,R4|R2,R3}.
Writes results39/f57v_quadrants.json and results39/f57v_slot_splits.json. numpy, scipy, opencv."""
import json, pathlib, itertools, sys
import numpy as np, cv2
from scipy import ndimage as ndi
BASE = pathlib.Path(__file__).resolve().parent.parent
R26 = BASE/'results26/f57v_symbols'
OUT = BASE/'results39'
MARK = json.load(open(OUT/'f57v_quadrants_marks.json'))['figures']
P = json.load(open(R26/'positions.json'))['positions']
RING = [p for p in P if p['ring_line'] == 'f57v.3']
SEQ = json.load(open(R26/'positions.json'))['seq']
def cd(a, b): return abs((a-b+180) % 360-180)
def nearest(a, S): return min(cd(a, s) for s in S)

fig = sorted(MARK.values())
bnd = [((fig[i]+((fig[(i+1) % 4]-fig[i]) % 360)/2)) % 360 for i in range(4)]
ang = {(p['repeat'], p['seq_index']): p['angle_deg'] for p in RING}
starts = [ang[(r, 0)] for r in (1, 2, 3, 4)]
ends = [ang[(r, 17)] for r in (1, 2, 3, 4)]
mids = [ang[(r, 8)] for r in (1, 2, 3, 4)]
def circ_mid(a, b): return (a+((b-a) % 360)/2) % 360
spans = [circ_mid(starts[i], ends[i]) for i in range(4)]
junc = {'R1|R2': circ_mid(ends[0], starts[1]), 'R2|R3': circ_mid(ends[1], starts[2]), 'R3|R4': circ_mid(ends[2], starts[3]), 'R4|R1': circ_mid(ends[3], starts[0])}
fp_lines = [junc['R2|R3'], junc['R4|R1']]

def stat_mean(angles, S): return float(np.mean([nearest(a, S) for a in angles]))
OFF = np.arange(0, 360, 0.1)
def rot_null(angles, S):
    return np.array([stat_mean([(a+o) % 360 for a in angles], S) for o in OFF])
res = dict(figure_angles=dict(MARK), figure_sorted=fig, boundaries=[round(b, 1) for b in bnd], starts=starts, ends=ends,
           slot9_angles=mids, repeat_centres=[round(x, 1) for x in spans], junctions={k: round(v, 1) for k, v in junc.items()})
tests = {}
for name, angles in (('starts_vs_figures', starts), ('starts_vs_boundaries', starts), ('ends_vs_boundaries', ends), ('repeat_centres_vs_figures', spans),
                     ('fp_lines_vs_boundaries', fp_lines), ('fp_lines_vs_figures', fp_lines), ('all4_junctions_vs_boundaries', list(junc.values()))):
    S = bnd if 'boundar' in name else fig
    obs = stat_mean(angles, S); nul = rot_null(angles, S)
    tests[name] = dict(observed_mean_deg=round(obs, 2), null_mean=round(float(nul.mean()), 2), null_sd=round(float(nul.std()), 2),
                       p_le=round(float((nul <= obs+1e-9).mean()), 4), per_angle=[round(nearest(a, S), 1) for a in angles])
res['tests'] = tests
# sensitivity to figure marks: jitter each mark by N(0, 8 deg)
rng = np.random.default_rng(39)
cnt = 0; vals = []
for _ in range(2000):
    f2 = sorted([(f+rng.normal(0, 8)) % 360 for f in fig])
    b2 = [((f2[i]+((f2[(i+1) % 4]-f2[i]) % 360)/2)) % 360 for i in range(4)]
    v = stat_mean(starts, b2); vals.append(v)
res['jitter8deg_starts_vs_boundaries'] = dict(mean=round(float(np.mean(vals)), 2), p95=round(float(np.percentile(vals, 95)), 2))
res['p_value_note'] = 'p_le = fraction of 3600 rigid rotations of the observed angle set (0.1 deg grid) with mean nearest distance <= observed'
json.dump(res, open(OUT/'f57v_quadrants.json', 'w'), indent=1)
print(json.dumps(res, indent=1))

# ------------- C: slot splits -------------
if '--no-splits' in sys.argv: sys.exit(0)
Z = np.load(R26/'crops.npz')
def zs_thin(b):
    b = np.pad(b.astype(np.uint8), 1)
    while True:
        ch = 0
        for step in (0, 1):
            P2, P3, P4, P5, P6, P7, P8, P9 = (np.roll(b, s, (0, 1)) for s in [(1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1)])
            Bn = P2+P3+P4+P5+P6+P7+P8+P9
            seq = [P2, P3, P4, P5, P6, P7, P8, P9, P2]
            A = sum(((seq[i] == 0) & (seq[i+1] == 1)).astype(np.uint8) for i in range(8))
            c1 = (P2*P4*P6 == 0) if step == 0 else (P2*P4*P8 == 0)
            c2 = (P4*P6*P8 == 0) if step == 0 else (P2*P6*P8 == 0)
            rm = (b == 1) & (Bn >= 2) & (Bn <= 6) & (A == 1) & c1 & c2
            if rm.any(): b[rm] = 0; ch = 1
        if not ch: break
    return b[1:-1, 1:-1]
def clean(mc):
    m = cv2.morphologyEx(mc, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    k = np.zeros_like(m)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= 25: k[lab == i] = 1
    return k
CAN = 256
SH = np.array([(dx, dy) for dy in range(-10, 11, 2) for dx in range(-10, 11, 2)], int)
def raster(pc):
    r = np.zeros((CAN, CAN), np.uint8)
    xy = np.round(pc+CAN//2).astype(int)
    ok = (xy[:, 0] >= 0) & (xy[:, 0] < CAN) & (xy[:, 1] >= 0) & (xy[:, 1] < CAN)
    r[xy[ok, 1], xy[ok, 0]] = 1; return r
def chamfer(A, dtB, B, dtA):
    ia = np.clip(np.round(A+CAN//2).astype(int)[:, None, :]+SH[None], 0, CAN-1)
    ib = np.clip(np.round(B+CAN//2).astype(int)[:, None, :]-SH[None], 0, CAN-1)
    s1 = dtB[ia[..., 1], ia[..., 0]].mean(0); s2 = dtA[ib[..., 1], ib[..., 0]].mean(0)
    return float(np.min(0.5*(s1+s2)))
D = {}
for p in RING:
    m = clean(Z[p['id']+'|m']); sk = zs_thin(m)
    ys, xs = np.nonzero(sk)
    pts = np.stack([xs, ys], 1).astype(float) if len(xs) else np.zeros((1, 2))
    ptc = pts-pts.mean(0)
    D[(p['repeat'], p['seq_index'])] = (ptc, ndi.distance_transform_edt(raster(ptc) == 0), len(xs))
def dist(a, b):
    A, dA, _ = D[a]; B, dB, _ = D[b]; return chamfer(A, dB, B, dA)
SPL = {'12|34': ((1, 2), (3, 4)), '13|24': ((1, 3), (2, 4)), '14|23': ((1, 4), (2, 3))}
slots = []
for s in range(18):
    d = {(i, j): dist((i, s), (j, s)) for i, j in itertools.combinations((1, 2, 3, 4), 2)}
    row = dict(slot=s+1, code=SEQ[s], skeleton_px=[D[(r, s)][2] for r in (1, 2, 3, 4)], pair_dist={f'{i}{j}': round(v, 2) for (i, j), v in d.items()})
    for nm, (A, B) in SPL.items():
        within = np.mean([d[tuple(sorted(A))], d[tuple(sorted(B))]])
        cross = np.mean([d[tuple(sorted((a, b)))] for a in A for b in B])
        row['score_'+nm] = round(float(within/cross), 3)
    best = min(SPL, key=lambda k: row['score_'+k]); row['best_split'] = best
    row['flag_12|34'] = bool(best == '12|34' and row['score_12|34'] < 0.7)
    slots.append(row)
best_counts = {k: sum(r['best_split'] == k for r in slots) for k in SPL}
flag_counts = {k: sum((r['best_split'] == k and r['score_'+k] < 0.7) for r in slots) for k in SPL}
json.dump(dict(slots=slots, best_split_counts=best_counts, flagged_counts=flag_counts, expected_best_each=6.0), open(OUT/'f57v_slot_splits.json', 'w'), indent=1)
print('best split counts', best_counts, 'flagged (<0.7)', flag_counts)
for r in slots: print(r['slot'], r['code'], r['score_12|34'], r['score_13|24'], r['score_14|23'], r['best_split'], r['flag_12|34'])
