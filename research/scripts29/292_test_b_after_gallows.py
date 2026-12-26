#!/usr/bin/env python3
"""Round 29 test B: what follows the opener gallows (title vs capital). See PREREG29_OPENER_MARKERS.md."""
import sys, json, random, math, collections, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common29 import *

NPERM = 5000
LIT = {"t", "k", "p", "f", "cth", "ckh", "cph", "cfh"}          # literal prereg set
EXT = LIT | {"tch", "pch", "fch"}                               # sensitivity: gallows+ch units
rng = np.random.default_rng(29)

def strip(u, allowed):
    if not u or u[0] not in allowed: return None
    rest = u[1:]
    r = ["ch"] + rest if u[0] not in {"t", "k", "p", "f"} else rest
    return "".join(r) if r else None

def ks_stats(x, y, nperm=NPERM, seed=3):
    """x = sample (remainders), y = reference. D+ = max(F_x - F_y) (x stochastically smaller / rarer);
    D = two-sided. Permutation p-values (ties handled exactly by recomputing on pooled labels)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    pool = np.concatenate([x, y]); nx = len(x)
    vals = np.unique(pool)
    def stat(lab):
        a = pool[lab]; b = pool[~lab]
        Fa = np.searchsorted(np.sort(a), vals, side="right") / len(a)
        Fb = np.searchsorted(np.sort(b), vals, side="right") / len(b)
        d = Fa - Fb
        return d.max(), np.abs(d).max()
    lab0 = np.zeros(len(pool), bool); lab0[:nx] = True
    dp, d2 = stat(lab0)
    r = np.random.default_rng(seed)
    cnt1 = cnt2 = 0
    for _ in range(nperm):
        l = r.permutation(lab0)
        a, b = stat(l)
        cnt1 += a >= dp - 1e-12; cnt2 += b >= d2 - 1e-12
    return {"n_x": len(x), "n_y": len(y), "mean_x": float(x.mean()), "mean_y": float(y.mean()), "median_x": float(np.median(x)), "median_y": float(np.median(y)),
            "D_plus_x_rarer": float(dp), "D_two_sided": float(d2), "p_one_sided_rarer": (1 + cnt1) / (nperm + 1), "p_two_sided": (1 + cnt2) / (nperm + 1)}

def analyse(tokens, openers_idx, strip_fn, labels=None, nperm=NPERM, section_key="se", min_pair_pages=2):
    """tokens: ordered stream with u, w, li, pi, pg, se. openers_idx: indices of paragraph openers."""
    isop = set(openers_idx)
    key = lambda t: "".join(t["u"])
    freq = collections.Counter(key(t) for i, t in enumerate(tokens) if i not in isop)
    lis = collections.Counter(); tot = collections.Counter()
    for i, t in enumerate(tokens):
        if i in isop: continue
        tot[key(t)] += 1
        if t["li"]: lis[key(t)] += 1
    lv = lambda k: math.log10(1 + freq.get(k, 0))
    share = lambda k: lis[k] / tot[k] if tot[k] else float("nan")
    rem = []
    for i in openers_idx:
        r = strip_fn(tokens[i])
        if r is None: continue
        rem.append((i, r))
    present = [(i, r) for i, r in rem if freq.get(r, 0) > 0]
    li_pool = [key(t) for i, t in enumerate(tokens) if t["li"] and not t["pi"] and i not in isop]
    out = {"n_openers": len(openers_idx), "n_stripped": len(rem), "n_remainder_exists_elsewhere": len(present),
           "n_distinct_remainders": len({r for _, r in present})}
    if len(present) < 10: out["note"] = "too few remainders"; return out
    xr = [lv(r) for _, r in present]; xl = [lv(k) for k in li_pool]
    out["freq_vs_line_initial"] = ks_stats(xr, xl, nperm)
    out["lineinit_share_vs_line_initial"] = ks_stats([share(r) for _, r in present], [share(k) for k in li_pool], nperm)
    if labels is not None:
        lab = [k for k in labels]
        out["freq_vs_labels"] = ks_stats(xr, [lv(k) for k in lab], nperm)
        out["lineinit_share_vs_labels"] = ks_stats([share(r) for _, r in present if not math.isnan(share(r))],
                                                   [share(k) for k in lab if not math.isnan(share(k))], nperm)
        out["n_label_tokens"] = len(lab)
    # recurrence: same remainder on different pages, same section more than page-shuffle null
    by = collections.defaultdict(list)
    for i, r in present: by[r].append(tokens[i]["pg"])
    pairs = []
    for r, pgs in by.items():
        for a in range(len(pgs)):
            for b in range(a + 1, len(pgs)):
                if pgs[a] != pgs[b]: pairs.append((pgs[a], pgs[b]))
    pg_sec = {}
    for t in tokens: pg_sec[t["pg"]] = t.get(section_key)
    pgs_all = sorted({p for pr in pairs for p in pr})
    if len(pairs) >= 10:
        secs = [pg_sec[p] for p in pgs_all]
        def frac(sec_map): return sum(sec_map[a] == sec_map[b] for a, b in pairs) / len(pairs)
        obs = frac({p: pg_sec[p] for p in pgs_all})
        r2 = random.Random(7); null = []
        for _ in range(nperm):
            s = secs[:]; r2.shuffle(s)
            null.append(frac(dict(zip(pgs_all, s))))
        null = np.array(null)
        out["recurrence_same_section"] = {"n_pairs": len(pairs), "n_pages": len(pgs_all), "observed": obs, "null_mean": float(null.mean()),
            "null_sd": float(null.std()), "z": float((obs - null.mean()) / null.std()) if null.std() > 0 else None,
            "p_one_sided": float((1 + (null >= obs).sum()) / (nperm + 1))}
    else:
        out["recurrence_same_section"] = {"n_pairs": len(pairs), "note": "too few pairs"}
    fk = out["freq_vs_line_initial"]
    out["reading_flags"] = {
        "capital_pattern_KS_two_sided_p_gt_0.05": bool(fk["p_two_sided"] > 0.05),
        "title_pattern_rarer_p_lt_0.01": bool(fk["p_one_sided_rarer"] < 0.01),
        "recurrence_p_lt_0.01": bool(out["recurrence_same_section"].get("p_one_sided", 1) < 0.01),
    }
    if labels is not None:
        out["reading_flags"]["unlike_labels_KS_two_sided_p_lt_0.05"] = bool(out["freq_vs_labels"]["p_two_sided"] < 0.05)
    return out

res = {"meta": {"nperm": NPERM, "literal_set": sorted(LIT), "extended_set": sorted(EXT)}}
voy = L.load_corpus("voynich_running", version="10b")
allv = L.load_corpus("voynich_all", version="10b")
label_words = ["".join(t["u"]) for t in allv if t.get("lt") == "label" and t.get("u")]
ops = [i for i, t in enumerate(voy) if t["pi"]]

# ---- positive control 1: Latin/Italian decorated capital (first letter replaced by marker -> strip first letter)
vlens = []; n = 0
for t in voy:
    if t["li"] and n: vlens.append(n); n = 0
    n += 1
pc1 = {}
for name in ["latin_bede", "italian_prose"]:
    nat = L.load_corpus(name, seg="natural", version="10b")
    toks = reflow(nat, vlens, 5)
    for t in toks: t["u"] = list(t["w"])
    idx = [i for i, t in enumerate(toks) if t["pi"] and len(t["w"]) >= 2]
    pc1[name] = analyse(toks, idx, lambda t: t["w"][1:] if len(t["w"]) > 1 else None, nperm=NPERM)
res["positive_control_decorated_capital"] = pc1

# ---- positive control 2: synthetic title+name openers on the Voynich skeleton
def synthetic(seed):
    r = random.Random(seed)
    toks = [dict(t) for t in voy]
    glyphs = ["o", "a", "e", "y", "d", "l", "r", "s", "ch", "sh", "k", "t", "iin", "n", "q", "ol", "or"]
    existing = {"".join(t["u"]) for t in toks}
    secs = sorted({t["se"] for t in toks})
    names = {}
    for s in secs:
        lst = []
        while len(lst) < 6:
            u = [r.choice(glyphs) for _ in range(r.randint(3, 5))]
            if "".join(u) not in existing and u not in lst: lst.append(u)
        names[s] = lst
    # insert each name ~3 times mid-line in same-section pages
    midpos = collections.defaultdict(list)
    for i, t in enumerate(toks):
        if not t["li"] and not t["pi"]: midpos[t["se"]].append(i)
    for s in secs:
        for nm in names[s]:
            for i in r.sample(midpos[s], 3):
                toks[i]["u"] = list(nm); toks[i]["w"] = "".join(nm)
    idx = []
    for i, t in enumerate(toks):
        if t["pi"]:
            nm = r.choice(names[t["se"]]); g = r.choice(["t", "k", "p", "f"])
            t["u"] = [g] + list(nm); t["w"] = "".join(t["u"]); idx.append(i)
    return toks, idx
toks, idx = synthetic(77)
res["positive_control_synthetic_title_name"] = analyse(toks, idx, lambda t: strip(t["u"], LIT), labels=None, nperm=NPERM)

# ---- Voynich
vo = {}
for tag, allowed in [("literal", LIT), ("extended_incl_tch_pch_fch", EXT)]:
    sub = {}
    for g, cu in [("all", None), ("A", "A"), ("B", "B")]:
        idx = [i for i in ops if cu is None or voy[i]["cu"] == cu]
        sub[g] = analyse(voy, idx, lambda t, a=allowed: strip(t["u"], a), labels=label_words, nperm=NPERM)
    vo[tag] = sub
res["voynich"] = vo
json.dump(res, open(pathlib.Path(__file__).resolve().parent.parent / "results29" / "test_b.json", "w"), indent=1)

def brief(o):
    if "note" in o: return o
    f = o["freq_vs_line_initial"]
    return {k: o[k] for k in ("n_openers", "n_stripped", "n_remainder_exists_elsewhere")} | {
        "med_rem": round(f["median_x"], 3), "med_li": round(f["median_y"], 3), "p_rarer": f["p_one_sided_rarer"], "p_2s": f["p_two_sided"],
        "recur": o["recurrence_same_section"].get("observed"), "recur_null": o["recurrence_same_section"].get("null_mean"), "recur_p": o["recurrence_same_section"].get("p_one_sided"),
        "vs_labels_p2s": (o.get("freq_vs_labels") or {}).get("p_two_sided")}
for k, v in pc1.items(): print("PC1", k, brief(v))
print("PC2", brief(res["positive_control_synthetic_title_name"]))
for tag, sub in vo.items():
    for g, o in sub.items(): print(tag, g, brief(o))
