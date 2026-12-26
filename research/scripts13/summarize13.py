#!/usr/bin/env python3
"""Turn results13/*.json into the markdown tables used by REPORT13 (stdout)."""
import json
from hybrid.common import RES, CORPORA, LANGS


def J(name):
    p = RES / name
    return json.loads(p.read_text()) if p.exists() else None


def f(x, d=3):
    return "n/a" if x is None else f"{x:.{d}f}"


def zr(s, d=0):
    """real / null mean (z)."""
    z = "n/a" if s["z"] is None else f"{s['z']:+.1f}"
    return f"{s['real']:.{d}f} / {s['null_mean']:.{max(d,1)}f} (z {z})"


def strata():
    r = J("strata66.json")
    if not r:
        return
    print("## #66 strata\n")
    print("### Markov mixture: held-out gain over k=1 (nats per type), chosen k\n")
    print("| dataset | types | gain k=2 | k=3 | k=4 | k=5 | k=6 | k by held-out | k by BIC | order-2 null gain k=2 (mean ± sd) | z | excess | order-2 null best gain | z best |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for c, d in r["datasets"].items():
        g = d["mm"]["gain"]; n2 = d["null_o2"]["mm_gain_k2"]; nb = d["null_o2"]["mm_best_gain"]
        print(f"| {c} | {d['n_types']} | " + " | ".join(f(g[str(k)]) for k in range(2, 7)) +
              f" | {d['mm']['k_ho']} | {d['mm']['k_bic']} | {f(n2['null_mean'])} ± {f(n2['null_sd'])} | {f(n2['z'],1)} | "
              f"{f(n2['real']-n2['null_mean'])} | {f(nb['null_mean'])} | {f(nb['z'],1)} |")
    print("\n### Calibration: order-1 single-model null (a mixture should gain nothing)\n")
    print("| dataset | null gain k=2 mean ± sd | null best gain | k chosen by held-out in nulls (count for k=0..6) |")
    print("|---|---|---|---|")
    for c, d in r["datasets"].items():
        if "null_o1" in d:
            n = d["null_o1"]
            print(f"| {c} | {f(n['mm_gain_k2']['null_mean'])} ± {f(n['mm_gain_k2']['null_sd'])} | {f(n['mm_best_gain']['null_mean'])} | {n['mm_k_ho_null']} |")
    print("\n### Feature GMM (12 PCs): held-out gain over k=1 (nats per type)\n")
    print("| dataset | gain k=2 | best gain | k held-out | k BIC | order-2 null gain k=2 | z | null best gain | z |")
    print("|---|---|---|---|---|---|---|---|---|")
    for c, d in r["datasets"].items():
        g = d["gmm"]; n2 = d["null_o2"]["gmm_gain_k2"]; nb = d["null_o2"]["gmm_best_gain"]
        print(f"| {c} | {f(g['gain']['2'])} | {f(g['best_gain'])} | {g['k_ho']} | {g['k_bic']} | {f(n2['null_mean'])} ± {f(n2['null_sd'])} | {f(n2['z'],1)} | {f(nb['null_mean'])} | {f(nb['z'],1)} |")
    cn = J("strata66_control_nulls.json") or {}
    print("\n### Positive controls\n")
    print("| control | types | minority share | ARI Markov k=2 | ARI Markov k(held-out) | supervised ceiling ARI | ARI GMM k=2 | ARI GMM k(BIC) | gain k=2 | k held-out | k BIC | order-2 null gain k=2 | z | excess |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for c, d in r["controls"].items():
        n = cn.get(c)
        nn = f"{f(n['null_mean'])} ± {f(n['null_sd'])} | {f(n['z'],1)} | {f(n['real']-n['null_mean'])}" if n else "n/a | n/a | n/a"
        print(f"| {c} | {d['n_types']} | {f(d['minority_share'],2)} | {f(d['ari_mm_k2'],2)} | {f(d.get('ari_mm_kho'),2)} | {f(d['ari_supervised_ceiling'],2)} | "
              f"{f(d['ari_gmm_k2'],2)} | {f(d['ari_gmm_kbic'],2)} | {f(d['mm']['gain']['2'])} | {d['mm']['k_ho']} | {d['mm']['k_bic']} | {nn} |")
    x = J("strata66_crosstab.json")
    if x:
        print("\n### Voynich strata against Currier language, hand, section (token level)\n")
        for k in [k for k in x if k != "k_ho"]:
            print(f"**{k}**\n")
            print("| stratum | types | tokens | mean length | hapax share | commonest types |")
            print("|---|---|---|---|---|---|")
            for p in x[k]["profiles"]:
                print(f"| {p['stratum']} | {p['n_types']} | {p['n_tokens']} | {f(p['mean_len_units'],2)} | {f(p['hapax_share'],2)} | {' '.join(p['top_types'])} |")
            print()
            for m in ("cu", "hd", "se"):
                v = x[k][m]["cramers_v"]
                print(f"- {m}: Cramér's V {f(v['real'])}; random type partitions {f(v['null_mean'])} ± {f(v['null_sd'])}, z {f(v['z'],1)}")
                T = x[k][m]["table_tokens"]; cols = x[k][m]["cols"]
                print("  - share of each stratum's tokens by column: " + "; ".join(
                    f"s{i}: " + ", ".join(f"{c} {v_/sum(row):.2f}" for c, v_ in zip(cols, row)) for i, row in enumerate(T)))
                print("  - share of each column's tokens in stratum 0: " + ", ".join(
                    f"{c} {T[0][j]/sum(T[i][j] for i in range(len(T))):.2f}" for j, c in enumerate(cols)))
            if "page_share_stratum1" in x[k]:
                print(f"- mean page share of stratum-1 tokens: {x[k]['page_share_stratum1']}")
            print()


def codeswitch():
    r = J("codeswitch66.json")
    if not r:
        return
    print("## #66 test 1b: code-switching\n")
    print("### Held-out fit and chosen k (HMM), d_run by k\n")
    print("| text | HMM held-out LL/token k=1..4 | k chosen | d_run k=2 | k=3 | k=4 | learned self-transition (k=2) | start distribution |")
    print("|---|---|---|---|---|---|---|---|")
    for n, d in r["sets"].items():
        A = d["k2"]["A"]
        print(f"| {n} | " + ", ".join(f(d["ho_hmm"][str(k)], 2) for k in (1, 2, 3, 4)) + f" | {d['k_ho_hmm']} | " +
              " | ".join(f(d["d_run"][str(k)], 4) for k in (2, 3, 4)) + f" | {A[0][0]:.2f}, {A[1][1]:.2f} | {d['k2']['pi'][0]:.2f}, {d['k2']['pi'][1]:.2f} |")
    for kind in ("within_page", "within_line"):
        print(f"\n### Against the {kind} shuffle (30 seeds): real / null mean ± sd (z)\n")
        print("| text | d_run k=2 (pre-registered) | stickiness = mean self-transition - stationary | mean run length (words) |")
        print("|---|---|---|---|")
        for n, d in r["sets"].items():
            if kind not in d:
                continue
            cells = []
            for st, dd in (("d_run_k2", 4), ("self_minus_stationary", 3), ("mean_run", 2)):
                v = d[kind][st]
                cells.append(f"{v['real']:.{dd}f} / {v['null_mean']:.{dd}f} ± {v['null_sd']:.{dd+1}f} (z {f(v['z'],1)})")
            print(f"| {n} | " + " | ".join(cells) + " |")
    print("\n### Controls: switch-point recovery (k=2, posterior-argmax labels)\n")
    print("| control | token accuracy | F1 ±1 word (precision / recall) | F1 ±2 | F1 ±1 of the memoryless labels | true runs: mean, median | recovered runs: mean, median |")
    print("|---|---|---|---|---|---|---|")
    for n, d in r["sets"].items():
        k = d["k2"]
        if "f1_tol1" in k:
            a = k["f1_tol1"]
            print(f"| {n} | {k['token_accuracy']:.2f} | {a['f1']:.2f} ({a['precision']:.2f} / {a['recall']:.2f}) | {k['f1_tol2']['f1']:.2f} | "
                  f"{k['f1_tol1_memoryless_labels']['f1']:.2f} | {k['true_runs']['mean']:.1f}, {k['true_runs']['median']:.0f} | {k['runs']['mean']:.1f}, {k['runs']['median']:.0f} |")
    d = r["sets"]["voynich_running"]
    print(f"\n### Voynich regimes\n\nRun lengths at k=2: {d['k2']['runs']}\n")
    for kk, a in d.get("alignment", {}).items():
        print(f"**{kk}**\n")
        for m in ("cu", "hd", "se", "li", "lf", "pi"):
            v = a[m]["cramers_v"]
            T = a[m]["table_tokens"]; cols = a[m]["cols"]
            print(f"- {m}: Cramér's V {f(v['real'])}; circular shifts {f(v['null_mean'])} ± {f(v['null_sd'])}, z {f(v['z'],1)}; "
                  "share of each column in state 0: " + ", ".join(f"{c} {T[0][j]/sum(T[i][j] for i in range(len(T))):.2f}" for j, c in enumerate(cols)))
        print(f"- switches at line breaks: {a['switch_at_line_break']}")
        print(f"- mean page share of state 1 by Currier language: {a['page_share_state1_by_currier']}\n")


def compounds():
    r = J("compounds67.json")
    if not r:
        return
    print("## #67 compounds\n")
    for key, title in (("L6|m3", "types of >= 6 units, parts >= 3 units"), ("L7|m2", "types of >= 7 units, parts >= 2 units"),
                       ("L8|m3", "types of >= 8 units, parts >= 3 units"), ("L4|m2", "all types of >= 4 units, parts >= 2 units")):
        print(f"### Share of long types that split into attested shorter types ({title})\n")
        print("| corpus | long types | real | all-glyph shuffle null | z | long-type glyph shuffle null | z | order-2 Markov pseudo-word null (mean ± sd) | z | real / Markov null |")
        print("|---|---|---|---|---|---|---|---|---|---|")
        for c, d in r["corpora"].items():
            k = key + "|frac_types_split"
            a, b, m = d["null_glyph_all"][k], d["null_long_shuffle"][k], d["null_markov"][k]
            print(f"| {c} | {int(d['real'][key+'|n_long_types'])} | {f(d['real'][k])} | {f(a['null_mean'])} | {f(a['z'],0)} | {f(b['null_mean'])} | {f(b['z'],0)} | "
                  f"{f(m['null_mean'])} ± {f(m['null_sd'])} | {f(m['z'],1)} | {f(m['ratio'],2)} |")
        print()
    print("### Bigram-attested splits: long type = A+B where 'A B' also occurs as two adjacent words\n")
    print("| corpus | statistic | real / within-line shuffle (z) | real / within-page shuffle (z) |")
    print("|---|---|---|---|")
    for c, d in r["corpora"].items():
        for key in ("L6|m3|frac_types_bigram", "L6|m3|tok_bigram", "L4|m2|frac_types_bigram", "L4|m2|tok_bigram"):
            print(f"| {c} | {key} | {zr(d['null_within_line'][key], 3 if 'frac' in key else 0)} | {zr(d['null_within_page'][key], 3 if 'frac' in key else 0)} |")
    print("\n### Positive control: random adjacent-word merges\n")
    print("| corpus | merge rate | merged tokens | recall (parts >= 2) | recall (parts >= 3, len >= 6) | tok_split L4 m2 | Markov null | excess tokens | est. rate = excess / pairs | frac split L6 m3 | Markov null | z |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    base = {c: d for c, d in r["corpora"].items()}
    def row(c, rate, d):
        m = d["null_markov"]["L4|m2|tok_split"]; q = d["null_markov"]["L6|m3|frac_types_split"]
        ex = m["real"] - m["null_mean"]
        r2 = d.get("recall_m2") or {}; r3 = d.get("recall_m3") or {}
        print(f"| {c} | {rate} | {r2.get('n_merged', 0)} | {f(r2.get('recall'),2)} | {f(r3.get('recall'),2)} | {m['real']:.0f} | {m['null_mean']:.0f} ± {m['null_sd']:.0f} | "
              f"{ex:.0f} | {ex/d['n_pairs']:.4f} | {f(q['real'])} | {f(q['null_mean'])} | {f(q['z'],1)} |")
    for c in list(LANGS) + ["voynich_running"]:
        row(c, 0.0, base[c])
        for name, d in r["merge_controls"].items():
            if name.startswith(c + "|"):
                row(c, name.split("merge")[1], d)
    print("\n### Voynich examples of bigram-attested splits (strings only)\n")
    print(", ".join(f"{e['type']} = {e['split'][0]} + {e['split'][1]} ({e['count']}; parts {e['part_counts'][0]}, {e['part_counts'][1]})"
                    for e in r["voynich_examples_bigram_m3"][:25]))
    print()


def phrases():
    r = J("phrases68.json")
    if not r:
        return
    print("## #68 phrases\n")
    norms = ["exact", "trunc2", "trunc3", "trunc4", "suf5", "suf10", "both", "stem"]
    for kind in ("within_page", "within_line"):
        for n in (2, 3, 4, 5, 6):
            print(f"### Tokens inside repeated {n}-grams, real / {kind} shuffle mean (z), 30 seeds\n")
            print("| normalization | " + " | ".join(CORPORA) + " |")
            print("|---|" + "---|" * len(CORPORA))
            for nm in norms + ["exact one-edit"]:
                key = f"exact|n{n}|near_cov" if nm == "exact one-edit" else f"{nm}|n{n}|cov"
                cells = []
                for c in CORPORA:
                    s = r["corpora"][c][kind].get(key)
                    cells.append(zr(s) + (f" x{s['ratio']:.1f}" if s and s["ratio"] else "") if s else "n/a")
                print(f"| {nm} | " + " | ".join(cells) + " |")
            print()
    print("### Formula candidates: distinct 3- and 4-grams occurring >= 4 times; largest count (real / within-page null mean)\n")
    print("| statistic | " + " | ".join(CORPORA) + " |")
    print("|---|" + "---|" * len(CORPORA))
    for nm in ("exact", "trunc3", "suf10", "stem"):
        for n in (3, 4):
            for st in ("ge4", "max"):
                key = f"{nm}|n{n}|{st}"
                print(f"| {key} | " + " | ".join(zr(r["corpora"][c]["within_page"][key]) if key in r["corpora"][c]["within_page"] else "n/a" for c in CORPORA) + " |")
    print("\n### Line-aligned repeats (real / null mean (z))\n")
    for kind in ("within_line", "within_page", "rotate_lines"):
        print(f"**null: {kind}**\n")
        print("| statistic | " + " | ".join(CORPORA) + " |")
        print("|---|" + "---|" * len(CORPORA))
        for nm in ("exact", "trunc3"):
            for st in ("any2", "alL2", "alR2", "any3", "alL3", "alR3", "tmpl3"):
                key = f"{nm}|{st}"
                print(f"| {key} | " + " | ".join(zr(r["corpora"][c][kind][key]) for c in CORPORA) + " |")
        print()
    print("### Positive control: endings scrambled (tokens in repeated n-grams, real / within-page null (z)); original text in brackets\n")
    print("| corpus | normalization | n=3 scrambled | [n=3 original] | n=4 scrambled | [n=4 original] |")
    print("|---|---|---|---|---|---|")
    for c, d in r["scrambled"].items():
        for nm in norms:
            if f"{nm}|n3|cov" in d["within_page"]:
                o = r["corpora"][c]["within_page"]
                print(f"| {c} | {nm} | {zr(d['within_page'][f'{nm}|n3|cov'])} | {o[f'{nm}|n3|cov']['real']:.0f} | {zr(d['within_page'][f'{nm}|n4|cov'])} | {o[f'{nm}|n4|cov']['real']:.0f} |")
    print("\n### Positive control: formulas injected into a within-page shuffle (3 formulas of 4 words; tokens in repeated 4-grams, real / within-page null (z))\n")
    print("| base and variant | injected tokens | exact | trunc3 | trunc4 | suf5 | suf10 | both |")
    print("|---|---|---|---|---|---|---|---|")
    for c, d in r["formula"].items():
        print(f"| {c} | {d['n_injected_tokens']} | " + " | ".join(zr(d["within_page"][f"{nm}|n4|cov"]) for nm in ("exact", "trunc3", "trunc4", "suf5", "suf10", "both")) + " |")
    print("\nAligned formula control (full statistics):\n")
    for c, d in r["formula"].items():
        if "aligned" in c or "none" in c:
            print(f"- {c}: " + "; ".join(f"{k} {zr(d['within_line'][k])}" for k in ("exact|alL3", "exact|any3", "exact|tmpl3", "exact|n4|cov")))
    print("\n### Most repeated sequences in Voynich (key strings, count)\n")
    for k in ("exact|n3", "exact|n4", "trunc3|n4", "trunc3|n5", "suf10|n4", "both|n4"):
        print(f"- {k}: " + "; ".join(f"`{s}` x{v}" for s, v in r["top"]["voynich_running"][k][:6]))
    for c in LANGS:
        print(f"- {c} exact|n4: " + "; ".join(f"`{s}` x{v}" for s, v in r["top"][c]["exact|n4"][:4]))
    print("\nAffix lists used (data-driven, by token count): ")
    for c, a in r["affixes"].items():
        print(f"- {c}: 2-unit endings {a['suf2']}; 1-unit endings {a['suf1']}; first units {a['pre1']}")


if __name__ == "__main__":
    strata(); codeswitch(); compounds(); phrases()
