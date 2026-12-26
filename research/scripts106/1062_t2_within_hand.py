#!/usr/bin/env python3
"""Round 106 T2 (Gemini #4, R84b): within-hand cross-section core vs edge decomposition.

R84's components (I, F, IF, C, W) and classification, with page units and rarefaction of the larger
side to the smaller side's token count (prereg T2).  200 page-label permutations; observed = mean of
30 rarefactions.  Carvings D74 (1 glyph) and D74x (up to 3 glyphs).  -> results106/t2_within_hand.json
"""
import common106 as U
import random, json, collections
import numpy as np
import common84 as C
import common75 as C75

log = U.Log("run1062_log.txt")
N_PERM, N_RAR = 200, 30
COMPS = ("I", "F", "IF", "C", "W")


def analyse(toks, seed, n_perm=N_PERM):
    """toks: decorated tokens with side ('A' = X, 'B' = Y) and pg."""
    rng = np.random.default_rng(seed)
    pages = sorted({t["pg"] for t in toks})
    pi = {p: k for k, p in enumerate(pages)}
    tp = np.array([pi[t["pg"]] for t in toks])
    ids, ntypes = {}, {}
    for c in COMPS:
        vals = {}
        ids[c] = np.array([vals.setdefault(t[c], len(vals)) for t in toks])
        ntypes[c] = len(vals)
    lab0 = np.zeros(len(pages), bool)
    for t in toks:
        lab0[pi[t["pg"]]] = t["side"] == "A"
    by_page = [np.where(tp == k)[0] for k in range(len(pages))]

    def stat(lab, nrar):
        xi = np.concatenate([by_page[k] for k in np.where(lab)[0]])
        yi = np.concatenate([by_page[k] for k in np.where(~lab)[0]])
        n = min(len(xi), len(yi))
        acc = {c: 0.0 for c in COMPS}
        for _ in range(nrar):
            xs = xi if len(xi) == n else rng.choice(xi, n, replace=False)
            ys = yi if len(yi) == n else rng.choice(yi, n, replace=False)
            for c in COMPS:
                cx = np.bincount(ids[c][xs], minlength=ntypes[c]).astype(float)
                cy = np.bincount(ids[c][ys], minlength=ntypes[c]).astype(float)
                acc[c] += float(C.js_vec(cx, cy))
        return {c: v / nrar for c, v in acc.items()}, n
    obs, n_rar = stat(lab0, N_RAR)
    nulls = collections.defaultdict(list)
    for _ in range(n_perm):
        lab = rng.permutation(lab0)
        s, _ = stat(lab, 1)
        for c in COMPS:
            nulls[c].append(s[c])
    res = {"js_" + c: C.null_summary(obs[c], nulls[c]) for c in COMPS}
    E = {c: res["js_" + c]["excess"] for c in COMPS}
    res["R"] = E["IF"] / E["C"] if E["C"] > 0 else float("inf")
    res["S_core"] = E["C"] / E["W"] if E["W"] > 0 else None
    res["S_edges"] = E["IF"] / E["W"] if E["W"] > 0 else None
    res["n_pages"] = {"X": int(lab0.sum()), "Y": int((~lab0).sum())}
    res["n_tokens"] = {"X": int(sum(t["side"] == "A" for t in toks)), "Y": int(sum(t["side"] == "B" for t in toks))}
    res["rarefied_to"] = n_rar
    res["label"] = C.classify_component(res)
    return res


def short(r):
    return {"label": r["label"], "R": r["R"], "z_IF": r["js_IF"]["z"], "z_C": r["js_C"]["z"],
            "E_IF": r["js_IF"]["excess"], "E_C": r["js_C"]["excess"], "S_core": r["S_core"],
            "S_edges": r["S_edges"], "pages": r["n_pages"], "tokens": r["n_tokens"], "rar": r["rarefied_to"]}


def edge_map(toks, k=3):
    ci = collections.Counter(t["I"] for t in toks if t["I"] != C.NONE)
    cf = collections.Counter(t["F"] for t in toks if t["F"] != C.NONE)
    ti = [s for s, _ in ci.most_common(k)]
    tf = [s for s, _ in cf.most_common(k)]
    return ({ti[j]: ti[(j + 1) % k] for j in range(k)}, {tf[j]: tf[(j + 1) % k] for j in range(k)})


def plants(base, dec, carving, seed=1062):
    pages = sorted({t["pg"] for t in base})
    random.Random(seed).shuffle(pages)
    Y = set(pages[: len(pages) // 2])
    half = C.decorate([dict(t, side="B" if t["pg"] in Y else "A") for t in base], dec)
    inv = sorted({u for t in half for u in t["C"]} - {u for t in half for s in (t["I"], t["F"]) if s != C.NONE
                                                       for u in s.split(".")})
    if carving == "D74":
        pe_fn = C.plant_edges
    else:
        im, fm = edge_map(half)

        def pe_fn(i, f):
            return im.get(i, i), fm.get(f, f)
    pc, pe = [], []
    for t in half:
        if t["side"] == "B":
            pc.append(dict(t, u=C.assemble(t["I"], C.plant_core(t["C"], inv), t["F"])))
            i, f = pe_fn(t["I"], t["F"])
            pe.append(dict(t, u=C.assemble(i, t["C"], f)))
        else:
            pc.append(t)
            pe.append(t)
    return C.decorate(half, dec), C.decorate(pc, dec), C.decorate(pe, dec)


def split_neg(base, n_x, seed):
    pages = sorted({t["pg"] for t in base})
    X = set(random.Random(seed).sample(pages, n_x))
    return [dict(t, side="A" if t["pg"] in X else "B") for t in base]


def culpeper():
    d = json.load(open(U.BASE / "data62/culpeper_tokens.json"))
    out = []
    for pg in d["pages"]:
        for w, k in pg["words"]:
            out.append({"u": tuple(w), "pg": pg["pg"], "side": "A" if pg["se"] == "simples" else "B"})
    return out


def main():
    voy = C75.voynich()
    Ix, Fx = C.inventory_x([t["u"] for t in voy])
    decs = {"D74": C.dec74, "D74x": C.make_decx(Ix, Fx)}
    out = {"prereg": "scripts106/PREREG106_COUPLING_STRUCTURE.md T2",
           "D74x_inventory": {"I": sorted(".".join(s) for s in Ix), "F": sorted(".".join(s) for s in Fx)},
           "results": {}, "negatives": {}, "culpeper_inventories": {}}

    def sel(hd, se, cu):
        return [t for t in voy if t["hd"] == hd and t["se"] == se and t["side"] == cu]
    h1h, h1p = sel("1", "herbal", "A"), sel("1", "pharmaceutical", "A")
    h3h, h3s = sel("3", "herbal", "B"), sel("3", "stars", "B")
    pairs = {
        "H1_herbalA_vs_pharmaA": [dict(t, side="A") for t in h1h] + [dict(t, side="B") for t in h1p],
        "H3_herbalB_vs_starsB": [dict(t, side="A") for t in h3h] + [dict(t, side="B") for t in h3s],
        "ref_pooled_A_vs_B": voy,
        "ref_herbalA_vs_herbalB": [t for t in voy if t["se"] == "herbal"],
    }
    cul = culpeper()
    cu_dec = {}
    for maxl, name in ((1, "D74"), (3, "D74x")):
        I, F = C.inventory_x([t["u"] for t in cul], maxl=maxl)
        out["culpeper_inventories"][name] = {"I": sorted(".".join(s) for s in I), "F": sorted(".".join(s) for s in F)}
        cu_dec[name] = C.make_decx(I, F, maxl=maxl) if (I or F) else None
    seed = 10620
    for carv, dec in decs.items():
        R = out["results"].setdefault(carv, {})
        for name, toks in pairs.items():
            seed += 1
            R[name] = analyse(C.decorate(toks, dec), seed)
            log(carv, name, short(R[name]))
        base, pc, pe = plants([dict(t, side="A") for t in h1h], dec, carv)
        for name, toks in (("PC-C_multitable_core", pc), ("PC-E_multitable_edge", pe)):
            seed += 1
            R[name] = analyse(toks, seed)
            log(carv, name, short(R[name]))
        if cu_dec[carv] is not None:
            seed += 1
            R["PC_culpeper_simples_vs_compounds"] = analyse(C.decorate(cul, cu_dec[carv]), seed)
            log(carv, "culpeper", short(R["PC_culpeper_simples_vs_compounds"]))
        else:
            R["PC_culpeper_simples_vs_compounds"] = {"label": "uninformative (empty inventory)"}
        N = out["negatives"].setdefault(carv, {})
        for name, src, nx in (("NC_h1_herbalA_split16", h1h, len({t["pg"] for t in h1p})),
                              ("NC_h3_starsB_split6", h3s, len({t["pg"] for t in h3h}))):
            labs = []
            for s in range(10):
                seed += 1
                r = analyse(C.decorate(split_neg(src, nx, 1062000 + s), dec), seed)
                labs.append(short(r))
            N[name] = {"labels": [x["label"] for x in labs], "n_NONE": sum(x["label"] == "NONE" for x in labs),
                       "runs": labs}
            log(carv, name, N[name]["labels"])
        U.jdump(out, "t2_within_hand.json")   # checkpoint per carving
    gate = {}
    for carv in decs:
        R, N = out["results"][carv], out["negatives"][carv]
        g = {"PC-C": R["PC-C_multitable_core"]["label"] == "CORE", "PC-E": R["PC-E_multitable_edge"]["label"] == "EDGE",
             "NC": all(v["n_NONE"] >= 8 for v in N.values()),
             "culpeper": R["PC_culpeper_simples_vs_compounds"]["label"]}
        g["pass"] = g["PC-C"] and g["PC-E"] and g["NC"]
        gate[carv] = g
    out["gate"] = gate
    cells = {}
    for carv in decs:
        for h in ("H1_herbalA_vs_pharmaA", "H3_herbalB_vs_starsB"):
            r = out["results"][carv][h]
            core_diff = r["js_C"]["z"] >= 3 and r["js_C"]["above_all"]
            cells[f"{carv}:{h}"] = {"R": r["R"], "core_differs": core_diff, "label": r["label"],
                                    "core_holds": core_diff and r["R"] < 0.5,
                                    "falsifier": (not core_diff) or (carv == "D74x" and r["R"] > 1)}
    out["cells"] = cells
    if all(c["core_holds"] for c in cells.values()):
        v = "core holds within hand (both hands, both carvings)"
    elif any(c["falsifier"] for c in cells.values()):
        v = "falsified in: " + ", ".join(k for k, c in cells.items() if c["falsifier"])
    else:
        v = "mixed"
    out["verdict"] = v if all(g["pass"] for g in gate.values()) else f"instrument not certified (descriptive: {v})"
    log("gate", gate, "verdict", out["verdict"])
    U.jdump(out, "t2_within_hand.json")


if __name__ == "__main__":
    main()
