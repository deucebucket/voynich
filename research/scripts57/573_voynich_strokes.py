"""Round 57 part C (descriptive): Voynich stroke-count series and one-stroke minimal pairs, against controls.
Prereg: scripts57/PREREG57_MARK_SYMBOLISM.md part C.  Corpus 10b voynich_running; controls latin_bede, italian_dante,
encrypted Bede (lib10.substitution_encrypt seed 1), Timm fake (scripts23/sf23/nulls.timm_tokens seed 8),
within-page shuffle (seed 20261117).  Writes results57/voynich_strokes.json.  No meaning is assigned to any glyph."""
import json, sys, random, collections
from pathlib import Path
import numpy as np
BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / 'scripts10')); sys.path.insert(0, str(BASE / 'scripts23'))
import lib10 as L
from sf23.nulls import timm_tokens
OUT = BASE / 'results57'

V_SUBS = [('k', 't'), ('f', 'p'), ('k', 'f'), ('t', 'p'), ('ch', 'sh'), ('ckh', 'cth'), ('cfh', 'cph'), ('ckh', 'cfh'), ('cth', 'cph')]
V_RUNS = ['i', 'e']
LAT_SUBS = [('n', 'm'), ('c', 'e'), ('l', 't'), ('i', 'l')]


def types_of(tokens):
    return collections.Counter(tuple(t['u']) for t in tokens)


def neighbours(w, subs, runs):
    """Yield (neighbour tuple, position index, rule) for one-stroke edits of the unit tuple w."""
    n = len(w)
    for i, u in enumerate(w):
        for a, b in subs:
            for x, y in ((a, b), (b, a)):
                if u == x:
                    yield w[:i] + (y,) + w[i + 1:], i, f'{a}-{b}'
    for r in runs:
        i = 0
        while i < n:
            if w[i] == r:
                j = i
                while j < n and w[j] == r:
                    j += 1
                yield w[:j] + (r,) + w[j:], i, f'{r}+1'
                if j - i >= 2:
                    yield w[:i] + w[i + 1:], i, f'{r}-1'
                i = j
            else:
                i += 1


def minimal_pair_stats(C, subs, runs, detail=False):
    typeset = set(C)
    elig = [w for w, c in C.items() if c >= 2]
    hit_types, hit_tok, tot_tok = 0, 0, 0
    pos = collections.Counter(); rule = collections.Counter()
    for w in elig:
        tot_tok += C[w]
        found = False
        for nb, i, r in neighbours(w, subs, runs):
            if nb in typeset and nb != w:
                found = True
                if detail:
                    pos['initial' if i == 0 else 'final' if i == len(w) - 1 else 'medial'] += 1
                    rule[r] += 1
        if found:
            hit_types += 1; hit_tok += C[w]
    out = dict(n_types=len(elig), share_types=hit_types / len(elig), share_tokens=hit_tok / tot_tok)
    if detail:
        out['positions'] = dict(pos); out['rules'] = dict(rule.most_common())
    return out


def own_null(C, n_rules, seed, nsets=30):
    units = collections.Counter()
    for w, c in C.items():
        for u in w:
            units[u] += c
    top = [u for u, _ in units.most_common(20)]
    rng = random.Random(seed)
    allpairs = [(a, b) for i, a in enumerate(top) for b in top[i + 1:]]
    vals = []
    for s in range(nsets):
        subs = rng.sample(allpairs, n_rules)
        vals.append(minimal_pair_stats(C, subs, [])['share_types'])
    return np.array(vals)


def evaluate(name, tokens, subs, runs, seed):
    C = types_of(tokens)
    obs = minimal_pair_stats(C, subs, runs, detail=True)
    null = own_null(C, len(subs) + len(runs), seed)
    obs_subs_only = minimal_pair_stats(C, subs, [])['share_types']
    null_subs = own_null(C, len(subs), seed + 1)
    return dict(corpus=name, rule_set=[f'{a}-{b}' for a, b in subs] + [f'{r} run +-1' for r in runs], **obs,
                own_null_mean=float(null.mean()), own_null_sd=float(null.std()), z=float((obs['share_types'] - null.mean()) / (null.std() or 1e-9)),
                ratio=float(obs['share_types'] / null.mean()) if null.mean() else None,
                substitutions_only=dict(share_types=obs_subs_only, null_mean=float(null_subs.mean()), null_sd=float(null_subs.std()),
                                        z=float((obs_subs_only - null_subs.mean()) / (null_subs.std() or 1e-9))))


def stroke_series(tokens):
    c = collections.Counter(u for t in tokens for u in t['u'])
    irun, erun = collections.Counter(), collections.Counter()
    after_i = collections.Counter()
    for t in tokens:
        u = t['u']; i = 0
        while i < len(u):
            if u[i] in ('i', 'e'):
                j = i
                while j < len(u) and u[j] == u[i]:
                    j += 1
                (irun if u[i] == 'i' else erun)[j - i] += 1
                if u[i] == 'i':
                    after_i[u[j] if j < len(u) else '#'] += 1
                i = j
            else:
                i += 1
    g = {k: c[k] for k in ('k', 't', 'f', 'p', 'ckh', 'cth', 'cfh', 'cph', 'ch', 'sh')}
    tot_g = g['k'] + g['t'] + g['f'] + g['p']
    return dict(units=g,
                gallows_one_loop_k_f=(g['k'] + g['f']) / tot_g, gallows_two_loops_t_p=(g['t'] + g['p']) / tot_g,
                gallows_with_left_bar_f_p=(g['f'] + g['p']) / tot_g,
                benched_share_of_all_gallows=(g['ckh'] + g['cth'] + g['cfh'] + g['cph']) / (tot_g + g['ckh'] + g['cth'] + g['cfh'] + g['cph']),
                sh_share_of_ch_sh=g['sh'] / (g['ch'] + g['sh']),
                i_run_lengths=dict(sorted(irun.items())), e_run_lengths=dict(sorted(erun.items())),
                unit_after_i_run=dict(after_i.most_common(8)))


def main():
    V = L.load_corpus('voynich_running', version='10b')
    bede = L.load_corpus('latin_bede', version='10b')
    dante = L.load_corpus('italian_dante', version='10b')
    enc, key = L.substitution_encrypt(bede, seed=1)
    timm = timm_tokens(V, 8)
    shuf = L.shuffle_tokens(V, 'within_page', 20261117)
    enc_subs = [(key[a], key[b]) for a, b in LAT_SUBS if a in key and b in key]
    res = {'series_voynich': stroke_series(V)}
    rows = [evaluate('voynich_running', V, V_SUBS, V_RUNS, 1),
            evaluate('latin_bede', bede, LAT_SUBS, [], 2),
            evaluate('italian_dante', dante, LAT_SUBS, [], 3),
            evaluate('encrypted_bede', enc, enc_subs, [], 2),
            evaluate('timm_fake', timm, V_SUBS, V_RUNS, 4),
            evaluate('voynich_shuffled_within_page', shuf, V_SUBS, V_RUNS, 1)]
    # positive control: Bede with an n->m variant planted for 20% of its frequency>=2 types containing n
    rng = random.Random(57)
    C = types_of(bede)
    cand = [w for w, c in C.items() if c >= 2 and 'n' in w]
    k = int(0.2 * sum(1 for w, c in C.items() if c >= 2))
    planted = list(bede)
    for w in rng.sample(cand, min(k, len(cand))):
        pos = [i for i, u in enumerate(w) if u == 'n']
        i = rng.choice(pos)
        v = list(w[:i]) + ['m'] + list(w[i + 1:])
        planted.append(dict(bede[0], w=''.join(v), u=v))
    pc = evaluate('latin_bede_planted_n_to_m', planted, LAT_SUBS, [], 2)
    pc['n_planted'] = min(k, len(cand)); pc['pass_z_gt_3'] = pc['z'] > 3
    res['minimal_pairs'] = rows
    res['positive_control'] = pc
    res['note'] = ('Encrypted Bede uses the Latin one-stroke set mapped through its key: identical to Bede by construction (sanity check). '
                   'The within-page shuffle keeps the type inventory, so type-level shares equal voynich_running by construction. '
                   'Voynich and Latin rule sets differ in size and kind, so the cross-corpus comparison is the z against each corpus\'s own random-pair null.')
    json.dump(res, open(OUT / 'voynich_strokes.json', 'w'), indent=1)
    print(json.dumps(res['series_voynich'], indent=1))
    for r in rows + [pc]:
        print(r['corpus'], round(r['share_types'], 4), round(r['share_tokens'], 4), 'null', round(r['own_null_mean'], 4), '+-', round(r['own_null_sd'], 4), 'z', round(r['z'], 2),
              'subs-only z', round(r['substitutions_only']['z'], 2), r.get('positions'))


if __name__ == '__main__':
    main()
