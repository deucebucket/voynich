#!/usr/bin/env python3
"""Round 42 Part 1: scribe habits with section held fixed (prereg PREREG42_SCRIBES.md).
Writes results42/habits_voynich.json, habits_controls.json, strangeness.json."""
import sys, pathlib, collections, random
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import common42 as C  # noqa: E402
from sf23.nulls import timm_tokens  # noqa: E402

L = C.L
OMNI_CELLS = {"HB": (dict(hands={"2", "3", "5"}, section="herbal", cu="B"), "hand"),
              "HAB": (dict(hands={"1", "2", "3", "5"}, section="herbal"), "AB"),
              "S3": (dict(hands={"3"}, section="stars"), "cu"),
              "C24": (dict(hands={"2", "4"}, section="cosmological"), "hand"),
              "P1": (dict(hands={"1"}), "se")}
N_CTRL = 20


def omni_cell(tokens, pages, meta, name, n_perm=C.N_PERM, seed=C.SEED):
    kw, lab = OMNI_CELLS[name]
    ix = C.cell_pages(pages, meta, **kw)
    if name == "P1":
        ix = [i for i in ix if meta[pages[i]][1] in ("pharmaceutical", "herbal")]
    pg = [pages[i] for i in ix]
    units, U = C.unit_matrix(tokens, pg)
    if lab == "hand":
        labels = [meta[p][0] for p in pg]
    elif lab == "AB":
        labels = ["1" if meta[p][0] == "1" else "B" for p in pg]
    elif lab == "cu":
        labels = [meta[p][2] for p in pg]
    else:
        labels = [meta[p][1] for p in pg]
    return C.omnibus(U, labels, n_perm=n_perm, seed=seed)


def shuffle_within_cells(tokens, vrows, cells, seed):
    """move word identities (u, w) among token slots of the pages of each cell; v101 codes
    shuffled within EVA letter among the rows of the cell."""
    rng = random.Random(seed)
    out = [dict(t) for t in tokens]
    vout = [dict(x) for x in vrows]
    for pg_set in cells:
        ix = [i for i, t in enumerate(out) if t["pg"] in pg_set]
        words = [(out[i]["w"], out[i]["u"]) for i in ix]
        rng.shuffle(words)
        for i, (w, u) in zip(ix, words):
            out[i]["w"], out[i]["u"] = w, list(u)
        by_letter = collections.defaultdict(list)
        for j, x in enumerate(vout):
            if x["page"] in pg_set:
                by_letter[x["letter"]].append(j)
        for js in by_letter.values():
            codes = [vout[j]["code"] for j in js]
            rng.shuffle(codes)
            for j, c in zip(js, codes):
                vout[j]["code"] = c
    return out, vout


def plant_units(tokens, page_set, rules, seed):
    """rules: list of (from_unit, to_unit, fraction)"""
    rng = random.Random(seed)
    out = []
    for t in tokens:
        if t["pg"] in page_set:
            t = dict(t)
            u = list(t["u"])
            for a, b, fr in rules:
                u = [b if (g == a and rng.random() < fr) else g for g in u]
            t["u"] = u
            t["w"] = "".join(u)
        out.append(t)
    return out


def strangeness():
    va = [t for t in L.load_corpus("voynich_all", version=C.VERSION) if t["hd"] in C.HANDS]
    tot = collections.Counter(g for t in va for g in t["u"])
    n_all = sum(tot.values())
    per = {h: collections.Counter() for h in C.HANDS}
    pages = {h: collections.defaultdict(set) for h in C.HANDS}
    nh = collections.Counter()
    for t in va:
        for g in t["u"]:
            per[t["hd"]][g] += 1
            pages[t["hd"]][g].add(t["pg"])
        nh[t["hd"]] += len(t["u"])
    out = {}
    for h in C.HANDS:
        rows = []
        for g, n in per[h].items():
            only = n == tot[g]
            ratio = (n / nh[h]) / (tot[g] / n_all)
            if (only and n >= 1 and (g.startswith("@") or g == "'" or n >= 2)) or (ratio >= 3 and n >= 5):
                rows.append({"unit": g, "n": n, "book_n": tot[g], "only_this_hand": only,
                             "rate_ratio": round(ratio, 2), "pages": len(pages[h][g]),
                             "page_list": sorted(pages[h][g])[:12]})
        rows.sort(key=lambda r: (-r["rate_ratio"], -r["n"]))
        n_at = sum(n for g, n in per[h].items() if g.startswith("@") or g == "'")
        out[h] = {"units_total": nh[h], "rare_code_tokens": n_at,
                  "rare_code_per_1000": round(1000 * n_at / nh[h], 3),
                  "distinct_rare_codes": sum(1 for g in per[h] if g.startswith("@")),
                  "strange": rows}
    return out


def main():
    v = C.voynich()
    vr = C.v101_rows()
    pages, meta, R = C.page_matrix(v, vr)
    cs = C.contrasts(pages, meta)
    res = {"n_pages": len(pages), "contrasts": {}, "omnibus": {}}
    for k, (a, b) in cs.items():
        res["contrasts"][k] = {"n_a": len(a), "n_b": len(b),
                               "feats": C.perm_test_feats(R, a, b, C.S_FULL)}
    for k in OMNI_CELLS:
        res["omnibus"][k] = omni_cell(v, pages, meta, k)
        print("omnibus", k, {x: res["omnibus"][k][x] for x in ("chi2", "z", "ratio", "p")})
    habits = {}
    for f in C.S_FULL:
        hits = [k for k in ("HB_2v3", "HB_2v5", "HB_3v5")
                if (res["contrasts"][k]["feats"][f].get("p_holm") or 1) < C.ALPHA]
        habits[f] = hits
    res["section_controlled_habits"] = {f: h for f, h in habits.items() if h}
    # per-hand pooled values per cell (habits table)
    table = {}
    cellsdef = {"herbal_B": dict(section="herbal", cu="B"), "herbal_A": dict(section="herbal", cu="A"),
                "stars_A": dict(section="stars", cu="A"), "stars_B": dict(section="stars", cu="B"),
                "biological": dict(section="biological"), "cosmological": dict(section="cosmological"),
                "pharmaceutical": dict(section="pharmaceutical"), "text_only": dict(section="text_only"),
                "astronomical": dict(section="astronomical")}
    for h in C.HANDS:
        table[h] = {}
        for cn, kw in cellsdef.items():
            ix = C.cell_pages(pages, meta, hands={h}, **kw)
            if not ix:
                continue
            X = R[ix].sum(0)
            table[h][cn] = {"pages": len(ix), "words": int(X[C.RI["words"]]),
                            **{f: C._f(C.feat_value(X, f)) for f in C.S_FULL},
                            "den": {f: float(C.feat_den(X, f)) for f in C.S_FULL}}
    res["habits_table"] = table
    C.dump("habits_voynich.json", res)
    for k, x in res["contrasts"].items():
        sig = {f: (round(y["a"], 3), round(y["b"], 3), round(y["p"], 4), round(y["p_holm"], 4))
               for f, y in x["feats"].items() if y.get("p") is not None and y["p"] < 0.05}
        print(k, sig)
    print("habits", res["section_controlled_habits"])

    # ---------------- controls
    ctrl = {"standard": {}, "negative_voynich": [], "positive_voynich": [], "positive_bede": []}
    for name in ("latin_bede", "italian_prose"):
        toks = C.control_with_meta(name)
        pg, mt, _ = C.page_matrix(toks)
        ctrl["standard"][name] = {k: omni_cell(toks, pg, mt, k) for k in ("HB", "HAB")}
        if name == "latin_bede":
            enc, key = L.substitution_encrypt(toks, seed=1)
            pg2, mt2, _ = C.page_matrix(enc)
            ctrl["standard"]["encrypted_bede"] = {k: omni_cell(enc, pg2, mt2, k) for k in ("HB", "HAB")}
            bede = (toks, pg, mt)
    tm = timm_tokens(v, C.SEED)
    pg, mt, _ = C.page_matrix(tm)
    ctrl["standard"]["timm"] = {k: omni_cell(tm, pg, mt, k) for k in ("HB", "HAB")}
    for k, x in ctrl["standard"].items():
        print("CTRL", k, {c: (round(y["z"], 2), round(y["p"], 4)) for c, y in x.items()})

    hb_pages = {pages[i] for i in C.cell_pages(pages, meta, hands={"2", "3", "5"}, section="herbal", cu="B")}
    hab_pages = {pages[i] for i in C.cell_pages(pages, meta, hands={"1", "2", "3", "5"}, section="herbal")}
    h3 = {p for p in hb_pages if meta[p][0] == "3"}
    for s in range(N_CTRL):
        seed = 4200 + s
        # negative: HB and HAB cells shuffled separately (HB is inside HAB: shuffle HAB first? no:
        # each cell's test uses its own shuffled copy)
        rec = {"seed": seed}
        for cellname, pset, keys in (("HB", hb_pages, ("HB_2v3", "HB_2v5", "HB_3v5")),
                                     ("HAB", hab_pages, ("HAB_1vB",))):
            sh, svr = shuffle_within_cells(v, vr, [pset], seed)
            p2, m2, R2 = C.page_matrix(sh, svr)
            c2 = C.contrasts(p2, m2)
            rec[cellname + "_omni_p"] = omni_cell(sh, p2, m2, cellname, n_perm=2000, seed=seed)["p"]
            for k in keys:
                ft = C.perm_test_feats(R2, *c2[k], C.S_FULL, n_perm=2000, seed=seed)
                rec[k + "_min_p"] = min(y["p"] for y in ft.values() if y.get("p") is not None)
                rec[k + "_n_raw_p_lt_alpha"] = sum(1 for y in ft.values() if (y.get("p") or 1) < C.ALPHA)
                rec[k + "_n_holm_lt_alpha"] = sum(1 for y in ft.values() if (y.get("p_holm") or 1) < C.ALPHA)
        ctrl["negative_voynich"].append(rec)
        # positive: HB shuffle + plant on hand-3 pages
        sh, svr = shuffle_within_cells(v, vr, [hb_pages], seed)
        sh = plant_units(sh, h3, [("ch", "sh", 0.15), ("ckh", "cth", 0.30)], seed)
        p2, m2, R2 = C.page_matrix(sh, svr)
        c2 = C.contrasts(p2, m2)
        prec = {"seed": seed, "HB_omni_p": omni_cell(sh, p2, m2, "HB", n_perm=2000, seed=seed)["p"]}
        for k in ("HB_2v3", "HB_3v5"):
            ft = C.perm_test_feats(R2, *c2[k], C.S_FULL, n_perm=2000, seed=seed)
            prec[k] = {f: {"p": ft[f]["p"], "p_holm": ft[f]["p_holm"], "a": ft[f]["a"], "b": ft[f]["b"]}
                       for f in ("sh", "ckh")}
        ctrl["positive_voynich"].append(prec)
        btoks, bpg, bmt = bede
        bh3 = {p for p in bpg if bmt[p][0] == "3" and bmt[p][1] == "herbal" and bmt[p][2] == "B"}
        bp = plant_units(btoks, bh3, [("u", "v", 0.15)], seed)
        pg3, mt3, _ = C.page_matrix(bp)
        ctrl["positive_bede"].append({"seed": seed, "HB_omni_p": omni_cell(bp, pg3, mt3, "HB", n_perm=2000, seed=seed)["p"]})
        print("ctrl seed", seed, rec["HB_omni_p"], rec["HAB_omni_p"], prec["HB_omni_p"],
              {k: {f: round(x["p_holm"], 4) for f, x in prec[k].items()} for k in ("HB_2v3", "HB_3v5")},
              ctrl["positive_bede"][-1]["HB_omni_p"])
    # summaries
    neg = ctrl["negative_voynich"]
    n_tests = n_hits = 0
    for r in neg:
        for k in ("HB_omni_p", "HAB_omni_p"):
            n_tests += 1; n_hits += r[k] < C.ALPHA
        for k in ("HB_2v3", "HB_2v5", "HB_3v5", "HAB_1vB"):
            n_tests += 1; n_hits += r[k + "_n_holm_lt_alpha"] > 0
    pos = ctrl["positive_voynich"]
    pos_ok = sum(1 for r in pos if r["HB_omni_p"] < C.ALPHA and all(
        r[k][f]["p_holm"] < C.ALPHA for k in ("HB_2v3", "HB_3v5") for f in ("sh", "ckh")))
    bede_ok = sum(1 for r in ctrl["positive_bede"] if r["HB_omni_p"] < C.ALPHA)
    ctrl["summary"] = {
        "negative_share_of_tests_passing": n_hits / n_tests, "negative_n_tests": n_tests,
        "negative_ok": n_hits / n_tests <= 0.10,
        "positive_voynich_share": pos_ok / N_CTRL, "positive_voynich_ok": pos_ok / N_CTRL >= 0.8,
        "positive_voynich_omni_share": sum(r["HB_omni_p"] < C.ALPHA for r in pos) / N_CTRL,
        "positive_voynich_feature_share": {f"{k}:{f}": sum(r[k][f]["p_holm"] < C.ALPHA for r in pos) / N_CTRL
                                           for k in ("HB_2v3", "HB_3v5") for f in ("sh", "ckh")},
        "positive_bede_share": bede_ok / N_CTRL, "positive_bede_ok": bede_ok / N_CTRL >= 0.8,
        "standard_language_false_pass": any(ctrl["standard"][k][c]["p"] < C.ALPHA
                                            for k in ("latin_bede", "italian_prose", "encrypted_bede")
                                            for c in ("HB", "HAB")),
        "timm_pass": {c: ctrl["standard"]["timm"][c]["p"] < C.ALPHA for c in ("HB", "HAB")},
    }
    print(ctrl["summary"])
    C.dump("habits_controls.json", ctrl)
    C.dump("strangeness.json", strangeness())


if __name__ == "__main__":
    main()
