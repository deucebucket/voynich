#!/usr/bin/env python3
"""Round 44b analysis (prereg scripts44b/PREREG44b_TRANSFER_RETEST.md): gains, calibrated
(difference-in-differences) gains and advantages, gates G1/G2, the primary Latin/Nahuatl
family, secondary tests, labels.  Uses complete seeds only.

Out: results44b/summary.json, results44b/tables.md
"""
import collections
import json
import math
import pathlib
import random
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lm44b as B  # noqa: E402

M = B.M
SRC = list(B.SOURCES)
ALPHA = 0.05
_SIGNS = {}


def tcrit(df):
    # two-sided 95% Student t quantiles
    T = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262,
         10: 2.228, 11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131, 16: 2.120, 17: 2.110,
         18: 2.101, 19: 2.093, 20: 2.086, 21: 2.080, 22: 2.074, 23: 2.069, 24: 2.064, 25: 2.060,
         26: 2.056, 27: 2.052, 28: 2.048, 29: 2.045}
    return T.get(df, 1.96)


def boot(x, n=10000, seed=44):
    x = np.asarray(x, float)
    rng = np.random.default_rng(seed)
    mm = x[rng.integers(0, len(x), size=(n, len(x)))].mean(1)
    return [float(np.percentile(mm, 2.5)), float(np.percentile(mm, 97.5))]


def ci(x):
    x = np.asarray(x, float)
    n = len(x)
    m = float(x.mean())
    if n < 2:
        return {"mean": m, "lo": None, "hi": None, "n": n}
    sd = float(x.std(ddof=1))
    h = tcrit(n - 1) * sd / math.sqrt(n)
    return {"mean": m, "sd": sd, "lo": m - h, "hi": m + h, "boot": boot(x), "n": n}


def signs(n):
    if n not in _SIGNS:
        k = np.arange(2 ** n, dtype=np.int64)[:, None]
        _SIGNS[n] = (1 - 2 * ((k >> np.arange(n)) & 1)).astype(np.float64)
    return _SIGNS[n]


def signflip(d, two_sided=False):
    """Exact sign-flip p over all 2^n sign patterns (one-sided: mean > 0)."""
    d = np.asarray(d, np.float64)
    S = signs(len(d))
    means = (S @ d) / len(d)
    obs = d.mean()
    if two_sided:
        return float((np.abs(means) >= abs(obs) - 1e-12).mean())
    return float((means >= obs - 1e-12).mean())


def holm(p):
    items = sorted(p.items(), key=lambda kv: kv[1])
    out, alive = {}, True
    for i, (k, v) in enumerate(items):
        thr = ALPHA / (len(items) - i)
        ok = alive and v <= thr
        alive = ok
        out[k] = {"p": v, "thr": thr, "pass": ok}
    return out


def load():
    R = {}
    for r in M.read_jsonl(B.RES / "transfer.jsonl"):
        R[(r["target"], r["source"], r["variant"], r["seed"])] = r["test_bits"]
    return R


def gains(R, tgt, variant, seeds):
    """{source: array over seeds} of scratch - pretrained bits/glyph."""
    return {L: np.array([R[(tgt, "scratch", "none", s)] - R[(tgt, L, variant, s)] for s in seeds])
            for L in SRC}


def complete_seeds(R, targets, variant):
    out = []
    for s in B.SEEDS:
        if all((t, "scratch", "none", s) in R and all((t, L, variant, s) in R for L in SRC) for t in targets):
            out.append(s)
    return out


def advantage(G, L, others=None):
    others = [M_ for M_ in (others or SRC) if M_ != L]
    return G[L] - np.mean([G[o] for o in others], axis=0)


def adv_table(G, two=False):
    res = {L: {"adv": ci(advantage(G, L)), "p": signflip(advantage(G, L))} for L in SRC}
    h = holm({L: res[L]["p"] for L in SRC})
    for L in SRC:
        res[L]["holm"] = h[L]["pass"]
    return res


def variant_block(R, variant):
    out = {"variant": variant}
    # ---------------- G1 positive controls
    sp = complete_seeds(R, B.GATE_TARGETS, variant)
    g1 = {}
    for tgt, true in B.TRUE_SOURCE.items():
        G = gains(R, tgt, variant, sp)
        tops = [max(SRC, key=lambda L: G[L][i]) for i in range(len(sp))]
        at = adv_table(G)
        rec = {"n_seeds": len(sp), "true": true, "recovered": sum(t == true for t in tops),
               "top_counts": dict(collections.Counter(tops)),
               "gain": {L: ci(G[L]) for L in SRC}, "adv": at,
               "pass_a": sum(t == true for t in tops) >= 16 if len(sp) == 20 else None,
               "pass_b": at[true]["holm"]}
        rec["pass"] = bool(rec["pass_a"]) and bool(rec["pass_b"])
        # not a gate: same with each source's Voynich-noise gain subtracted
        sn = complete_seeds(R, [tgt, "noise"], variant)
        if len(sn) >= 2:
            Gt, Gn = gains(R, tgt, variant, sn), gains(R, "noise", variant, sn)
            Gc = {L: Gt[L] - Gn[L] for L in SRC}
            tc = [max(SRC, key=lambda L: Gc[L][i]) for i in range(len(sn))]
            rec["calibrated"] = {"n_seeds": len(sn), "recovered": sum(t == true for t in tc),
                                 "top_counts": dict(collections.Counter(tc)),
                                 "adv_true": ci(advantage(Gc, true)), "p_true": signflip(advantage(Gc, true))}
        g1[tgt] = rec
    out["G1"] = g1
    out["G1_pass"] = all(g1[t]["pass"] for t in g1)
    # ---------------- Voynich-side targets
    sv = complete_seeds(R, ["voynich", "noise", "timm"], variant)
    out["n_seeds_voynich"] = len(sv)
    if len(sv) < 2:
        return out
    Gv, Gn, Gt = (gains(R, t, variant, sv) for t in ("voynich", "noise", "timm"))
    out["scratch"] = {t: ci([R[(t, "scratch", "none", s)] for s in sv]) for t in ("voynich", "noise", "timm")}
    out["gain"] = {t: {L: ci(G[L]) for L in SRC} for t, G in (("voynich", Gv), ("noise", Gn), ("timm", Gt))}
    out["generic"] = {t: ci(np.mean([G[L] for L in SRC], axis=0)) for t, G in (("voynich", Gv), ("noise", Gn), ("timm", Gt))}
    D = {"noise": {L: Gv[L] - Gn[L] for L in SRC}, "timm": {L: Gv[L] - Gt[L] for L in SRC}}
    out["did"] = {c: {L: {**ci(D[c][L]), "p_gt0": signflip(D[c][L])} for L in SRC} for c in D}
    out["raw_adv_voynich"] = adv_table(Gv)
    # G2: Timm calibrated by noise
    Dtn = {L: Gt[L] - Gn[L] for L in SRC}
    out["G2"] = adv_table(Dtn)
    out["G2_pass"] = not any(out["G2"][L]["holm"] for L in SRC)
    # secondary: calibrated advantage for all 10, Holm over 10 per calibrator
    out["ca_all"] = {c: adv_table(D[c]) for c in D}
    # primary family
    p = {}
    for c in ("noise", "timm"):
        for L in B.LEADS:
            p["%s|%s" % (c, L)] = signflip(advantage(D[c], L))
    h = holm(p)
    out["primary"] = {k: {**h[k], "ca": ci(advantage(D[k.split("|")[0]], k.split("|")[1]))} for k in p}
    out["survives"] = {L: h["noise|" + L]["pass"] and h["timm|" + L]["pass"] for L in B.LEADS}
    # sensitivity: comparison set = round-44 sources only (other 6)
    out["vs_other6"] = {}
    for c in ("noise", "timm"):
        for L in B.LEADS:
            a = advantage(D[c], L, others=B.R44_SOURCES)
            out["vs_other6"]["%s|%s" % (c, L)] = {**ci(a), "p": signflip(a)}
    # Latin vs Nahuatl (two-sided)
    out["latin_vs_nahuatl"] = {c: {**ci(D[c]["latin"] - D[c]["nahuatl"]),
                                   "p2": signflip(D[c]["latin"] - D[c]["nahuatl"], two_sided=True)} for c in D}
    return out


def overlap_r44():
    """Overlap of the fixed 44b test blocks with each round-44 seed's test blocks."""
    tb = set(B.TEST_BLOCKS)
    res = {}
    for s in range(1, 11):
        o = list(range(40))
        random.Random(1000 + s).shuffle(o)
        res[s] = len(tb & set(o[8:18]))
    return res


def f3(x):
    return "%+.3f" % x if x is not None else "-"


def cis(c, sign=False):
    fmt = "%+.3f [%+.3f, %+.3f]" if sign else "%.3f [%.3f, %.3f]"
    return fmt % (c["mean"], c["lo"], c["hi"])


def tables(S):
    L = ["# Round 44b tables", ""]
    L.append("Overlap of the fixed 44b test blocks (10 of 40) with each round-44 seed's 10 test blocks: "
             + ", ".join("s%d %d" % (k, v) for k, v in S["overlap_r44"].items()))
    L.append("")
    for v, blk in S["variants"].items():
        L += ["## Variant: %s" % v, ""]
        L += ["### G1 positive controls", "",
              "| target | seeds | true source top (of 10) | top counts | true-source advantage [95% CI] | p | Holm | calibrated (minus noise gain): top | gate |",
              "|---|---|---|---|---|---|---|---|---|"]
        for t, g in blk["G1"].items():
            a = g["adv"][g["true"]]
            cal = g.get("calibrated")
            L.append("| %s | %d | %d/%d | %s | %s | %.2g | %s | %s | %s |" % (
                t, g["n_seeds"], g["recovered"], g["n_seeds"],
                ", ".join("%s %d" % kv for kv in sorted(g["top_counts"].items(), key=lambda kv: -kv[1])),
                cis(a["adv"], True), a["p"], "pass" if a["holm"] else "fail",
                "%d/%d" % (cal["recovered"], cal["n_seeds"]) if cal else "-",
                "**pass**" if g["pass"] else "**fail**"))
        L.append("")
        L += ["Gain per source on the encrypted targets (bits/glyph, mean [95% CI]):", "",
              "| target | " + " | ".join(SRC) + " |", "|---|" + "---|" * len(SRC)]
        for t, g in blk["G1"].items():
            L.append("| %s | " % t + " | ".join(cis(g["gain"][s]) for s in SRC) + " |")
        L.append("")
        if blk.get("n_seeds_voynich", 0) < 2:
            L += ["(Voynich targets not run for this variant.)", ""]
            continue
        L += ["### Gains on the Voynich-skeleton targets (%d seeds)" % blk["n_seeds_voynich"], "",
              "| target | scratch | " + " | ".join(SRC) + " | generic |", "|---|---|" + "---|" * (len(SRC) + 1)]
        for t in ("voynich", "noise", "timm"):
            L.append("| %s | %.3f | " % (t, blk["scratch"][t]["mean"]) + " | ".join(cis(blk["gain"][t][s]) for s in SRC)
                     + " | %s |" % cis(blk["generic"][t]))
        L.append("")
        L += ["### Calibrated gains (difference-in-differences), mean [95% CI], one-sided p for > 0", "",
              "| language | DiD noise (Voynich - noise) | p | DiD Timm (Voynich - Timm) | p |", "|---|---|---|---|---|"]
        for s in SRC:
            a, b = blk["did"]["noise"][s], blk["did"]["timm"][s]
            L.append("| %s | %s | %.2g | %s | %.2g |" % (s, cis(a, True), a["p_gt0"], cis(b, True), b["p_gt0"]))
        L.append("")
        L += ["### Calibrated advantage (DiD minus mean DiD of the other 9), Holm over 10 per column", "",
              "| language | raw advantage on Voynich | p | CA noise | p | CA Timm | p | G2: Timm-minus-noise advantage | p |",
              "|---|---|---|---|---|---|---|---|---|"]
        for s in SRC:
            r, n, t, g2 = blk["raw_adv_voynich"][s], blk["ca_all"]["noise"][s], blk["ca_all"]["timm"][s], blk["G2"][s]
            st = lambda x: "*" if x["holm"] else ""
            L.append("| %s | %s%s | %.2g | %s%s | %.2g | %s%s | %.2g | %s%s | %.2g |" % (
                s, cis(r["adv"], True), st(r), r["p"], cis(n["adv"], True), st(n), n["p"],
                cis(t["adv"], True), st(t), t["p"], cis(g2["adv"], True), st(g2), g2["p"]))
        L.append("")
        L.append("G2 (no language passes Timm-minus-noise): **%s**" % ("pass" if blk["G2_pass"] else "fail"))
        L.append("")
        L += ["### Primary family (Holm over 4)", "", "| test | CA [95% CI] | bootstrap | p | Holm threshold | pass |", "|---|---|---|---|---|---|"]
        for k, v in blk["primary"].items():
            L.append("| %s | %s | [%+.3f, %+.3f] | %.2g | %.4f | %s |" % (k, cis(v["ca"], True), v["ca"]["boot"][0], v["ca"]["boot"][1],
                                                                      v["p"], v["thr"], "**pass**" if v["pass"] else "fail"))
        L.append("")
        L.append("Survives (both calibrators): " + ", ".join("%s %s" % (k, "yes" if x else "no") for k, x in blk["survives"].items()))
        L.append("")
        L += ["Sensitivity, comparison set = the other 6 round-44 sources:", "", "| test | CA [95% CI] | p |", "|---|---|---|"]
        for k, v in blk["vs_other6"].items():
            L.append("| %s | %s | %.2g |" % (k, cis(v, True), v["p"]))
        L.append("")
        L += ["Latin minus Nahuatl (DiD), two-sided:", ""]
        for c, v in blk["latin_vs_nahuatl"].items():
            L.append("- %s: %s, p %.2g" % (c, cis(v, True), v["p2"]))
        L.append("")
    return "\n".join(L) + "\n"


def main():
    R = load()
    S = {"overlap_r44": overlap_r44(), "variants": {}}
    S["variants"]["rank"] = variant_block(R, "rank")
    if any(k[2] == "reinit" for k in R):
        S["variants"]["reinit"] = variant_block(R, "reinit")
    st = B.RES / "reinit_gate_state.json"
    S["reinit_gate_state"] = json.load(open(st)) if st.exists() else None
    labels = {}
    reported = [v for v, b in S["variants"].items() if b.get("n_seeds_voynich", 0) >= 2 and b["G1_pass"]]
    for L in B.LEADS:
        ok = bool(reported) and all(S["variants"][v]["G2_pass"] and S["variants"][v]["survives"][L] for v in reported)
        labels[L] = ok
    S["labels"] = {"reported_variants": reported, "closest_in_structure": labels}
    json.dump(S, open(B.RES / "summary.json", "w"), indent=1, default=float)
    (B.RES / "tables.md").write_text(tables(S))
    print(tables(S))
    print(json.dumps(S["labels"]))


if __name__ == "__main__":
    main()
