"""Review check (fork D): absolute goodness of fit in round 61b.  Reads results61b/fits.json only.
Usage: python3 abs_fit_61b.py <repo root>.  If f/p = d + staff + bar, the M_d cost on f/p should be near the cost on
true d composites; it is about twice that and close to k/t."""
import json, sys, collections, numpy as np
its = json.load(open(sys.argv[1] + '/results61b/fits.json'))['items']
C = lambda it, m: it['fit'][m]['cost']
g = collections.defaultdict(list)
for it in its:
    if it['fit'].get('d') is None: continue
    g[it['unit'] if it['group'] in 'fpkt' and it.get('unit') else it['group']].append(it)
ref = np.array([C(i, 'd') for i in g['synthetic_d']]); q95 = np.quantile(ref, 0.95)
print('group n  M_d_share  mean_r_d  median C_d / C_o / C_loop   share with C_d <= 95th pct of true d composites (%.2f)' % q95)
for k in ('synthetic_d', 'synthetic_o', 'f', 'p', 'k', 't', 'null', 'named'):
    v = g[k]; cd = np.array([C(i, 'd') for i in v])
    rd = [np.log(min(C(i, 'o'), C(i, 'loop')) / C(i, 'd')) for i in v]
    md = np.mean([min(('d', 'o', 'loop'), key=lambda m: C(i, m)) == 'd' for i in v])
    print('%-12s %4d  %.3f  %+.3f  %.2f / %.2f / %.2f   %.3f' % (k, len(v), md, np.mean(rd), np.median(cd),
          np.median([C(i, 'o') for i in v]), np.median([C(i, 'loop') for i in v]), np.mean(cd <= q95)))
