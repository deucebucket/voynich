#!/usr/bin/env python3
"""Bootstrap rank distributions and the markdown tables.  Reads ranking15.json and
boot_*.jsonl; writes results15/summary15.json and results15/tables15.md."""
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from world import rank as K  # noqa: E402
from world.build import load_manifest  # noqa: E402
from world.criteria import FAMILIES, FEATURES  # noqa: E402
from world.paths import RESULTS  # noqa: E402


def load_boot(size):
    out = {}
    p = RESULTS / f"boot_{size}.jsonl"
    if p.exists():
        for line in open(p):
            r = json.loads(line)
            out[tuple(r["job"])] = np.array(r["reps"], float)
    return out


def rank_dist(vreps, items, s, w=K.W):
    """vreps: (B, F) Voynich replicates; items: {label: (B, F)}.  Per-label summary."""
    labels = list(items)
    B = min([len(vreps)] + [len(items[k]) for k in labels])
    D = np.array([[K.dist(vreps[b], items[k][b], s, w) for k in labels] for b in range(B)])
    ranks = D.argsort(axis=1).argsort(axis=1) + 1
    return {k: {"p_rank1": float((ranks[:, j] == 1).mean()), "p_top3": float((ranks[:, j] <= 3).mean()),
                "rank_median": float(np.median(ranks[:, j])), "rank_lo": int(np.percentile(ranks[:, j], 5)),
                "rank_hi": int(np.percentile(ranks[:, j], 95)),
                "D_boot_median": float(np.median(D[:, j])), "D_boot_lo": float(np.percentile(D[:, j], 5)),
                "D_boot_hi": float(np.percentile(D[:, j], 95))} for j, k in enumerate(labels)}, B


def main():
    man = load_manifest()
    R = json.load(open(RESULTS / "ranking15.json"))
    out = {}
    md = []
    # ---------------- full
    bf = load_boot("full")
    s = np.array([R["full"]["scale"][f] for f in FEATURES])
    V = bf.get(("voynich", "none", "full"))
    base = [k for k, _ in R["full"]["languages"]]
    if V is not None:
        langs = {n: bf[(n, "none", "full")] for n in base if (n, "none", "full") in bf}
        out["full_languages"], B = rank_dist(V, langs, s)
        pairs = {f"{n}+{t}": v for (n, t, k), v in bf.items() if n != "voynich" and not man[n]["variant_of"]}
        out["full_pairs"], _ = rank_dist(V, pairs, s)
        alts = {**langs, **{n: v for (n, t, k), v in bf.items() if n != "voynich" and man[n]["variant_of"]}}
        out["full_with_alternates"], _ = rank_dist(V, alts, s)
        out["n_boot_full"] = B
        w8 = K.family_weights("F8 hapax by line position (vs within-page shuffle)")
        out["full_languages_noF8"], _ = rank_dist(V, langs, s, w8)
        out["full_pairs_noF8"], _ = rank_dist(V, pairs, s, w8)
        out["full_with_alternates_noF8"], _ = rank_dist(V, alts, s, w8)
        # Voynich against itself: spread of the Voynich replicates around their mean
        out["voynich_self_spread"] = float(np.median([K.dist(v, V.mean(axis=0), s) for v in V]))
    # ---------------- mid
    bm = load_boot("mid")
    mids = [bm[k] for k in sorted(bm) if k[0] == "voynich"]
    if mids:
        mbase = [k for k, _ in R["mid"]["languages"]]
        feats = R["mid"]["features_by_corpus"]
        ms = K.scale([K.vec(feats[n]) for n in mbase])
        Vm = np.array([mids[b % len(mids)][b] for b in range(len(mids[0]))])
        mitems = {n: bm[(n, "none", "mid")] for n in mbase if (n, "none", "mid") in bm}
        out["mid_languages"], out["n_boot_mid"] = rank_dist(Vm, mitems, ms)
        out["mid_languages_noF8"], _ = rank_dist(Vm, mitems, ms, K.family_weights("F8 hapax by line position (vs within-page shuffle)"))
    json.dump(out, open(RESULTS / "summary15.json", "w"), indent=1)

    # ---------------- tables
    tag = lambda n: ("T " if man.get(n, {}).get("traveller") else "") + ("(later text) " if man.get(n, {}).get("period") == "later" else "")
    pc = R["positive_control"]
    md.append("## Positive control\n")
    md.append(f"corpora {pc['n_corpora']}; top-1 {pc['top1']:.3f}; top-3 {pc['top3']:.3f}; top-1 same language {pc['top1_same_language']:.3f}; "
              f"Voynich own-half rank {pc['voynich_rank_own']}; PASS = {pc['pass']}\n")
    md.append("| held-out sample | rank of own corpus | three nearest | D to own | D to nearest other |\n|---|---|---|---|---|")
    for q, r in sorted(pc["rows"].items(), key=lambda x: -x[1]["rank_own"]):
        md.append(f"| {q} | {r['rank_own']} | {', '.join(r['nearest'])} | {r['d_own']:.2f} | {r['d_nearest_other']:.2f} |")

    def rank_table(title, ranking, boot, tau=None):
        md.append(f"\n## {title}\n")
        md.append("| # | item | flags | D | boot D median [5%, 95%] | P(rank 1) | P(top 3) | boot rank median [5%, 95%] |\n|---|---|---|---|---|---|---|---|")
        for i, (k, d) in enumerate(ranking, 1):
            b = (boot or {}).get(k) or (boot or {}).get(k.replace("+none", "")) or (boot or {}).get(k + "+none")
            bs = (f"{b['D_boot_median']:.2f} [{b['D_boot_lo']:.2f}, {b['D_boot_hi']:.2f}] | {b['p_rank1']:.2f} | {b['p_top3']:.2f} | "
                  f"{b['rank_median']:.0f} [{b['rank_lo']}, {b['rank_hi']}]") if b else "- | - | - | -"
            md.append(f"| {i} | {k} | {tag(k.split('+')[0])} | {d:.2f} | {bs} |")

    md.append(f"\ntau (same language, different text, full size) = {R['full']['tau']:.2f}: " +
              ", ".join(f"{k} {v:.2f}" for k, v in R["full"]["tau_pairs"].items()) +
              f"; median nearest-neighbour distance between different languages = {R['full']['median_nn_between_languages']:.2f}\n")
    rank_table("Languages nearest to Voynich, full size (34,873 tokens)", R["full"]["languages"], out.get("full_languages"))
    pair_boot = dict(out.get("full_pairs", {}))
    rank_table("Language+transform pairs nearest to Voynich, full size (top 40; bootstrap ranks are among the bootstrapped set)",
               R["full"]["pairs"][:40], pair_boot)
    rank_table("Languages nearest to Voynich, 20,000 tokens (includes the shorter corpora)", R["mid"]["languages"], out.get("mid_languages"))
    md.append("\nmid-size same-language distances: " + ", ".join(f"{k} {v:.2f}" for k, v in R["mid"]["tau_pairs"].items()) +
              f"; largest distance between the three Voynich 20k samples {R['mid']['voynich_sample_spread']:.2f}\n")

    # ---- secondary: F8 left out
    N8 = R["full_noF8"]
    md.append(f"\n# Secondary reading: family F8 left out\n\ntau = {N8['tau']:.2f}: " + ", ".join(f"{k} {v:.2f}" for k, v in N8["tau_pairs"].items()) +
              f"; median nearest-neighbour distance between different languages = {N8['median_nn_between_languages']:.2f}\n")
    for key in ("positive_control_noF8_posthoc", "positive_control_posthoc_interleaved", "positive_control_posthoc_interleaved_noF8"):
        if key in R:
            q = R[key]
            md.append(f"- {key}: top-1 {q['top1']:.3f}, top-3 {q['top3']:.3f}, same-language top-1 {q['top1_same_language']:.3f}, Voynich own rank {q['voynich_rank_own']}, "
                      f"Voynich D own {q['rows']['voynich']['d_own']:.2f} / nearest other {q['rows']['voynich']['d_nearest_other']:.2f}; misses: " +
                      ", ".join(f"{k} (rank {r['rank_own']}, nearest {r['nearest'][0]})" for k, r in q["rows"].items() if r["rank_own"] > 1))
    rank_table("F8 left out: languages nearest to Voynich, full size", N8["languages"], out.get("full_languages_noF8"))
    rank_table("F8 left out: language+transform pairs, full size (top 40)", N8["pairs"][:40], out.get("full_pairs_noF8"))
    rank_table("F8 left out: alternate schemes, full size (bootstrap ranks among base languages plus alternates)", N8["alternates"], out.get("full_with_alternates_noF8"))
    rank_table("F8 left out: languages nearest to Voynich, 20,000 tokens", R["mid"]["noF8_languages"], out.get("mid_languages_noF8"))
    md.append("\nmid-size same-language distances (F8 left out): " + ", ".join(f"{k} {v:.2f}" for k, v in R["mid"]["noF8_tau_pairs"].items()) +
              f"; largest distance between the three Voynich 20k samples {R['mid']['noF8_voynich_sample_spread']:.2f}\n")
    md.append("\n## F8 left out: share of D^2 by family, fifteen nearest pairs\n")
    fams8 = [f for f in FAMILIES if not f.startswith("F8")]
    md.append("| item | " + " | ".join(f.split()[0] for f in fams8) + " |\n|---|" + "---|" * len(fams8))
    for k, _ in N8["pairs"][:15]:
        c = N8["contributions"][k.replace("+none", "")]
        md.append(f"| {k} | " + " | ".join(f"{c[f]:.2f}" for f in fams8) + " |")
    md.append("\n## F8 left out: D to Voynich by transform\n")
    bt = N8["best_transform_per_language"]
    ts = ["none", "abbr_trunc", "abbr_susp", "verbose", "naibbe", "alpha", "mark_edge", "mark_type", "abjad"]
    md.append("| language | " + " | ".join(ts) + " |\n|---|" + "---|" * len(ts))
    for n, row in sorted(bt.items(), key=lambda x: min(x[1].values())):
        lo = min(row.values())
        md.append(f"| {n} | " + " | ".join((f"**{row[t]:.2f}**" if row.get(t) == lo else f"{row[t]:.2f}") if t in row else "-" for t in ts) + " |")
    md.append("\nmean D over languages by transform: " + ", ".join(
        f"{t} {np.mean([r[t] for r in bt.values() if t in r]):.2f}" for t in ts if any(t in r for r in bt.values())))
    md.append("\nF8 left out, D between schemes: " + ", ".join(f"{k} {v:.2f}" for k, v in N8["between_schemes"].items()))

    md.append("\n# Pre-stated distance, continued\n\n## Best transform per language (D to Voynich, full size)\n")
    bt = R["full"]["best_transform_per_language"]
    ts = ["none", "abbr_trunc", "abbr_susp", "verbose", "naibbe", "alpha", "mark_edge", "mark_type", "abjad"]
    md.append("| language | " + " | ".join(ts) + " |\n|---|" + "---|" * len(ts))
    for n, row in sorted(bt.items(), key=lambda x: min(x[1].values())):
        lo = min(row.values())
        md.append(f"| {n} | " + " | ".join((f"**{row[t]:.2f}**" if row.get(t) == lo else f"{row[t]:.2f}") if t in row else "-" for t in ts) + " |")
    md.append("\nmean D over languages by transform: " + ", ".join(
        f"{t} {np.mean([r[t] for r in bt.values() if t in r]):.2f}" for t in ts if any(t in r for r in bt.values())))

    md.append("\n## Romanization and script sensitivity\n")
    md.append("| corpus | size | primary scheme | alternate scheme | D between schemes | D to Voynich primary -> alternate | rank primary -> alternate | script-dominated |\n|---|---|---|---|---|---|---|---|")
    for n, r in R["romanization_sensitivity"].items():
        md.append(f"| {r['primary']} | {r['size']} | {r['scheme_primary']} | {r['scheme_alternate']} | {r['d_between_schemes']:.2f} | "
                  f"{r['D_voynich_primary']:.2f} -> {r['D_voynich_alternate']:.2f} | {r['rank_primary']} -> {r['rank_alternate']} of {r['of']} | {r['script_dominated']} |")

    md.append("\n## Leave one family out: five nearest languages (full size)\n")
    for fam, top in R["full"]["leave_one_family_out"].items():
        md.append(f"- without {fam}: " + ", ".join(f"{k} {d:.2f}" for k, d in top))

    md.append("\n## Where the distance comes from: share of D^2 by family, ten nearest languages\n")
    fams = list(FAMILIES)
    md.append("| language | " + " | ".join(f.split()[0] for f in fams) + " |\n|---|" + "---|" * len(fams))
    for k, _ in R["full"]["languages"][:10]:
        c = R["full"]["contributions"][k]
        md.append(f"| {k} | " + " | ".join(f"{c[f]:.2f}" for f in fams) + " |")

    md.append("\n## Feature values (full size)\n")
    md.append("| corpus | " + " | ".join(FEATURES) + " |\n|---|" + "---|" * len(FEATURES))
    md.append("| **voynich_running** | " + " | ".join(f"{R['full']['voynich'][f]:.3f}" for f in FEATURES) + " |")
    for k, _ in R["full"]["languages"]:
        md.append(f"| {k} | " + " | ".join(f"{R['full']['features_by_corpus'][k][f]:.3f}" for f in FEATURES) + " |")
    md.append("| *scale s_k* | " + " | ".join(f"{R['full']['scale'][f]:.3f}" for f in FEATURES) + " |")
    md.append("\n## Corpora\n")
    md.append("| corpus | T | tokens available | size used | types (available) | units | mean length | scheme | text | text date | language attested | licence |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
    for n, m in man.items():
        size = "full" if m["tokens_available"] >= 34873 else ("20k only" if m["tokens_available"] >= 20000 else "too short")
        md.append(f"| {n} | {'T' if m['traveller'] else ''} | {m['tokens_available']}{'+' if m.get('capped_at') == m['tokens_available'] else ''} | {size} | {m['types']} | {m['n_units']} | "
                  f"{m['mean_len']} | {m['scheme']} | {m['text']}{' (' + m['part'] + ')' if m.get('part') else ''} | {m['period']} | {m['attested']} | {m['licence']} |")
    open(RESULTS / "tables15.md", "w").write("\n".join(md) + "\n")
    print("\n".join(md[:60]))


if __name__ == "__main__":
    main()
