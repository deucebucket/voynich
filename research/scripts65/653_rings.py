#!/usr/bin/env python3
"""Round 65 T3 (prereg): ring texts of the nine rosettes vs the rings of the rest of the book (round-43 data).
Output results65/t3_rings.json."""
import json, random, collections
import numpy as np
from lib65 import *  # noqa

SEED = 6503
rows = [json.loads(l) for l in open(BASE / "data/eva_words.jsonl")]
rings = collections.OrderedDict()
for d in rows:
    if d["line_type"] == "circle": rings.setdefault((d["page_id"], d["line_id"]), []).append(d["word"])
ros = {}
for (pg, lid), ws in rings.items():
    if pg == "fRos":
        n = int(lid.split(":")[1])
        if n in RING_CIRCLE: ros[RING_CIRCLE[n]] = ws
other = [(pg, lid, ws) for (pg, lid), ws in rings.items() if pg != "fRos" and len(ws) >= 5]
spiral = rings[("fRos", "fRos:36")]
allring = [w for ws in rings.values() for w in ws]
TOP30 = set(w for w, _ in collections.Counter(allring).most_common(30))

def meas(ws):
    n = len(ws); u = [len(units(w)) for w in ws]
    return dict(words=n, mean_units=float(np.mean(u)), ttr=len(set(ws)) / n,
                o=sum(w.startswith("o") for w in ws) / n, otok=sum(w[:2] in ("ot", "ok") for w in ws) / n,
                qo=sum(w.startswith("qo") for w in ws) / n, y_final=sum(w.endswith("y") for w in ws) / n,
                top30=sum(w in TOP30 for w in ws) / n, opener_otok=ws[0][:2] in ("ot", "ok"))
MEAS = ["mean_units", "ttr", "o", "otok", "qo", "y_final", "top30"]

# pooled statistics over a set of rings: word-pooled shares; mean of per-ring TTR
def pooled(rs):
    ws = [w for r in rs for w in r]; n = len(ws)
    return np.array([np.mean([len(units(w)) for w in ws]), np.mean([len(set(r)) / len(r) for r in rs]),
                     sum(w.startswith("o") for w in ws) / n, sum(w[:2] in ("ot", "ok") for w in ws) / n,
                     sum(w.startswith("qo") for w in ws) / n, sum(w.endswith("y") for w in ws) / n,
                     sum(w in TOP30 for w in ws) / n])
def diff(R, O): return pooled(R) - pooled(O)

def perm_null(R, O, n, rng):
    allr = R + O; k = len(R); out = np.empty((n, len(MEAS)))
    # precompute per-ring sums for speed
    P = [(len(r), sum(len(units(w)) for w in r), len(set(r)) / len(r), sum(w.startswith("o") for w in r),
          sum(w[:2] in ("ot", "ok") for w in r), sum(w.startswith("qo") for w in r), sum(w.endswith("y") for w in r),
          sum(w in TOP30 for w in r)) for r in allr]
    P = np.array(P, dtype=float)
    def pool(ix):
        s = P[ix]; n_ = s[:, 0].sum()
        return np.array([s[:, 1].sum() / n_, s[:, 2].mean(), s[:, 3].sum() / n_, s[:, 4].sum() / n_, s[:, 5].sum() / n_, s[:, 6].sum() / n_, s[:, 7].sum() / n_])
    idx = np.arange(len(allr)); obs = pool(idx[:k]) - pool(idx[k:])
    for i in range(n):
        rng.shuffle(idx); out[i] = pool(idx[:k]) - pool(idx[k:])
    return obs, out
def p2(null, obs):
    lo = (1 + np.sum(null <= obs + 1e-12, 0)) / (1 + len(null)); hi = (1 + np.sum(null >= obs - 1e-12, 0)) / (1 + len(null))
    return np.minimum(1, 2 * np.minimum(lo, hi))
def holm(ps):
    order = np.argsort(ps); m = len(ps); out = np.empty(m); run = 0
    for i, j in enumerate(order): run = max(run, min(1, (m - i) * ps[j])); out[j] = run
    return out

if __name__ == "__main__":
    rng = np.random.default_rng(SEED); prng = random.Random(SEED)
    R = [ros[c] for c in NODES]; O = [ws for _, _, ws in other]
    per = {}
    om = [meas(ws) for ws in O]
    for c in NODES:
        m = meas(ros[c])
        m["percentile_vs_other_rings"] = {k: float(np.mean([x[k] < m[k] for x in om]) + 0.5 * np.mean([x[k] == m[k] for x in om])) for k in MEAS + ["words"]}
        per[c] = m
    obs, null = perm_null(R, O, 10000, rng); ps = p2(null, obs); ph = holm(ps)
    seeds = [perm_null(R, O, 1000, np.random.default_rng(65300 + s))[1] for s in range(30)]
    smean = np.mean([s.mean(0) for s in seeds], 0); ssd = np.mean([s.std(0) for s in seeds], 0)
    pooled_tab = {k: dict(rosettes=float(pooled(R)[i]), other=float(pooled(O)[i]), diff=float(obs[i]), p=float(ps[i]), p_holm=float(ph[i]),
                          seeds30=dict(mean=float(smean[i]), sd=float(ssd[i]), z=float((obs[i] - smean[i]) / ssd[i]),
                                       ratio=float(pooled(R)[i] / (pooled(O)[i] + smean[i])) if (pooled(O)[i] + smean[i]) else None))
                  for i, k in enumerate(MEAS)}
    openers = dict(rosettes=sum(per[c]["opener_otok"] for c in NODES), of=9,
                   other_rate=float(np.mean([x["opener_otok"] for x in om])), other_rings=len(om))
    # positive control: herbal-A paragraph words in place of the nine rosette rings
    herb = [d["word"] for d in rows if d["line_type"] == "paragraph" and d.get("section") == "herbal" and d.get("currier_language") == "A"]
    hit_qo = hit_o = 0
    for r in range(200):
        R2 = []
        for ws in R:
            s = prng.randrange(len(herb) - len(ws)); R2.append(herb[s:s + len(ws)])
        o2, n2 = perm_null(R2, O, 2000, rng); pp = p2(n2, o2)
        hit_qo += pp[MEAS.index("qo")] < 0.05; hit_o += pp[MEAS.index("o")] < 0.05
    # negative control
    fp = np.zeros(len(MEAS))
    for r in range(200):
        ix = prng.sample(range(len(O)), 9); R2 = [O[i] for i in ix]; O2 = [O[i] for i in range(len(O)) if i not in ix] + R
        o2, n2 = perm_null(R2, O2, 2000, rng); fp += p2(n2, o2) < 0.05
    # orientation: data10 controls cut into 30-word rings
    import lib10 as L10
    orient = {}
    for name in L10.LANGUAGE_CORPORA:
        toks = L10.load_corpus(name, version="10b"); ws = [t["w"] for t in toks]
        rs = [ws[i:i + 30] for i in range(0, min(len(ws), 30 * 300), 30)]
        orient[name] = dict(mean_units=float(np.mean([len(t["u"]) for t in toks[:9000]])), ttr_30=float(np.mean([len(set(r)) / 30 for r in rs])),
                            y_final=float(np.mean([w.endswith("y") for w in ws[:9000]])))
    vr = [w for (pg, lid), ws in rings.items() if pg != "fRos" for w in ws]
    out = dict(ring_assignment={str(k): v for k, v in RING_CIRCLE.items()}, per_rosette=per,
               spiral_circle7=meas(spiral), clock_ring=dict(words=rings[("fRos", "fRos:113")] + rings[("fRos", "fRos:114")]),
               n_other_rings=len(O), pooled=pooled_tab, openers=openers,
               positive_control=dict(detect_qo=hit_qo / 200, detect_o=hit_o / 200),
               negative_control_fp={k: float(fp[i] / 200) for i, k in enumerate(MEAS)},
               decision={k: bool(ph[i] < 0.05) for i, k in enumerate(MEAS)},
               orientation_controls_30word_rings=orient)
    dump(out, "t3_rings.json")
    print(json.dumps({k: out[k] for k in ("pooled", "openers", "positive_control", "negative_control_fp", "decision", "orientation_controls_30word_rings")}, indent=1))
    for c in NODES: print(c, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in per[c].items() if k != "percentile_vs_other_rings"}, {k: round(v, 2) for k, v in per[c]["percentile_vs_other_rings"].items()})
