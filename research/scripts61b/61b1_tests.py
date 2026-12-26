#!/usr/bin/env python3
"""Round 61b step 2 (PREREG61b): controls PC1-PC4, primary P1-P3 (Holm), secondary splits (own Holm family),
descriptive assignment shares, BIC-like single vs two-core, named cases.  Reads results61b/fits.json,
writes results61b/tests.json.  CPU only.  Usage: python3 scripts61b/61b1_tests.py"""
import json, sys
from collections import Counter
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib61b as L

B = 10000; SEED = 61103
SINGLE, TWO = ("d", "o", "loop"), ("two_d", "two_o", "two_loop")


def perm(a, b, rng):
    """one-sided: mean(a) > mean(b)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    obs = a.mean() - b.mean(); pool = np.concatenate([a, b]); n = len(a)
    nd = np.empty(B)
    for i in range(B):
        p = rng.permutation(pool); nd[i] = p[:n].mean() - p[n:].mean()
    return dict(n_a=len(a), n_b=len(b), mean_a=float(a.mean()), mean_b=float(b.mean()), diff=float(obs),
                null_mean=float(nd.mean()), null_sd=float(nd.std()), z=float((obs - nd.mean()) / (nd.std() + 1e-12)),
                ratio=float(a.mean() / b.mean()) if b.mean() else None, p=float((1 + (nd >= obs).sum()) / (B + 1)), B=B)


def holm(ps):
    ps = np.asarray(ps, float); o = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0
    for r, i in enumerate(o):
        run = max(run, (m - r) * ps[i]); adj[i] = min(1.0, run)
    return adj.tolist()


def main():
    items = json.load(open(L.OUT / "fits.json"))["items"]
    items = [it for it in items if "error" not in it["fit"]]
    for it in items:
        f = it["fit"]
        c = {k: f[k]["cost"] for k in SINGLE}
        it["asg"] = min(c, key=c.get)
        it["r_d"] = float(np.log(min(c["o"], c["loop"]) / c["d"]))
        if "two_d" in f:
            c2 = {k: f[k]["cost"] for k in TWO}
            it["asg2"] = min(c2, key=c2.get)
            it["r_dd"] = float(np.log(min(c2["two_o"], c2["two_loop"]) / c2["two_d"]))
            N = f["n_target_pts"]
            bic1 = N * np.log(min(c.values()) ** 2) + 13 * np.log(N)
            bic2 = N * np.log(min(c2.values()) ** 2) + 14 * np.log(N)
            it["two_better_bic"] = bool(bic2 < bic1)
    G = lambda pred: [it for it in items if pred(it)]
    grp = lambda *g: G(lambda it: it["group"] in g)
    FP, KT, NUL = grp("f", "p"), grp("k", "t"), grp("null")

    def shares(lst, key="asg", models=SINGLE):
        c = Counter(it[key] for it in lst if key in it); n = max(1, sum(c.values()))
        return dict(n=sum(c.values()), **{m: round(c[m] / n, 3) for m in models})

    def summ(lst):
        out = dict(n=len(lst), assign=shares(lst), mean_r_d=float(np.mean([it["r_d"] for it in lst])) if lst else None,
                   median_cost={k: float(np.median([it["fit"][k]["cost"] for it in lst])) for k in SINGLE} if lst else None)
        two = [it for it in lst if "asg2" in it]
        if two:
            out["assign_two"] = shares(two, "asg2", TWO)
            out["mean_r_dd"] = float(np.mean([it["r_dd"] for it in two]))
            out["two_better_bic"] = round(float(np.mean([it["two_better_bic"] for it in two])), 3)
        return out

    groups = {g: summ(grp(g)) for g in ("f", "p", "k", "t", "null", "synthetic_d", "synthetic_o", "synthetic_two_d", "synthetic_two_o")}
    groups["f/p"] = summ(FP); groups["k/t"] = summ(KT)
    for st in ("flat", "hook"):
        groups["f/p " + st] = summ([it for it in FP if it.get("style") in (st, "both")])
    for h in ("1", "2", "3", "5"):
        groups["f/p hand " + h] = summ([it for it in FP if it["hand"] == h])
        groups["k/t hand " + h] = summ([it for it in KT if it["hand"] == h])
    for c in ("g", "j"):
        groups["p v101 " + c] = summ([it for it in grp("p") if it.get("v101") == c])

    rng = np.random.default_rng(SEED)
    sd_, so_ = grp("synthetic_d"), grp("synthetic_o")
    t2d, t2o = grp("synthetic_two_d"), grp("synthetic_two_o")
    ctrl = dict(
        PC1_d_to_Md=float(np.mean([it["asg"] == "d" for it in sd_])),
        PC1_by_kind={k: float(np.mean([it["asg"] == "d" for it in sd_ if it["kind"] == k])) for k in ("bar", "hook")},
        PC2_o_to_loopfamily=float(np.mean([it["asg"] in ("o", "loop") for it in so_])),
        PC2_o_to_Mo=float(np.mean([it["asg"] == "o" for it in so_])),
        PC3_twod_to_Mtwod=float(np.mean([it["asg2"] == "two_d" for it in t2d])),
        PC4_twoo_to_loopfamily=float(np.mean([it["asg2"] in ("two_o", "two_loop") for it in t2o])),
        n=dict(synthetic_d=len(sd_), synthetic_o=len(so_), synthetic_two_d=len(t2d), synthetic_two_o=len(t2o)),
        discrimination_synth_d_vs_kt=perm([it["r_d"] for it in sd_], [it["r_d"] for it in KT], rng),
        discrimination_synth_twod_vs_kt=perm([it["r_dd"] for it in t2d], [it["r_dd"] for it in KT], rng),
        negative_kt_vs_null_two_sided_info=perm([it["r_d"] for it in KT], [it["r_d"] for it in NUL], rng),
    )
    ctrl["single_pass"] = bool(ctrl["PC1_d_to_Md"] >= 0.8 and ctrl["PC2_o_to_loopfamily"] >= 0.8)
    ctrl["two_pass"] = bool(ctrl["PC3_twod_to_Mtwod"] >= 0.8 and ctrl["PC4_twoo_to_loopfamily"] >= 0.8)

    P = dict(P1=perm([it["r_d"] for it in FP], [it["r_d"] for it in KT], rng),
             P2=perm([it["r_d"] for it in FP], [it["r_d"] for it in NUL], rng),
             P3=perm([it["r_dd"] for it in grp("p")], [it["r_dd"] for it in KT], rng))
    for k, v in zip(P, holm([P[k]["p"] for k in P])): P[k]["p_holm"] = v

    rd = lambda lst: [it["r_d"] for it in lst]
    kt_h = lambda h: [it for it in KT if it["hand"] == h]
    sec = dict(f_vs_kt=perm(rd(grp("f")), rd(KT), rng), p_vs_kt=perm(rd(grp("p")), rd(KT), rng),
               flat_vs_kt=perm(rd([it for it in FP if it.get("style") in ("flat", "both")]), rd(KT), rng),
               hook_vs_kt=perm(rd([it for it in FP if it.get("style") in ("hook", "both")]), rd(KT), rng))
    for h in ("1", "2", "3", "5"):
        fp = [it for it in FP if it["hand"] == h]
        if len(fp) >= 10 and kt_h(h): sec["hand%s_vs_kt_hand%s" % (h, h)] = perm(rd(fp), rd(kt_h(h)), rng)
    for k, v in zip(sec, holm([sec[k]["p"] for k in sec])): sec[k]["p_holm"] = v

    named = []
    for it in grp("named"):
        f = it["fit"]
        named.append(dict(name=it["name"], cost={k: round(f[k]["cost"], 3) for k in SINGLE + TWO}, assign=it["asg"],
                          assign_two=it.get("asg2"), r_d=round(it["r_d"], 3), r_dd=round(it.get("r_dd", np.nan), 3)))
    named.sort(key=lambda x: x["name"])

    v = {}
    a_fp, a_kt = groups["f/p"]["assign"], groups["k/t"]["assign"]
    plural = max(SINGLE, key=lambda m: a_fp[m])
    if not ctrl["single_pass"]: v["H1"] = "not interpretable"
    elif P["P1"]["p_holm"] < 0.05 and P["P2"]["p_holm"] < 0.05 and plural == "d" and a_fp["d"] > a_kt["d"]: v["H1"] = "supported at the shape level"
    elif P["P1"]["p_holm"] >= 0.05 and P["P2"]["p_holm"] >= 0.05: v["H1"] = "not supported"
    else: v["H1"] = "partial"
    plural2 = max(TWO, key=lambda m: groups["p"]["assign_two"][m])
    if not ctrl["two_pass"]: v["H2"] = "not interpretable"
    elif P["P3"]["p_holm"] < 0.05 and plural2 == "two_d": v["H2"] = "supported"
    elif P["P3"]["p_holm"] >= 0.05: v["H2"] = "not supported"
    else: v["H2"] = "partial"
    v["fp_plurality"] = plural; v["p_two_plurality"] = plural2

    out = dict(controls=ctrl, primary=P, secondary=sec, groups=groups, named=named, verdict=v)
    json.dump(out, open(L.OUT / "tests.json", "w"), indent=1)
    print(json.dumps(dict(controls={k: ctrl[k] for k in ctrl if not isinstance(ctrl[k], dict) or k == "PC1_by_kind"},
                          primary={k: {x: round(P[k][x], 4) for x in ("mean_a", "mean_b", "z", "p", "p_holm")} for k in P},
                          secondary={k: {x: round(sec[k][x], 4) for x in ("n_a", "mean_a", "mean_b", "z", "p_holm")} for k in sec},
                          verdict=v), indent=1))
    for g, s in groups.items(): print(g, s)
    for n in named: print(n)


if __name__ == "__main__":
    main()
