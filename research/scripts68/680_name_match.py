#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 68: do proposed plant IDs on tier-A animal pages carry the drawn animal's name? See PREREG68_PLANT_ANIMALS.md.
Stdlib + random only. Output: results68/name_match.json"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import images_dir  # noqa: E402  (portability: no hard-coded paths)
import json, re, random, glob, hashlib, itertools
from pathlib import Path
from math import comb
BASE = Path(__file__).resolve().parent.parent
inv = json.load(open(BASE/'data68/inventory68.json'))
lex = json.load(open(BASE/'data68/lexicon68.json'))['entries']
ctl = json.load(open(BASE/'data68/control_psa68.json'))
d26 = json.load(open(BASE/'data26/prior_research_by_page.json'))['entries']

# inspected pages = image file ids
insp = set()
LIB = BASE/'library/manuscripts/voynich/source'
if not LIB.exists(): LIB = images_dir()  # images are not in git
for p in glob.glob(str(LIB/'*.jpg')):
    m = re.search(r'\d{4}-(f(\d+)[rv])\.jpg', p)
    if m and (1 <= int(m.group(2)) <= 57 or 87 <= int(m.group(2)) <= 100): insp.add(m.group(1))
def page_ok(pg):
    if pg in insp: return pg
    m = re.fullmatch(r'(f\d+[rv])\d', pg or '')
    return m.group(1) if m and m.group(1) in insp else None
rows = {}
for e in d26:
    if e['kind'] == 'plant_id' and page_ok(e['page']):
        rows.setdefault(page_ok(e['page']), []).append(e)
pool = sorted(rows)
CIRC_POSSIBLE = {'pr0142', 'pr0163'}   # f33r Mandragora? (ELV), f43v Bistorta? (ThP)
T1 = [x for x in lex if x['tier'] == 'T1']
def classes(page, entries, drop=frozenset(), extra=()):
    cl = set()
    texts = [(e['id'], e['claim']) for e in rows.get(page, []) if e['id'] not in drop] + list(extra)
    for _id, t in texts:
        for x in entries:
            if re.search(x['regex'], t, re.I): cl |= set(x['classes'])
    return cl
pairs = [(a['page'], a['class']) for a in inv['tierA']]
def run(entries, drop=frozenset(), extra_by_page=None, collapse=None, B=100000, seed=68001):
    extra_by_page = extra_by_page or {}
    def cls(pg, own=False):
        c = classes(pg, entries, drop if own else frozenset(), extra_by_page.get(pg, ()) if own else ())
        if collapse: c = {collapse.get(x, x) for x in c}
        return c
    def pc(c): return collapse.get(c, c) if collapse else c
    obs = [pc(c) in cls(pg, own=True) for pg, c in pairs]
    # per pair match probability on other pool pages (all IDs kept in pool)
    probs = []
    for pg, c in pairs:
        others = [q for q in pool if q != pg]
        probs.append(sum(pc(c) in cls(q) for q in others) / len(others))
    # exact Poisson-binomial
    dist = [1.0]
    for p in probs:
        nd = [0.0]*(len(dist)+1)
        for k, v in enumerate(dist): nd[k] += v*(1-p); nd[k+1] += v*p
        dist = nd
    K = sum(obs)
    p_exact = sum(dist[K:])
    rng = random.Random(seed); sims = []
    for _ in range(B):
        sims.append(sum(rng.random() < p for p in probs))
    mu = sum(sims)/B; sd = (sum((s-mu)**2 for s in sims)/B)**.5
    return dict(K=K, matched_pairs=[pairs[i][0] for i, o in enumerate(obs) if o], per_pair_null_rate=dict(zip([p for p, _ in pairs], [round(x, 4) for x in probs])),
                null_mean=round(mu, 4), null_sd=round(sd, 4), z=round((K-mu)/sd, 2) if sd else None, ratio=round(K/mu, 1) if mu else None,
                p_mc=(sum(s >= K for s in sims)+1)/(B+1), p_exact=p_exact, p_min_attainable_K5=sum(dist[5:]), p_at_K2=sum(dist[2:]))
res = {'pool_pages': len(pool), 'inspected_pages': len(insp), 'tierA_pairs': pairs}
res['A1_strict'] = run(T1)
res['A2_liberal'] = run(lex)
res['A3_liberal_no_circular'] = run(lex, drop=CIRC_POSSIBLE | {'OWNER'})
owner = {'f25v': [('OWNER', 'Arisaema dracontium (green dragon)'), ('OWNER', 'Dracunculus vulgaris (dragon arum)')]}
lexS1 = lex + [{'regex': 'dracunc|dracont', 'classes': ['dragon', 'snake'], 'tier': 'S1', 'key': 'dracunculus'}]
res['S1_with_Owner_f25v'] = run(lexS1, extra_by_page=owner)
lexS2 = lex + [{'regex': 'leontopod', 'classes': ['lion'], 'tier': 'S2', 'key': 'leontopodium'}]
res['S2_beast_collapse'] = run(lexS2, collapse={'dragon': 'beast', 'lion': 'beast'})
# which pool pages match each class (liberal)
res['pool_matches_liberal'] = {c: [q for q in pool if c in classes(q, lex)] for c in ('dragon', 'snake', 'human')}
res['pool_matches_strict'] = {c: [q for q in pool if c in classes(q, T1)] for c in ('dragon', 'snake', 'human')}
res['own_page_ids'] = {pg: [(e['id'], e['researcher'][:30], e['claim'][:90]) for e in rows.get(pg, [])] for pg, _ in pairs}

# B: control herbal
def fisher(a, b, c, d):
    n = a+b+c+d; r1 = a+b; c1 = a+c
    def pr(x): return comb(r1, x)*comb(n-r1, c1-x)/comb(n, c1)
    p0 = pr(a); return sum(pr(x) for x in range(max(0, r1+c1-n), min(r1, c1)+1) if pr(x) <= p0+1e-12)
cm = ctl['pages']
def ctl_items(strict):
    out = []
    for pg in cm:
        for dr in pg['drawn']:
            nc = set(pg['name_classes'])
            if strict: nc -= {'human'}      # mandrake 'human' is T2 only
            out.append((pg['id'], dr, dr in nc))
    return out
vo_lib = [pg in res['A2_liberal']['matched_pairs'] for pg, _ in pairs]
vo_str = [pg in res['A1_strict']['matched_pairs'] for pg, _ in pairs]
B = {}
for nm, vo, st in (('liberal', vo_lib, False), ('strict', vo_str, True)):
    ci = ctl_items(st); a = sum(vo); b = len(vo)-a; c = sum(x[2] for x in ci); d = len(ci)-c
    B[nm] = dict(voynich=f'{a}/{len(vo)}', control=f'{c}/{len(ci)}', fisher_p=fisher(a, b, c, d), control_items=[(x[0], x[1], x[2]) for x in ci])
# reverse: pages whose name carries dragon/snake/human -> drawn with that animal
three = {'dragon', 'snake', 'human'}
vp = [q for q in pool if classes(q, lex) & three]
vdrawn = [q for q in vp if q in {a['page'] for a in inv['tierA'] if a['class'] in classes(q, lex)}]
cp = [pg for pg in cm if set(pg['name_classes']) & three]
cdrawn = [pg for pg in cp if set(pg['drawn']) & set(pg['name_classes'])]
a, b, c, d = len(vdrawn), len(vp)-len(vdrawn), len(cdrawn), len(cp)-len(cdrawn)
B['reverse_liberal'] = dict(voynich=f'{a}/{len(vp)}', voynich_pages=vp, control=f'{c}/{len(cp)}', fisher_p=fisher(a, b, c, d))
B['animal_page_rate'] = dict(voynich=f"{len(inv['tierA'])}/{len(insp)}", control=f"{sum(1 for p in cm if p['drawn'])}/{len(cm)}")
res['B_control'] = B
# Holm over A1, A2, A3, B(liberal)
fam = {'A1': res['A1_strict']['p_exact'], 'A2': res['A2_liberal']['p_exact'], 'A3': res['A3_liberal_no_circular']['p_exact'], 'B': B['liberal']['fisher_p']}
order = sorted(fam, key=fam.get); m = len(fam); adj = {}; run_max = 0
for i, k in enumerate(order):
    run_max = max(run_max, min(1, (m-i)*fam[k])); adj[k] = run_max
res['holm'] = {'raw': fam, 'adjusted': adj}
res['sources_hash'] = {f: hashlib.sha256(open(BASE/f, 'rb').read()).hexdigest()[:16] for f in ('data26/prior_research_by_page.json', 'data68/lexicon68.json', 'data68/inventory68.json', 'data68/control_psa68.json')}
json.dump(res, open(BASE/'results68/name_match.json', 'w'), indent=1, default=str)
print(json.dumps({k: res[k] for k in ('pool_pages', 'A1_strict', 'A2_liberal', 'A3_liberal_no_circular', 'S1_with_Owner_f25v', 'S2_beast_collapse', 'pool_matches_liberal', 'pool_matches_strict', 'B_control', 'holm')}, indent=1, default=str))
