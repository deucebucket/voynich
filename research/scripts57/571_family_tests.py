"""Round 57, part B: do crossbar counts / mark parts track date, family, partners and office in Hudd?
Prereg: scripts57/PREREG57_MARK_SYMBOLISM.md.  Reads results41/labels.json (pass1), results57/labels57_extra.txt,
data31/merchant_marks/index.json.  Writes results57/labels_all.json, results57/groups.json, results57/family_tests.json.
Usage: 571_family_tests.py [--quick]   (--quick: fewer control replicates, for testing the code only)"""
import json, re, sys, random, collections
from pathlib import Path
import numpy as np
BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / 'scripts57'))
import owners57 as O

QUICK = '--quick' in sys.argv
NPERM = 10000
NREP = 20 if QUICK else 200
NPERM_REP = 500 if QUICK else 2000
BARS = ('bs', 'bc', 'bh', 'bd')
OUT = BASE / 'results57'


# ---------------------------------------------------------------- labels
def parts_of(tokens):
    out = []
    for t in tokens:
        ty = t.split(':')[0]
        if ty in ('P', 'Z') or ty.startswith('P_') or ty.startswith('Z_'):
            continue
        out.append(ty)
    return out


def load_labels():
    L = {k: {'staff': v['staff'], 'tokens': v['tokens']} for k, v in json.load(open(BASE / 'results41/labels.json'))['pass1'].items()}
    for line in open(OUT / 'labels57_extra.txt'):
        if not line.strip() or line.startswith('#'):
            continue
        w = line.split()
        L[w[0]] = {'staff': w[1], 'tokens': w[2:], 'round': 57}
    return L


marks = json.load(open(BASE / 'data31/merchant_marks/index.json'))['marks']
LAB = load_labels()
rec, pid, persons = O.build(marks)
ids = sorted(rec, key=int)
assert all(k in LAB for k in ids), [k for k in ids if k not in LAB]
json.dump(LAB, open(OUT / 'labels_all.json', 'w'), indent=0)

N = len(ids)
idx = {k: i for i, k in enumerate(ids)}
years = np.array([rec[k]['year'] for k in ids])
bins = (years - 1250) // 50
partlists = [parts_of(LAB[k]['tokens']) for k in ids]
TYPES = sorted({p for pl in partlists for p in pl})
TI = {t: i for i, t in enumerate(TYPES)}


def count_matrix(pls):
    X = np.zeros((len(pls), len(TYPES)), np.int16)
    for i, pl in enumerate(pls):
        for p in pl:
            X[i, TI[p]] += 1
    return X


X = count_matrix(partlists)
bars = X[:, [TI[b] for b in BARS if b in TI]].sum(1)
bars3 = X[:, [TI[b] for b in ('bs', 'bc', 'bh') if b in TI]].sum(1)
staff = np.array([LAB[k]['staff'] in ('S1', 'S2') for k in ids])


def dist_matrix(X):
    return np.abs(X[:, None, :].astype(np.int32) - X[None, :, :]).sum(-1)


def jacc_matrix(X):
    mn = np.minimum(X[:, None, :], X[None, :, :]).sum(-1)
    mx = np.maximum(X[:, None, :], X[None, :, :]).sum(-1)
    return 1 - np.where(mx > 0, mn / np.maximum(mx, 1), 1.0)


D = dist_matrix(X)
J = jacc_matrix(X)

# ---------------------------------------------------------------- B1 date
def spearman(x, y):
    rx = np.argsort(np.argsort(x, kind='stable'), kind='stable').astype(float)
    ry = np.argsort(np.argsort(y, kind='stable'), kind='stable').astype(float)
    # average ranks for ties
    def avg(v):
        s = np.argsort(v, kind='stable'); r = np.empty(len(v)); r[s] = np.arange(len(v))
        vals = v[s]; i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and vals[j + 1] == vals[i]:
                j += 1
            r[s[i:j + 1]] = (i + j) / 2
            i = j + 1
        return r
    rx, ry = avg(np.asarray(x, float)), avg(np.asarray(y, float))
    return float(np.corrcoef(rx, ry)[0, 1])


def perm_spearman(x, y, seed):
    rng = np.random.default_rng(seed)
    obs = spearman(x, y)
    null = np.array([spearman(x, rng.permutation(y)) for _ in range(NPERM)])
    return dict(rho=obs, null_mean=float(null.mean()), null_sd=float(null.std()), z=float((obs - null.mean()) / null.std()),
                p_two=float((1 + (np.abs(null) >= abs(obs)).sum()) / (1 + NPERM)), n=int(len(x)))


B1 = {'all_marks': perm_spearman(years, bars, 1), 'staff_marks': perm_spearman(years[staff], bars[staff], 2),
      'all_marks_bars_without_diagonals': perm_spearman(years, bars3, 3),
      'part_count_vs_year': perm_spearman(years, X.sum(1), 4)}
per = []
for lo in range(1250, 1800, 50):
    m = (years >= lo) & (years < lo + 50)
    if m.sum() == 0:
        continue
    c = collections.Counter(int(b) for b in bars[m])
    per.append(dict(period=f'{lo}-{lo + 49}', n=int(m.sum()), mean_bars=float(bars[m].mean()), dist={str(k): c[k] for k in sorted(c)},
                    share_2plus=float((bars[m] >= 2).mean()), share_3plus=float((bars[m] >= 3).mean()), mean_parts=float(X[m].sum(1).mean()),
                    staff_marks=int((m & staff).sum()), mean_bars_staff=float(bars[m & staff].mean()) if (m & staff).any() else None))
B1['by_period'] = per

# ---------------------------------------------------------------- groups
G1, G2, G3, G4, G4b = O.groups(rec, pid, persons)


def pairs_G1(G1):
    return [(a, b) for g in G1 for i, a in enumerate(g) for b in g[i + 1:]]


def pairs_G2(G2):
    out = []
    for fam in G2:
        for i, p in enumerate(fam):
            for q in fam[i + 1:]:
                out += [(a, b) for a in p['marks'] for b in q['marks']]
    return out


PAIRS = {'G1_same_person': pairs_G1(G1), 'G2_surname_kin': pairs_G2(G2), 'G3_documented_kin': [tuple(p) for p in G3],
         'G4_partners_named': [tuple(p) for p in G4], 'G4b_same_day_deed': [tuple(p) for p in G4b]}


def slot_test(pairs, Dm, seed, stratified=True, nperm=NPERM, excl=None):
    """Mean within-pair distance vs a null that refills every slot (distinct mark in the pair list)
    with a random mark from the full pool, from the same 50-year bin (stratified) or anywhere."""
    if excl:
        pairs = [p for p in pairs if p[0] not in excl and p[1] not in excl]
    if not pairs:
        return None
    slots = sorted({m for p in pairs for m in p}, key=int)
    si = {m: i for i, m in enumerate(slots)}
    A = np.array([si[a] for a, b in pairs]); B = np.array([si[b] for a, b in pairs])
    sm = np.array([idx[m] for m in slots])
    obs_d = Dm[sm[A], sm[B]]
    obs = float(obs_d.mean())
    rng = np.random.default_rng(seed)
    pool = {}
    for b in np.unique(bins):
        pool[b] = np.where(bins == b)[0]
    null = np.empty(nperm); null0 = np.empty(nperm); null1 = np.empty(nperm)
    for r in range(nperm):
        rep = np.empty(len(slots), int)
        if stratified:
            for b in np.unique(bins[sm]):
                where = np.where(bins[sm] == b)[0]
                rep[where] = rng.choice(pool[b], size=len(where), replace=len(where) > len(pool[b]))
        else:
            rep[:] = rng.choice(N, size=len(slots), replace=False)
        d = Dm[rep[A], rep[B]]
        null[r] = d.mean(); null0[r] = (d == 0).mean(); null1[r] = (d <= 1).mean() if Dm is D else 0
    sd = null.std() if null.std() > 0 else 1e-9
    return dict(n_pairs=len(pairs), n_marks=len(slots), mean=obs, null_mean=float(null.mean()), null_sd=float(null.std()),
                z=float((obs - null.mean()) / sd), ratio=float(obs / null.mean()) if null.mean() else None,
                p_closer=float((1 + (null <= obs).sum()) / (1 + nperm)),
                share_d0=float((obs_d == 0).mean()), null_share_d0=float(null0.mean()),
                share_d1=float((obs_d == 1).mean()) if Dm is D else None, share_le1=float((obs_d <= 1).mean()) if Dm is D else None,
                null_share_le1=float(null1.mean()) if Dm is D else None,
                share_le2=float((obs_d <= 2).mean()) if Dm is D else None)


SIMILAR = {k for k in ids if rec[k]['similar_flag']}
B2 = {}
for g, pairs in PAIRS.items():
    B2[g] = {'stratified': slot_test(pairs, D, 10), 'unstratified': slot_test(pairs, D, 11, stratified=False),
             'jaccard_stratified': slot_test(pairs, J, 12),
             'without_similar_entries': slot_test(pairs, D, 13, excl=SIMILAR)}


# ---------------------------------------------------------------- B3 generations
def gen_pairs(G2fam, yrs, mingap=10):
    """Ordered (earlier, later) mark pairs of distinct persons in a family, years at least mingap apart."""
    out = []
    for fam in G2fam:
        for i, p in enumerate(fam):
            for q in fam[i + 1:]:
                for a in p['marks']:
                    for b in q['marks']:
                        ya, yb = yrs[a], yrs[b]
                        if abs(ya - yb) >= mingap:
                            out.append((a, b) if ya < yb else (b, a))
    return out


def superset(xa, xb):
    return bool(np.all(xb >= xa)) and bool((xb > xa).any())


def gen_stat(pairs, Xm, barsm, map_=None):
    if not pairs:
        return None, None
    e = np.array([idx[a] for a, b in pairs]); l = np.array([idx[b] for a, b in pairs])
    if map_ is not None:
        e, l = map_[e], map_[l]
    Dd = (barsm[l] - barsm[e]).mean()
    sup = np.mean([superset(Xm[i], Xm[j]) for i, j in zip(e, l)])
    return float(Dd), float(sup)


def gen_test(G2fam, Xm, barsm, seed, nperm=NPERM):
    yrs = {k: rec[k]['year'] for k in ids}
    pairs = gen_pairs(G2fam, yrs)
    if not pairs:
        return None
    obsD, obsS = gen_stat(pairs, Xm, barsm)
    rng = np.random.default_rng(seed)
    pool = {b: np.where(bins == b)[0] for b in np.unique(bins)}
    nullD, nullS = np.empty(nperm), np.empty(nperm)
    involved = np.array(sorted({idx[m] for p in pairs for m in p}))
    for r in range(nperm):   # null 1: content of each involved mark replaced by a random same-bin mark
        mp = np.arange(N)
        for b in np.unique(bins[involved]):
            w = involved[bins[involved] == b]
            mp[w] = rng.choice(pool[b], size=len(w), replace=len(w) > len(pool[b]))
        e = np.array([mp[idx[a]] for a, b in pairs]); l = np.array([mp[idx[b]] for a, b in pairs])
        nullD[r] = (barsm[l] - barsm[e]).mean()
        nullS[r] = np.mean([superset(Xm[i], Xm[j]) for i, j in zip(e, l)]) if r < 2000 else np.nan
    # null 2: years permuted within each family (order only)
    null2 = np.empty(nperm)
    for r in range(nperm):
        yr2 = dict(yrs)
        for fam in G2fam:
            ms = [m for p in fam for m in p['marks']]
            ys = [yrs[m] for m in ms]
            rng.shuffle(ys)
            for m, y in zip(ms, ys):
                yr2[m] = y
        pp = gen_pairs(G2fam, yr2)
        null2[r] = np.mean([barsm[idx[b]] - barsm[idx[a]] for a, b in pp]) if pp else 0.0
    nS = nullS[~np.isnan(nullS)]
    two = lambda null, obs: float((1 + (np.abs(null - null.mean()) >= abs(obs - null.mean())).sum()) / (1 + len(null)))
    return dict(n_pairs=len(pairs), n_families=len(G2fam), mean_bar_change=obsD,
                null1_mean=float(nullD.mean()), null1_sd=float(nullD.std()), z1=float((obsD - nullD.mean()) / (nullD.std() or 1e-9)), p1_two=two(nullD, obsD),
                null2_mean=float(null2.mean()), null2_sd=float(null2.std()), p2_two=two(null2, obsD),
                superset_share=obsS, superset_null_mean=float(nS.mean()), superset_p_upper=float((1 + (nS >= obsS).sum()) / (1 + len(nS))),
                pairs=[dict(earlier=a, later=b, years=[rec[a]['year'], rec[b]['year']], bars=[int(bars[idx[a]]), int(bars[idx[b]])],
                            parts=[partlists[idx[a]], partlists[idx[b]]]) for a, b in pairs])


# G3 as families: restrict G2 families to persons that appear in a documented-kin pair
g3marks = {m for p in G3 for m in p}
G3fam = []
for fam in G2:
    f = [p for p in fam if any(m in g3marks for m in p['marks'])]
    if len(f) > 1:
        G3fam.append(f)
B3 = {'G2_surname_kin': gen_test(G2, X, bars, 20), 'G3_documented_kin': gen_test(G3fam, X, bars, 21)}

# ---------------------------------------------------------------- B4 office (marks with an extracted owner)
has_owner = np.array([rec[k]['owner'] is not None for k in ids])
office = np.array([rec[k]['office'] for k in ids])


def office_test(seed):
    rng = np.random.default_rng(seed)
    sel = np.where(has_owner)[0]
    feats = {'bars': bars.astype(float), 'parts': X.sum(1).astype(float),
             'four': (X[:, TI['four']] > 0).astype(float), 'cross_top': (X[:, TI['ct']] > 0).astype(float),
             'orb': (X[:, [TI[t] for t in ('op', 'os', 'ox', 'od') if t in TI]].sum(1) > 0).astype(float),
             'initials': (X[:, TI['init']] > 0).astype(float), 'shield': (X[:, TI['sh']] > 0).astype(float)}
    off = office[sel]; b = bins[sel]
    res = {'n_office': int(off.sum()), 'n_other': int((off == 0).sum())}
    perms = []
    for r in range(NPERM):
        o2 = off.copy()
        for bb in np.unique(b):
            w = np.where(b == bb)[0]
            o2[w] = rng.permutation(o2[w])
        perms.append(o2)
    perms = np.array(perms, bool)
    for f, v in feats.items():
        v = v[sel]
        obs = v[off == 1].mean() - v[off == 0].mean()
        null = np.array([v[p].mean() - v[~p].mean() for p in perms])
        res[f] = dict(office=float(v[off == 1].mean()), other=float(v[off == 0].mean()), diff=float(obs), null_mean=float(null.mean()), null_sd=float(null.std()),
                      z=float((obs - null.mean()) / (null.std() or 1e-9)), p_two=float((1 + (np.abs(null - null.mean()) >= abs(obs - null.mean())).sum()) / (1 + NPERM)))
    return res


B4 = office_test(30)


# ---------------------------------------------------------------- controls
def detect(G2fam, Xm, barsm, seed, nperm):
    """B2 (stratified, G2 cross-person pairs) and B3 null 1 p-values on a modified dataset."""
    Dm = dist_matrix(Xm)
    pairs = pairs_G2(G2fam)
    p2 = slot_test(pairs, Dm, seed, nperm=nperm)['p_closer'] if pairs else None
    yrs = {k: rec[k]['year'] for k in ids}
    gp = gen_pairs(G2fam, yrs)
    if not gp:
        return p2, None
    obsD = np.mean([barsm[idx[b]] - barsm[idx[a]] for a, b in gp])
    rng = np.random.default_rng(seed + 1)
    pool = {b: np.where(bins == b)[0] for b in np.unique(bins)}
    involved = np.array(sorted({idx[m] for p in gp for m in p}))
    null = np.empty(nperm)
    for r in range(nperm):
        mp = np.arange(N)
        for b in np.unique(bins[involved]):
            w = involved[bins[involved] == b]
            mp[w] = rng.choice(pool[b], size=len(w), replace=len(w) > len(pool[b]))
        null[r] = np.mean([barsm[mp[idx[b]]] - barsm[mp[idx[a]]] for a, b in gp])
    p3 = float((1 + (np.abs(null - null.mean()) >= abs(obsD - null.mean())).sum()) / (1 + nperm))
    return p2, p3


def simulate_families(seed, mode):
    rng = random.Random(seed)
    Xs = X.copy()
    pool = {b: list(np.where(bins == b)[0]) for b in np.unique(bins)}
    for fam in G2:
        fam_sorted = sorted(fam, key=lambda p: min(rec[m]['year'] for m in p['marks']))
        first = fam_sorted[0]
        b0 = bins[idx[first['marks'][0]]]
        cur = X[rng.choice(pool[b0])].copy()
        for gi, p in enumerate(fam_sorted):
            if gi > 0:
                cur = cur.copy()
                if mode == 'add_bar':
                    cur[TI['bs']] += 1
                else:   # add or remove one random part
                    if cur.sum() > 0 and rng.random() < 0.5:
                        nz = [i for i in range(len(TYPES)) if cur[i] > 0]
                        cur[rng.choice(nz)] -= 1
                    else:
                        cur[rng.randrange(len(TYPES))] += 1
            for m in p['marks']:
                Xs[idx[m]] = cur
    bs = Xs[:, [TI[b] for b in BARS]].sum(1)
    return Xs, bs


def control_runs():
    out = {}
    for mode in ('add_bar', 'plus_minus_one_part'):
        res = [detect(G2, *simulate_families(1000 + r, mode), seed=2000 + r, nperm=NPERM_REP) for r in range(NREP)]
        p2 = np.array([r[0] for r in res]); p3 = np.array([r[1] for r in res], float)
        out['positive_' + mode] = dict(replicates=NREP, perms_each=NPERM_REP, B2_detect_p01=float((p2 < 0.01).mean()), B3_detect_p01=float((p3 < 0.01).mean()),
                                        B2_detect_p05=float((p2 < 0.05).mean()), B3_detect_p05=float((p3 < 0.05).mean()))
    # negative: owners shuffled within 50-year bins, groups rebuilt
    fp2, fp3, ngroups = [], [], []
    owned = [k for k in ids if rec[k]['owner']]
    for r in range(NREP):
        rng = random.Random(3000 + r)
        rec2 = {k: dict(rec[k]) for k in ids}
        byb = collections.defaultdict(list)
        for k in owned:
            byb[bins[idx[k]]].append(k)
        for b, ks in byb.items():
            own = [rec[k]['owner'] for k in ks]
            rng.shuffle(own)
            for k, o in zip(ks, own):
                rec2[k]['owner'] = o
        # rebuild persons with the shuffled owners
        pid2, persons2 = {}, []
        for k in sorted(rec2, key=lambda k: rec2[k]['year']):
            o = rec2[k]['owner']
            if not o:
                continue
            hit = None
            for p in persons2:
                if p['first'] == o['first'] and p['sur'] == o['sur'] and abs(rec2[k]['year'] - p['last']) <= 40:
                    hit = p; break
            if hit is None:
                hit = {'id': len(persons2), 'first': o['first'], 'sur': o['sur'], 'marks': [], 'last': rec2[k]['year']}
                persons2.append(hit)
            hit['marks'].append(k); hit['last'] = rec2[k]['year']
        bys = collections.defaultdict(list)
        for p in persons2:
            bys[p['sur']].append(p)
        G2s = [v for v in bys.values() if len(v) > 1]
        ngroups.append(len(G2s))
        p2, p3 = detect(G2s, X, bars, 4000 + r, NPERM_REP)
        fp2.append(p2); fp3.append(p3)
    fp2 = np.array([p for p in fp2 if p is not None]); fp3 = np.array([p for p in fp3 if p is not None])
    out['negative_shuffled_owners'] = dict(replicates=NREP, mean_families=float(np.mean(ngroups)), B2_fpr_p05=float((fp2 < 0.05).mean()),
                                           B3_fpr_p05=float((fp3 < 0.05).mean()), B2_fpr_p01=float((fp2 < 0.01).mean()), B3_fpr_p01=float((fp3 < 0.01).mean()))
    return out


CONTROLS = control_runs()

# ---------------------------------------------------------------- mark minimal pairs (for part C)
iu = np.triu_indices(N, 1)
nonempty = X.sum(1) > 0
has_d1 = np.array([((D[i] == 1) & nonempty).sum() > 0 for i in range(N)]) & nonempty
d1_pairs = [(ids[i], ids[j]) for i, j in zip(*iu) if D[i, j] == 1 and nonempty[i] and nonempty[j]]
added = collections.Counter()
added_h = collections.Counter()
for a, b in d1_pairs:
    xa, xb = X[idx[a]], X[idx[b]]
    t = TYPES[int(np.argmax(np.abs(xb - xa)))]
    added[t] += 1
    big = b if xb.sum() > xa.sum() else a
    small = a if big == b else b
    toks_b = [tk for tk in LAB[big]['tokens'] if tk.split(':')[0] == t]
    toks_s = [tk for tk in LAB[small]['tokens'] if tk.split(':')[0] == t]
    extra = collections.Counter(toks_b) - collections.Counter(toks_s)
    for tk in extra:
        pos = tk.split(':')[1] if ':' in tk else '-'
        if t == 'init' or not pos or pos[0] not in 'TUMF':   # init tokens carry the letter, not a height
            pos = '-'
        added_h[pos[0]] += 1
MINPAIRS = dict(n_marks=int(nonempty.sum()), share_with_distance1_neighbour=float(has_d1.sum() / nonempty.sum()),
                n_distance1_pairs=len(d1_pairs), all_pairs=int(nonempty.sum() * (nonempty.sum() - 1) / 2),
                differing_part=dict(added.most_common()), height_of_differing_part=dict(added_h.most_common()))

# within-group distance-1 examples
EXAMPLES = []
for g, pairs in PAIRS.items():
    for a, b in pairs:
        d = int(D[idx[a], idx[b]])
        if d <= 1:
            EXAMPLES.append(dict(group=g, a=a, b=b, d=d, years=[rec[a]['year'], rec[b]['year']], parts=[partlists[idx[a]], partlists[idx[b]]]))

# ---------------------------------------------------------------- write
def grp_dump():
    return dict(G1=[[dict(mark=m, year=rec[m]['year'], owner=rec[m]['owner']['raw']) for m in g] for g in G1],
                G2=[[dict(person=f"{p['first']} {p['sur']}", marks=p['marks'], years=[rec[m]['year'] for m in p['marks']]) for p in fam] for fam in G2],
                G3=[list(p) for p in G3], G4=[list(p) for p in G4], G4b=[list(p) for p in G4b],
                owners={k: (rec[k]['owner'] or {}).get('raw') for k in ids}, owner_rule={k: (rec[k]['owner'] or {}).get('rule') for k in ids},
                office={k: rec[k]['office'] for k in ids})


json.dump(grp_dump(), open(OUT / 'groups.json', 'w'), indent=1)
res = dict(meta=dict(prereg='scripts57/PREREG57_MARK_SYMBOLISM.md', n_dated_labelled=N, n_with_owner=int(has_owner.sum()), n_persons=len(persons),
                     n_office=int(office.sum()), nperm=NPERM, control_replicates=NREP, control_perms=NPERM_REP, quick=QUICK,
                     bars_definition='bs+bc+bh+bd', distance='multiset symmetric difference of part types (positions and P:/Z: flags dropped)'),
           B1_date=B1, B2_similarity=B2, B3_generations=B3, B4_office=B4, controls=CONTROLS, mark_minimal_pairs=MINPAIRS, within_group_d_le1=EXAMPLES)
json.dump(res, open(OUT / ('family_tests_quick.json' if QUICK else 'family_tests.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in res.items() if k not in ('B3_generations', 'within_group_d_le1')}, indent=1)[:6000])
for g, v in B3.items():
    if v:
        print(g, {k: v[k] for k in v if k != 'pairs'})
