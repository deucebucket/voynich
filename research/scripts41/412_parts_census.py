# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 41: parse eye labels, kappa, part frequencies, tests (a) flag+orb, (b) rulership, (c) position grammar.
Reads results41/labels_pass1.txt, labels_pass2.txt, sample.json, pass2_ids.json. Writes results41/labels.json and results41/census.json.
Standard library + numpy only. Seeds: 41 (sample), 4141 (pass-2 subset), 1..: permutation seeds below."""
import json, math, random, collections
from pathlib import Path
import numpy as np
BASE = Path(__file__).resolve().parent.parent
R = BASE/'results41'
NPERM = 10000

def parse(p):
    out = {}
    for ln in open(p):
        if not ln.strip() or ln[0] == '#': continue
        f = ln.split(); k = f[0]; staff = f[1]; toks = []
        for t in f[2:]:
            if t.startswith('Z:') or t.startswith('P:'):
                toks.append((t[0]+'_'+t[2:], '-')); continue
            part, pos = t.rsplit(':', 1)
            if part == 'init': pos = '-'  # the letter is not a position
            toks.append((part, pos))
        out[k] = {'staff': staff, 'tokens': toks}
    return out
L1, L2 = parse(R/'labels_pass1.txt'), parse(R/'labels_pass2.txt')
S = json.load(open(R/'sample.json')); A, B = S['A'], S['B']
json.dump({'pass1': {k: {'staff': v['staff'], 'tokens': [':'.join(t) for t in v['tokens']]} for k, v in L1.items()},
           'pass2': {k: {'staff': v['staff'], 'tokens': [':'.join(t) for t in v['tokens']]} for k, v in L2.items()},
           'groups': S}, open(R/'labels.json', 'w'), indent=0)

ORB = {'op', 'os', 'ox', 'od', 'oo'}
def feats(m):
    t = [p for p, _ in m['tokens']]; c = collections.Counter(t)
    f = {
     'staff': m['staff'] != 'S0', 'two_stems': m['staff'] == 'S2',
     'bar': any(c[x] for x in ('bs', 'bc', 'bh')), 'bar_curved': c['bc'] > 0, 'bar_hooked': c['bh'] > 0,
     'bar_straight': c['bs'] > 0, 'diag': c['bd'] > 0, 'multi_bar': (c['bs']+c['bc']+c['bh']) >= 2,
     'four': c['four'] > 0, 'streamer': c['str'] > 0,
     'orb': any(c[x] for x in ORB), 'orb_plain': c['op'] > 0, 'orb_staff': c['os'] > 0, 'orb_cross': c['ox'] > 0, 'orb_dot': c['od'] > 0,
     'cross_top': c['ct'] > 0, 'cross_free': c['xf'] > 0, 'shield': c['sh'] > 0, 'initial': c['init'] > 0, 'loop': c['lp'] > 0,
     'base2': c['b2'] > 0, 'foot_hook': c['fh'] > 0, 'star': c['star'] > 0, 'heart': c['heart'] > 0, 'tri': c['tri'] > 0,
     'crescent': c['cres'] > 0, 'pict': c['pict'] > 0,
     'Z_any': any(x.startswith('Z_') for x in c), 'P_any': any(x.startswith('P_') for x in c),
    }
    f['four_and_orb'] = f['four'] and f['orb']
    return f
F1 = {k: feats(v) for k, v in L1.items()}; F2 = {k: feats(v) for k, v in L2.items()}

def kappa(a, b):
    a = np.array(a, bool); b = np.array(b, bool); n = len(a)
    po = (a == b).mean(); pa, pb = a.mean(), b.mean(); pe = pa*pb+(1-pa)*(1-pb)
    return None if pe == 1 else float((po-pe)/(1-pe))
sub = json.load(open(R/'pass2_ids.json'))
kap = {}
for name in F1[sub[0]]:
    a = [F1[k][name] for k in sub]; b = [F2[k][name] for k in sub]
    npos = (sum(a), sum(b))
    kap[name] = {'kappa': kappa(a, b), 'pos_pass1': npos[0], 'pos_pass2': npos[1], 'agree': float(np.mean(np.array(a) == np.array(b)))}
rel = [v['kappa'] for v in kap.values() if v['kappa'] is not None and max(v['pos_pass1'], v['pos_pass2']) >= 3]
kap_mean = float(np.mean(rel))
# position agreement: multiset overlap of exact part:pos tokens among positioned tokens
ov = tot = 0; ovp = totp = 0
for k in sub:
    c1 = collections.Counter(L1[k]['tokens']); c2 = collections.Counter(L2[k]['tokens'])
    ov += sum((c1 & c2).values()); tot += sum((c1 | c2).values())
    p1 = collections.Counter(t for t in L1[k]['tokens'] if t[1] != '-'); p2 = collections.Counter(t for t in L2[k]['tokens'] if t[1] != '-')
    ovp += sum((p1 & p2).values()); totp += sum((p1 | p2).values())
pos_agree = {'token_jaccard_all': ov/tot, 'token_jaccard_positioned': ovp/totp}

# ---- frequencies
def freq(ids, F):
    n = len(ids); return {name: sum(F[k][name] for k in ids) for name in F[ids[0]]}, n
fa, na = freq(A, F1); fb, nb = freq(B, F1)

# ---- test (a)
def fisher_two_sided(a, b, c, d):
    r1, r2, c1, n = a+b, c+d, a+c, a+b+c+d
    def pr(x): return math.comb(r1, x)*math.comb(r2, c1-x)/math.comb(n, c1)
    p0 = pr(a); lo, hi = max(0, c1-r2), min(r1, c1)
    return float(sum(pr(x) for x in range(lo, hi+1) if pr(x) <= p0*(1+1e-9)))
def or_hald(x, y):
    a = sum(1 for i, j in zip(x, y) if i and j)+.5; b = sum(1 for i, j in zip(x, y) if i and not j)+.5
    c = sum(1 for i, j in zip(x, y) if not i and j)+.5; d = sum(1 for i, j in zip(x, y) if not i and not j)+.5
    return a*d/(b*c)
def test_pair(x, y, seed, nperm=NPERM):
    x = np.array(x, bool); y = np.array(y, bool); n = len(x)
    joint = int((x & y).sum()); rng = np.random.default_rng(seed)
    null = np.array([(x & rng.permutation(y)).sum() for _ in range(nperm)])
    z = (joint-null.mean())/null.std() if null.std() > 0 else float('nan')
    p_hi = float((null >= joint).mean()); p_lo = float((null <= joint).mean())
    ors = []
    for _ in range(2000):
        idx = rng.integers(0, n, n); ors.append(or_hald(x[idx], y[idx]))
    a = joint; b = int((x & ~y).sum()); c = int((~x & y).sum()); d = int((~x & ~y).sum())
    return {'n': n, 'n_x': int(x.sum()), 'n_y': int(y.sum()), 'joint': joint, 'expected_null': float(null.mean()), 'sd_null': float(null.std()), 'z': float(z),
            'p_two_sided_perm': float(min(1, 2*min(p_hi, p_lo))), 'odds_ratio_haldane': or_hald(x, y), 'or_ci95': [float(np.percentile(ors, 2.5)), float(np.percentile(ors, 97.5))],
            'fisher_p': fisher_two_sided(a, b, c, d), 'table': [a, b, c, d]}
def ids_where(ids, F, cond): return [k for k in ids if cond(F[k])]
res_a = {}
for gname, ids in (('pre1450', A), ('later', B), ('pooled', A+B)):
    for sname, cond in (('S1_only', lambda f: f['staff'] and not f['two_stems']), ('any_staff', lambda f: f['staff']), ('all_marks', lambda f: True)):
        ii = ids_where(ids, F1, cond)
        if len(ii) < 5: continue
        res_a[f'{gname}/{sname}'] = test_pair([F1[k]['four'] for k in ii], [F1[k]['orb'] for k in ii], seed=11)
# positive control: orb copied from four for 30% of marks
rng = random.Random(99); ii = ids_where(A+B, F1, lambda f: f['staff'])
orb_pc = [F1[k]['orb'] or (F1[k]['four'] and rng.random() < .3) for k in ii]
# stronger planted: for a random 30% of marks, orb := four
orb_pc = []
for k in ii:
    orb_pc.append(F1[k]['four'] if rng.random() < .3 else F1[k]['orb'])
res_a['positive_control_planted'] = test_pair([F1[k]['four'] for k in ii], orb_pc, seed=12)
# added after the 30% plant failed to be detected (see report): full plant and a power sweep
for frac in (0.5, 1.0):
    rng2 = random.Random(100+int(frac*10)); op2 = [F1[k]['four'] if rng2.random() < frac else F1[k]['orb'] for k in ii]
    res_a[f'positive_control_planted_{int(frac*100)}pct_of_marks'] = test_pair([F1[k]['four'] for k in ii], op2, seed=13)
power = {}
for frac_of_fours in (0.25, 0.5, 0.75, 1.0):
    hits = 0; nrep = 100
    for r in range(nrep):
        rng3 = random.Random(1000+r); xs = [F1[k]['four'] for k in ii]
        ys = [True if (x and rng3.random() < frac_of_fours) else F1[k]['orb'] for x, k in zip(xs, ii)]
        t = test_pair(xs, ys, seed=r, nperm=500); hits += t['p_two_sided_perm'] < 0.05
    power[str(frac_of_fours)] = hits/nrep
res_a['power_sweep_planted_fraction_of_fours_given_orb'] = power
# position of four and orb on the staff when jointly present
joint_marks = {k: [':'.join(t) for t in L1[k]['tokens'] if t[0] in ({'four'} | ORB)] for k in A+B if F1[k]['four_and_orb']}

# ---- test (b) rulership (strict: labelled Z/P) and exploratory proxy
RULE = {'pisces': 'jupiter', 'sagittarius': 'jupiter', 'aries': 'mars', 'scorpio': 'mars', 'taurus': 'venus', 'libra': 'venus', 'leo': 'sun',
        'cancer': 'moon', 'gemini': 'mercury', 'virgo': 'mercury', 'capricorn': 'saturn', 'aquarius': 'saturn'}
def zp(m):
    Z = {p[2:] for p, _ in m['tokens'] if p.startswith('Z_')}; P = {p[2:] for p, _ in m['tokens'] if p.startswith('P_')}; return Z, P
strict = {}
for gname, ids in (('pre1450', A), ('later', B)):
    both = [k for k in ids if zp(L1[k])[0] and zp(L1[k])[1]]
    strict[gname] = {'n_marks_with_Z': sum(1 for k in ids if zp(L1[k])[0]), 'n_marks_with_P': sum(1 for k in ids if zp(L1[k])[1]), 'n_with_both': len(both),
                     'verdict': 'too sparse to test' if len(both) < 5 else 'testable'}
# exploratory proxy rules, written AFTER labels existed, flagged post hoc in the report:
#   Pisces-proxy: two or more curved crossbars; Taurus-proxy: an orb and a crescent in one mark; Aries-proxy: a curved bar at the top ('bc:T*').
#   Jupiter = 'four' flag; Venus = labelled P:venus; Moon = crescent; Sun = P:sun.
def proxy(m):
    c = collections.Counter(p for p, _ in m['tokens']); Z = set(); P = set()
    if c['bc'] >= 2: Z.add('pisces')
    if any(c[x] for x in ORB) and c['cres']: Z.add('taurus')
    if any(p == 'bc' and h.startswith('T') for p, h in m['tokens']): Z.add('aries')
    if c['four']: P.add('jupiter')
    if c['P_venus']: P.add('venus')
    if c['cres']: P.add('moon')
    if c['P_sun']: P.add('sun')
    return Z, P
def rule_count(ZP):
    return sum(1 for Z, P in ZP if any(RULE[z] in P for z in Z))
proxy_res = {}
for gname, ids in (('pre1450', A), ('later', B), ('pooled', A+B)):
    ZP = [proxy(L1[k]) for k in ids]
    withP = [i for i, (Z, P) in enumerate(ZP) if P]; Zs = [Z for Z, P in ZP]; Ps = [P for Z, P in ZP]
    obs = rule_count(ZP); both = sum(1 for Z, P in ZP if Z and P)
    rng = random.Random(21); null = []
    for _ in range(NPERM):
        perm = [Ps[i] for i in withP]; rng.shuffle(perm); Pn = list(Ps)
        for j, i in enumerate(withP): Pn[i] = perm[j]
        null.append(rule_count(list(zip(Zs, Pn))))
    null = np.array(null)
    proxy_res[gname] = {'n_Z_proxy': sum(1 for Z in Zs if Z), 'n_P': len(withP), 'n_both': both, 'ruling_pair_marks': obs, 'null_mean': float(null.mean()), 'null_sd': float(null.std()),
                        'p_upper': float((null >= obs).mean()), 'Z_marks': [k for k, (Z, P) in zip(ids, ZP) if Z], 'ruling_marks': [k for k, (Z, P) in zip(ids, ZP) if any(RULE[z] in P for z in Z)]}
# Owner's mark 211 as labelled (reported separately)
m211 = {'label': [':'.join(t) for t in L1['211']['tokens']]} if '211' in L1 else None

# ---- test (c) position grammar
H = 'TUMF'; SD = 'LRC'
def pos_table(ids):
    tab = collections.defaultdict(lambda: collections.Counter()); side = collections.defaultdict(collections.Counter)
    for k in ids:
        if L1[k]['staff'] == 'S0': continue
        for p, pos in L1[k]['tokens']:
            if pos == '-' or p.startswith(('Z_', 'P_')): continue
            tab[p][pos[0]] += 1; side[p][pos[1]] += 1
    return tab, side
def concentration(ids, seed, parts_min=8):
    toks = [(p, pos[0]) for k in ids if L1[k]['staff'] != 'S0' for p, pos in L1[k]['tokens'] if pos != '-' and not p.startswith(('Z_', 'P_'))]
    heights = [h for _, h in toks]; byp = collections.defaultdict(list)
    for p, h in toks: byp[p].append(h)
    rng = random.Random(seed); out = {}
    for p, hs in byp.items():
        if len(hs) < parts_min: continue
        c = collections.Counter(hs); mh, mc = c.most_common(1)[0]; share = mc/len(hs)
        null = []
        for _ in range(NPERM//5):
            s = [rng.choice(heights) for _ in hs]; null.append(collections.Counter(s).most_common(1)[0][1]/len(hs))
        null = np.array(null); out[p] = {'n': len(hs), 'modal_height': mh, 'share': share, 'null_mean': float(null.mean()), 'null_sd': float(null.std()),
                                       'z': float((share-null.mean())/null.std()) if null.std() > 0 else None, 'heights': dict(c)}
    return out
tabA, sideA = pos_table(A); tabB, sideB = pos_table(B)
posres = {'pre1450': {'height': {p: dict(c) for p, c in tabA.items()}, 'side': {p: dict(c) for p, c in sideA.items()}, 'concentration': concentration(A, 5)},
          'later': {'height': {p: dict(c) for p, c in tabB.items()}, 'side': {p: dict(c) for p, c in sideB.items()}, 'concentration': concentration(B, 6)}}
# positive control for (c): planted position, concentration must reach z>5
rng = random.Random(3); planted = {'n': 40}
toks = ['T']*10+['U']*10+['M']*10+['F']*10+['F']*60
share = collections.Counter(toks).most_common(1)[0][1]/len(toks); planted['share'] = share
heights = [rng.choice('TUMF') for _ in range(2000)]
nul = np.array([collections.Counter(rng.choice(heights) for _ in toks).most_common(1)[0][1]/len(toks) for _ in range(500)])
planted['z'] = float((share-nul.mean())/nul.std()); posres['positive_control_planted_z'] = planted['z']

# group descriptives
def desc(ids, F):
    n = len(ids); st = [k for k in ids if F[k]['staff']]
    nbar = [sum(1 for p, _ in L1[k]['tokens'] if p in ('bs', 'bc', 'bh')) for k in st]
    return {'n': n, 'n_staff': len(st), 'staff_share': len(st)/n, 'mean_bars_given_staff': float(np.mean(nbar)), 'bar_count_dist': dict(collections.Counter(nbar))}
out = {'n_A': na, 'n_B': nb, 'freq_A': fa, 'freq_B': fb, 'desc_A': desc(A, F1), 'desc_B': desc(B, F1), 'kappa': kap, 'kappa_mean': kap_mean, 'kappa_n_features': len(rel),
       'pos_agree': pos_agree, 'n_pass2': len(sub), 'test_a': res_a, 'four_and_orb_marks': joint_marks, 'test_b_strict': strict, 'test_b_proxy_exploratory': proxy_res, 'mark211': m211, 'test_c': posres}
json.dump(out, open(R/'census.json', 'w'), indent=1)
print('kappa mean', kap_mean, len(rel)); 
for k, v in kap.items(): print(f"  {k:14s} k={v['kappa'] if v['kappa'] is None else round(v['kappa'],2)} pos={v['pos_pass1']}/{v['pos_pass2']}")
print(pos_agree)
for k, v in res_a.items():
    if k.startswith('power'): print(k, v); continue
    print(k, {x: (round(y, 3) if isinstance(y, float) else y) for x, y in v.items() if x not in ('or_ci95',)}, [round(z, 2) for z in v['or_ci95']])
print(strict); print({g: {k: v for k, v in d.items() if k not in ('Z_marks',)} for g, d in proxy_res.items()})
