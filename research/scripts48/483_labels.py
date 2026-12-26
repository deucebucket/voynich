#!/usr/bin/env python3
"""Round 48 Part 4: documented repeats (pharma fragment -> herbal page) and the fragment's label words.
R1 label word on the matched herbal page, R2 pharma page text vs matched herbal page, PC-R (Cruydeboeck plant
names), NC-R (link targets permuted).  Writes results48/labels.json."""
import collections
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common48 as C  # noqa: E402

N_DRAW = 10000
SEED = 4803
K_NEAR = 10


def one_edit_or_less(a, b):
    if a == b:
        return True
    return C.L.one_edit(list(a), list(b))


def comparison_pages(h, herbal, meta, ntok, k=K_NEAR, rng=None):
    s = (meta[h]["hd"], meta[h]["cu"])
    cand = [p for p in herbal if p != h and (meta[p]["hd"], meta[p]["cu"]) == s]
    tie = rng.random(len(cand)) if rng is not None else np.zeros(len(cand))
    cand = [p for _, _, p in sorted(zip([abs(ntok[p] - ntok[h]) for p in cand], tie, cand))]
    return cand[:k]


def r1_scores(link_words, targets, page_words, page_units, near=False):
    out = []
    for words, h in zip(link_words, targets):
        W = page_words[h]
        if not near:
            out.append(int(any(w in W for w in words)))
        else:
            hit = 0
            for w in words:
                u = tuple(C.L.tokenize(w, version=C.VERSION))
                if len(u) < 4:
                    continue
                if w in W or any(abs(len(v) - len(u)) <= 1 and one_edit_or_less(u, v) for v in page_units[h]):
                    hit = 1; break
            out.append(hit)
    return np.array(out)


def r1_test(links, comps, page_words, page_units, near, rng, n_draw=N_DRAW):
    words = [l["label_words"] for l in links]
    obs_per = r1_scores(words, [l["herbal_page"] for l in links], page_words, page_units, near)
    # per-link hit probability over its comparison pages (exact), then Monte Carlo of the sum
    probs = [r1_scores([w] * len(c), c, page_words, page_units, near).mean() for w, c in zip(words, comps)]
    sims = (rng.random((n_draw, len(probs))) < np.array(probs)).sum(1)
    obs = int(obs_per.sum())
    return {"n_links": len(links), "hits": obs, "hit_links": [f'{l["pharma_page"]}#{l["fragment"]}->{l["herbal_page"]}' for l, o in zip(links, obs_per) if o],
            "null_mean": float(sims.mean()), "null_sd": float(sims.std()), "per_link_null_prob": [round(float(p), 3) for p in probs],
            "p_one_sided": float(((sims >= obs).sum() + 1) / (n_draw + 1))}


def main():
    rep = json.load(open(C.RES / "repeats.json"))
    pages, meta, para, labels = C.page_data()
    herbal = [p for p in pages if meta[p]["se"] == "herbal" and len(para[p]) >= C.MIN_TOK and meta[p]["cu"] in ("A", "B")]
    ntok = {p: len(para[p]) for p in pages}
    page_words = {p: set(t["w"] for t in para[p]) for p in pages}
    page_units = {p: set(tuple(t["u"]) for t in para[p]) for p in pages}
    rng = np.random.default_rng(SEED)
    links = [l for l in rep["links"] if l["label_words"] and l["herbal_page"] in herbal]
    strict = [l for l in links if l["label_assigned_by"] == ["zl_comment"] or
              (l["label_assigned_by"] == ["order_assigned"] and l["pharma_page"] in ("f88r", "f88v", "f89r1"))]
    comps = [comparison_pages(l["herbal_page"], herbal, meta, ntok, rng=rng) for l in links]
    out = {"built_by": "scripts48/483_labels.py", "n_links_total": len(rep["links"]), "n_links_with_labels_and_text": len(links),
           "links": [{"pharma": l["pharma_page"], "fragment": l["fragment"], "herbal": l["herbal_page"], "tier": l["tier"],
                      "label_words": l["label_words"], "assigned_by": l["label_assigned_by"], "comparison_pages": c,
                      "label_word_counts_on_herbal": {w: sum(1 for t in para[l["herbal_page"]] if t["w"] == w) for w in l["label_words"]},
                      "label_word_pages_in_herbal": {w: sum(1 for p in herbal if w in page_words[p]) for w in l["label_words"]}}
                     for l, c in zip(links, comps)]}
    out["R1_exact"] = r1_test(links, comps, page_words, page_units, False, rng)
    out["R1_near"] = r1_test(links, comps, page_words, page_units, True, rng)
    sc = [comparison_pages(l["herbal_page"], herbal, meta, ntok, rng=np.random.default_rng(SEED)) for l in strict]
    out["R1_exact_strict_prereg_assignment"] = r1_test(strict, sc, page_words, page_units, False, rng)
    out["R1_same_tier_exact"] = r1_test([l for l in links if l["tier"] == "same"], [c for l, c in zip(links, comps) if l["tier"] == "same"],
                                        page_words, page_units, False, rng)
    print("R1", {k: (out[k]["hits"], out[k]["null_mean"], out[k]["p_one_sided"]) for k in out if k.startswith("R1")})
    # ---------------- R2: pharma page text vs matched herbal page
    pharma_pages = sorted({l["pharma_page"] for l in rep["links"]})
    docs_p = {p: [t["w"] for t in para[p]] + [t["w"] for t in labels[p]] for p in pharma_pages}
    allp = herbal + pharma_pages
    M = C.tfidf_cos([[t["w"] for t in para[p]] if p in herbal else docs_p[p] for p in allp])
    ix = {p: i for i, p in enumerate(allp)}
    links2 = [l for l in rep["links"] if l["herbal_page"] in herbal]
    comps2 = [comparison_pages(l["herbal_page"], herbal, meta, ntok, rng=rng) for l in links2]
    pct, nullsets = [], []
    for l, c in zip(links2, comps2):
        grp = [l["herbal_page"]] + c
        s = np.array([M[ix[l["pharma_page"]], ix[g]] for g in grp])
        pcts = np.array([((np.delete(s, i) < s[i]).sum() + 0.5 * (np.delete(s, i) == s[i]).sum()) / (len(s) - 1) for i in range(len(s))])
        pct.append(pcts[0]); nullsets.append(pcts[1:])
    obs = float(np.mean(pct))
    sims = np.array([np.mean([ns[rng.integers(len(ns))] for ns in nullsets]) for _ in range(N_DRAW)])
    out["R2"] = {"n_links": len(links2), "mean_pct": obs, "null_mean": float(sims.mean()), "null_sd": float(sims.std()),
                 "p_one_sided": float(((sims >= obs).sum() + 1) / (N_DRAW + 1)), "pcts": [round(float(x), 3) for x in pct]}
    print("R2", out["R2"]["mean_pct"], out["R2"]["p_one_sided"])
    # ---------------- PC-R (Cruydeboeck)
    chs = [c for c in C.cruydeboeck_chapters() if len(c["tokens"]) >= 300]
    cp, cch = {}, {}
    for ci, c in enumerate(chs):
        t = c["tokens"]; n = len(t) // 150
        for j in range(n):
            pid = f"c{ci}p{j}"
            cp[pid] = t[j * 150:(j + 1) * 150] if j < n - 1 else t[j * 150:]
            cch[pid] = (ci, j)
    cw = {p: set(v) for p, v in cp.items()}
    cn = {p: len(v) for p, v in cp.items()}
    pc_links, pc_comps = [], []
    for ci, c in enumerate(chs):
        tgt = f"c{ci}p1"
        if tgt not in cp:
            continue
        name = c["name"].split()[0].lower()
        cand = [p for p in cp if p != tgt and cch[p][0] != ci]
        tie = rng.random(len(cand))
        cand = [p for _, _, p in sorted(zip([abs(cn[p] - cn[tgt]) for p in cand], tie, cand))][:K_NEAR]
        pc_links.append({"label_words": [name], "herbal_page": tgt, "pharma_page": c["name"], "fragment": 0})
        pc_comps.append(cand)
    out["PC_R"] = r1_test(pc_links, pc_comps, cw, {p: set() for p in cp}, False, rng)
    out["PC_R"]["pass"] = out["PC_R"]["p_one_sided"] < 0.05
    # note: comparison pages exclude the label's own chapter (other plants), as a real herbal's other pages would
    print("PC_R", out["PC_R"]["hits"], out["PC_R"]["null_mean"], out["PC_R"]["p_one_sided"])
    # ---------------- NC-R: link targets permuted among the documented links
    rej = []
    for s in range(100):
        r = np.random.default_rng(7000 + s)
        perm = r.permutation(len(links))
        pl = [dict(links[i], herbal_page=links[perm[k]]["herbal_page"]) for k, i in enumerate(range(len(links)))]
        pcmp = [comparison_pages(l["herbal_page"], herbal, meta, ntok, rng=r) for l in pl]
        rej.append(r1_test(pl, pcmp, page_words, page_units, False, r, n_draw=2000)["p_one_sided"] < 0.05)
    out["NC_R"] = {"n_seeds": 100, "reject_rate_p05": float(np.mean(rej))}
    print("NC_R", out["NC_R"])
    ok = out["PC_R"]["pass"] and out["NC_R"]["reject_rate_p05"] <= 0.10
    out["controls_pass"] = bool(ok)
    out["verdict_R1"] = "uninformative (controls)" if not ok else ("label shares words with matched herbal page" if out["R1_exact"]["p_one_sided"] < 0.05 else "not shown")
    out["verdict_R2"] = "pharma page text closer to matched herbal page" if out["R2"]["p_one_sided"] < 0.05 else "not shown"
    json.dump(out, open(C.RES / "labels.json", "w"), indent=1)
    print(out["verdict_R1"], "|", out["verdict_R2"])


if __name__ == "__main__":
    main()
