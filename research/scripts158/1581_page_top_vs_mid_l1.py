#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 158 (Proposal R): page-top vs mid-page paragraph line 1, {p,f} gallows rate.
Prereg: scripts158/PREREG158_PROPOSAL_R_PAGE_TOP_VS_MIDPAGE_L1.md (locked before any Voynich number).
Controls -> results158/controls_158.json first; Voynich -> results158/eval_158.json."""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import collections, json, pathlib, sys
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
MAIN = main_root()
sys.path.insert(0, str(BASE / "scripts10"))
import lib10 as L  # noqa: E402
if not (BASE / "data10" / "corpora10b.json").exists():
    L.CORPORA_FILES["10b"] = MAIN / "data10" / "corpora10b.json"
OUT = BASE / "results158"; OUT.mkdir(exist_ok=True)
M1 = {"p", "f", "pch", "fch", "cph", "cfh"}
M2 = {"cph", "cfh"}
TOP, MID, BODY = 0, 1, 2


def lines():
    t = L.load_corpus("voynich_running", version="10b")
    by = collections.OrderedDict()
    for x in t:
        by.setdefault(x["ln"], []).append(x)
    pages, rows, first_on_page = {}, [], set()
    for ln, toks in by.items():
        pg = toks[0]["pg"]
        if pg not in pages:
            pages[pg] = len(pages); first_on_page.add(ln)
        para = bool(toks[0]["pi"])
        cls = TOP if (para and ln in first_on_page) else MID if para else BODY
        rows.append((pages[pg], cls, len(toks), sum(any(u in M1 for u in x["u"]) for x in toks),
                     sum(any(u in M2 for u in x["u"]) for x in toks), toks[0]["cu"] or "", toks[0]["hd"] or "", toks[0]["se"] or ""))
    a = lambda i: np.array([r[i] for r in rows])  # noqa: E731
    return {"pg": a(0), "cls": a(1), "n": a(2), "k1": a(3), "k2": a(4), "cu": a(5), "hd": a(6), "se": a(7)}


def block_perm(blocks, rng):
    return np.lexsort((rng.random(len(blocks)), blocks))


def ratio(k, n, a, b):
    ra = k[a].sum() / max(n[a].sum(), 1); rb = k[b].sum() / max(n[b].sum(), 1)
    return ra / rb if rb > 0 else np.nan


def contrast(D, k, mask, which, N, rng):
    """which='C1' MID vs BODY among non-top lines; 'C2' TOP vs MID on pages with both."""
    pg, cls, n = D["pg"][mask], D["cls"][mask], D["n"][mask]
    k = k[mask]
    if which == "C1":
        sel = cls != TOP; lab = (cls == MID)
    else:
        para = cls != BODY
        pages_ok = {p for p in set(pg[para & (cls == TOP)]) if np.any((pg == p) & (cls == MID))}
        sel = para & np.isin(pg, list(pages_ok)); lab = (cls == TOP)
    pg, lab, n, k = pg[sel], lab[sel], n[sel], k[sel]
    if lab.sum() == 0 or (~lab).sum() == 0:
        return None
    obs = ratio(k, n, lab, ~lab)
    order = np.lexsort((np.arange(len(pg)), pg))   # lines grouped by page
    pg, lab, n, k = pg[order], lab[order], n[order], k[order]
    null = np.empty(N)
    for i in range(N):
        pl = lab[block_perm(pg, rng)]
        null[i] = ratio(k, n, pl, ~pl)
    null = null[~np.isnan(null)]
    mu, sd = float(null.mean()), float(null.std(ddof=1))
    return {"ratio": float(obs), "null_mean": mu, "null_sd": sd, "z": (obs - mu) / sd if sd > 0 else None,
            "p": float((1 + np.sum(null >= obs)) / (1 + len(null))), "n_a": int(lab.sum()), "n_b": int((~lab).sum())}


def holm2(a, b):
    ps = sorted([(a["p"], "a"), (b["p"], "b")]); out = {}
    out[ps[0][1]] = min(1, 2 * ps[0][0]); out[ps[1][1]] = max(out[ps[0][1]], min(1, ps[1][0]))
    a["p_holm"], b["p_holm"] = out["a"], out["b"]


def decide(D, k, N, rng, hands):
    res = {}
    for name, m in [("all", np.ones(len(D["n"]), bool)), ("A", D["cu"] == "A"), ("B", D["cu"] == "B")]:
        c1, c2 = contrast(D, k, m, "C1", N, rng), contrast(D, k, m, "C2", N, rng)
        if c1 and c2:
            holm2(c1, c2)
        res[name] = {"C1": c1, "C2": c2}
    res["hands_C1_ratio"] = {h: ratio(k[D["hd"] == h], D["n"][D["hd"] == h], (D["cls"] == MID)[D["hd"] == h], (D["cls"] == BODY)[D["hd"] == h])
                             for h in hands}
    a = res["all"]
    c1s = all(res[s]["C1"] and res[s]["C1"]["p_holm"] < 0.01 for s in ("all", "A", "B"))
    hand_ok = all(v > 1 for v in res["hands_C1_ratio"].values())
    c2s = a["C2"]["p_holm"] < 0.01
    if c2s and a["C1"]["p_holm"] >= 0.05:
        v = "PAGE_TOP_ONLY"
    elif c1s and hand_ok and c2s:
        v = "HYBRID_GRADIENT"
    elif c1s and hand_ok:
        v = "MID_PAGE_REPLICATED"
    else:
        v = "UNRESOLVED"
    res["verdict"] = v
    return res


def main():
    rng = np.random.default_rng(158000)
    D = lines()
    hands = sorted(h for h in set(D["hd"]) if h and np.sum((D["hd"] == h) & (D["cls"] == MID)) >= 20)
    counts = {c: int(np.sum(D["cls"] == i)) for c, i in (("TOP_L1", TOP), ("MID_L1", MID), ("BODY", BODY))}
    print("lines", counts, "eligible hands", hands, flush=True)
    ctrl = {"counts": counts, "hands": hands}
    for name, enrich, want in (("PC_MARGIN_CADEL", {TOP: 3.0}, "PAGE_TOP_ONLY"),
                               ("PC_PARA_RULE", {TOP: 3.0, MID: 3.0}, "MID_PAGE_REPLICATED"),
                               ("NC_LINE_PERM", {}, None)):
        vs = []
        for s in range(30):
            r2 = np.random.default_rng(158100 + s + 1000 * len(ctrl))
            p = np.array([0.05 * enrich.get(c, 1.0) for c in D["cls"]])
            k = r2.binomial(D["n"], p)
            vs.append(decide(D, k, 1000, r2, hands)["verdict"])
        rate = (np.mean([v == want for v in vs]) if want else np.mean([v != "UNRESOLVED" for v in vs]))
        ok = bool(rate >= 0.90) if want else bool(rate <= 0.05)
        ctrl[name] = {"verdicts": dict(collections.Counter(vs)), "rate": float(rate), "pass": ok}
        print(name, ctrl[name], flush=True)
    ctrl["all_pass"] = all(ctrl[n]["pass"] for n in ("PC_MARGIN_CADEL", "PC_PARA_RULE", "NC_LINE_PERM"))
    (OUT / "controls_158.json").write_text(json.dumps(ctrl, indent=1))

    ev = {"instrument": "OK" if ctrl["all_pass"] else "INSTRUMENT_BLIND"}
    for met, k in (("M1_pf_any", D["k1"]), ("M2_bench_cph_cfh", D["k2"])):
        r = decide(D, k, 10000, rng, hands)
        r["rates"] = {c: float(k[D["cls"] == i].sum() / D["n"][D["cls"] == i].sum()) for c, i in (("TOP_L1", TOP), ("MID_L1", MID), ("BODY", BODY))}
        r["counts_k"] = {c: int(k[D["cls"] == i].sum()) for c, i in (("TOP_L1", TOP), ("MID_L1", MID), ("BODY", BODY))}
        r["by_section_rates"] = {s: {c: (float(k[(D["se"] == s) & (D["cls"] == i)].sum() / max(1, D["n"][(D["se"] == s) & (D["cls"] == i)].sum())))
                                     for c, i in (("TOP_L1", TOP), ("MID_L1", MID), ("BODY", BODY))} for s in sorted(set(D["se"]))}
        if not ctrl["all_pass"]:
            r["verdict"] = "INSTRUMENT_BLIND (" + r["verdict"] + ")"
        ev[met] = r
        print(met, r["verdict"], r["rates"], {s: (r[s]["C1"]["ratio"], r[s]["C1"]["p_holm"], r[s]["C2"]["ratio"], r[s]["C2"]["p_holm"]) for s in ("all", "A", "B")}, r["hands_C1_ratio"], flush=True)
    (OUT / "eval_158.json").write_text(json.dumps(ev, indent=1, default=float))


if __name__ == "__main__":
    main()
