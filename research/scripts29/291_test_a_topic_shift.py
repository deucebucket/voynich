#!/usr/bin/env python3
"""Round 29 test A (+ exploratory d/e): topic shift at paragraph openers. See PREREG29_OPENER_MARKERS.md."""
import sys, json, random, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common29 import *

NPERM = 5000
voy = L.load_corpus("voynich_running", version="10b")
vpages = make_pages(voy)
vlens = []
n = 0
for t in voy:
    if t["li"] and n: vlens.append(n); n = 0
    n += 1
vlens.append(n)

def cache(pg, j, minside):
    k = (j, minside)
    c = pg.setdefault("_c", {})
    if k not in c: c[k] = pos_jsd(pg, j, minside)
    return c[k]

def bucket(lp): return min(lp, 5)

def run_group(pages, minside, nperm=NPERM, do_d=True, mode="trunc"):
    """mode 'page': strata = page (prereg as written). mode 'trunc': strata = page x window-truncation class
    (deviation D1, needed because the page-stratified test fails the negative control)."""
    sk = (lambda pg, j: (pg["pg"],)) if mode == "page" else (lambda pg, j: (pg["pg"], trunc_class(pg, j)))
    A, C, D = {}, {}, {}
    for pg in pages:
        for j, k in enumerate(pg["kind"]):
            x = cache(pg, j, minside)
            if x is None: continue
            if k in ("P", "L"):
                A.setdefault(sk(pg, j), []).append((x, k == "P"))
                if k == "L": C.setdefault(sk(pg, j), []).append((x, pg["gi"][j]))
            elif do_d:
                D.setdefault(sk(pg, j) + (bucket(pg["lpos"][j]),), []).append((x, pg["pf"][j]))
    pack = lambda dct: [(np.array([a for a, _ in l]), np.array([b for _, b in l], bool)) for l in dct.values()]
    out = {"a_para_vs_line_breaks": perm_test(pack(A), nperm, 11),
           "c_pf_gallows_line_starts_vs_other_nonpara_line_breaks": perm_test(pack(C), nperm, 12)}
    if do_d: out["d_midline_pf_word_vs_e_random_midline_matched"] = perm_test(pack(D), nperm, 13)
    return out

VARIANTS = [("page_strata_as_prereg", MINSIDE, "page"), ("trunc_strata_D1", MINSIDE, "trunc"), ("fullwindow_only_both_sides_60", 60, "page")]

def sent_sanity(pages, mode="trunc"):
    D = {}
    for pg in pages:
        for j, k in enumerate(pg["kind"]):
            if k != "M": continue
            x = cache(pg, j, MINSIDE)
            if x is None: continue
            key = (pg["pg"], trunc_class(pg, j), bucket(pg["lpos"][j]))
            D.setdefault(key, []).append((x, pg["sent"][j]))
    return perm_test([(np.array([a for a, _ in l]), np.array([b for _, b in l], bool)) for l in D.values()], NPERM, 14)

def all_variants(pages, do_d=True, nperm=NPERM):
    return {name: run_group(pages, ms, nperm, do_d, mode) for name, ms, mode in VARIANTS}

res = {"meta": {"W": W, "nperm": NPERM, "minside_primary": MINSIDE, "corpus": "10b voynich_running", "variants": [v[0] for v in VARIANTS]}}
ctrl = {}
for name in ["latin_bede", "italian_prose"]:
    for src in ["matched34873", "full_text"]:
        nat = L.load_corpus(name, seg="natural", version="10b") if src == "matched34873" else full_text_tokens(name)
        for t in nat: t.setdefault("nli", False)
        pages = make_pages(reflow(nat, vlens, seed=5))
        ctrl[f"{name}:{src}"] = {"n_paragraph_breaks": sum(k == "P" for pg in pages for k in pg["kind"]), "n_pages": len(pages),
                                  "variants": all_variants(pages), "d_sanity_midline_sentence_starts_vs_random_midline": sent_sanity(pages)}
res["positive_controls"] = ctrl

neg = []
for seed in range(3):
    rng = random.Random(100 + seed)
    pgs = []
    for pg in vpages:
        w = pg["w"][:]; rng.shuffle(w)
        q = dict(pg); q["w"] = w; q.pop("_c", None); pgs.append(q)
    neg.append({"seed": 100 + seed, "variants": all_variants(pgs, nperm=1000)})
res["negative_control_page_shuffled_voynich"] = neg

vo = {}
for g, cu in {"all": None, "A": "A", "B": "B"}.items():
    pgs = [p for p in vpages if cu is None or p["cu"] == cu]
    vo[g] = {"n_pages": len(pgs), "variants": all_variants(pgs)}
res["voynich"] = vo

desc = [{"pg": pg["pg"], "cu": pg["cu"], "word": pg["w"][j]} for pg in vpages for j, k in enumerate(pg["kind"]) if k == "L" and pg["gi"][j]]
res["descriptive_pf_initial_nonparagraph_lines"] = {"n": len(desc), "list": desc}
json.dump(res, open(pathlib.Path(__file__).resolve().parent.parent / "results29" / "test_a.json", "w"), indent=1)

def sh(r):
    return None if r is None else (round(r["mean_labelled"], 4), round(r["mean_other"], 4), r["n_labelled"], round(r["z"], 2) if r["z"] is not None else None, round(r["p_one_sided"], 4))
def show(tag, vs):
    for k, v in vs.items():
        print(tag, k, "a", sh(v["a_para_vs_line_breaks"]), "c", sh(v["c_pf_gallows_line_starts_vs_other_nonpara_line_breaks"]), "d", sh(v.get("d_midline_pf_word_vs_e_random_midline_matched")))
for n_, r in ctrl.items(): print(n_, r["n_paragraph_breaks"], "sent", sh(r["d_sanity_midline_sentence_starts_vs_random_midline"])); show("  ", r["variants"])
for x in neg: show("neg%d" % x["seed"], x["variants"])
for g, r in vo.items(): show("VOY " + g, r["variants"])
print(len(desc))
