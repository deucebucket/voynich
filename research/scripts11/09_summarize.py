#!/usr/bin/env python3
"""Raw runs -> results11/ladder_summary.json, order_fit_summary.json, unit_fit_summary.json,
verdict.json, and markdown tables (results11/tables.md).  Applies the pre-registered rules
(results11/preregistration.json) mechanically."""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from rolecons import blind, templates
from rolecons.metrics import summarize
from rolecons.paths import RESULTS

MODELS = {"blind": "m1", "own": "acc", "blind+rep": "m1", "own+rep": "acc"}
md = []


def gain_test(par, sent):
    g = par["mean"] - sent["mean"]
    s = float(np.sqrt((par["sd"] ** 2 + sent["sd"] ** 2) / 2))
    return {"gain": g, "pooled_sd": s, "ratio": g / s if s > 0 else float("inf"), "present": bool(g > 3 * s)}


def ladder(raw_name="ladder_raw.json", out_name="ladder_summary.json", models=MODELS, title="Regime P"):
    raw = json.load(open(RESULTS / raw_name))
    langs = sorted({r["lang"] for r in raw["records"]}, key=lambda n: [r["lang"] for r in raw["records"]].index(n))
    out = {"n_seeds": raw["n_seeds"], "baselines": raw.get("baselines", {}), "languages": {}}
    for lang in langs:
        L = {}
        for model, metric in models.items():
            M = {}
            for cond in ("real", "shuffled"):
                recs = [r for r in raw["records"] if r["lang"] == lang and r["cond"] == cond]
                C = {}
                for ctx in blind.CONTEXTS:
                    runs = [r["runs"][f"{model}|{ctx}"] for r in recs if f"{model}|{ctx}" in r["runs"]]
                    if not runs:
                        continue
                    cell = {}
                    for subset in ("all", "rep_in_par", "once_in_par", "hapax"):
                        key = metric if subset == "all" or metric == "acc" else "m1_global"
                        cell[subset] = {"acc": summarize([x[subset][key] for x in runs]),
                                        "v": summarize([x[subset]["v"] for x in runs]),
                                        "ent": summarize([x[subset]["ent"] for x in runs]),
                                        "cent": summarize([x[subset]["cent"] for x in runs])}
                    if "kappa_cross_par" in runs[0]:
                        cell["kappa"] = summarize([x["kappa_cross_par"] for x in runs])
                    if "logp" in runs[0]:
                        cell["logp"] = summarize([x["logp"] for x in runs])
                    C[ctx] = cell
                M[cond] = C
            if not M["real"]:
                continue
            T = {c: gain_test(M[c]["par"]["all"]["acc"], M[c]["sent"]["all"]["acc"]) for c in M if M[c]}
            if "shuffled" in T:
                s = float(np.sqrt((T["real"]["pooled_sd"] ** 2 + T["shuffled"]["pooled_sd"] ** 2) / 2))
                d = T["real"]["gain"] - T["shuffled"]["gain"]
                T["real_minus_shuffled"] = {"diff": d, "pooled_sd": s, "exceeds_3sd": bool(d > 3 * s)}
                T["pass_i_ii_iii"] = bool(T["real"]["present"] and not T["shuffled"]["present"] and d > 3 * s)
            for subset in ("rep_in_par", "once_in_par", "hapax"):
                T[f"gain_{subset}"] = gain_test(M["real"]["par"][subset]["acc"], M["real"]["sent"][subset]["acc"])
            if "kappa" in M["real"]["par"]:
                T["kappa_gain"] = {c: gain_test(M[c]["par"]["kappa"], M[c]["sent"]["kappa"]) for c in M if M[c]}
            M["tests"] = T
            L[model] = M
        out["languages"][lang] = L
    json.dump(out, open(RESULTS / out_name, "w"), indent=1)
    f = lambda s: f"{s['mean']:.3f}±{s['sd']:.3f}"
    for model, metric in models.items():
        if not any(model in L for L in out["languages"].values()):
            continue
        md.append(f"\n### {title}, model `{model}`: {'many-to-one accuracy' if metric == 'm1' else 'accuracy (named slots)'} by context, {raw['n_seeds']} seeds\n")
        md.append("| language | text | sentence | paragraph | document | corpus | par − sent | ÷ sd | gain present |")
        md.append("|---|---|---|---|---|---|---|---|---|")
        for lang, L in out["languages"].items():
            if model not in L:
                continue
            for cond in ("real", "shuffled"):
                C = L[model][cond]
                if not C:
                    continue
                t = L[model]["tests"][cond]
                md.append(f"| {lang} | {cond} | " + " | ".join(f(C[c]["all"]["acc"]) if c in C else "" for c in blind.CONTEXTS)
                          + f" | {t['gain']:+.3f} | {t['ratio']:.1f} | {'yes' if t['present'] else 'no'} |")
    return out


def table_split(out, model, title):
    f = lambda s: f"{s['mean']:.3f}"
    md.append(f"\n### {title}: `{model}`, real text, accuracy sentence → paragraph → corpus by kind of token; posterior entropy (bits/token)\n")
    md.append("| language | repeated in paragraph | once in paragraph | hapax | gain repeated (÷sd) | gain once (÷sd) | entropy sent → par → corpus | V-measure sent → par → corpus |")
    md.append("|---|---|---|---|---|---|---|---|")
    for lang, L in out["languages"].items():
        if model not in L:
            continue
        C, T = L[model]["real"], L[model]["tests"]
        tri = lambda sub, k="acc": " → ".join(f(C[c][sub][k]) for c in ("sent", "par", "corpus"))
        md.append(f"| {lang} | {tri('rep_in_par')} | {tri('once_in_par')} | {tri('hapax')} | {T['gain_rep_in_par']['gain']:+.3f} ({T['gain_rep_in_par']['ratio']:.1f}) | "
                  f"{T['gain_once_in_par']['gain']:+.3f} ({T['gain_once_in_par']['ratio']:.1f}) | {tri('all', 'ent')} | {tri('all', 'v')} |")


def order_fit():
    p = RESULTS / "order_fit_raw.json"
    if not p.exists():
        return None
    raw = json.load(open(p))
    build = json.load(open(RESULTS / "build_log.json"))
    out = {}
    md.append("\n### Word-order template fit: held-out bits/token gained over a unigram model (blinded text)\n")
    md.append("| language | measured order (gold trees) | text | SVO | SOV | VSO | free (learned) | own gold flow | best template | margin ÷ sd | recovered |")
    md.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for lang in dict.fromkeys(r["lang"] for r in raw["records"]):
        out[lang] = {}
        dom = build[lang]["gold_order"]["dominant_order"]
        share = build[lang]["gold_order"]["svo_orders"].get(dom, 0)
        for cond in ("real", "shuffled"):
            S = {fl: summarize([r["gain_bits"] for r in raw["records"] if r["lang"] == lang and r["cond"] == cond and r["flow"] == fl])
                 for fl in ("SVO", "SOV", "VSO", "free", "own")}
            acc = {fl: summarize([r["named_acc_train"] for r in raw["records"] if r["lang"] == lang and r["cond"] == cond and r["flow"] == fl])
                   for fl in ("SVO", "SOV", "VSO", "own")}
            rank = sorted(("SVO", "SOV", "VSO"), key=lambda k: -S[k]["mean"])
            sd = float(np.sqrt((S[rank[0]]["sd"] ** 2 + S[rank[1]]["sd"] ** 2) / 2))
            margin = S[rank[0]]["mean"] - S[rank[1]]["mean"]
            rec = (rank[0] == dom and margin > 3 * sd) if (dom in templates.POOLS and share >= 0.5) else None
            out[lang][cond] = {"gain_bits": S, "named_acc_train": acc, "best_template": rank[0], "margin": margin,
                               "margin_over_sd": margin / sd if sd else None, "measured_order": dom,
                               "measured_share": share, "recovered": rec}
            md.append(f"| {lang} | {dom} {share:.0%} | {cond} | " + " | ".join(f"{S[k]['mean']:+.3f}±{S[k]['sd']:.3f}" for k in ("SVO", "SOV", "VSO", "free", "own"))
                      + f" | {rank[0]} | {margin / sd if sd else 0:.1f} | {'n/a (mixed order)' if rec is None else 'yes' if rec else 'NO'} |")
    json.dump(out, open(RESULTS / "order_fit_summary.json", "w"), indent=1)
    return out


def unit_fit():
    p = RESULTS / "unit_fit_raw.json"
    if not p.exists():
        return None
    raw = json.load(open(p))
    out = {}
    md.append("\n### Unit fit: held-out bits/token gained, by what is treated as the 'sentence'\n")
    md.append("| language | text | true sentence | pseudo-line | paragraph | sentence − pseudo-line | ÷ sd | passes |")
    md.append("|---|---|---|---|---|---|---|---|")
    for lang in dict.fromkeys(r["lang"] for r in raw["records"]):
        out[lang] = {}
        for cond in ("real", "shuffled"):
            S = {u: summarize([r["gain_bits"] for r in raw["records"] if r["lang"] == lang and r["cond"] == cond and r["unit"] == u])
                 for u in ("sent", "pseudo", "par")}
            t = gain_test(S["sent"], S["pseudo"])
            out[lang][cond] = {"gain_bits": S, "sent_minus_pseudo": t}
            md.append(f"| {lang} | {cond} | " + " | ".join(f"{S[u]['mean']:+.3f}±{S[u]['sd']:.3f}" for u in ("sent", "pseudo", "par"))
                      + f" | {t['gain']:+.3f} | {t['ratio']:.1f} | {'yes' if t['present'] else 'no'} |")
    json.dump(out, open(RESULTS / "unit_fit_summary.json", "w"), indent=1)
    return out


if __name__ == "__main__":
    lad = ladder()
    for m in ("blind", "own"):
        table_split(lad, m, "Regime P")
    md.append("\n### Baselines on the eval documents\n")
    md.append("| language | majority slot | frequency-only M-1 | frequency-only named acc | random-by-type M-1 | random-by-token M-1 | random named acc |")
    md.append("|---|---|---|---|---|---|---|")
    for lang, b in lad["baselines"].items():
        md.append(f"| {lang} | {b['majority']:.3f} | {b['freq_m1']:.3f} | {b['freq_named_acc']:.3f} | {b['random_type_m1']['mean']:.3f}±{b['random_type_m1']['sd']:.3f} | "
                  f"{b['random_token_m1']['mean']:.3f}±{b['random_token_m1']['sd']:.3f} | {b['random_token_named_acc']['mean']:.3f} |")
    joint = None
    if (RESULTS / "joint_raw.json").exists():
        joint = ladder("joint_raw.json", "joint_summary.json", {"joint": "m1"}, "Regime U (joint)")
    of, uf = order_fit(), unit_fit()
    prim = {"Latin": "la_proiel", "Italian": "it_isdt"}
    verdict = {"primary_treebanks": prim, "models": {}}
    for model in MODELS:
        v = {}
        for k, lang in prim.items():
            T = lad["languages"][lang][model]["tests"]
            b = lad["baselines"][lang]
            par = lad["languages"][lang][model]["real"]["par"]["all"]["acc"]["mean"]
            bar = b["freq_m1"] if MODELS[model] == "m1" else max(b["freq_named_acc"], b["majority"])
            v[lang] = {"i_gain_present_real": T["real"]["present"], "ii_gain_absent_shuffled": not T["shuffled"]["present"],
                       "iii_real_exceeds_shuffled": T["real_minus_shuffled"]["exceeds_3sd"], "pass": T["pass_i_ii_iii"],
                       "gain": T["real"]["gain"], "gain_over_sd": T["real"]["ratio"], "shuffled_gain": T["shuffled"]["gain"],
                       "paragraph_accuracy": par, "frequency_bar": bar, "beats_frequency_bar": bool(par > bar),
                       "repeated_gain_larger_than_once": bool(T["gain_rep_in_par"]["gain"] > T["gain_once_in_par"]["gain"])}
        v["hypothesis_pass"] = bool(all(x["pass"] for x in v.values()))
        v["useful"] = bool(all(x["beats_frequency_bar"] for k, x in v.items() if isinstance(x, dict)))
        verdict["models"][model] = v
    verdict["phase4_gate_open"] = bool(verdict["models"]["blind"]["hypothesis_pass"] or verdict["models"]["own"]["hypothesis_pass"])
    verdict["phase4_regimes"] = [m for m in ("blind", "own") if verdict["models"][m]["hypothesis_pass"]]
    json.dump(verdict, open(RESULTS / "verdict.json", "w"), indent=1)
    open(RESULTS / "tables.md", "w").write("\n".join(md) + "\n")
    print(json.dumps(verdict, indent=1))
