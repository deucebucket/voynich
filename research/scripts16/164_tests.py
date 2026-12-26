#!/usr/bin/env python3
"""Stage 4: line mapping accuracy, prevalence, H1 (uncertain readings vs ghosts), H2 (retouched
folios), candidate ghost-contaminated lines.  Reads results16/pairs.json; writes tests.json, tables.md."""
import sys, json, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from ghost16 import config as C, pages, stats as S

FLAGS = ["uncertain", "illegible", "alternates", "uncertain_space"]
METRICS = ["density", "pred_fine", "pred_coarse"]


def main():
    R = json.loads((C.RESULTS / "pairs.json").read_text())
    T = pages.transcription()
    out = {}

    # ---- line mapping ----------------------------------------------------------------------
    cand = [l for l in R if l in T and {x["line_type"] for x in T[l]} == {"paragraph"} and R[l]["lines"]]
    diffs = {l: R[l]["lines"]["n"] - len(T[l]) for l in cand}
    used = [l for l in cand if diffs[l] == 0]
    rhos, rhos_shuf = [], []
    rng = np.random.default_rng(C.SEED)
    for l in used:
        sp = R[l]["spans"]
        ln = np.array([(s[1] - s[0]) if s else 0 for s in sp], float)
        cc = np.array([x["char_count"] for x in T[l]], float)
        if len(ln) >= 5 and ln.std() > 0 and cc.std() > 0:
            rk = lambda v: S._rank(v) - S._rank(v).mean()
            rho = lambda a, b: float((rk(a) * rk(b)).sum() / np.sqrt((rk(a) ** 2).sum() * (rk(b) ** 2).sum()))
            rhos.append(rho(ln, cc))
            rhos_shuf.append(float(np.mean([rho(ln, rng.permutation(cc)) for _ in range(30)])))
    out["line_mapping"] = {
        "simple_pages": len(R), "pages_all_paragraph_with_detection": len(cand),
        "count_agree": len(used), "count_agree_share": len(used) / max(1, len(cand)),
        "within_1": int(sum(abs(d) <= 1 for d in diffs.values())),
        "diff_hist": dict(sorted(collections.Counter(int(np.clip(d, -6, 6)) for d in diffs.values()).items())),
        "used_pages": used, "n_lines_used": int(sum(len(T[l]) for l in used)),
        "sanity_median_spearman_length_vs_charcount": float(np.median(rhos)) if rhos else None,
        "sanity_shuffled_lines_median": float(np.median(rhos_shuf)) if rhos_shuf else None,
        "sanity_n_pages": len(rhos),
        "sanity_pass": bool(rhos and np.median(rhos) >= 0.5),
        "params": {"LINE_REL_HEIGHT": C.LINE_REL_HEIGHT, "LINE_MIN_RUN": C.LINE_MIN_RUN},
    }

    # ---- prevalence ------------------------------------------------------------------------
    prev = {}
    for kind in ("rv", "facing"):
        ps = [(l, R[l]["partners"][kind]) for l in R if kind in R[l]["partners"]]
        nullf = np.concatenate([R[l]["null"]["alpha_fine"] for l, _ in ps])
        nullc = np.concatenate([R[l]["null"]["alpha_coarse"] for l, _ in ps])
        prev[kind] = {
            "n_host_pages": len(ps),
            "detected_share": float(np.mean([p["detected"] for _, p in ps])),
            "detected_fine_share": float(np.mean([p["z_r_fine"] > 3 for _, p in ps])),
            "detected_coarse_share": float(np.mean([p["z_r_coarse"] > 3 for _, p in ps])),
            "decoy_false_positive_share": float(np.mean([
                max((v - (np.delete(n, i).mean())) / (np.delete(n, i).std(ddof=1) + 1e-9)
                    for v, n in ((R[l]["null"][k][i], np.array(R[l]["null"][k])) for k in ("r_fine", "r_coarse"))) > 3
                for l, _ in ps for i in range(len(R[l]["null"]["r_fine"]))])),
            "median_alpha_fine": float(np.median([p["alpha_fine"] for _, p in ps])),
            "median_alpha_coarse": float(np.median([p["alpha_coarse"] for _, p in ps])),
            "iqr_alpha_fine": [float(x) for x in np.percentile([p["alpha_fine"] for _, p in ps], [25, 75])],
            "iqr_alpha_coarse": [float(x) for x in np.percentile([p["alpha_coarse"] for _, p in ps], [25, 75])],
            "decoy_median_alpha_fine": float(np.median(nullf)), "decoy_median_alpha_coarse": float(np.median(nullc)),
            "decoy_iqr_alpha_fine": [float(x) for x in np.percentile(nullf, [25, 75])],
            "decoy_iqr_alpha_coarse": [float(x) for x in np.percentile(nullc, [25, 75])],
            "median_z_fine": float(np.median([p["z_r_fine"] for _, p in ps])),
            "median_z_coarse": float(np.median([p["z_r_coarse"] for _, p in ps])),
            "detected_pages": [l for l, p in ps if p["detected"]],
        }
    out["prevalence"] = prev

    # ---- H1 line level ---------------------------------------------------------------------
    h1 = {}
    counts = collections.Counter()
    for l in used:
        for x in T[l]:
            f = pages.line_flags(x)
            for k in FLAGS:
                counts[k] += f[k]
    out["flag_counts_on_used_pages"] = dict(counts)
    for kind in ("rv", "facing"):
        for subset in ("all_used", "detected_only"):
            for metric in METRICS:
                for flag in FLAGS:
                    groups = []
                    for l in used:
                        p = R[l]["partners"].get(kind)
                        if not p or "line_stats" not in p or (subset == "detected_only" and not p["detected"]):
                            continue
                        f, v = [], []
                        for x, ls in zip(T[l], p["line_stats"]):
                            if ls is not None:
                                f.append(pages.line_flags(x)[flag])
                                v.append(ls[metric])
                        groups.append((f, v))
                    r = S.within_page_shuffle(groups)
                    fl = np.concatenate([np.asarray(f, bool) for f, _ in groups]) if groups else np.array([], bool)
                    va = np.concatenate([np.asarray(v, float) for _, v in groups]) if groups else np.array([])
                    r["mean_flagged"] = float(va[fl].mean()) if fl.any() else None
                    r["mean_unflagged"] = float(va[~fl].mean()) if (~fl).any() else None
                    r["pages_in"] = len(groups)
                    h1[f"{kind}|{subset}|{metric}|{flag}"] = r
    out["H1_line_level"] = h1

    # ---- H1 page level (does not need the line mapping) --------------------------------------
    pl = {}
    for kind in ("rv", "facing"):
        labs = [l for l in R if kind in R[l]["partners"] and l in T and
                sum(x["char_count"] for x in T[l] if x["line_type"] == "paragraph") >= 100]
        tot = {l: sum(x["char_count"] for x in T[l]) for l in labs}
        rate = {
            "uncertain": [100 * sum(x["text_raw"].count("?") for x in T[l]) / tot[l] for l in labs],
            "alternates": [100 * sum(len(x["alternates"]) for x in T[l]) / tot[l] for l in labs],
            "uncertain_space": [100 * sum(x["uncertain_spaces"] for x in T[l]) / tot[l] for l in labs],
        }
        for flag, y in rate.items():
            for m in ("alpha_fine", "alpha_coarse", "z_r_fine", "z_r_coarse"):
                pl[f"{kind}|{m}|{flag}"] = S.spearman_perm([R[l]["partners"][kind][m] for l in labs], y)
    out["H1_page_level"] = pl

    # ---- H2 retouched folios -----------------------------------------------------------------
    h2 = {"listed": C.RETOUCHED, "testable": [l for l in C.RETOUCHED if l in R and "rv" in R[l]["partners"]],
          "untestable": [l for l in C.RETOUCHED if not (l in R and "rv" in R[l]["partners"])]}
    for kind in ("rv", "facing"):
        labs = [l for l in R if kind in R[l]["partners"]]
        mem = [l in C.RETOUCHED for l in labs]
        g = lambda f: [f(R[l]["partners"][kind]) for l in labs]
        vals = {"alpha_fine": g(lambda p: p["alpha_fine"]), "alpha_coarse": g(lambda p: p["alpha_coarse"]),
                "z_r_fine": g(lambda p: p["z_r_fine"]), "z_r_coarse": g(lambda p: p["z_r_coarse"]),
                "ink_overlap_z": g(lambda p: p["ink_overlap"]["z"]),
                "ink_overlap_ratio": g(lambda p: p["ink_overlap"]["ratio"])}
        h2[kind] = {k: S.subset_mean_perm(v, mem) for k, v in vals.items()}
        h2[kind]["per_folio"] = {l: {k: float(v[labs.index(l)]) for k, v in vals.items()}
                                 | {"partner": R[l]["partners"][kind]["partner"],
                                    "detected": R[l]["partners"][kind]["detected"]}
                                 for l in labs if l in C.RETOUCHED}
        io = np.array(vals["ink_overlap_ratio"])
        h2[kind]["all_pages_ink_overlap_ratio_median"] = float(np.median(io))
        h2[kind]["all_pages_ink_overlap_z_gt3_share"] = float(np.mean(np.array(vals["ink_overlap_z"]) > 3))
    out["H2_retouched"] = h2

    # ---- candidate lines ---------------------------------------------------------------------
    cands = []
    for l in used:
        for kind in ("rv", "facing"):
            p = R[l]["partners"].get(kind)
            if not p or "line_stats" not in p or not p["detected"]:
                continue
            for x, ls in zip(T[l], p["line_stats"]):
                if ls and ls["coverage"] >= 0.03 and ls["excess"] > 0:
                    f = pages.line_flags(x)
                    cands.append({"line_id": x["line_id"], "kind": kind, "partner": p["partner"],
                                  "density": ls["density"], "excess": ls["excess"], "coverage": ls["coverage"],
                                  "pred_coarse": ls["pred_coarse"],
                                  "flags": [k for k in FLAGS if f[k]]})
    cands.sort(key=lambda c: -c["density"])
    out["candidate_lines_top"] = cands[:40]
    out["candidate_lines_n"] = len(cands)
    (C.RESULTS / "tests.json").write_text(json.dumps(out, indent=1))

    # ---- tables ------------------------------------------------------------------------------
    md = ["# Round 16 tables (generated by 164_tests.py)\n", "## Line mapping\n",
          f"count agreement {len(used)}/{len(cand)}; sanity Spearman "
          f"{out['line_mapping']['sanity_median_spearman_length_vs_charcount']}\n", "## Prevalence\n",
          "| pair | hosts | detected | fine z>3 | coarse z>3 | decoy FP | median alpha fine | median alpha coarse |",
          "|---|---|---|---|---|---|---|---|"]
    for k, p in prev.items():
        md.append(f"| {k} | {p['n_host_pages']} | {p['detected_share']:.2f} | {p['detected_fine_share']:.2f} | "
                  f"{p['detected_coarse_share']:.2f} | {p['decoy_false_positive_share']:.3f} | "
                  f"{p['median_alpha_fine']:.4f} | {p['median_alpha_coarse']:.3f} |")
    md += ["\n## H1 line level (within-page shuffle, 1000 seeds)\n",
           "| pair | pages | metric | flag | pages in | flagged lines | mean flagged | mean unflagged | z | p |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for k, r in h1.items():
        a = k.split("|")
        if r["n_pages"]:
            md.append(f"| {a[0]} | {a[1]} | {a[2]} | {a[3]} | {r['n_pages']} | {int(r['n_flagged'])} | "
                      f"{r['mean_flagged']:.5f} | {r['mean_unflagged']:.5f} | {r['z']:.2f} | {r['p_upper']:.3f} |")
    md += ["\n## H1 page level (Spearman, 1000 permutations)\n", "| pair | ghost measure | flag rate | n | rho | z | p |",
           "|---|---|---|---|---|---|---|"]
    for k, r in pl.items():
        a = k.split("|")
        md.append(f"| {a[0]} | {a[1]} | {a[2]} | {r['n']} | {r['rho']:.3f} | {r['z']:.2f} | {r['p_upper']:.3f} |")
    md += ["\n## H2 retouched folios (mean rank vs 10000 random subsets)\n", "| pair | measure | k | mean rank pct | z | p |",
           "|---|---|---|---|---|---|"]
    for kind in ("rv", "facing"):
        for k, r in h2[kind].items():
            if isinstance(r, dict) and "mean_rank_pct" in r:
                md.append(f"| {kind} | {k} | {r['k']} | {r['mean_rank_pct']:.2f} | {r['z']:.2f} | {r['p_upper']:.3f} |")
    md += ["\n## Candidate lines (top 40 by density, detected pages with agreed line counts)\n",
           "| line | pair | partner | density | excess | coverage | flags |", "|---|---|---|---|---|---|---|"]
    for c in cands[:40]:
        md.append(f"| {c['line_id']} | {c['kind']} | {c['partner']} | {c['density']:.5f} | {c['excess']:.4f} | "
                  f"{c['coverage']:.3f} | {','.join(c['flags'])} |")
    (C.RESULTS / "tables.md").write_text("\n".join(md) + "\n")
    print(json.dumps({k: out[k] for k in ("line_mapping", "flag_counts_on_used_pages")}, indent=1)[:3000])
    print("\n".join(md[4:]))


if __name__ == "__main__":
    main()
