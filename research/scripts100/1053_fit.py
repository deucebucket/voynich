"""Round 100: MDL grammar fit of every source set to the Voynich inventory, nulls (pooled complexity-matched pseudo-scripts,
coherent null scripts, scrambled Voynich), positive / negative controls, X and Y rule contributions.  PREREG100 sections 3-8d.
-> results100/derived/fit.json.  Usage: 1053_fit.py [part] [nparts] (parts are merged by 1053_fit.py merge).
Shapes only; pairings are shape derivation candidates, not readings."""
import json, sys, time
import numpy as np
import lib100d as D

PRIMARY = ["goth_tex", "goth_frak", "cappelli", "alch_pre", "alch_later", "alch_uni", "planet_apoth", "latin_min", "roman_num",
           "marks_pre", "marks_later"]
SECONDARY = ["masons_pre", "masons_later", "runes", "latin_cap", "greek_min", "greek_cap"]
EXTRA = ["cipher_pre1450", "lavinde_k03"]          # dated exploratory addendum (PREREG100_ADDENDUM_LAVINDE.md)
KMAX, R, B, LAMS = 24, 20, 1000, (20, 10, 40)
B_CAL = 200


class Data:
    def __init__(self, extra=False):
        parts = [np.load(D.CACHE / ("dist_%d.npz" % c)) for c in range(2)]
        if extra: parts += [np.load(f) for f in sorted(D.CACHE.glob("dist_x*.npz"))]
        self.tg = list(parts[0]["targets"]); self.tix = {t: i for i, t in enumerate(self.tg)}
        src = [s for p in parts for s in p["sources"]]; self.six = {s: i for i, s in enumerate(src)}
        self.Dv = np.concatenate([p["Dv"] for p in parts]).astype(np.float32)
        self.Dh = np.concatenate([p["Dh"] for p in parts]).astype(np.float32)
        self.DpY = parts[0]["DpY"].astype(np.float32); self.DpX = parts[0]["DpX"].astype(np.float32)
        self.man = json.load(open(D.OUT / "sets.json")); self.cx = self.man["complexity"]
        if extra:
            ex = json.load(open(D.OUT / "sets_extra.json")); self.man["sets"].update(ex["sets"]); self.cx.update(ex["complexity"])
        self.groups = {}

    def group(self, g):
        if g not in self.groups:
            ti = np.array([self.tix[t] for t in self.man["targets"][g]])
            self.groups[g] = dict(Dv=self.Dv[:, :, ti], DL=self.Dh[:, 2 * ti], DR=self.Dh[:, 2 * ti + 1],
                                  DpY=np.stack([self.DpY[2 * ti], self.DpY[2 * ti + 1]]), DpX=np.stack([self.DpX[2 * ti], self.DpX[2 * ti + 1]]), n=len(ti))
        return self.groups[g]


def gain(data, g, idx, lam=20, allowed=None, detail=False):
    G = data.group(g); idx = np.asarray(idx); k = len(idx); n = G["n"]
    Bm = D.pair_bits(G["Dv"][idx], G["DL"][idx], G["DR"][idx], G["DpY"], G["DpX"], lam)
    K = np.log2(k) + lam * 1.0
    L, gram, det = D.fit(Bm, K, allowed=allowed, return_detail=detail)
    return n * K - L, gram, det


NOX = np.ones(D.NR, bool); NOX[D.X_RULES] = False
NOY = np.ones(D.NR, bool); NOY[D.Y_RULES] = False


def multi(data, g, idx):
    """gains for lambda 20/10/40 and the X / Y ablations (lambda 20)."""
    g20 = gain(data, g, idx, 20)[0]
    return np.array([g20, gain(data, g, idx, 10)[0], gain(data, g, idx, 40)[0],
                     g20 - gain(data, g, idx, 20, NOX)[0], g20 - gain(data, g, idx, 20, NOY)[0]])


def subsets(ids, seed=100):
    if len(ids) <= KMAX: return [list(ids)]
    rng = np.random.default_rng(seed)
    return [list(np.array(ids)[np.sort(rng.choice(len(ids), KMAX, replace=False))]) for _ in range(R)]


class Pool:
    def __init__(self, data, exclude=()):
        self.data = data
        self.scripts = {sc: ids for sc, ids in data.man["null"].items() if sc not in exclude}
        self.all = [g for ids in self.scripts.values() for g in ids]
        c = np.array([data.cx[g] for g in self.all]); self.edges = np.quantile(c, np.linspace(0, 1, 11)[1:-1])
        self.dec = np.searchsorted(self.edges, c); self.byd = {d: np.flatnonzero(self.dec == d) for d in range(10)}

    def pseudo(self, members, rng):
        out, used = [], set()
        for m in members:
            cand = [i for i in self.byd[int(np.searchsorted(self.edges, self.data.cx[m]))] if i not in used]
            i = int(rng.choice(cand)); used.add(i); out.append(self.all[i])
        return out

    def coherent(self, sc, members):
        ids = list(self.scripts[sc]); cx = {g: self.data.cx[g] for g in ids}; out = []
        for m in sorted(members, key=lambda x: -self.data.cx[x]):
            g = min(ids, key=lambda x: abs(cx[x] - self.data.cx[m])); ids.remove(g); out.append(g)
        return out


def six(data, ids): return [data.six[g] for g in ids]


def test(data, g, set_ids, pool, b=B, seed=100, full=True):
    """observed (mean over subsets), pooled null (b replicates), coherent scripts. full: lambdas + X/Y ablations."""
    subs = subsets(set_ids, seed); k = len(subs[0])
    f = (lambda idx: multi(data, g, idx)) if full else (lambda idx: np.array([gain(data, g, idx)[0]]))
    obs = np.mean([f(six(data, s)) for s in subs], 0)
    rng = np.random.default_rng(seed + 7)
    null = np.array([np.mean([f(six(data, pool.pseudo(s, rng))) for s in subs], 0) for _ in range(b)])
    coh = {}
    for sc, ids in pool.scripts.items():
        if len(ids) < k: continue
        coh[sc] = float(np.mean([gain(data, g, six(data, pool.coherent(sc, s)))[0] for s in subs]))
    p = (1 + (null >= obs[None]).sum(0)) / (b + 1)
    out = dict(k=k, n_subsets=len(subs), obs=obs.tolist(), null_mean=null.mean(0).tolist(), null_sd=null.std(0).tolist(),
               z=((obs - null.mean(0)) / (null.std(0) + 1e-9)).tolist(), p=p.tolist(), coherent=coh,
               coherent_max=max(coh.values()) if coh else None, above_all_coherent=bool(bool(coh) and obs[0] > max(coh.values())),
               coherent_rank=1 + sum(v >= obs[0] for v in coh.values()), n_coherent=len(coh),
               coherent_z=float((obs[0] - np.mean(list(coh.values()))) / (np.std(list(coh.values())) + 1e-9)) if coh else None)
    out["ratio"] = obs[0] / out["null_mean"][0] if out["null_mean"][0] else None
    out["cols"] = ["gain_l20", "gain_l10", "gain_l40", "X_contribution", "Y_contribution"][:len(obs)]
    return out


def describe(data, g, set_ids):
    """full-set fit (k = |S|) with the assignment: recovered grammar, rule use, pairings."""
    idx = six(data, set_ids); gn, gram, det = gain(data, g, idx, 20, detail=True)
    tg = data.man["targets"][g]; G = data.group(g)
    pairs = []
    for d in det:
        if d["source"] is None: continue
        r = d["rule"]; s = set_ids[d["source"]]; v = d["target"]
        Dval = float(G["Dv"][idx[d["source"]], D.VRULES.index(tuple(r.split("|"))), v]) if "|" in r else None
        pairs.append(dict(target=tg[v], source=s, rule=r, D=Dval, bits=d["bits"]))
    use = {}
    for p in pairs: use[p["rule"]] = use.get(p["rule"], 0) + 1
    return dict(gain=gn, grammar=[D.RULES[i] for i in gram], rule_use=use, n_explained=len(pairs), pairs=sorted(pairs, key=lambda p: p["bits"]))


def jdump(o, f):
    def conv(x):
        if isinstance(x, (np.bool_,)): return bool(x)
        if isinstance(x, np.integer): return int(x)
        if isinstance(x, np.floating): return float(x)
        if isinstance(x, np.ndarray): return x.tolist()
        raise TypeError(type(x))
    json.dump(o, open(f, "w"), default=conv, indent=1)


def run(part, nparts):
    data = Data(extra=True); t0 = time.time(); out = {}
    pool = Pool(data)
    jobs = [("set", s) for s in PRIMARY + SECONDARY + EXTRA] + [("pc1", s) for s in sorted(data.man["pc1"])] + [("pc2", s) for s in ("latin_cap", "greek_cap")] \
        + [("neg", s) for s in ("ethiopic", "thai", "tamil", "georgian", "armenian")] + [("cal", sc) for sc in sorted(data.man["null"])]
    for j, (kind, s) in enumerate(jobs):
        if j % nparts != part: continue
        if kind == "set":
            r = test(data, "voy", data.man["sets"][s], pool)
            r["describe"] = describe(data, "voy", data.man["sets"][s])
            r["scrambled"] = {}
            for sd in range(1, 6):
                gs = "scr%d" % sd; subs = subsets(data.man["sets"][s])
                r["scrambled"][gs] = float(np.mean([gain(data, gs, six(data, x))[0] for x in subs]))
            out["set|" + s] = r
        elif kind == "pc1":
            src = data.man["sets"]["latin_min_libserif"]; g = "pc1_" + s
            r = test(data, g, src, pool, full=False); r["describe"] = describe(data, g, src); r["truth"] = data.man["pc1"][s]
            out["pc1|" + s] = r
        elif kind == "pc2":
            p2 = Pool(data, exclude=("cherokee",))
            r = test(data, "cherokee", data.man["sets"][s], p2, full=False); r["describe"] = describe(data, "cherokee", data.man["sets"][s])
            out["pc2|" + s] = r
        elif kind == "neg":
            p3 = Pool(data, exclude=(s,))
            r = test(data, "tgt_" + s, data.man["sets"]["latin_min"], p3, b=B_CAL, full=False)
            out["neg|" + s] = r
        elif kind == "cal":
            p4 = Pool(data, exclude=(s,))
            r = test(data, "voy", data.man["null"][s], p4, b=B_CAL, full=False); r.pop("coherent")
            out["cal|" + s] = r
        print(part, kind, s, "%.0fs" % (time.time() - t0), flush=True)
        jdump(out, D.CACHE / ("fit_part%d.partial.json" % part))
    jdump(out, D.CACHE / ("fit_part%d.json" % part))


def merge(nparts):
    out = {}
    for p in range(nparts): out.update(json.load(open(D.CACHE / ("fit_part%d.json" % p))))
    prim = [k for k in out if k.startswith("set|") and k[4:] in PRIMARY]
    hp = D.holm([out[k]["p"][0] for k in prim])
    for k, h in zip(prim, hp):
        out[k]["holm_p"] = float(h); out[k]["beats_null"] = bool(h < 0.05 and out[k]["above_all_coherent"])
    cal = [k for k in out if k.startswith("cal|")]
    out["_calibration"] = dict(n=len(cal), fp_p05=sum(out[k]["p"][0] < 0.05 for k in cal), fp_p05_and_top=sum(out[k]["p"][0] < 0.05 for k in cal))
    jdump(out, D.OUT / "fit.json")


if __name__ == "__main__":
    if sys.argv[1] == "merge": merge(int(sys.argv[2]))
    else: run(int(sys.argv[1]), int(sys.argv[2]))
