#!/usr/bin/env python3
"""Round 61c step 2 (PREREG61c): calibrate the decision threshold on the calibration split, fix it, apply it once
to the held-out split.  Controls PC1-PC3 on held-out composites; primary P1 (held-out f/p vs k/t, same hands);
secondary S1-S4 (own Holm family); descriptive shares and named cases.  Reads results61c/fits.json, writes
results61c/tests.json.  CPU only.  Usage: python3 scripts61c/61c2_tests.py"""
import json, sys
from collections import Counter
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib61c as L

B = 10000; SEED = 61205
GRID = np.round(np.arange(-1.0, 1.0001, 0.005), 3)
HANDS = ("1", "2", "3", "5")
MODELS = ("d_real", "o_real", "loop", "two_lobe")


def wilson(k, n, z=1.96):
    if n == 0: return (None, None)
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(float(c - h), 3), round(float(c + h), 3))


def calibrate(pos, negs):
    """theta maximising TPR(pos) - max_k FPR(neg_k); the median of the maximising set."""
    J = []
    for th in GRID:
        tpr = np.mean(pos > th); fpr = max(np.mean(n > th) for n in negs.values())
        J.append(tpr - fpr)
    J = np.array(J); best = np.flatnonzero(J >= J.max() - 1e-12)
    th = float(GRID[best[len(best) // 2]])
    return th, float(J.max()), dict(tpr=float(np.mean(pos > th)), **{"fpr_" + k: float(np.mean(v > th)) for k, v in negs.items()})


def strat_perm(x, lab, strata, rng, stat="rate"):
    """one-sided: group 1 > group 0, labels permuted within strata.  Statistic: Mantel-Haenszel-weighted
    difference of means (w_h = n1 n0 / (n1 + n0))."""
    x, lab, strata = np.asarray(x, float), np.asarray(lab, int), np.asarray(strata)
    S = [np.flatnonzero(strata == h) for h in np.unique(strata)]
    S = [s for s in S if 0 < lab[s].sum() < len(s)]
    def T(l):
        num = den = 0.0
        for s in S:
            a, b = x[s][l[s] == 1], x[s][l[s] == 0]
            w = len(a) * len(b) / (len(a) + len(b)); num += w * (a.mean() - b.mean()); den += w
        return num / den
    obs = T(lab); nd = np.empty(B); l2 = lab.copy()
    for i in range(B):
        for s in S: l2[s] = rng.permutation(lab[s])
        nd[i] = T(l2)
    keep = np.concatenate(S) if S else np.array([], int)
    a, b = x[keep][lab[keep] == 1], x[keep][lab[keep] == 0]
    return dict(n_a=int(len(a)), n_b=int(len(b)), mean_a=float(a.mean()), mean_b=float(b.mean()), mh_diff=float(obs),
                null_mean=float(nd.mean()), null_sd=float(nd.std()), z=float((obs - nd.mean()) / (nd.std() + 1e-12)),
                ratio=float(a.mean() / b.mean()) if b.mean() else None, p=float((1 + (nd >= obs).sum()) / (B + 1)), B=B,
                strata=[str(strata[s[0]]) for s in S])


def holm(ps):
    ps = np.asarray(ps, float); o = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0
    for r, i in enumerate(o):
        run = max(run, (m - r) * ps[i]); adj[i] = min(1.0, run)
    return adj.tolist()


def main():
    F = json.load(open(L.OUT / "fits.json"))
    items = [it for it in F["items"] if "error" not in it["fit"]]
    n_err = len(F["items"]) - len(items)
    for it in items:
        c = {k: it["fit"][k]["cost"] for k in MODELS}
        it["m"] = L.score_m(c)
        it["best"] = min(c, key=c.get)
    G = lambda grp, sp=None: [it for it in items if it["group"] in grp and (sp is None or it.get("split") in sp)]
    arr = lambda lst: np.array([it["m"] for it in lst])

    # ---- calibration (calibration split only)
    pos = arr(G(("synthetic_d",), ("cal",)))
    negs = dict(o=arr(G(("synthetic_o",), ("cal",))), two_lobe=arr(G(("synthetic_two_lobe",), ("cal",))),
                kt=arr(G(("k", "t"), ("cal",))))
    th, Jmax, cal_rates = calibrate(pos, negs)
    cal = dict(theta=th, J=Jmax, rates=cal_rates, n=dict(d=len(pos), **{k: len(v) for k, v in negs.items()}))
    call = lambda lst: np.array([it["m"] > th for it in lst])

    # ---- held-out controls
    hd, ho, h2 = G(("synthetic_d",), ("held",)), G(("synthetic_o",), ("held",)), G(("synthetic_two_lobe",), ("held",))
    def rate(lst, neg=False):
        c = call(lst); k = int((~c).sum() if neg else c.sum())
        return dict(n=len(lst), k=k, rate=round(k / max(1, len(lst)), 3), ci95=wilson(k, len(lst)))
    ctrl = dict(PC1_d_called_d=rate(hd), PC2_o_not_called_d=rate(ho, True), PC3_two_lobe_not_called_d=rate(h2, True),
                PC1_by_kind={k: rate([it for it in hd if it["kind"] == k]) for k in ("bar", "hook")},
                held_kt_called_d=rate(G(("k", "t"), ("held",))),
                best_model_held={g: dict(Counter(it["best"] for it in G((g,), ("held",)))) for g in ("synthetic_d", "synthetic_o", "synthetic_two_lobe")})
    ctrl["pass"] = bool(ctrl["PC1_d_called_d"]["rate"] >= 0.8 and ctrl["PC2_o_not_called_d"]["rate"] >= 0.8
                        and ctrl["PC3_two_lobe_not_called_d"]["rate"] >= 0.8)

    # ---- primary (held-out, same hands)
    rng = np.random.default_rng(SEED)
    FPh = [it for it in G(("f", "p"), ("held",)) if it["hand"] in HANDS]
    KTh = [it for it in G(("k", "t"), ("held",)) if it["hand"] in HANDS]
    def cmp(a, b, key="call"):
        lst = a + b
        x = [float(it["m"] > th) if key == "call" else it["m"] for it in lst]
        return strat_perm(x, [1] * len(a) + [0] * len(b), [it["hand"] for it in lst], rng)
    P1 = cmp(FPh, KTh)
    sty = lambda lst, s: [it for it in lst if it.get("style") in (s, "both")]
    # S1: flat vs hook among held-out f/p (labels permuted within hand)
    only = lambda lst, s: [it for it in lst if it.get("style") == s]
    sec = dict(S1_flat_vs_hook=cmp(only(FPh, "flat"), only(FPh, "hook")),
               S2_flat_vs_kt=cmp(sty(FPh, "flat"), KTh), S3_hook_vs_kt=cmp(sty(FPh, "hook"), KTh),
               S4_mean_m_fp_vs_kt=cmp(FPh, KTh, key="m"))
    for k, v in zip(sec, holm([sec[k]["p"] for k in sec])): sec[k]["p_holm"] = v

    # ---- descriptive
    def summ(lst):
        if not lst: return dict(n=0)
        c = call(lst)
        return dict(n=len(lst), d_call=round(float(c.mean()), 3), ci95=wilson(int(c.sum()), len(lst)),
                    mean_m=round(float(np.mean([it["m"] for it in lst])), 3),
                    best=dict(Counter(it["best"] for it in lst)),
                    median_cost={k: round(float(np.median([it["fit"][k]["cost"] for it in lst])), 3) for k in MODELS})
    desc = {}
    for sp, lab in ((("held",), "held"), (("cal", "held"), "all")):
        d = {}
        for g in ("f", "p", "k", "t"): d[g] = summ(G((g,), sp))
        d["f/p"] = summ(G(("f", "p"), sp)); d["k/t"] = summ(G(("k", "t"), sp))
        d["f/p flat"] = summ(sty(G(("f", "p"), sp), "flat")); d["f/p hook"] = summ(sty(G(("f", "p"), sp), "hook"))
        for h in HANDS:
            d["f/p hand " + h] = summ([it for it in G(("f", "p"), sp) if it["hand"] == h])
            d["k/t hand " + h] = summ([it for it in G(("k", "t"), sp) if it["hand"] == h])
        desc[lab] = d
    desc["composites"] = {"%s %s" % (g, s): summ(G((g,), (s,))) for g in ("synthetic_d", "synthetic_o", "synthetic_two_lobe") for s in ("cal", "held")}
    # old (61b master) vs new (real-crop) d template on the same real items
    real = G(("f", "p", "k", "t"))
    desc["d_real_vs_d_master"] = dict(
        median_cost_d_real=round(float(np.median([it["fit"]["d_real"]["cost"] for it in real])), 3),
        median_cost_d_master=round(float(np.median([it["fit"]["d_master"]["cost"] for it in real])), 3),
        share_d_real_lower=round(float(np.mean([it["fit"]["d_real"]["cost"] < it["fit"]["d_master"]["cost"] for it in real])), 3))
    named = []
    for it in G(("named",)):
        named.append(dict(name=it["name"], cost={k: round(it["fit"][k]["cost"], 3) for k in MODELS + ("d_master", "o_master")},
                          best=it["best"], m=round(it["m"], 3), d_call=bool(it["m"] > th)))
    named.sort(key=lambda x: x["name"])

    # ---- Q2 (secondary question, own controls): two-lobe family {d_real, two_lobe} vs one-loop family {o_real, loop}
    m2 = lambda it: float(np.log(min(it["fit"]["o_real"]["cost"], it["fit"]["loop"]["cost"]) /
                                 min(it["fit"]["d_real"]["cost"], it["fit"]["two_lobe"]["cost"])))
    for it in items: it["m2"] = m2(it)
    a2 = lambda lst: np.array([it["m2"] for it in lst])
    pos2 = np.concatenate([a2(G(("synthetic_d",), ("cal",))), a2(G(("synthetic_two_lobe",), ("cal",)))])
    th2, J2, r2 = calibrate(pos2, dict(o=a2(G(("synthetic_o",), ("cal",)))))
    def rate2(lst, neg=False):
        c = a2(lst) > th2; k = int((~c).sum() if neg else c.sum())
        return dict(n=len(lst), k=k, rate=round(k / max(1, len(lst)), 3), ci95=wilson(k, len(lst)))
    q2c = dict(theta=th2, J=J2, cal_rates=r2, PC_d=rate2(hd), PC_two_lobe=rate2(h2), PC_o_not=rate2(ho, True),
               held_fp=rate2(FPh), held_kt=rate2(KTh))
    q2c["pass"] = bool(min(q2c["PC_d"]["rate"], q2c["PC_two_lobe"]["rate"], q2c["PC_o_not"]["rate"]) >= 0.8)
    lst = FPh + KTh
    q2c["test_fp_vs_kt"] = strat_perm([float(it["m2"] > th2) for it in lst], [1] * len(FPh) + [0] * len(KTh),
                                      [it["hand"] for it in lst], rng)
    q2c["verdict"] = ("not interpretable (controls failed)" if not q2c["pass"] else
                      ("f/p called two-lobe more often than k/t" if q2c["test_fp_vs_kt"]["p"] < 0.05 else "no difference shown"))

    if not ctrl["pass"]: verdict = "not interpretable (held-out controls failed)"
    elif P1["p"] < 0.05 and P1["mh_diff"] > 0: verdict = "supported at the shape level: f/p d-called more often than k/t"
    else: verdict = "not supported: f/p not d-called more often than k/t"
    out = dict(Q2_two_lobe_family=q2c, calibration=cal, controls=ctrl, primary=dict(P1=P1), secondary=sec, descriptive=desc, named=named,
               verdict=verdict, n_fit_errors=n_err, determinism_check=F.get("determinism_check"))
    json.dump(out, open(L.OUT / "tests.json", "w"), indent=1)
    print(json.dumps(dict(calibration=cal, controls={k: ctrl[k] for k in ctrl}, P1={k: P1[k] for k in P1 if k != "strata"},
                          secondary={k: {x: (round(v[x], 4) if isinstance(v[x], float) else v[x]) for x in ("n_a", "n_b", "mean_a", "mean_b", "mh_diff", "z", "p", "p_holm")} for k, v in sec.items()},
                          verdict=verdict), indent=1))
    print("Q2", json.dumps({k: v for k, v in q2c.items() if k != "test_fp_vs_kt"}), {k: q2c["test_fp_vs_kt"][k] for k in ("mean_a", "mean_b", "mh_diff", "z", "p")})
    for lab in ("held", "all"):
        for g, s in desc[lab].items(): print(lab, g, s)
    for g, s in desc["composites"].items(): print(g, s)
    print(desc["d_real_vs_d_master"])
    for n in named: print(n)


if __name__ == "__main__":
    main()
