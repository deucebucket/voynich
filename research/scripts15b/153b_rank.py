#!/usr/bin/env python3
"""Round 15b point estimates under the pre-registered rules (results15b/criteria.json): control, full-size
ranking, pairs, romanization sensitivity, 20,000 tier, 10,000 tier (with kaqchikel_annals).
Weights: F8 off.  Writes results15b/ranking.json and results15b/boot_jobs.json.  --control-only stops after the control."""
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import w15b as W  # noqa: E402
from world import rank as K  # noqa: E402

w8 = W.W8
man = W.load_manifest()
base = [n for n, m in man.items() if not m["variant_of"]]
SAME = K.SAME_LANGUAGE_PAIRS


def control():
    even = K.load_stage("even")
    pc = K.positive_control(even, base, "evenA", "evenB", w8)
    pc["pass_primary"] = bool(pc["top1"] >= 0.90 and pc["top3"] >= 0.97 and pc["voynich_rank_own"] == 1)
    pc["pass_round15_bars"] = bool(pc["top1"] >= 0.80 and pc["top3"] >= 0.95 and pc["voynich_rank_own"] == 1)
    pc["misses"] = {q: {"rank_own": r["rank_own"], "nearest": r["nearest"], "d_own": r["d_own"]}
                    for q, r in pc["rows"].items() if q != "voynich" and r["rank_own"] > 1}
    pc["voynich"] = pc["rows"]["voynich"]
    pc["n_top1"] = int(round(pc["top1"] * pc["n_corpora"]))
    pc["n_top3"] = int(round(pc["top3"] * pc["n_corpora"]))
    return pc, even


def main():
    out = {"features": W.FEATURES, "weights_F8_zero": True}
    pc, even = control()
    out["positive_control"] = pc
    print("CONTROL", {k: pc[k] for k in ("n_corpora", "top1", "top3", "top1_same_language", "voynich_rank_own", "pass_primary", "pass_round15_bars")}, flush=True)
    print("misses", {q: (m["rank_own"], m["nearest"]) for q, m in pc["misses"].items()})
    if "--control-only" in sys.argv:
        return
    full, mid, trans = K.load_stage("full"), K.load_stage("mid"), K.load_stage("trans")
    V = K.vec(full[("voynich", "none", "full")]["features"])
    fb = {n: K.vec(full[(n, "none", "full")]["features"]) for n in base if (n, "none", "full") in full}
    s = K.scale(list(fb.values()))
    alts = {n: K.vec(r["features"]) for (n, t, k), r in full.items() if n in man and man[n]["variant_of"]}
    pairs = {f"{n}+{t}": K.vec(r["features"]) for (n, t, k), r in trans.items()}
    tau_pairs = {f"{a}|{b}": K.dist(fb[a], fb[b], s, w8) for a, b in SAME}
    tau = max(tau_pairs.values())
    nn = {a: min(K.dist(fb[a], fb[b], s, w8) for b in fb if b != a and K.LANGUAGE_OF.get(a, a) != K.LANGUAGE_OF.get(b, b)) for a in fb}
    med_nn = float(np.median(list(nn.values())))
    allp = {**{f"{n}+none": v for n, v in fb.items()}, **pairs}
    contrib = lambda v, ww: {fam: float(sum((ww * ((V - v) / s) ** 2)[W.FEATURES.index(x)] for x in fs) / np.sum(ww * ((V - v) / s) ** 2)) for fam, fs in W.FAMILIES.items()}
    out["full"] = {
        "scale": dict(zip(W.FEATURES, s.tolist())), "voynich": full[("voynich", "none", "full")]["features"],
        "tau": tau, "tau_pairs": tau_pairs, "median_nn_between_languages": med_nn,
        "languages": K.ranking(V, fb, s, w8), "alternates": K.ranking(V, alts, s, w8), "pairs": K.ranking(V, allp, s, w8),
        "contributions": {n: contrib(v, w8) for n, v in {**fb, **pairs}.items()},
        "features_by_corpus": {n: dict(zip(W.FEATURES, v.tolist())) for n, v in {**fb, **alts}.items()},
        "best_transform_per_language": {n: {"none": K.dist(V, fb[n], s, w8), **{t: K.dist(V, pairs[f"{n}+{t}"], s, w8) for (m, t, k) in trans if m == n}} for n in fb},
        "between_schemes": {n: K.dist(alts[n], fb[man[n]["variant_of"]], s, w8) for n in alts if man[n]["variant_of"] in fb},
        "leave_one_family_out": {fam: K.ranking(V, fb, s, K.family_weights(fam) * (w8 > 0))[:5] for fam in W.FAMILIES if fam != W.F8},
        "all_families_for_reference": {"languages": K.ranking(V, fb, s)[:5]},
    }
    # same-language noise: Voynich own A/B halves at the control size
    # ---- romanization sensitivity
    sens = {}
    for n, m in man.items():
        b = m["variant_of"]
        if not b or n not in alts or b not in fb:
            continue
        r = [k for k, _ in K.ranking(V, fb, s, w8)]
        r_alt = [k for k, _ in K.ranking(V, {**{k: x for k, x in fb.items() if k != b}, b: alts[n]}, s, w8)]
        d = K.dist(alts[n], fb[b], s, w8)
        sens[n] = {"primary": b, "scheme_primary": man[b]["scheme"], "scheme_alternate": m["scheme"], "d_between_schemes": d,
                   "D_voynich_primary": K.dist(V, fb[b], s, w8), "D_voynich_alternate": K.dist(V, alts[n], s, w8),
                   "rank_primary": r.index(b) + 1, "rank_alternate": r_alt.index(b) + 1, "of": len(r),
                   "median_nn_between_languages": med_nn, "script_dominated": bool(d > med_nn)}
    out["romanization_sensitivity"] = sens
    # ---- 20,000 tier
    mb = {n: K.vec(mid[(n, "none", "mid")]["features"]) for n in base if (n, "none", "mid") in mid}
    ms = K.scale(list(mb.values()))
    Vm = {k: K.vec(mid[("voynich", "none", k)]["features"]) for k in ("mid1", "mid2", "mid3") if ("voynich", "none", k) in mid}
    Vmean = np.mean(list(Vm.values()), axis=0)
    ex = [("greek_nt", "greek_byzantine"), ("coptic_sahidic", "coptic_bohairic")]
    out["mid"] = {"languages": K.ranking(Vmean, mb, ms, w8),
                  "per_voynich_sample": {k: K.ranking(v, mb, ms, w8)[:8] for k, v in Vm.items()},
                  "voynich_sample_spread": max(K.dist(a, b, ms, w8) for a in Vm.values() for b in Vm.values()),
                  "tau_pairs": {f"{a}|{b}": K.dist(mb[a], mb[b], ms, w8) for a, b in SAME + ex if a in mb and b in mb}}
    # ---- 10,000 tier (interleaved samples) with kaqchikel_annals
    ev = {k: r for k, r in even.items()}
    kq = K.load_stage("kaq")
    t10 = {}
    if (W.NEW, "none", "halfA") in kq:
        kv = K.vec(kq[(W.NEW, "none", "halfA")]["features"])
        names = [n for n in base if (n, "none", "evenA") in ev and (n, "none", "evenB") in ev]
        for qk, rk in (("evenB", "evenA"), ("evenA", "evenB")):     # Voynich sample qk vs pool samples rk
            pool = {n: K.vec(ev[(n, "none", rk)]["features"]) for n in names}
            sc = K.scale(list(pool.values()))
            Vq = K.vec(ev[("voynich", "none", qk)]["features"])
            pool[W.NEW] = kv
            r = K.ranking(Vq, pool, sc, w8)
            taup = {f"{a}|{b}": K.dist(pool[a], pool[b], sc, w8) for a, b in SAME}
            nn10 = [min(K.dist(pool[a], pool[b], sc, w8) for b in names if b != a and K.LANGUAGE_OF.get(a, a) != K.LANGUAGE_OF.get(b, b)) for a in names]
            t10[f"voynich_{qk}_vs_pool_{rk}"] = {
                "ranking": r, "kaqchikel_rank": [k for k, _ in r].index(W.NEW) + 1, "of": len(r), "tau": max(taup.values()), "tau_pairs": taup,
                "median_nn_between_languages": float(np.median(nn10)),
                "voynich_other_half_D": K.dist(Vq, K.vec(ev[("voynich", "none", rk)]["features"]), sc, w8),
                "kaqchikel_nearest_language": min(((K.dist(kv, pool[n], sc, w8), n) for n in names)),
                "nahuatl_nt_D": K.dist(Vq, pool["nahuatl_nt"], sc, w8) if "nahuatl_nt" in pool else None}
    out["tier10k"] = t10
    json.dump(out, open(W.R15B / "ranking.json", "w"), indent=1)

    # ---- bootstrap job lists
    top = [k for k, _ in out["full"]["pairs"] if not k.endswith("+none")][:25]
    bj = {"full": [["voynich", "none", "full"]] + [[n, "none", "full"] for n in list(fb) + list(alts)] + [k.split("+") + ["full"] for k in top]}
    if t10:
        names = [n for n in base if (n, "none", "evenA") in ev]
        bj["tier10k"] = [["voynich", "none", "evenA"], ["voynich", "none", "evenB"]] + [[n, "none", "evenA"] for n in names] + [[W.NEW, "none", "halfA"]]
    json.dump(bj, open(W.R15B / "boot_jobs.json", "w"), indent=1)

    f = out["full"]
    print("tau", round(tau, 3), {k: round(v, 3) for k, v in tau_pairs.items()}, "median nn", round(med_nn, 3))
    print("languages:", [(k, round(d, 2)) for k, d in f["languages"][:12]])
    print("pairs:", [(k, round(d, 2)) for k, d in f["pairs"][:12]])
    print("mid:", [(k, round(d, 2)) for k, d in out["mid"]["languages"][:8]])
    for k, v in t10.items():
        print(k, "kaq rank", v["kaqchikel_rank"], "of", v["of"], "tau", round(v["tau"], 2), "ownhalf", round(v["voynich_other_half_D"], 2), [(a, round(b, 2)) for a, b in v["ranking"][:6]])


if __name__ == "__main__":
    main()
