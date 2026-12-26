#!/usr/bin/env python3
"""Round 44 analysis: Part 1 tables and gates, Part 2 transfer gains, Holm, gates and verdict
(prereg scripts44/PREREG44_LM_TRANSFER.md).

Out: results44/summary.json, results44/tables.md
"""
import collections
import itertools
import json
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lm44 as M  # noqa: E402

TCRIT = {9: 2.2622, 8: 2.3060, 7: 2.3646, 6: 2.4469, 5: 2.5706, 4: 2.7764, 3: 3.1824, 2: 4.3027, 1: 12.706}


def ci(x):
    x = np.asarray(x, float)
    n = len(x)
    m = float(x.mean())
    if n < 2:
        return {"mean": m, "sd": None, "lo": None, "hi": None, "n": n}
    sd = float(x.std(ddof=1))
    h = TCRIT.get(n - 1, 1.96) * sd / math.sqrt(n)
    return {"mean": m, "sd": sd, "lo": m - h, "hi": m + h, "n": n}


def boot(x, n=10000, seed=44):
    x = np.asarray(x, float)
    rng = np.random.default_rng(seed)
    mm = x[rng.integers(0, len(x), size=(n, len(x)))].mean(1)
    return [float(np.percentile(mm, 2.5)), float(np.percentile(mm, 97.5))]


def signflip_p(d):
    """One-sided exact sign-flip p for mean(d) > 0."""
    d = np.asarray(d, float)
    obs = d.mean()
    cnt = 0
    tot = 0
    for signs in itertools.product((1, -1), repeat=len(d)):
        tot += 1
        if (d * np.array(signs)).mean() >= obs - 1e-12:
            cnt += 1
    return cnt / tot


def holm(pvals, alpha=0.05):
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    out, alive = {}, True
    for i, (k, p) in enumerate(items):
        thr = alpha / (m - i)
        ok = alive and p <= thr
        if not ok:
            alive = False
        out[k] = {"p": p, "thr": thr, "pass": ok}
    return out


# ------------------------------------------------------------------ part 1
def part1():
    real = M.read_jsonl(M.RES / "ngram_real.jsonl")
    null = M.read_jsonl(M.RES / "ngram_null.jsonl")
    neu = M.read_jsonl(M.RES / "neural_pred.jsonl")
    R = collections.defaultdict(list)
    for r in real:
        R[r["corpus"]].append(r)
    Nn = collections.defaultdict(list)
    for r in null:
        Nn[r["corpus"]].append(r["bits5"])
    NE = collections.defaultdict(dict)
    for r in neu:
        NE[r["corpus"]][r["fold"]] = r
    out = {}
    for c in M.PART1:
        rs = sorted(R[c], key=lambda r: r["fold"])
        if len(rs) < 10:
            continue
        nsym = sum(r["n_sym"] for r in rs)
        nw = sum(r["n_words"] for r in rs)
        pooled = [sum(r["bits"][k] for r in rs) / nsym for k in range(6)]
        perfold = {k + 1: ci([r["bits"][k] / r["n_sym"] for r in rs]) for k in range(6)}
        best = int(np.argmin(pooled)) + 1
        d = {"n_words": nw, "n_sym": nsym,
             "kn_pooled": {k + 1: pooled[k] for k in range(6)}, "kn_fold": perfold, "kn_best_order": best,
             "kn_best_bits_word": sum(r["bits"][best - 1] for r in rs) / nw,
             "kn_bnd5_f1": ci([r["bnd5"]["f1"] for r in rs]), "kn_bnd5_acc": ci([r["bnd5"]["acc"] for r in rs]),
             "bnd_base": sum(r["bnd5"]["base"] * r["n_sym"] for r in rs) / nsym}
        nv = Nn.get(c if c != "voynich_shuffled" else "voynich", [])
        if len(nv) >= 30:
            nm, ns = float(np.mean(nv)), float(np.std(nv, ddof=1))
            d["null5"] = {"real": pooled[4], "null_mean": nm, "null_sd": ns, "n": len(nv),
                          "z": (pooled[4] - nm) / ns if ns > 0 else None, "ratio": pooled[4] / nm,
                          "crossword_gain": nm - pooled[4]}
        ne = NE.get(c, {})
        if len(ne) == 10:
            fs = [ne[f] for f in range(10)]
            d["nn"] = {"bits_sym": ci([r["bits"] / r["n_sym"] for r in fs]),
                       "bits_word": ci([r["bits"] / r["n_words"] for r in fs]),
                       "bnd_f1": ci([r["bnd"]["f1"] for r in fs]), "bnd_acc": ci([r["bnd"]["acc"] for r in fs]),
                       "best_step": [r["best_step"] for r in fs], "params": fs[0]["params"]}
            d["nn"]["ppl_glyph"] = 2 ** d["nn"]["bits_sym"]["mean"]
            d["nn"]["ppl_word"] = 2 ** d["nn"]["bits_word"]["mean"]
            sh = NE.get("voynich_shuffled" if c == "voynich" else c + "__shuf", {})
            if c not in ("voynich_shuffled", "enc_latin") and len(sh) == 10:
                diff = [sh[f]["bits"] / sh[f]["n_sym"] - ne[f]["bits"] / ne[f]["n_sym"] for f in range(10)]
                d["nn"]["crossword_gain"] = ci(diff)
        out[c] = d
    g = {}
    if "enc_latin" in out and "latin_bede" in out:
        g["C1_pipeline"] = abs(out["enc_latin"]["kn_pooled"][5] - out["latin_bede"]["kn_pooled"][5]) < 1e-9
    zs = [out[c].get("null5", {}).get("z") for c in ("latin_bede", "italian_dante") if c in out]
    if len(zs) == 2 and None not in zs:
        g["C2_positive"] = all(z <= -3 for z in zs)
    if "noise" in out and "null5" in out["noise"]:
        n = out["noise"]
        g["C3_negative"] = (n["kn_pooled"][6] >= n["kn_pooled"][1] - 0.02) and abs(n["null5"]["z"]) < 3
    if "latin_bede" in out and "nn" in out["latin_bede"]:
        lb = out["latin_bede"]
        g["C4_neural"] = lb["nn"]["bits_sym"]["mean"] <= min(lb["kn_pooled"].values()) + 0.10
    return out, g


# ------------------------------------------------------------------ part 2
def part2():
    rows = M.read_jsonl(M.RES / "transfer.jsonl")
    T = {}
    for r in rows:
        T[(r["target"], r["source"], r["variant"], r["seed"])] = r["test_bits"]
    seeds = list(range(1, 11))
    langs = list(M.SOURCES)
    fam = collections.defaultdict(list)
    for l, (_, f) in M.SOURCES.items():
        fam[f].append(l)
    out = {}
    for tgt in M.TARGETS:
        out[tgt] = {}
        if not all((tgt, "scratch", "none", s) in T for s in seeds):
            continue
        scratch = np.array([T[(tgt, "scratch", "none", s)] for s in seeds])
        out[tgt]["scratch_bits"] = ci(scratch)
        for v in ("rank", "reinit"):
            if not all((tgt, l, v, s) in T for l in langs for s in seeds):
                continue
            G = {l: scratch - np.array([T[(tgt, l, v, s)] for s in seeds]) for l in langs}
            res = {"gain": {}, "family": {}, "adv": {}}
            for l in langs:
                res["gain"][l] = {**ci(G[l]), "boot": boot(G[l])}
            for f, ls in fam.items():
                x = np.mean([G[l] for l in ls], axis=0)
                res["family"][f] = {**ci(x), "boot": boot(x), "langs": ls}
            gen = np.mean([G[l] for l in langs], axis=0)
            res["generic"] = {**ci(gen), "boot": boot(gen)}
            p = {}
            for l in langs:
                d = G[l] - np.mean([G[y] for y in langs if y != l], axis=0)
                p[l] = signflip_p(d)
                res["adv"][l] = {"mean": float(d.mean())}
            h = holm(p)
            for l in langs:
                res["adv"][l].update(h[l])
            res["top"] = max(langs, key=lambda l: res["gain"][l]["mean"])
            res["holm_pass"] = [l for l in langs if h[l]["pass"]]
            out[tgt][v] = res
    gates, verdict = {}, {}
    for v in ("rank", "reinit"):
        pos = {}
        for tgt, famset in M.OWN_FAMILY.items():
            r = out.get(tgt, {}).get(v)
            if r is None:
                continue
            pos[tgt] = (r["top"] in famset) and any(l in r["holm_pass"] for l in famset)
        rn = out.get("noise", {}).get(v)
        gates[v] = {"positive": pos, "noise_clean": (len(rn["holm_pass"]) == 0) if rn else None,
                    "valid": len(pos) == len(M.OWN_FAMILY) and all(pos.values())}
        rv = out.get("voynich", {}).get(v)
        if rv:
            verdict[v] = {"holm_pass": rv["holm_pass"], "top": rv["top"],
                          "also_in_shuffled": [l for l in rv["holm_pass"]
                                               if l in out.get("voynich_shuffled", {}).get(v, {}).get("holm_pass", [])],
                          "also_in_timm": [l for l in rv["holm_pass"]
                                           if l in out.get("timm", {}).get(v, {}).get("holm_pass", [])],
                          "generic_gain": rv["generic"]}
    closest = {}
    for v in verdict:
        if gates[v]["valid"] and gates[v]["noise_clean"]:
            for l in verdict[v]["holm_pass"]:
                closest.setdefault(l, []).append(v)
    return out, gates, verdict, closest


def f3(x):
    return "-" if x is None else "%.3f" % x


def tables(p1, g1, p2, gates, verdict, closest):
    L = ["# Round 44 tables", ""]
    L += ["## Part 1: predictability (10 folds; bits per symbol, boundary symbol included)", "",
          "| corpus | words | KN-2 | KN-3 | KN-4 | KN-5 | KN-6 | best | KN bits/word | NN bits/sym [95% CI] | NN glyph PPL | NN bits/word [95% CI] | NN word PPL | NN boundary F1 [CI] | boundary base |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for c, d in p1.items():
        k = d["kn_pooled"]
        nn = d.get("nn")
        if nn:
            b, w, f = nn["bits_sym"], nn["bits_word"], nn["bnd_f1"]
            ns = "%.3f [%.3f, %.3f]" % (b["mean"], b["lo"], b["hi"])
            nw = "%.2f [%.2f, %.2f]" % (w["mean"], w["lo"], w["hi"])
            nf = "%.3f [%.3f, %.3f]" % (f["mean"], f["lo"], f["hi"])
            pg, pw = "%.2f" % nn["ppl_glyph"], "%.0f" % nn["ppl_word"]
        else:
            ns = nw = nf = pg = pw = "-"
        L.append("| %s | %d | %s | %s | %s | %s | %s | %d | %.2f | %s | %s | %s | %s | %s | %.3f |" % (
            c, d["n_words"], *(f3(k[str(i)] if str(i) in k else k[i]) for i in range(2, 7)), d["kn_best_order"],
            d["kn_best_bits_word"], ns, pg, nw, pw, nf, d["bnd_base"]))
    L += ["", "## Part 1: cross-word gain (own shuffle within pages)", "",
          "| corpus | KN-5 real | null mean (30) | null sd | z | ratio | KN gain | NN gain (shuf-real) [95% CI] |",
          "|---|---|---|---|---|---|---|---|"]
    for c, d in p1.items():
        n = d.get("null5")
        g = d.get("nn", {}).get("crossword_gain")
        gs = "%.3f [%.3f, %.3f]" % (g["mean"], g["lo"], g["hi"]) if g else "-"
        if n:
            L.append("| %s | %.4f | %.4f | %.4f | %.1f | %.4f | %.4f | %s |" % (
                c, n["real"], n["null_mean"], n["null_sd"], n["z"], n["ratio"], n["crossword_gain"], gs))
        else:
            L.append("| %s | - | - | - | - | - | - | %s |" % (c, gs))
    L += ["", "Part 1 gates: " + json.dumps(g1), ""]
    L += ["## Part 2: transfer gain (bits/symbol, scratch minus pretrained; 10 seeds)", ""]
    for v in ("rank", "reinit"):
        L += ["### Variant %s" % v, "",
              "| target | scratch bits | " + " | ".join(M.SOURCES) + " | generic | Holm pass |",
              "|---|---|" + "---|" * len(M.SOURCES) + "---|---|"]
        for tgt in M.TARGETS:
            r = p2.get(tgt, {}).get(v)
            if not r:
                continue
            cells = []
            for l in M.SOURCES:
                g = r["gain"][l]
                cells.append("%.3f [%.3f, %.3f]%s" % (g["mean"], g["lo"], g["hi"], "*" if l in r["holm_pass"] else ""))
            ge = r["generic"]
            L.append("| %s | %.3f | %s | %.3f [%.3f, %.3f] | %s |" % (
                tgt, p2[tgt]["scratch_bits"]["mean"], " | ".join(cells), ge["mean"], ge["lo"], ge["hi"],
                ", ".join(r["holm_pass"]) or "none"))
        L += ["", "Per-family gain (mean of member languages), variant %s:" % v, "",
              "| target | " + " | ".join(sorted({f for _, f in M.SOURCES.values()})) + " |",
              "|---|" + "---|" * len({f for _, f in M.SOURCES.values()})]
        for tgt in M.TARGETS:
            r = p2.get(tgt, {}).get(v)
            if not r:
                continue
            L.append("| %s | %s |" % (tgt, " | ".join(
                "%.3f [%.3f, %.3f]" % (r["family"][f]["mean"], r["family"][f]["lo"], r["family"][f]["hi"])
                for f in sorted(r["family"]))))
        L += ["", "Language advantage over the other sources (sign-flip p, Holm), variant %s:" % v, "",
              "| target | " + " | ".join(M.SOURCES) + " |", "|---|" + "---|" * len(M.SOURCES)]
        for tgt in M.TARGETS:
            r = p2.get(tgt, {}).get(v)
            if not r:
                continue
            L.append("| %s | %s |" % (tgt, " | ".join(
                "%+.3f p=%.3f%s" % (r["adv"][l]["mean"], r["adv"][l]["p"], "*" if r["adv"][l]["pass"] else "")
                for l in M.SOURCES)))
        L.append("")
    L += ["Part 2 gates: " + json.dumps(gates), "", "Voynich verdict data: " + json.dumps(
        {v: {k: x for k, x in d.items() if k != "generic_gain"} for v, d in verdict.items()}),
        "", "Closest in structure (valid variants): " + json.dumps(closest), ""]
    return "\n".join(L)


def main():
    p1, g1 = part1()
    p2, gates, verdict, closest = part2()
    S = {"part1": p1, "part1_gates": g1, "part2": p2, "part2_gates": gates, "verdict": verdict,
         "closest": closest, "meta": {"voynich_units": M.load_meta()["voynich_units"]}}
    json.dump(S, open(M.RES / "summary.json", "w"), indent=1)
    S = json.load(open(M.RES / "summary.json"))
    open(M.RES / "tables.md", "w").write(tables(S["part1"], S["part1_gates"], S["part2"], S["part2_gates"],
                                                 S["verdict"], S["closest"]))
    print(open(M.RES / "tables.md").read())


if __name__ == "__main__":
    main()
