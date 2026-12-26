#!/usr/bin/env python3
"""Round 39 parts 1-2: assemble results39/wheels.json from rings_auto.json + wheels_curate.json; family test and ratio test (see PREREG39_WHEELS.md)."""
import json, pathlib, math
import numpy as np
from scipy.stats import binom
BASE = pathlib.Path(__file__).resolve().parent.parent
A = json.load(open(BASE/'results39/rings_auto.json')); CUR = json.load(open(BASE/'scripts39/wheels_curate.json'))
W = {}
for k, r in A.items():
    c = CUR[k]; r = dict(r)
    r.update(divisions=c.get('divisions'), division_kind=c['kind'], division_confidence=c['d_conf'], centre_point_visible=c['centre_point'], text_bands_eye=c.get('text_bands_eye'))
    r['empty_bands'] = [b for b in r['bands'] if b.get('ink_frac') is not None and b['ink_frac'] < 0.005]
    W[k] = r
json.dump(W, open(BASE/'results39/wheels.json', 'w'), indent=1)
def fam(d):
    if d >= 4 and d & (d-1) == 0: return 'S'
    x = d
    while x % 2 == 0: x //= 2
    return 'T' if x == 3 else 'O'
# ---- family test ----
res = {}
entries = {}
for k, r in W.items():
    d = r['divisions']
    if d is None: continue
    key = k if not (k[:3] in ('f70', 'f71', 'f72', 'f73') and 'figure' in r['division_kind']) else 'zodiac'
    entries.setdefault(key, set()).add(d)
single = {}
for k, ds in entries.items():
    single[k] = sorted(ds)
# foldout bottom-middle rosette (8 blue petals, counted separately, not in the image-wheel table)
extra = {'foldout_bottom_mid': [8]}
def run(entries_list, label):
    fams = [fam(d) for d in entries_list]
    n = len(fams); st = sum(f in 'ST' for f in fams)
    p = 8/30
    return dict(label=label, n=n, S=fams.count('S'), T=fams.count('T'), O=fams.count('O'), ST=st, p_upper=float(binom.sf(st-1, n, p)), expected=round(n*p, 2), D=entries_list)
# primary: zodiac collapsed to one entry (D=10 and 15 both O), + foldout rosette
prim = []
for k, ds in single.items():
    if k == 'zodiac': prim.append(15)
    else: prim.append(list(ds)[0])
prim += extra['foldout_bottom_mid']
res['primary_zodiac_collapsed'] = run(prim, 'one entry per wheel; 12 zodiac wheels collapsed to 1 (O either way)')
nz = [r['divisions'] for k, r in W.items() if r['divisions'] and 'figure' in r['division_kind']]
nonz = [d for k, d in ((k, r['divisions']) for k, r in W.items() if r['divisions'] and 'figure' not in r['division_kind'])]
res['zodiac_each_counted'] = run(nonz+extra['foldout_bottom_mid']+nz, 'each of the 12 zodiac wheels counted once')
res['no_zodiac'] = run(nonz+extra['foldout_bottom_mid'], 'zodiac wheels excluded')
res['f57v_excluded'] = run([d for d in (nonz+extra['foldout_bottom_mid']) if d is not None][1:] if False else [d for k, d in ((k, r['divisions']) for k, r in W.items() if r['divisions'] and 'figure' not in r['division_kind'] and k != 'f57v')]+extra['foldout_bottom_mid']+[15], 'f57v removed (its 4 are figures, not divisions)')
# ---- ratio test ----
C = [math.sqrt(2), math.sqrt(3), 2.0, (1+math.sqrt(5))/2]; TOL = 0.03
def hit(r): return any(abs(r/c-1) <= TOL for c in C)
rings = {k: r['radii_rel_outer'] for k, r in W.items() if len(r['radii_rel_outer']) >= 2}
obs_hits = {k: sum(hit(v[i+1]/v[i]) for i in range(len(v)-1)) for k, v in rings.items()}
obs_n = {k: len(v)-1 for k, v in rings.items()}
tot_obs = sum(obs_hits.values()); tot_n = sum(obs_n.values())
rng = np.random.default_rng(39); NS = 20000
def sim(kind):
    tot = np.zeros(NS)
    for k, v in rings.items():
        m = len(v)
        for s in range(NS):
            if kind == 'A':
                x = np.sort(np.append(rng.uniform(0.15, 1, m-1), 1.0))
            else:
                x = (np.arange(1, m+1)/m)+rng.normal(0, 0.05/m, m); x[-1] = 1.0; x = np.sort(np.clip(x, 0.02, None))
            tot[s] += sum(hit(x[i+1]/x[i]) for i in range(m-1))
    return tot
nA = sim('A'); nB = sim('B')
res['ratio'] = dict(constants=C, tol=TOL, wheels=len(rings), successive_ratios=tot_n, observed_hits=tot_obs, per_wheel_hits=obs_hits,
    nullA_mean=float(nA.mean()), nullA_p_ge=float((nA >= tot_obs).mean()), nullB_mean=float(nB.mean()), nullB_p_ge=float((nB >= tot_obs).mean()),
    hit_ratios=[(k, round(v[i+1]/v[i], 3)) for k, v in rings.items() for i in range(len(v)-1) if hit(v[i+1]/v[i])],
    all_successive={k: [round(v[i+1]/v[i], 3) for i in range(len(v)-1)] for k, v in rings.items()})
# lodge reference (theoretical): outer/inner circle radius ratios of regular n-gon in/circumscribed circles
res['lodge_theoretical_outer_over_inner'] = {n: round(1/math.cos(math.pi/n), 4) for n in (3, 4, 6, 8, 12)}
json.dump(res, open(BASE/'results39/stats.json', 'w'), indent=1, default=float)
print(json.dumps({k: v for k, v in res.items() if k != 'ratio'}, indent=1, default=float))
print({k: v for k, v in res['ratio'].items() if k not in ('all_successive',)})
