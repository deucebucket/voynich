#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 93: markdown tables of all results -> results93/tables.md"""
import collections
import common93 as C
import lib93 as T


def f(x, d=3):
    if x is None:
        return "-"
    if isinstance(x, (int,)) and not isinstance(x, bool):
        return str(x)
    try:
        return f"{float(x):.{d}f}"
    except (TypeError, ValueError):
        return str(x)


def row(d):
    return f"{f(d.get('obs'))} | {f(d.get('null_mean'))} | {f(d.get('null_sd'))} | {f(d.get('z'), 2)} | {f(d.get('ratio'), 2)} | {f(d.get('p'), 4)}"


def main():
    out = []
    cat = C.load("catalogue.json")["rows"]
    lab = [r for r in cat if r.get("lab")]
    out.append(f"# Round 93 tables\n\nParagraphs {len(cat)}, located {sum(1 for r in cat if r['loc'].get('located'))}, labelled {len(lab)}.\n")
    good = [r for r in lab if r["lab"].get("Q") != "wrong_place"]
    out.append("## Catalogue by eye form (wrong_place excluded)\n\n| F | n | roofed | median RL (roofed) | attached element (AT not none) | half_t | bowl | curl end |\n|---|---|---|---|---|---|---|---|")
    by = collections.defaultdict(list)
    for r in good:
        by[r["lab"].get("F")].append(r["lab"])
    import numpy as np
    for k, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
        rf = [l for l in v if T.tb(l.get("R"))]
        out.append(f"| {k} | {len(v)} | {len(rf)} | {f(np.median([float(l.get('RL') or 0) for l in rf]) if rf else None, 1)} | "
                   f"{sum(1 for l in v if l.get('AT') not in (None, 'none'))} | {sum(1 for l in v if l.get('AT') == 'half_t')} | "
                   f"{sum(1 for l in v if T.tb(l.get('BW')))} | {sum(1 for l in rf if l.get('RE') == 'curl')} |")
    for key in ("LE", "RE", "RG", "AT", "AP", "QTR", "QTL", "QBR", "QBL", "Q"):
        c = collections.Counter(str(r["lab"].get(key)) for r in good)
        out.append(f"\n{key}: " + ", ".join(f"{a} {b}" for a, b in c.most_common()))
    k = C.load("kappa.json")
    out.append(f"\n## Agreement, blind second labeller (n pairs {k['n_pairs']})\n\n| label | n | kappa / Spearman | raw agreement | gate |\n|---|---|---|---|---|")
    for a, v in k["labels"].items():
        out.append(f"| {a} | {v['n']} | {f(v.get('kappa', v.get('spearman')))} | {f(v.get('agreement', v.get('median_abs_diff')))} | {'pass' if v['gate'] else 'FAIL'} |")
    t = C.load("tests.json")
    out.append(f"\n## Step 3 tests (rows {t['n_rows']}, tests {t['n_tests']})\n\n| test | n | obs | null mean | sd | z | ratio | p | Holm p | planted detected |\n|---|---|---|---|---|---|---|---|---|---|")
    for a, v in t["tests"].items():
        if "p" in v:
            out.append(f"| {a} | {v['n']} | {row(v)} | {f(v.get('p_holm'), 4)} | {f(v.get('planted_detected'), 2)} |")
    if t.get("gated_out_descriptive"):
        out.append("\nGated out (labels failed the reliability gate; descriptive only):\n\n| test | n | obs | null mean | sd | z | ratio | p |\n|---|---|---|---|---|---|---|---|")
        for a, v in t["gated_out_descriptive"].items():
            if "p" in v:
                out.append(f"| {a} | {v['n']} | {row(v)} |")
    ct = C.load("controls.json")
    out.append("\n## Negative controls (Holm-significant tests per control)\n")
    for a, v in ct["text_controls"].items():
        out.append(f"- {a}: {sum(1 for x in v.values() if x.get('holm_sig'))} of {len(v)}")
    out.append(f"- null-label seeds with any Holm hit: {sum(1 for x in ct['null_label_holm_sig_per_seed'] if x)} of {len(ct['null_label_holm_sig_per_seed'])}")
    cp = C.load("composite.json")
    out.append(f"\n## Step 4 composite\n\nattached-element openers {cp['n_attached']}; verdict: **{cp.get('verdict')}**")
    if "top_share" in cp:
        out.append(f"\ncommonest config {cp['commonest']}; top share {row(cp['top_share'])}")
        out.append("\n| config (F, AT, AP, R) | n |\n|---|---|")
        for c in cp["configs"]:
            out.append(f"| {' / '.join(c['config'])} | {c['n']} |")
    out.append(f"\nSplit-bench openers {cp['split_bench']['n']}, top share {f(cp['split_bench']['top_share'])}; pages {cp['split_bench']['pages']}")
    out.append(f"\nComposite class (F = composite): {cp['composite_class']['n']}")
    for r in cp["composite_class"]["rows"]:
        out.append(f"- {r['par']} ({r['section']}, hand {r['hand']}): ZL `{(r['zl'] or '')[:40]}` RF `{(r['rf'] or '')[:40]}` GC `{(r['gc'] or '')[:30]}`")
    cn = C.load("counting.json")
    out.append(f"\n## Step 5 counting (n {cn['n']}); verdict: **{cn['verdict']}**; method ok: {cn['method_ok']}\n\n| test | obs | null mean | sd | z | ratio | p | Holm p |\n|---|---|---|---|---|---|---|---|")
    for a, v in cn["tests"].items():
        out.append(f"| {a} | {row(v)} | {f(v.get('p_holm'), 4)} |")
    out.append("\nControl detection rates: " + "; ".join(f"{g}: " + ", ".join(f"{k} {f(x, 2)}" for k, x in d.items()) for g, d in cn["control_rates"].items()))
    cb = C.load("cistercian.json")
    out.append(f"\n## 93b Cistercian readings; verdict: **{cb['verdict']}**\n\nReachable values: {cb['reachable_values_count']}; 1399 writable: {cb['owner_1399_writable']}\n\n| mapping | test | obs | null mean | sd | z | ratio | p | Holm p |\n|---|---|---|---|---|---|---|---|---|")
    for m in ("M1", "M2", "M3"):
        for a in ("a_band", "b_book", "b_section", "c_step1", "c_step1_first_prereg"):
            v = cb[m][a]
            out.append(f"| {m} | {a} | {row(v)} | {f(v.get('p_holm'), 4)} |")
        out.append(f"| {m} | top readings | {cb[m]['readings_top'][:8]} | distinct {cb[m]['n_distinct']} | | | | | |")
    out.append(f"\nPositive control: {cb['positive_control']}\n\nComposite readings: {cb['composite_readings']}")
    nm = C.load("number_match.json")
    out.append(f"\n## 93c opener number vs counted property ({nm['n_comparisons']} comparisons); verdict: **{nm['verdict']}**\n\nHolm-significant: {nm['n_holm_sig']}; random-book flag rate {nm['random_book_flag_rate']}; positive controls {nm['positive_control']}\n\nSmallest p:\n\n| pair | stat | obs | null mean | sd | z | ratio | p | Holm p |\n|---|---|---|---|---|---|---|---|---|")
    items = [(a, s, v[s]) for a, v in nm["tests"].items() if not v.get("skipped") for s in ("exact", "spearman")]
    for a, s, v in sorted(items, key=lambda x: x[2]["p"])[:12]:
        out.append(f"| {a} | {s} | {row(v)} | {f(v.get('p_holm'), 4)} |")
    ns = C.load("number_signatures.json")
    out.append(f"\n## 93d signatures ({ns['n_comparisons']} comparisons); verdict: **{ns['verdict']}**\n\nslot-independence p {ns['slot_independence_p']}; non-specific {ns['non_specific']}\n\n| mapping | signature | obs | null mean | sd | z | ratio | p | Holm p |\n|---|---|---|---|---|---|---|---|---|")
    for m in ("M1", "M2", "M3"):
        for s in ("S1", "S2", "S5", "S4a", "S4b"):
            if s in ns[m]:
                v = ns[m][s]
                out.append(f"| {m} | {s} | {row(v)} | {f(v.get('p_holm'), 4)} |")
    out.append("\nControl detection rates (share of 200 simulations with p < 0.05):\n\n| control | S1 | S2 | S5 | S4a | S4b |\n|---|---|---|---|---|---|")
    for k_, v in ns["controls"].items():
        out.append(f"| {k_} | " + " | ".join(f(v.get(s), 2) for s in ("S1", "S2", "S5", "S4a", "S4b")) + " |")
    nw = C.load("number_word.json")
    out.append(f"\n## 93e version B, opener word ({nw['n_comparisons']} comparisons); verdict: **{nw['verdict']}**\n\n| test | obs | null mean | sd | z | ratio | p | Holm p |\n|---|---|---|---|---|---|---|---|")
    for a, v in nw.items():
        if isinstance(v, dict) and "p_holm" in v:
            out.append(f"| {a} | {row(v)} | {f(v.get('p_holm'), 4)} |")
    out.append(f"\nAmount-list reference: {nw['amount_list_reference']}\n\nText controls (B-S5a hapax, B-S5b top-5; obs, z, p):")
    for a, v in nw["text_controls"].items():
        out.append(f"- {a}: hapax {f(v['B_S5a']['obs'])} z {f(v['B_S5a']['z'], 1)} p {f(v['B_S5a']['p'], 3)}; top5 {f(v['B_S5b']['obs'])} z {f(v['B_S5b']['z'], 1)} p {f(v['B_S5b']['p'], 3)}")
    fa = C.load("families.json")
    out.append(f"\n## Multiplicity\n\nTotal comparisons {fa['n_total']}: {fa['n_by_family']}\n\n"
               f"Gated out (labels failed kappa): families {fa['gated_out_families']}; 93c pairs {len(fa['gated_out_93c'])}\n\n"
               f"Gated-in comparisons {fa['n_gated_in']}\n\nHolm within family: {fa['sig_family']}\n\n"
               f"Holm over all {fa['n_total']}: {fa['sig_overall']}\n\nHolm over the {fa['n_gated_in']} gated-in: {fa['sig_gated_in']}")
    (C.RES / "tables.md").write_text("\n".join(out) + "\n")
    print("ok")


if __name__ == "__main__":
    main()
