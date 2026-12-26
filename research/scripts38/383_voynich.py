#!/usr/bin/env python3
"""Round 38 Voynich run: T1-T3 for ckh, comparators, standard controls, d secondary.
-> results38/voynich_t1.json, voynich_t2_t3.json, standard_controls.json, d_secondary.json"""
import sys, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common38 as C  # noqa: E402
from sf23.nulls import timm_tokens  # noqa: E402
L = C.L

CELLS = {
    "currierA": lambda t: t["cu"] == "A",
    "hand1": lambda t: t["hd"] == "1",
    "pharma_vs_herbalA_hand1": lambda t: t["hd"] == "1" and t["se"] in ("pharmaceutical", "herbal")
                                          and t["cu"] == "A",
}
IS_PH = lambda t: t["se"] == "pharmaceutical"


def t1_cells(toks, count_fn, **kw):
    return {k: C.t1(toks, count_fn, IS_PH, f, **kw) for k, f in CELLS.items()}


def t2t3_block(toks, cls_fn, target_fn, ing, page_ing=None):
    ph = [t for t in toks if IS_PH(t)]
    feats = {"num": C.v_num, "ing": lambda t: t["w"] in ing}
    out = {"T2": C.t2(ph, cls_fn, feats),
           "T3": C.t3(ph, target_fn, lambda t: t["w"] in ing)}
    if page_ing is not None:
        out["T3_own_page"] = C.t3(ph, target_fn, None, page_ing=page_ing)
        out["T3_w1"] = C.t3(ph, target_fn, lambda t: t["w"] in ing, window=1)
    return out


def main():
    v = C.voynich()
    n = len(v)
    ckh_rate = 1000 * sum(C.unit_count("ckh")(t) for t in v) / n
    print("overall ckh per 1000:", round(ckh_rate, 2))
    # descriptive per-section rates (issue #183 replication)
    sec = collections.defaultdict(lambda: [0, 0])
    for t in v:
        sec[t["se"]][0] += C.unit_count("ckh")(t)
        sec[t["se"]][1] += 1
    by_section = {s: {"ckh": a, "tokens": b, "per_1000": 1000 * a / b} for s, (a, b) in sec.items()}

    # ---------------- T1
    T1 = {"ckh": t1_cells(v, C.unit_count("ckh"))}
    # secondary (i): ckh share of gallows-family units, cell hand1, pages permuted
    # rate per gallows unit: one pseudo-token per gallows-family unit, pages permuted as in T1
    gtoks = []
    for t in v:
        for g in t["u"]:
            if g in C.GALLOWS:
                gtoks.append({"pg": t["pg"], "se": t["se"], "cu": t["cu"], "hd": t["hd"], "g": g})
    T1["secondary_share_of_gallows_hand1"] = C.t1(gtoks, lambda t: int(t["g"] == "ckh"), IS_PH,
                                                  CELLS["hand1"])
    T1["secondary_share_of_gallows_hand1"]["note"] = "rates are per 1,000 gallows-family units"
    # (ii) paragraph-first lines removed
    first_lines = {t["ln"] for t in v if t["pi"]}
    T1["secondary_no_par_first_lines"] = t1_cells(v, C.unit_count("ckh"),
                                                  line_filter=lambda t: t["ln"] not in first_lines)
    # (iii) labels vs paragraph text in pharma
    lab = [t for t in C.voynich_all() if t.get("lt") == "label" and t["se"] == "pharmaceutical"]
    ph = [t for t in v if IS_PH(t)]
    lab_r = 1000 * sum(C.unit_count("ckh")(t) for t in lab) / len(lab)
    ph_r = 1000 * sum(C.unit_count("ckh")(t) for t in ph) / len(ph)
    T1["secondary_labels_vs_text"] = {"label_tokens": len(lab), "label_ckh_per_1000": lab_r,
                                      "text_ckh_per_1000": ph_r,
                                      "label_ckh_count": sum(C.unit_count("ckh")(t) for t in lab)}
    # (iv) comparators
    matched, mrate = C.matched_unit(v, ckh_rate, exclude=set(C.GALLOWS) | {"ch", "sh"})
    T1["comparator_cth"] = t1_cells(v, C.unit_count("cth"))
    T1["comparator_matched_unit"] = {"unit": matched, "overall_per_1000": mrate,
                                     **t1_cells(v, C.unit_count(matched))}
    T1["pass"] = all(T1["ckh"][k]["p"] < C.ALPHA for k in CELLS)
    C.dump("voynich_t1.json", {"overall_ckh_per_1000": ckh_rate, "by_section": by_section, **T1})
    for k in CELLS:
        r = T1["ckh"][k]
        print("T1", k, "pharma %.1f other %.1f D %.1f z %.2f p %.4g" % (
            r["rate_pharma"], r["rate_other"], r["D"], r["z"], r["p"]))

    # ---------------- T2 / T3
    ing = C.pharma_labels()
    page_ing, lab_counts = C.pharma_labels(by_page=True)
    res = {"ingredient_types": len(ing),
           "ckh": t2t3_block(v, C.v_cls_ckh, C.has_unit("ckh"), ing, page_ing)}
    res["cth_T3"] = C.t3(ph, C.has_unit("cth"), lambda t: t["w"] in ing)
    # herbal A hand 1 contrast for T2 features
    herb = [t for t in v if t["se"] == "herbal" and t["cu"] == "A" and t["hd"] == "1"]
    res["herbalA_contrast_T2"] = C.t2(herb, C.v_cls_ckh, {"num": C.v_num,
                                                          "ing": lambda t: t["w"] in ing})
    # page level: label count vs ckh rate
    pr = collections.defaultdict(lambda: [0, 0])
    for t in ph:
        pr[t["pg"]][0] += C.unit_count("ckh")(t)
        pr[t["pg"]][1] += 1
    pgs = sorted(pr)
    res["page_level"] = C.spearman_perm([lab_counts.get(p, 0) for p in pgs],
                                        [1000 * pr[p][0] / pr[p][1] for p in pgs])
    res["page_level"]["pages"] = {p: {"labels": lab_counts.get(p, 0), "ckh_per_1000": 1000 * pr[p][0] / pr[p][1],
                                      "tokens": pr[p][1]} for p in pgs}
    res["T3_pass"] = res["ckh"]["T3"]["p"] < C.ALPHA
    res["T2_pass"] = res["ckh"]["T2"]["pass"]
    C.dump("voynich_t2_t3.json", res)
    for f, x in res["ckh"]["T2"]["features"].items():
        print("T2", f, "A %.3f (L %.3f R %.3f) null %.3f p=%.4g | B %.3f vsB p=%.4g" % (
            x["A_either"], x["A_left"], x["A_right"], x["shuffle"]["null_mean"], x["shuffle"]["p"],
            x["B_either"], x["vs_B"]["p"]))
    r3 = res["ckh"]["T3"]
    print("T3 share %.3f null %.3f p=%.4g (n_ing %d)" % (r3["share"], r3["null_mean"], r3["p"], r3["n_ing"]))

    # ---------------- standard controls
    sc = {}
    for name in ("latin_bede", "italian_prose"):
        toks = C.control_with_meta(name)
        bg, rate = C.matched_bigram(toks, ckh_rate)
        sc[name] = {"marker": "".join(bg), "per_1000": rate, **t1_cells(toks, C.bigram_count(bg))}
        if name == "latin_bede":
            enc, key = L.substitution_encrypt(toks, seed=1)
            ebg = (key[bg[0]], key[bg[1]])
            sc["encrypted_bede"] = {"marker": "".join(ebg), "per_1000": rate,
                                    **t1_cells(enc, C.bigram_count(ebg))}
    tm = timm_tokens(v, C.SEED)
    # Timm marker: matched unit among units present on the pharmaceutical pages (T2/T3 need targets there)
    ph_units = {g for t in tm if IS_PH(t) for g in t["u"]}
    absent = {g for t in tm for g in t["u"]} - ph_units
    tu, trate = C.matched_unit(tm, ckh_rate, exclude=absent)
    tu2, trate2 = C.matched_unit(tm, ckh_rate, exclude=absent | {tu})
    tcls = lambda t: "A" if tu in t["u"] else ("B" if tu2 in t["u"] else None)
    # T1 marker by the prereg rule (overall rate match, no restriction); deviation D2: T2/T3 use the
    # closest unit that occurs on the Timm pharmaceutical pages (tu), because the prereg unit is absent there
    tu0, trate0 = C.matched_unit(tm, ckh_rate)
    sc["timm"] = {"marker": tu0, "per_1000": trate0,
                  "T2T3_marker": tu, "T2T3_marker_per_1000": trate, "comparator_unit": tu2,
                  "pharma_page_units": sorted(ph_units),
                  **t1_cells(tm, C.unit_count(tu0)),
                  **{k: val for k, val in t2t3_block(tm, tcls, C.has_unit(tu), ing).items()}}
    sh = L.shuffle_tokens(v, "within_page", 20261117)
    sc["voynich_within_page_shuffle"] = t2t3_block(sh, C.v_cls_ckh, C.has_unit("ckh"), ing)
    C.dump("standard_controls.json", sc)
    for k, x in sc.items():
        if "currierA" in x:
            print("CTRL", k, x["marker"], " ".join("%s p=%.4g" % (c, x[c]["p"]) for c in CELLS if "p" in x[c]))
        if "T2" in x and "error" not in x["T2"]:
            print("CTRL", k, "T2 pass", x["T2"]["pass"], {f: (round(y["shuffle"]["p"], 4), round(y.get("vs_B", {}).get("p", 1), 4)) for f, y in x["T2"]["features"].items()},
                  "T3 p", x["T3"]["p"])

    # ---------------- d secondary
    dd = {"T1": t1_cells(v, C.unit_count("d")),
          "T2": C.t2(ph, lambda t: "A" if "d" in t["u"] else None,
                     {"num": C.v_num, "ing": lambda t: t["w"] in ing})}
    C.dump("d_secondary.json", dd)
    for k in CELLS:
        r = dd["T1"][k]
        print("d T1", k, "pharma %.1f other %.1f p %.4g" % (r["rate_pharma"], r["rate_other"], r["p"]))
    for f, x in dd["T2"]["features"].items():
        print("d T2", f, "A %.3f null %.3f p=%.4g" % (x["A_either"], x["shuffle"]["null_mean"], x["shuffle"]["p"]))


if __name__ == "__main__":
    main()
