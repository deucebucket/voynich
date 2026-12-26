#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 26 / issue #181 analysis: contact sheets, repeat consistency, decomposition of rare symbols.

Reads results26/f57v_symbols/positions.json + crops.npz (from f57v_symbols_extract.py). Descriptive only.
Needs numpy, scipy, opencv. Writes sheet.png, sheet_phone.png, overlays.png, consistency.json,
decomposition.json into results26/f57v_symbols/.
"""
import json, pathlib, itertools, sys
import numpy as np, cv2
from scipy import ndimage as ndi
BASE = pathlib.Path(__file__).resolve().parent.parent
OUT = BASE/'results26/f57v_symbols'
SEQ = "o l d r v x k m f @169 v t r @170 @171 y c @172".split()
RARE = ['@169', '@170', '@171', '@172', 'v', 'x', 'm']
N_SEEDS = 1000
CAN = 256

P = json.load(open(OUT/'positions.json'))['positions']
Z = np.load(OUT/'crops.npz')
for d in P:
    d['g'] = Z[d['id']+'|g']; d['m'] = Z[d['id']+'|m']
RING = [d for d in P if d['ring_line'] == 'f57v.3']
EXTRA = [d for d in P if d['ring_line'] != 'f57v.3']

# ---------------- skeleton (Zhang-Suen) ----------------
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

for d in P:
    d['clean'] = clean(d['m']); d['sk'] = zs_thin(d['clean'])
    ys, xs = np.nonzero(d['sk'])
    d['pts'] = np.stack([xs, ys], 1).astype(float) if len(xs) else np.zeros((1, 2))
    d['ptc'] = d['pts']-d['pts'].mean(0)              # centred skeleton points (x, y)
    d['code'] = d['code']
    d['label'] = d['code'] if d['ring_line'] != 'f57v.3' else d['code']
    d['skarea'] = len(xs)

# ---------------- contact sheets ----------------
def render(d, cell, cap=True):
    g = d['g'].astype(np.float32)
    lo, hi = np.percentile(g, 1), np.percentile(g, 92)
    im = np.clip((g-lo)/max(hi-lo, 1), 0, 1)
    h, w = im.shape; s = (cell-12)/max(h, w)
    im = cv2.resize(im, (max(1, int(w*s)), max(1, int(h*s))), interpolation=cv2.INTER_CUBIC)
    c = np.ones((cell, cell), np.float32); y0 = (cell-im.shape[0])//2; x0 = (cell-im.shape[1])//2
    c[y0:y0+im.shape[0], x0:x0+im.shape[1]] = im
    c = (np.clip(c, 0, 1)*255).astype(np.uint8); c = cv2.cvtColor(c, cv2.COLOR_GRAY2BGR)
    cv2.rectangle(c, (0, 0), (cell-1, cell-1), (200, 200, 200), 1)
    if cap: cv2.putText(c, f"{w-2*4}x{h-2*4}px", (3, cell-4), cv2.FONT_HERSHEY_SIMPLEX, cell/330, (120, 120, 120), 1)
    return c

def lab(txt, w, h, scale=0.7, bold=1):
    c = np.full((h, w, 3), 255, np.uint8)
    cv2.putText(c, txt, (4, h//2+6), cv2.FONT_HERSHEY_SIMPLEX, scale, (0, 0, 0), bold)
    return c

def by_pos(sid, rep): return next(d for d in RING if d['seq_index'] == sid and d['repeat'] == rep)
def names(i): return f"{i+1}. {SEQ[i]}"
def sheet(cell, blocks_side_by_side):
    LW = int(cell*0.9)
    def block(rows, title):
        out = [lab(title, LW+4*cell, 24, .5)]
        out.append(np.concatenate([np.full((24, LW, 3), 255, np.uint8)]+[lab(f'repeat {r}', cell, 24, .5) for r in range(1, 5)], 1))
        for kind, key, nm in rows:
            if kind == 'ring': cells = [render(by_pos(key, r), cell) for r in range(1, 5)]
            else: cells = [render(key[0], cell)]+[render(by_pos(key[1], r), cell) for r in range(1, 4)]
            out.append(np.concatenate([lab(nm, LW, cell, cell/150)]+cells, 1))
        return np.concatenate(out, 0)
    main = [('ring', i, names(i)) for i in range(len(SEQ))]
    extras_rows = []
    for d in EXTRA:
        sid = SEQ.index(d['code']) if d['code'] != 'v' else 4
        extras_rows.append(('extra', (d, sid), f"{d['code']} {d['ring_line']}"))
    ex = block_extra(extras_rows, cell, LW)
    if blocks_side_by_side:
        a = block(main[:9], 'ring 3 (f57v.3), positions 1-9'); b = block(main[9:], 'ring 3 (f57v.3), positions 10-18')
        H = max(a.shape[0], b.shape[0]); pad = lambda x: np.concatenate([x, np.full((H-x.shape[0], x.shape[1], 3), 255, np.uint8)], 0)
        top = np.concatenate([pad(a), np.full((H, 10, 3), 255, np.uint8), pad(b)], 1)
        W = top.shape[1]; ex = np.concatenate([ex, np.full((ex.shape[0], max(0, W-ex.shape[1]), 3), 255, np.uint8)], 1)
        return np.concatenate([top, ex], 0)
    return np.concatenate([block(main, 'ring 3 (f57v.3), 18-symbol sequence x 4 repeats'), ex], 0)

def block_extra(rows, cell, LW):
    out = [lab('other occurrences: first column = that occurrence, then ring-3 repeats 1-3 of the same symbol', LW+4*cell, 24, .45)]
    out.append(np.concatenate([np.full((24, LW, 3), 255, np.uint8)]+[lab(t, cell, 24, .45) for t in ('occurrence', 'ring-3 r1', 'ring-3 r2', 'ring-3 r3')], 1))
    for kind, (d, sid), nm in rows:
        cells = [render(d, cell)]+[render(by_pos(sid, r), cell) for r in range(1, 4)]
        out.append(np.concatenate([lab(nm, LW, cell, cell/150)]+cells, 1))
    return np.concatenate(out, 0)

cv2.imwrite(str(OUT/'sheet.png'), sheet(120, True))
cv2.imwrite(str(OUT/'sheet_phone.png'), sheet(230, False))

if '--sheet-only' in sys.argv: sys.exit(0)

# ---------------- chamfer machinery ----------------
def raster(pts_c, shift=(0, 0)):
    r = np.zeros((CAN, CAN), np.uint8)
    xy = np.round(pts_c+CAN//2+np.array(shift)).astype(int)
    ok = (xy[:, 0] >= 0) & (xy[:, 0] < CAN) & (xy[:, 1] >= 0) & (xy[:, 1] < CAN)
    r[xy[ok, 1], xy[ok, 0]] = 1
    return r
def dtmap(pts_c): return ndi.distance_transform_edt(raster(pts_c) == 0)
SH = np.array([(dx, dy) for dy in range(-10, 11, 2) for dx in range(-10, 11, 2)], float)

def chamfer(A, dtB, B, dtA):
    """symmetric mean nearest-skeleton distance (px) between centred point sets A,B, min over small shifts."""
    ia = np.round(A+CAN//2).astype(int)[:, None, :]+SH[None].astype(int)      # (nA, nS, 2)
    ib = np.round(B+CAN//2).astype(int)[:, None, :]-SH[None].astype(int)
    ia = np.clip(ia, 0, CAN-1); ib = np.clip(ib, 0, CAN-1)
    s1 = dtB[ia[..., 1], ia[..., 0]].mean(0); s2 = dtA[ib[..., 1], ib[..., 0]].mean(0)
    return float(np.min(0.5*(s1+s2)))

for d in P: d['dt'] = dtmap(d['ptc'])
def dist(a, b): return chamfer(a['ptc'], b['dt'], b['ptc'], a['dt'])

# ---------------- consistency across the 4 repeats ----------------
n = len(RING); D = np.zeros((n, n))
for i, j in itertools.combinations(range(n), 2): D[i, j] = D[j, i] = dist(RING[i], RING[j])
sid = np.array([d['seq_index'] for d in RING]); code = np.array([d['code'] for d in RING])
def mean_within(labels):
    vals = []
    for L in np.unique(labels):
        idx = np.where(labels == L)[0]
        vals += [D[i, j] for i, j in itertools.combinations(idx, 2)]
    return float(np.mean(vals))
cons = []
rng = np.random.default_rng(26181)
iu = np.triu_indices(n, 1)
diffpair = (code[iu[0]] != code[iu[1]])          # different glyph letters (v/v and r/r positions excluded from baseline)
base_all = float(D[iu][diffpair].mean())
for s in range(len(SEQ)):
    idx = np.where(sid == s)[0]
    w = np.mean([D[i, j] for i, j in itertools.combinations(idx, 2)])
    oth = np.where(code != code[idx[0]])[0]
    b = D[np.ix_(idx, oth)].mean()
    # null: random 4-subsets of the 68 crops that contain no repeated letter pair... (any 4 different positions)
    nulls = []
    for _ in range(N_SEEDS):
        pick = rng.choice(np.where(code != 'zz')[0], 4, replace=False)
        nulls.append(np.mean([D[i, j] for i, j in itertools.combinations(pick, 2)]))
    nulls = np.array(nulls)
    nn = np.mean([code[np.argmin(np.where(np.arange(n) == i, 1e9, D[i]))] == code[i] for i in idx])
    cons.append(dict(pos=s+1, code=SEQ[s], within=round(float(w), 2), vs_other_symbols=round(float(b), 2), ratio=round(float(w/b), 3),
                     null_mean=round(float(nulls.mean()), 2), null_sd=round(float(nulls.std()), 2), z=round(float((w-nulls.mean())/nulls.std()), 2),
                     nn_same_code=round(float(nn), 2)))
# overall + label-shuffle null (own shuffle: permute the 17 position labels among the 68 crops, >=30 seeds)
obs = mean_within(sid)
perm = []
for _ in range(N_SEEDS): perm.append(mean_within(rng.permutation(sid)))
perm = np.array(perm)
nn_all = float(np.mean([sid[np.argmin(np.where(np.arange(n) == i, 1e9, D[i]))] == sid[i] or code[np.argmin(np.where(np.arange(n) == i, 1e9, D[i]))] == code[i] for i in range(n)]))
vv = [dist(by_pos(4, r), by_pos(10, r2)) for r in range(1, 5) for r2 in range(1, 5)]
rr = [dist(by_pos(3, r), by_pos(12, r2)) for r in range(1, 5) for r2 in range(1, 5)]
overall = dict(mean_within=round(obs, 2), baseline_between_letters=round(base_all, 2), ratio=round(obs/base_all, 3), shuffle_mean=round(float(perm.mean()), 2),
               shuffle_sd=round(float(perm.std()), 2), z=round(float((obs-perm.mean())/perm.std()), 1), seeds=N_SEEDS, nn_same_letter=round(nn_all, 3),
               v_pos5_vs_pos11_mean=round(float(np.mean(vv)), 2), r_pos4_vs_pos13_mean=round(float(np.mean(rr)), 2))
json.dump(dict(per_symbol=cons, overall=overall), open(OUT/'consistency.json', 'w'), indent=1)

# ---------------- decomposition ----------------
codes = sorted(set(code), key=lambda c: SEQ.index(c))
medoid = {}
for c in codes:
    idx = np.where(code == c)[0]
    medoid[c] = RING[idx[np.argmin(D[np.ix_(idx, idx)].sum(1))]]

def stack(A, B, axis, target):
    """concatenate skeletons A,B along axis (1=vertical A above B, 0=horizontal A left of B), uniformly scaled to the target's extent."""
    a, b = A['ptc'], B['ptc']
    ext = lambda p, k: np.ptp(p[:, k])+1
    tk = np.ptp(target['ptc'][:, axis])+1
    s = tk/(ext(a, axis)+ext(b, axis)); s = float(np.clip(s, .3, 2.5))
    a, b = a*s, b*s
    ea, eb = ext(a, axis), ext(b, axis)
    a = a-np.array([a[:, 0].mean(), a[:, 1].mean()]); b = b-np.array([b[:, 0].mean(), b[:, 1].mean()])
    off = (ea+eb)/2
    if axis == 1: a = a+[0, -(off-ea/2)]; b = b+[0, (off-eb/2)]
    else: a = a+[-(off-ea/2), 0]; b = b+[(off-eb/2), 0]
    return a, b
def overlay_pair(A, B):
    a, b = A['ptc'], B['ptc']; dtA = dtmap(a); best = None
    for sh in SH:
        bb = b+sh*1.0
        s = 0.5*(dtA[np.clip(np.round(bb[:, 1]+CAN//2).astype(int), 0, CAN-1), np.clip(np.round(bb[:, 0]+CAN//2).astype(int), 0, CAN-1)].mean())
        # prefer arrangements where B sits on A's ink only moderately: keep the shift that makes the union most compact
        u = np.vstack([a, bb]); sc = np.linalg.norm(u.std(0))
        if best is None or sc < best[0]: best = (sc, sh)
    return a, b+best[1]
def score(comp, target):
    comp = comp-comp.mean(0)
    return chamfer(comp, target['dt'], target['ptc'], dtmap(comp))

def search(target, pool):
    res = []
    for c in pool:
        res.append(('single', (c,), score(medoid[c]['ptc'].copy(), target), (medoid[c]['ptc'].copy(),)))
    for c1, c2 in itertools.permutations(pool, 2):
        A, B = medoid[c1], medoid[c2]
        a, b = stack(A, B, 1, target); res.append(('stack-v', (c1, c2), score(np.vstack([a, b]), target), (a, b)))
        a, b = stack(A, B, 0, target); res.append(('stack-h', (c1, c2), score(np.vstack([a, b]), target), (a, b)))
    for c1, c2 in itertools.combinations(pool, 2):
        a, b = overlay_pair(medoid[c1], medoid[c2]); res.append(('overlay', (c1, c2), score(np.vstack([a, b]), target), (a, b)))
    return res

def target_runs(c):
    pool = [x for x in codes if x != c]
    out = []
    for r in range(1, 5):
        tg = next(d for d in RING if d['code'] == c and d['repeat'] == r and (c not in ('v', 'r') or d['seq_index'] in (4, 3)))
        out.append((tg, search(tg, pool)))
    return out

def summarise(c):
    runs = target_runs(c)
    keys = [(o, cs) for o, cs, _, _ in runs[0][1]]
    M = np.array([[x[2] for x in res] for _, res in runs])          # (4 repeats, ncand)
    mean = M.mean(0); order = np.argsort(mean)
    allsc = M.ravel()
    best = []
    for k in order[:3]:
        o, cs = keys[k]
        best.append(dict(op=o, members='+'.join(cs), mean_score_px=round(float(mean[k]), 2), per_repeat=[round(float(v), 2) for v in M[:, k]]))
    return dict(code=c, best=best, all_mean=round(float(mean.mean()), 2), all_sd=round(float(mean.std()), 2),
                z_best=round(float((mean[order[0]]-mean.mean())/mean.std()), 2), best_single=round(float(min(mean[i] for i, (o, _) in enumerate(keys) if o == 'single')), 2),
                n_cand=len(keys), runs=runs, order=order, keys=keys)

summ = {c: summarise(c) for c in RARE}
CONTROLS = ['o', 'l', 'd', 'k', 'f', 't', 'y', 'c']
ctrl = {c: summarise(c) for c in CONTROLS}
ctrl_best = np.array([s['best'][0]['mean_score_px'] for s in ctrl.values()])
rare_best = {c: summ[c]['best'][0]['mean_score_px'] for c in RARE}
dec = dict(
    rare={c: {k: v for k, v in summ[c].items() if k not in ('runs', 'order', 'keys')} for c in RARE},
    controls={c: {k: v for k, v in ctrl[c].items() if k not in ('runs', 'order', 'keys')} for c in CONTROLS},
    control_best_mean=round(float(ctrl_best.mean()), 2), control_best_sd=round(float(ctrl_best.std()), 2),
    rare_best_vs_controls={c: round(float((rare_best[c]-ctrl_best.mean())/ctrl_best.std()), 2) for c in RARE},
    notes='scores = symmetric mean skeleton distance in px (lower = closer); medoid skeleton per member symbol; candidates exclude the target letter')
# owner's specific observation (issue #181): @171 looks like l (loop-with-tail) and d ('8') combined
s = summ['@171']; M = np.array([[x[2] for x in res] for _, res in s['runs']]).mean(0); rank = {s['keys'][i]: int(r)+1 for r, i in enumerate(np.argsort(M))}
dec['owner_l_d_for_@171'] = {f'{o} {"+".join(cs)}': dict(mean_score_px=round(float(M[i]), 2), rank=rank[(o, cs)], of=len(M))
                               for i, (o, cs) in enumerate(s['keys']) if set(cs) == {'l', 'd'}}
json.dump(dec, open(OUT/'decomposition.json', 'w'), indent=1)

# ---------------- overlays.png ----------------
def draw_overlay(tgt, parts, cell=210):
    c = np.full((cell, cell, 3), 255, np.uint8)
    allp = np.vstack([tgt['ptc']]+list(parts)); s = (cell-30)/max(np.ptp(allp[:, 0]), np.ptp(allp[:, 1]), 1)
    def put(p, col, r=1):
        for x, y in p*s+cell/2: cv2.circle(c, (int(round(x)), int(round(y))), r, col, -1)
    cols = [(220, 120, 0), (0, 150, 0)]
    for p, col in zip(parts, cols): put(p, col, 2)
    put(tgt['ptc'], (0, 0, 230), 1)
    return c
tiles = []
hdr_h = 30
for c in RARE:
    s = summ[c]; runs = s['runs']; row = []
    # show the repeat whose best candidate scores best; use rank-1..3 candidates of mean ranking
    for rank in range(3):
        k = s['order'][rank]; o, cs = s['keys'][k]
        r_best = int(np.argmin([run[1][k][2] for run in runs])); tgt, res = runs[r_best]
        t = draw_overlay(tgt, res[k][3])
        cv2.putText(t, f"{c}: {o} {'+'.join(cs)}", (4, 14), cv2.FONT_HERSHEY_SIMPLEX, .42, (0, 0, 0), 1)
        cv2.putText(t, f"mean {s['best'][rank]['mean_score_px']}px (rep {r_best+1} shown)", (4, 205), cv2.FONT_HERSHEY_SIMPLEX, .4, (80, 80, 80), 1)
        row.append(t)
    tiles.append(np.concatenate(row, 1))
sheetO = np.concatenate([np.full((hdr_h, tiles[0].shape[1], 3), 255, np.uint8)]+tiles, 0)
cv2.putText(sheetO, 'red = target symbol skeleton; blue/green = member skeletons of the candidate (stack-v: first over second; stack-h: first left of second; overlay: superposed)', (4, 20), cv2.FONT_HERSHEY_SIMPLEX, .4, (0, 0, 0), 1)
cv2.imwrite(str(OUT/'overlays.png'), sheetO)
print(json.dumps(dict(overall=overall), indent=1))
for c in cons: print(c)
for c in RARE: print(c, summ[c]['best'], 'all', summ[c]['all_mean'], summ[c]['all_sd'], 'z', summ[c]['z_best'], 'best single', summ[c]['best_single'])
print('controls best', {c: ctrl[c]['best'][0]['members'] + ':' + str(ctrl[c]['best'][0]['mean_score_px']) for c in CONTROLS}, dec['control_best_mean'], dec['control_best_sd'])
print(dec['rare_best_vs_controls'])
