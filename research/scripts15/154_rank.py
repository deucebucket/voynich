#!/usr/bin/env python3
"""Point estimates: positive control, rankings at full and mid size, tau, family ablation,
romanization sensitivity.  Writes results15/ranking15.json and the list of bootstrap jobs
(results15/boot_jobs.json).  Reads only the battery output."""
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from world import rank as K  # noqa: E402
from world.build import load_manifest  # noqa: E402
from world.criteria import FAMILIES, FEATURES, TOP_PAIRS_BOOT  # noqa: E402
from world.paths import RESULTS  # noqa: E402


def main():
    man = load_manifest()
    base = [n for n, m in man.items() if not m["variant_of"]]
    out = {"features": FEATURES}
    half, full, mid, trans = (K.load_stage(s) for s in ("half", "full", "mid", "trans"))

    # ---- positive control (must pass first)
    pc = K.positive_control(half, base)
    pc["pass"] = bool(pc["top1"] >= 0.80 and pc["top3"] >= 0.95 and pc["voynich_rank_own"] == 1)
    out["positive_control"] = pc
    even = K.load_stage("even")
    if even:   # post-hoc diagnostic; does not change the verdict above
        out["positive_control_posthoc_interleaved"] = K.positive_control(even, base, "evenA", "evenB")

    # ---- full size
    V = K.vec(full[("voynich", "none", "full")]["features"])
    fb = {n: K.vec(full[(n, "none", "full")]["features"]) for n in base if (n, "none", "full") in full}
    s = K.scale(list(fb.values()))
    alts = {n: K.vec(r["features"]) for (n, t, k), r in full.items() if n in man and man[n]["variant_of"]}
    pairs = {f"{n}+{t}": K.vec(r["features"]) for (n, t, k), r in trans.items()}
    tau_pairs = {f"{a}|{b}": K.dist(fb[a], fb[b], s) for a, b in K.SAME_LANGUAGE_PAIRS if a in fb and b in fb}
    tau = max(tau_pairs.values())
    nn = {a: min(K.dist(fb[a], fb[b], s) for b in fb if b != a and K.LANGUAGE_OF.get(a, a) != K.LANGUAGE_OF.get(b, b)) for a in fb}
    out["full"] = {
        "scale": dict(zip(FEATURES, s.tolist())), "voynich": full[("voynich", "none", "full")]["features"],
        "tau": tau, "tau_pairs": tau_pairs, "median_nn_between_languages": float(np.median(list(nn.values()))),
        "languages": K.ranking(V, fb, s), "alternates": K.ranking(V, alts, s),
        "pairs": K.ranking(V, {**{f"{n}+none": v for n, v in fb.items()}, **pairs}, s),
        "contributions": {n: K.contributions(V, v, s) for n, v in fb.items()},
        "features_by_corpus": {n: dict(zip(FEATURES, v.tolist())) for n, v in {**fb, **alts}.items()},
        "features_by_pair": {n: dict(zip(FEATURES, v.tolist())) for n, v in pairs.items()},
        "leave_one_family_out": {fam: K.ranking(V, fb, s, K.family_weights(fam))[:5] for fam in FAMILIES},
        "best_transform_per_language": {},
    }
    for n in fb:
        cands = [(t, K.dist(V, pairs[f"{n}+{t}"], s)) for (m, t, k) in trans if m == n]
        if cands:
            out["full"]["best_transform_per_language"][n] = {"none": K.dist(V, fb[n], s), **dict(cands)}

    # ---- secondary reading: the pre-stated leave-one-family-out with F8 removed, in full.
    # F8 cannot differ between corpora laid on pseudo-lines (their s_k is the noise of the
    # layout), so it adds the same large term to every language; see the report.
    F8 = "F8 hapax by line position (vs within-page shuffle)"
    w8 = K.family_weights(F8)
    tp8 = {f"{a}|{b}": K.dist(fb[a], fb[b], s, w8) for a, b in K.SAME_LANGUAGE_PAIRS if a in fb and b in fb}
    nn8 = [min(K.dist(fb[a], fb[b], s, w8) for b in fb if b != a and K.LANGUAGE_OF.get(a, a) != K.LANGUAGE_OF.get(b, b)) for a in fb]
    out["full_noF8"] = {
        "tau": max(tp8.values()), "tau_pairs": tp8, "median_nn_between_languages": float(np.median(nn8)),
        "languages": K.ranking(V, fb, s, w8), "alternates": K.ranking(V, alts, s, w8),
        "pairs": K.ranking(V, {**{f"{n}+none": v for n, v in fb.items()}, **pairs}, s, w8),
        "best_transform_per_language": {n: {"none": K.dist(V, fb[n], s, w8), **{t: K.dist(V, pairs[f"{n}+{t}"], s, w8) for (m, t, k) in trans if m == n}} for n in fb},
        "between_schemes": {n: K.dist(alts[n], fb[man[n]["variant_of"]], s, w8) for n in alts if man[n]["variant_of"] in fb},
        "contributions": {n: {f: c for f, c in zip(FAMILIES, [float(sum((w8 * ((V - v) / s) ** 2)[FEATURES.index(x)] for x in fs) / np.sum(w8 * ((V - v) / s) ** 2)) for fs in FAMILIES.values()])} for n, v in {**fb, **pairs}.items()},
    }
    out["positive_control_noF8_posthoc"] = {k: v for k, v in K.positive_control(half, base, w=w8).items()}
    if even:
        out["positive_control_posthoc_interleaved_noF8"] = K.positive_control(even, base, "evenA", "evenB", w8)

    # ---- mid size (20,000 tokens): includes the corpora shorter than 34,873
    mb = {n: K.vec(mid[(n, "none", "mid")]["features"]) for n in base if (n, "none", "mid") in mid}
    ms = K.scale(list(mb.values()))
    Vm = {k: K.vec(mid[("voynich", "none", k)]["features"]) for k in ("mid1", "mid2", "mid3") if ("voynich", "none", k) in mid}
    Vmean = np.mean(list(Vm.values()), axis=0)
    malts = {n: K.vec(r["features"]) for (n, t, k), r in mid.items() if n in man and man[n]["variant_of"]}
    out["mid"] = {"languages": K.ranking(Vmean, mb, ms), "alternates": K.ranking(Vmean, malts, ms),
                  "per_voynich_sample": {k: K.ranking(v, mb, ms)[:8] for k, v in Vm.items()},
                  "voynich_sample_spread": max(K.dist(a, b, ms) for a in Vm.values() for b in Vm.values()),
                  "tau_pairs": {f"{a}|{b}": K.dist(mb[a], mb[b], ms) for a, b in K.SAME_LANGUAGE_PAIRS + [("greek_nt", "greek_byzantine"), ("coptic_sahidic", "coptic_bohairic")] if a in mb and b in mb},
                  "features_by_corpus": {n: dict(zip(FEATURES, v.tolist())) for n, v in {**mb, **malts}.items()},
                  "voynich": dict(zip(FEATURES, Vmean.tolist())),
                  "noF8_languages": K.ranking(Vmean, mb, ms, w8), "noF8_alternates": K.ranking(Vmean, malts, ms, w8),
                  "noF8_tau_pairs": {f"{a}|{b}": K.dist(mb[a], mb[b], ms, w8) for a, b in K.SAME_LANGUAGE_PAIRS + [("greek_nt", "greek_byzantine"), ("coptic_sahidic", "coptic_bohairic")] if a in mb and b in mb},
                  "noF8_voynich_sample_spread": max(K.dist(a, b, ms, w8) for a in Vm.values() for b in Vm.values())}

    # ---- romanization / script sensitivity
    sens = {}
    med_nn = out["full"]["median_nn_between_languages"]
    for n, m in man.items():
        b = m["variant_of"]
        if not b:
            continue
        if n in alts and b in fb:
            size, a, p, sc, v, pool, mnn = "full", alts[n], fb[b], s, V, fb, med_nn
        elif n in malts and b in mb:
            size, a, p, sc, v, pool = "mid", malts[n], mb[b], ms, Vmean, mb
            mnn = float(np.median([min(K.dist(mb[x], mb[y], ms) for y in mb if y != x and K.LANGUAGE_OF.get(x, x) != K.LANGUAGE_OF.get(y, y)) for x in mb]))
        else:
            continue
        r = [k for k, _ in K.ranking(v, pool, sc)]
        r_alt = [k for k, _ in K.ranking(v, {**{k: x for k, x in pool.items() if k != b}, b: a}, sc)]
        sens[n] = {"size": size, "primary": b, "scheme_primary": man[b]["scheme"], "scheme_alternate": m["scheme"],
                   "d_between_schemes": K.dist(a, p, sc), "D_voynich_primary": K.dist(v, p, sc), "D_voynich_alternate": K.dist(v, a, sc),
                   "rank_primary": r.index(b) + 1, "rank_alternate": r_alt.index(b) + 1, "of": len(r),
                   "median_nn_between_languages": mnn, "script_dominated": bool(K.dist(a, p, sc) > mnn)}
    out["romanization_sensitivity"] = sens

    json.dump(out, open(RESULTS / "ranking15.json", "w"), indent=1)

    top_pairs = [k for k, _ in out["full"]["pairs"] if not k.endswith("+none")][:TOP_PAIRS_BOOT]
    for k in [k for k, _ in out["full_noF8"]["pairs"] if not k.endswith("+none")][:TOP_PAIRS_BOOT]:
        if k not in top_pairs:      # added after F8 was seen to dominate: top 20 by the secondary distance too
            top_pairs.append(k)
    bj = {"full": [["voynich", "none", "full"]] + [[n, "none", "full"] for n in list(fb) + list(alts)] + [k.split("+") + ["full"] for k in top_pairs],
          "mid": [["voynich", "none", k] for k in Vm] + [[n, "none", "mid"] for n in list(mb) + list(malts)]}
    json.dump(bj, open(RESULTS / "boot_jobs.json", "w"), indent=1)

    print("PC:", {k: pc[k] for k in ("n_corpora", "top1", "top3", "top1_same_language", "voynich_rank_own", "pass")})
    if even:
        print("post hoc interleaved:", {k: out["positive_control_posthoc_interleaved"][k] for k in ("n_corpora", "top1", "top3", "top1_same_language", "voynich_rank_own")})
    print("tau", round(tau, 3), tau_pairs, "median nn", round(med_nn, 3))
    print("full languages:", [(k, round(d, 2)) for k, d in out["full"]["languages"][:10]])
    print("full pairs:", [(k, round(d, 2)) for k, d in out["full"]["pairs"][:12]])
    print("noF8 tau", round(out["full_noF8"]["tau"], 3), "languages:", [(k, round(d, 2)) for k, d in out["full_noF8"]["languages"][:10]])
    print("noF8 pairs:", [(k, round(d, 2)) for k, d in out["full_noF8"]["pairs"][:15]])
    print("noF8 PC:", {k: out["positive_control_noF8_posthoc"][k] for k in ("top1", "top3", "voynich_rank_own")})
    print("mid languages:", [(k, round(d, 2)) for k, d in out["mid"]["languages"][:10]])


if __name__ == "__main__":
    main()
