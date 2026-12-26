# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 100 addendum 3 (dated exploratory): [project hypothesis, see Research Questions in the ledger].
GLOBAL transform test: each source set is fitted with ONE fixed orientation applied to all its signs (identity, vertical flip
= mirTB, horizontal flip = mirLR, 180 deg), modifications free within that orientation, merges excluded; plus a
per-pair FREE-flip baseline (each pair takes the best of the four orientations at no grammar cost).
Nulls: the same five fits for pooled complexity-matched pseudo-scripts (B = 200) and for every coherent null script.
-> results100/derived/global_flip.json.  Usage: run <chunk> <n> | merge <n>.  Shapes only."""
import importlib.util, json, sys
from pathlib import Path
import numpy as np
import lib100d as D

ORS = ["id", "mirTB", "mirLR", "rot180"]
IDX = {o: [D.VRULES.index((o, m)) for m in D.MODS] for o in ORS}     # 14 rules each; position 0 = (o, none)
B_NULL = 200


def _imp(name, f):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).parent / f); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); return m


def gains5(F, data, idx, lam=20):
    G = data.group("voy"); idx = np.asarray(idx); k = len(idx); n = G["n"]
    Bm = D.pair_bits(G["Dv"][idx], G["DL"][idx], G["DR"][idx], G["DpY"], G["DpX"], lam)
    K = np.log2(k) + lam
    out = []
    for o in ORS:
        L, _, _ = D.fit(np.ascontiguousarray(Bm[:, IDX[o]]), K); out.append(n * K - L)
    free = np.min(np.stack([Bm[:, IDX[o]] for o in ORS]), 0)
    L, _, _ = D.fit(free, K); out.append(n * K - L)
    return np.array(out)


def run(chunk, nch):
    F = _imp("f1053", "1053_fit.py"); G = _imp("g1060", "1060_date_gradient.py"); data, tj = G.load(F); pool = F.Pool(data)
    sets = F.PRIMARY + F.SECONDARY + F.EXTRA + [s for s in ("bastarda_ljs174",) if s in data.man["sets"]]
    out = {}
    for j, s in enumerate(sets):
        if j % nch != chunk: continue
        subs = F.subsets(data.man["sets"][s]); obs = np.mean([gains5(F, data, F.six(data, x)) for x in subs], 0)
        rng = np.random.default_rng(100)
        null = np.array([np.mean([gains5(F, data, F.six(data, pool.pseudo(x, rng))) for x in subs], 0) for _ in range(B_NULL)])
        coh = {}
        for sc, ids in pool.scripts.items():
            if len(ids) < len(subs[0]): continue
            coh[sc] = np.mean([gains5(F, data, F.six(data, pool.coherent(sc, x))) for x in subs], 0).tolist()
        def spread(v): s4 = np.sort(v[:4]); return s4[-1] - s4[-2]          # best global orientation minus runner-up
        sp_null = np.array([spread(v) for v in null]); sp_coh = [spread(np.array(v)) for v in coh.values()]
        out[s] = dict(cols=ORS + ["free_flip"], obs=obs.tolist(), null_mean=null.mean(0).tolist(), null_sd=null.std(0).tolist(),
                      excess=(obs - null.mean(0)).tolist(), p=((1 + (null >= obs[None]).sum(0)) / (B_NULL + 1)).tolist(),
                      best_global=ORS[int(np.argmax(obs[:4]))], spread=float(spread(obs)),
                      spread_p_vs_pseudo=float((1 + (sp_null >= spread(obs)).sum()) / (B_NULL + 1)),
                      spread_rank_vs_coherent="%d/%d" % (1 + sum(x >= spread(obs) for x in sp_coh), len(sp_coh) + 1),
                      free_flip_inflation_obs=float(obs[4] - obs[0]), free_flip_inflation_null=float((null[:, 4] - null[:, 0]).mean()),
                      coherent_best_global_counts={o: sum(int(np.argmax(v[:4])) == i for v in coh.values()) for i, o in enumerate(ORS)},
                      coherent_mean=np.mean(list(coh.values()), 0).tolist())
        print(chunk, s, [round(x, 1) for x in out[s]["excess"]], out[s]["best_global"], round(out[s]["spread"], 1), out[s]["spread_p_vs_pseudo"], flush=True)
        F.jdump(out, D.CACHE / ("flip_part%d.json" % chunk))


def merge(nch):
    out = {}
    for c in range(nch): out.update(json.load(open(D.CACHE / ("flip_part%d.json" % c))))
    json.dump(out, open(D.OUT / "global_flip.json", "w"), indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "run": run(int(sys.argv[2]), int(sys.argv[3]))
    else: merge(int(sys.argv[2]))
