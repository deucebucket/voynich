#!/usr/bin/env python3
"""Bootstrap rank distributions (80% page subsampling) and markdown tables.
Reads ranking.json and boot_*.jsonl; writes results15b/summary.json and results15b/tables.md."""
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import w15b as W  # noqa: E402
from world import rank as K  # noqa: E402

w8 = W.W8
man = W.load_manifest()


def load_boot(tier):
    out = {}
    p = W.R15B / f"boot_{tier}.jsonl"
    if p.exists():
        for line in open(p):
            r = json.loads(line)
            out[tuple(r["job"])] = np.array(r["reps"], float)
    return out


def rank_dist(vreps, items, s):
    labels = list(items)
    B = min([len(vreps)] + [len(items[k]) for k in labels])
    D = np.array([[K.dist(vreps[b], items[k][b], s, w8) for k in labels] for b in range(B)])
    ranks = D.argsort(axis=1).argsort(axis=1) + 1
    return {k: {"p_rank1": float((ranks[:, j] == 1).mean()), "p_top3": float((ranks[:, j] <= 3).mean()),
                "rank_median": float(np.median(ranks[:, j])), "rank_lo": int(np.percentile(ranks[:, j], 5)),
                "rank_hi": int(np.percentile(ranks[:, j], 95)), "D_median": float(np.median(D[:, j])),
                "D_lo": float(np.percentile(D[:, j], 5)), "D_hi": float(np.percentile(D[:, j], 95))}
            for j, k in enumerate(labels)}, B


def main():
    R = json.load(open(W.R15B / "ranking.json"))
    out, md = {}, []
    f = R["full"]
    s = np.array([f["scale"][x] for x in W.FEATURES])
    bf = load_boot("full")
    V = bf[("voynich", "none", "full")]
    base = [k for k, _ in f["languages"]]
    langs = {n: bf[(n, "none", "full")] for n in base if (n, "none", "full") in bf}
    alts = {n: v for (n, t, k), v in bf.items() if n != "voynich" and man[n]["variant_of"]}
    pairs = {f"{n}+{t}": v for (n, t, k), v in bf.items() if n != "voynich" and not man[n]["variant_of"] and t != "none"}
    out["languages"], B = rank_dist(V, langs, s)
    out["languages_with_alternates"], _ = rank_dist(V, {**langs, **alts}, s)
    out["pairs_vs_languages"], _ = rank_dist(V, {**langs, **pairs}, s)
    out["n_boot"] = B
    # tier 10k
    b10 = load_boot("tier10k")
    t10 = R.get("tier10k", {})
    if b10:
        vA, vB = b10[("voynich", "none", "evenA")], b10[("voynich", "none", "evenB")]
        names = [n for n in base if (n, "none", "evenA") in b10]
        pool = {n: b10[(n, "none", "evenA")] for n in names}
        ev = K.load_stage('even')
        sc = K.scale([K.vec(ev[(n, 'none', 'evenA')]['features']) for n in names])
        pool[W.NEW] = b10[(W.NEW, "none", "halfA")]
        out["tier10k"], _ = rank_dist(vB, pool, sc)
    json.dump(out, open(W.R15B / "summary.json", "w"), indent=1)

    flag = lambda n: " (T)" if man[n].get("traveller") else ""
    md.append("## Languages, full size (F8 off); tau = %.3f, median nn between languages = %.3f\n" % (f["tau"], f["median_nn_between_languages"]))
    md.append("| Rank | Language | D | tau ratio | boot D median [5,95] | boot rank median [5,95] | P(rank1) |\n|---|---|---|---|---|---|---|")
    for i, (n, d) in enumerate(f["languages"], 1):
        b = out["languages"].get(n)
        md.append(f"| {i} | {n}{flag(n)} | {d:.2f} | {d / f['tau']:.2f} | " + (f"{b['D_median']:.2f} [{b['D_lo']:.2f}, {b['D_hi']:.2f}] | {b['rank_median']:.0f} [{b['rank_lo']}, {b['rank_hi']}] | {b['p_rank1']:.2f} |" if b else "- | - | - |"))
    md.append("\n## Language+transform pairs (top 25 by D; bootstrapped among 35 languages + bootstrapped pairs)\n")
    md.append("| Rank | Pair | D | tau ratio | boot rank median [5,95] | P(rank1) |\n|---|---|---|---|---|---|")
    for i, (n, d) in enumerate([x for x in f["pairs"] if not x[0].endswith("+none")][:25], 1):
        b = out["pairs_vs_languages"].get(n)
        md.append(f"| {i} | {n} | {d:.2f} | {d / f['tau']:.2f} | " + (f"{b['rank_median']:.0f} [{b['rank_lo']}, {b['rank_hi']}] | {b['p_rank1']:.2f} |" if b else "- | - |"))
    md.append("\n## Romanization sensitivity\n")
    md.append("| Alternate | d between schemes | D primary | D alternate | rank primary -> alternate (of 35) | script dominated |\n|---|---|---|---|---|---|")
    for n, r in R["romanization_sensitivity"].items():
        md.append(f"| {n} | {r['d_between_schemes']:.2f} | {r['D_voynich_primary']:.2f} | {r['D_voynich_alternate']:.2f} | {r['rank_primary']} -> {r['rank_alternate']} | {r['script_dominated']} |")
    open(W.R15B / "tables.md", "w").write("\n".join(md) + "\n")
    print("\n".join(md))
    if "tier10k" in out:
        print("tier10k", sorted(out["tier10k"].items(), key=lambda kv: kv[1]["rank_median"])[:6])
        print("kaq", out["tier10k"][W.NEW])


if __name__ == "__main__":
    main()
