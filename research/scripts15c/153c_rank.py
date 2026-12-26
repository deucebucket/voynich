#!/usr/bin/env python3
"""Round 15c point estimates.  --control-only stops after the control.  Writes results15c/ranking.json,
trans_jobs.json (after the full stage) and boot_jobs.json (after the trans stage)."""
import json, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import w15c as C  # noqa: E402
from world import rank as K  # noqa: E402

W, w8 = C.W, C.W.W8
SAME = K.SAME_LANGUAGE_PAIRS
FAM = dict(C.FAMILY)
for n, f in list(FAM.items()):
    if f in ("", "isolate"):
        FAM[n] = n
FAM["voynich"] = "voynich"
OLD_BIBLE = [n for n in ("german_luther czech_kralice hungarian_bible basque_1571 romani_nt hindi_bible syriac_peshitta turkish_bible "
                         "coptic_bohairic korean_bible kannada_bible vietnamese_bible malay_indonesian nahuatl_nt kabyle_nt").split()]
OUT = {"features": W.FEATURES, "weights_F8_zero": True}


def control():
    even = C.merged_stage("even")
    base = C.OLD_BASE + C.AM_USABLE
    pc = K.positive_control(even, base, "evenA", "evenB", w8)
    rows = pc["rows"]
    qs = [q for q in rows if q != "voynich"]
    pc["pass_primary"] = bool(pc["top1"] >= 0.90 and pc["top3"] >= 0.97 and pc["voynich_rank_own"] == 1)
    pc["n_top1"], pc["n_top3"] = int(round(pc["top1"] * pc["n_corpora"])), int(round(pc["top3"] * pc["n_corpora"]))
    fam_hit = {q: FAM.get(rows[q]["nearest"][0], rows[q]["nearest"][0]) == FAM[q] for q in qs}
    pc["top1_family"] = sum(fam_hit.values()) / len(qs)
    # same-language lenient must not count identical family labels: reported separately
    pc["misses"] = {q: {"rank_own": rows[q]["rank_own"], "nearest": rows[q]["nearest"], "d_own": rows[q]["d_own"],
                        "d_nearest_other": rows[q]["d_nearest_other"], "same_family_nearest": fam_hit[q]} for q in qs if rows[q]["rank_own"] > 1}
    pc["family_misses"] = [q for q in qs if not fam_hit[q]]
    pc["voynich"] = rows["voynich"]
    # strict control, old 41 only and Americas only, for reference
    for tag, grp in (("old41", C.OLD_BASE), ("americas60", C.AM_USABLE)):
        g = [q for q in qs if q in grp]
        pc[f"top1_{tag}"] = sum(rows[q]["rank_own"] == 1 for q in g) / len(g)
        pc[f"top3_{tag}"] = sum(rows[q]["rank_own"] <= 3 for q in g) / len(g)
    return pc


def main():
    pc = control()
    OUT["positive_control"] = pc
    print("CONTROL", {k: pc[k] for k in ("n_corpora", "top1", "top3", "top1_same_language", "top1_family", "voynich_rank_own", "pass_primary", "top1_old41", "top1_americas60")}, flush=True)
    print("misses", {q: (m["rank_own"], m["nearest"][:2], m["same_family_nearest"]) for q, m in pc["misses"].items()})
    if "--control-only" in sys.argv:
        return
    full, mid, k5, trans = C.merged_stage("full"), C.merged_stage("mid"), C.merged_stage("k5"), C.merged_stage("trans")
    V = K.vec(full[("voynich", "none", "full")]["features"])
    old35 = [n for n in C.OLD_BASE if (n, "none", "full") in full]
    pool = old35 + C.AM_USABLE
    fb = {n: K.vec(full[(n, "none", "full")]["features"]) for n in pool}
    s = K.scale(list(fb.values()))
    s15 = K.scale([fb[n] for n in old35])
    tau_pairs = {f"{a}|{b}": K.dist(fb[a], fb[b], s, w8) for a, b in SAME}
    tau = max(tau_pairs.values())
    tau15 = max(K.dist(fb[a], fb[b], s15, w8) for a, b in SAME)
    rk = K.ranking(V, fb, s, w8)
    rk15 = K.ranking(V, fb, s15, w8)
    ranks = {k: i for i, (k, _) in enumerate(rk, 1)}
    row = lambda k, d: {"name": k, "family": FAM[k], "D": d, "D_over_tau": d / tau, "rank": ranks[k], "americas": k in C.AM_USABLE}
    lang_rows = [row(k, d) for k, d in rk]
    am_rows = [r for r in lang_rows if r["americas"]]
    fam_best = {}
    for r in am_rows:
        fam_best.setdefault(r["family"], []).append(r)
    fam_tab = {f: {"best_variety": v[0]["name"], "best_D": v[0]["D"], "best_rank": v[0]["rank"], "n": len(v),
                   "mean_D": float(np.mean([x["D"] for x in v])), "median_D": float(np.median([x["D"] for x in v]))} for f, v in fam_best.items()}
    # old-world family table for comparison
    ow = {}
    for k, d in rk:
        if k in old35:
            ow.setdefault(FAM[k], []).append(d)
    OUT["full"] = {"scale": dict(zip(W.FEATURES, s.tolist())), "tau": tau, "tau_pairs": tau_pairs, "tau_15b_scale": tau15,
                   "languages": lang_rows, "ranking_15b_scale": [(k, d, d / tau15) for k, d in rk15[:15]],
                   "families_americas": fam_tab, "old_world_family_best": {f: min(v) for f, v in ow.items()},
                   "voynich": full[("voynich", "none", "full")]["features"],
                   "leave_one_family_out": {fam: [(k, d) for k, d in K.ranking(V, fb, s, K.family_weights(fam) * (w8 > 0))[:5]] for fam in W.FAMILIES if fam != W.F8},
                   "features": {n: dict(zip(W.FEATURES, v.tolist())) for n, v in fb.items()}}
    contrib = lambda v: {fam: float(sum((w8 * ((V - v) / s) ** 2)[W.FEATURES.index(x)] for x in fs) / np.sum(w8 * ((V - v) / s) ** 2)) for fam, fs in W.FAMILIES.items()}
    OUT["full"]["contributions_top"] = {r["name"]: contrib(fb[r["name"]]) for r in lang_rows[:12]}
    top = [r["name"] for r in am_rows[:12]]
    for f, v in fam_best.items():
        if v[0]["name"] not in top:
            top.append(v[0]["name"])
    OUT["transform_selection"] = top
    tj = [[n, t, "full"] for n in top for t in W.WL.T.TRANSFORMS if t != "none"] if hasattr(W.WL, "T") else None
    from world.transforms import TRANSFORMS
    tj = [[n, t, "full"] for n in top for t in TRANSFORMS if t != "none"]
    json.dump(tj, open(C.R15C / "trans_jobs.json", "w"))

    # ---- Bible effect
    D = lambda a, b: K.dist(fb[a], fb[b], s, w8)
    OWB = [n for n in OLD_BIBLE if n in fb]
    OWN = [n for n in old35 if n not in OWB]
    AMB, AMN = C.BIBLE_AM, C.NONBIBLE_AM
    def mp(A, B):
        v = [D(a, b) for a in A for b in B if a != b and K.LANGUAGE_OF.get(a, a) != K.LANGUAGE_OF.get(b, b)]
        return {"mean": float(np.mean(v)), "median": float(np.median(v)), "n": len(v)}
    be = {"groups": {"old_bible": OWB, "old_nonbible": OWN, "americas_bible": AMB, "americas_nonbible": AMN},
          "pairwise": {f"{a}|{b}": mp(A, B) for (a, A), (b, B) in
                       [(("AMB", AMB), ("AMB", AMB)), (("OWB", OWB), ("OWB", OWB)), (("AMB", AMB), ("OWB", OWB)), (("AMB", AMB), ("OWN", OWN)),
                        (("OWB", OWB), ("OWN", OWN)), (("OWN", OWN), ("OWN", OWN)), (("AMB", AMB), ("AMN", AMN)), (("AMN", AMN), ("OWB", OWB)), (("AMN", AMN), ("OWN", OWN))]}}
    be["americas_nearest_bible_vs_nonbible"] = {a: {"nearest_old_bible": min((D(a, b), b) for b in OWB), "nearest_old_nonbible": min((D(a, b), b) for b in OWN)} for a in AMB + AMN}
    be["americas_closer_to_old_bible_count"] = sum(v["nearest_old_bible"][0] < v["nearest_old_nonbible"][0] for v in be["americas_nearest_bible_vs_nonbible"].values())
    be["voynich_D_mean"] = {g: float(np.mean([K.dist(V, fb[n], s, w8) for n in grp])) for g, grp in be["groups"].items()}
    be["F7_share_of_D2_mean"] = {g: float(np.mean([contrib(fb[n])["F7 repeated n-grams (lift over within-page shuffle)"] for n in grp])) for g, grp in be["groups"].items()}
    be["feature_mean"] = {g: {f: float(np.mean([fb[n][W.FEATURES.index(f)] for n in grp])) for f in ("rep2_lift", "rep3_lift", "ttr", "hapax", "nwce_ratio")} for g, grp in be["groups"].items()}
    be["feature_mean"]["voynich"] = {f: float(V[W.FEATURES.index(f)]) for f in ("rep2_lift", "rep3_lift", "ttr", "hapax", "nwce_ratio")}
    nb = {n: v for n, v in fb.items() if n not in OWB and n not in AMB}
    be["ranking_without_bible_top10"] = [(k, d, d / tau) for k, d in K.ranking(V, nb, K.scale(list(nb.values())), w8)[:10]]
    be["same_language_bible_vs_wikipedia"] = {}
    for wk, pre in (("quechua_wikipedia", "quechua_"), ("guarani_wikipedia", "guarani_"), ("nahuatl_wikipedia", "nahuatl_"), ("aymara_wikipedia", None)):
        if pre:
            rel = [n for n in AMB if n.startswith(pre)] + (["nahuatl_nt"] if pre == "nahuatl_" else [])
            if rel:
                be["same_language_bible_vs_wikipedia"][wk] = {"mean_D_to_bible_varieties": float(np.mean([D(wk, n) for n in rel])), "n": len(rel),
                                                              "D_to_voynich": D(wk, "voynich") if False else K.dist(V, fb[wk], s, w8)}
    fam_ids = lambda grp: {FAM[n] for n in grp}
    be["median_D_between_different_family_pairs_all"] = float(np.median([D(a, b) for i, a in enumerate(pool) for b in pool[i + 1:] if FAM[a] != FAM[b]]))
    be["median_D_within_family_pairs_americas"] = float(np.median([D(a, b) for i, a in enumerate(C.AM_USABLE) for b in C.AM_USABLE[i + 1:] if FAM[a] == FAM[b] and K.LANGUAGE_OF.get(a) != K.LANGUAGE_OF.get(b)]))
    OUT["bible_effect"] = be

    # ---- 20,000 tier
    mpool = C.OLD_BASE + C.AM_USABLE
    mb = {n: K.vec(mid[(n, "none", "mid")]["features"]) for n in mpool if (n, "none", "mid") in mid}
    ms = K.scale(list(mb.values()))
    Vm = {k: K.vec(mid[("voynich", "none", k)]["features"]) for k in ("mid1", "mid2", "mid3")}
    Vmean = np.mean(list(Vm.values()), axis=0)
    ex = [("greek_nt", "greek_byzantine"), ("coptic_sahidic", "coptic_bohairic")]
    tau_mid = max(K.dist(mb[a], mb[b], ms, w8) for a, b in SAME + ex if a in mb and b in mb)
    po = ("kiche_popol_vuh_1861_ocr", "none", "mid")
    OUT["mid"] = {"tau": tau_mid, "ranking": [(k, d, d / tau_mid, FAM[k]) for k, d in K.ranking(Vmean, mb, ms, w8)[:25]],
                  "voynich_spread": max(K.dist(a, b, ms, w8) for a in Vm.values() for b in Vm.values()),
                  "n_pool": len(mb)}
    allr = K.ranking(Vmean, mb, ms, w8)
    OUT["mid"]["chinese_rank"] = [k for k, _ in allr].index("chinese_classical") + 1
    if po in mid:
        pv = K.vec(mid[po]["features"])
        d = K.dist(Vmean, pv, ms, w8)
        OUT["mid"]["popol_vuh_ocr"] = {"D": d, "D_over_tau": d / tau_mid, "rank_among": 1 + sum(1 for _, x in allr if x < d), "of": len(allr) + 1,
                                       "nearest_clean": sorted((K.dist(pv, mb[n], ms, w8), n) for n in mb if FAM[n] == "Mayan")[:3],
                                       "D_to_kiche_nt": K.dist(pv, mb["kiche_nt"], ms, w8)}
    # ---- 5,000 tier
    if ("voynich", "none", "k51") in k5:
        kpool = C.OLD_BASE + C.AM_USABLE
        kb = {n: K.vec(k5[(n, "none", "k5")]["features"]) for n in kpool if (n, "none", "k5") in k5}
        ks = K.scale(list(kb.values()))
        Vk = {i: K.vec(k5[("voynich", "none", f"k5{i}")]["features"]) for i in (1, 2, 3)}
        Vkm = np.mean(list(Vk.values()), axis=0)
        tau_k = max(K.dist(kb[a], kb[b], ks, w8) for a, b in SAME)
        rkk = K.ranking(Vkm, kb, ks, w8)
        ocr = {}
        for o in C.AM_OCR:
            if (o, "none", "k5") in k5:
                ov = K.vec(k5[(o, "none", "k5")]["features"])
                d = K.dist(Vkm, ov, ks, w8)
                fam = [n for n in kb if FAM[n] == FAM[o]]
                ocr[o] = {"D": d, "D_over_tau": d / tau_k, "rank_among": 1 + sum(1 for _, x in rkk if x < d), "of": len(rkk) + 1,
                          "nearest_clean_same_family": sorted((K.dist(ov, kb[n], ks, w8), n) for n in fam)[:3],
                          "median_D_clean_same_family_pairs": float(np.median([K.dist(kb[a], kb[b], ks, w8) for i, a in enumerate(fam) for b in fam[i + 1:]])),
                          "nearest_overall": sorted((K.dist(ov, kb[n], ks, w8), n) for n in kb)[:3]}
        OUT["k5"] = {"tau": tau_k, "ranking": [(k, d, d / tau_k, FAM[k]) for k, d in rkk[:20]], "voynich_spread": max(K.dist(a, b, ks, w8) for a in Vk.values() for b in Vk.values()),
                     "ocr": ocr, "chinese_rank": [k for k, _ in rkk].index("chinese_classical") + 1,
                     "voynich_k5_vs_full_scale_note": "k5 distances are not comparable with full-size D"}
    # ---- transforms and pairs
    if trans:
        # old trans from 15b (35 languages x 8) + new
        pairs = {f"{n}+{t}": K.vec(r["features"]) for (n, t, k), r in trans.items()}
        # scale s already enlarged-pool; 'none' items included
        allp = {**{f"{n}+none": v for n, v in fb.items()}, **pairs}
        pr = K.ranking(V, allp, s, w8)
        OUT["pairs"] = {"ranking_top40": [(k, d, d / tau) for k, d in pr[:40] if not k.endswith("+none")][:30],
                        "under_tau": [(k, d, d / tau) for k, d in pr if d <= tau and not k.endswith("+none")],
                        "americas_best_per_corpus": {n: {"none": K.dist(V, fb[n], s, w8), **{t: K.dist(V, pairs[f"{n}+{t}"], s, w8) for (m, t, k) in trans if m == n}} for n in top if all((n, t, "full") in trans for t in TRANSFORMS if t != "none")},
                        "mean_D_by_transform_americas_selected": {t: float(np.mean([K.dist(V, pairs[f"{n}+{t}"], s, w8) for n in top if f"{n}+{t}" in pairs])) for t in TRANSFORMS if t != "none"}}
        OUT["pairs"]["mean_D_by_transform_americas_selected"]["none"] = float(np.mean([K.dist(V, fb[n], s, w8) for n in top]))
        new_pairs = [k for k, d in pr if "+" in k and not k.endswith("+none") and k.split("+")[0] in top][:25]
        am_boot = [r["name"] for r in am_rows[:30]]
        bj = {"full": [["voynich", "none", "full"]] + [[n, "none", "full"] for n in am_boot] + [k.split("+") + ["full"] for k in new_pairs]}
        json.dump(bj, open(C.R15C / "boot_jobs.json", "w"), indent=1)
    json.dump(OUT, open(C.R15C / "ranking.json", "w"), indent=1)
    print("tau", round(tau, 3), "tau15", round(tau15, 3), {k: round(v, 3) for k, v in tau_pairs.items()})
    print("top:", [(r["name"], round(r["D"], 2), round(r["D_over_tau"], 2)) for r in lang_rows[:15]])
    print("americas:", [(r["name"], r["rank"], round(r["D"], 2)) for r in am_rows[:10]])
    print("fam:", {f: (v["best_variety"], round(v["best_D"], 2)) for f, v in sorted(fam_tab.items(), key=lambda kv: kv[1]["best_D"])})


if __name__ == "__main__":
    main()
