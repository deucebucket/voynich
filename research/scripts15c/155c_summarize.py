#!/usr/bin/env python3
"""Bootstrap rank tables.  Items bootstrapped: Voynich, the 35 old languages (from results15b), the 30 nearest
Americas varieties, and the new pair jobs.  Ranks are within that item set.  Writes results15c/summary.json and tables.md."""
import json, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import w15c as C  # noqa: E402
from world import rank as K  # noqa: E402
w8 = C.W.W8


def load_boot():
    out = {}
    for d in (C.R15B, C.R15C):
        p = d / "boot_full.jsonl"
        if p.exists():
            for line in open(p):
                r = json.loads(line); out[tuple(r["job"])] = np.array(r["reps"], float)
    return out


def rank_dist(vreps, items, s, tau):
    labels = list(items)
    B = min([len(vreps)] + [len(items[k]) for k in labels])
    D = np.array([[K.dist(vreps[b], items[k][b], s, w8) for k in labels] for b in range(B)])
    ranks = D.argsort(axis=1).argsort(axis=1) + 1
    return {k: {"p_rank1": float((ranks[:, j] == 1).mean()), "rank_median": float(np.median(ranks[:, j])),
                "rank_lo": int(np.percentile(ranks[:, j], 5)), "rank_hi": int(np.percentile(ranks[:, j], 95)),
                "D_median": float(np.median(D[:, j])), "D_lo": float(np.percentile(D[:, j], 5)), "D_hi": float(np.percentile(D[:, j], 95)),
                "p_under_tau": float((D[:, j] <= tau).mean())} for j, k in enumerate(labels)}, B


def main():
    R = json.load(open(C.R15C / "ranking.json"))
    f = R["full"]; tau = f["tau"]
    s = np.array([f["scale"][x] for x in C.W.FEATURES])
    bt = load_boot()
    V = bt[("voynich", "none", "full")]
    lang = {n: v for (n, t, k), v in bt.items() if t == "none" and n != "voynich" and n in C.OLD_BASE + C.AM_USABLE}
    pairs = {f"{n}+{t}": v for (n, t, k), v in bt.items() if t != "none" and n != "voynich"}
    out = {}
    out["languages"], B = rank_dist(V, lang, s, tau)
    out["pairs_vs_languages"], _ = rank_dist(V, {**lang, **pairs}, s, tau)
    out["n_boot"] = B; out["n_items"] = len(lang)
    json.dump(out, open(C.R15C / "summary.json", "w"), indent=1)
    md = ["## Languages (full size, enlarged pool); tau = %.3f; bootstrap among %d items\n" % (tau, len(lang)),
          "| Rank | Corpus | Family | D | D/tau | boot rank med [5,95] | P(rank1) | P(D<=tau) |", "|---|---|---|---|---|---|---|---|"]
    for r in f["languages"][:40]:
        b = out["languages"].get(r["name"])
        md.append(f"| {r['rank']} | {r['name']}{' (Am)' if r['americas'] else ''} | {r['family']} | {r['D']:.2f} | {r['D_over_tau']:.2f} | " +
                  (f"{b['rank_median']:.0f} [{b['rank_lo']}, {b['rank_hi']}] | {b['p_rank1']:.2f} | {b['p_under_tau']:.2f} |" if b else "- | - | - |"))
    if "pairs" in R:
        md += ["\n## Pairs (top 30)\n", "| Pair | D | D/tau | boot rank med [5,95] | P(rank1) |", "|---|---|---|---|---|"]
        for k, d, r in R["pairs"]["ranking_top40"]:
            b = out["pairs_vs_languages"].get(k)
            md.append(f"| {k} | {d:.2f} | {r:.2f} | " + (f"{b['rank_median']:.0f} [{b['rank_lo']}, {b['rank_hi']}] | {b['p_rank1']:.2f} |" if b else "- | - |"))
    open(C.R15C / "tables.md", "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
