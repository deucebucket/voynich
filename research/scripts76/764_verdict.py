#!/usr/bin/env python3
"""Round 76 tables and verdict (prereg scripts76/PREREG76_T9_SQUEEZE.md).
Reads results76/calibration.json, sweep.jsonl, linegrammar.json (if present).
Writes results76/verdict.json and results76/tables.md."""
import sys, json, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common76 as C  # noqa: E402

M = C.METRICS
F = {"h2": "{:.3f}", "wl": "{:.2f}", "ttr": "{:.3f}", "hapax": "{:.3f}", "dbl": "{:.2f}", "F1": "{:.3f}", "edge": "{:.3f}"}


def fm(m, v):
    return F.get(m, "{:.3f}").format(v)


def zs(v):
    return f"{v:+.1f}" if v == v else "nan"


def main():
    cal = json.load(open(C.RES / "calibration.json"))
    sweep = [json.loads(l) for l in open(C.RES / "sweep.jsonl")]
    lgp = C.RES / "linegrammar.json"
    lg = json.load(open(lgp)) if lgp.exists() else None
    T = []
    out = {}
    V, sd, own = cal["voynich"], cal["sd"], cal["own_half"]

    T.append("## Instrument checks\n")
    T.append(f"- Vectorised F1 equals lm44.KN (Voynich, Bede, Dante; folds 0, 5): **{cal['f1_vectorised_exact']}**")
    T.append(f"- Fast metrics equal lib10 (h2, windowed ttr/hapax, line doubling): **{cal['lib10_exact']}**")
    T.append(f"- Encrypted Bede equals plain Bede on all 7 metrics: **{cal['pipeline_check_enc_equals_plain']}**")
    d = cal["instrument_check_dbl_shuffle"]
    T.append(f"- Doubling detects word order (shuffled Voynich EVAL dbl z <= -3): z {d['z']:+.2f}, **{'pass' if d['pass'] else 'FAIL'}**\n")

    T.append("## Voynich halves, yardstick and self-ceiling\n")
    T.append(f"Tokens FIT {cal['split']['n_tokens']['fit']}, EVAL {cal['split']['n_tokens']['eval']}; pages {cal['split']['n_pages']['fit']} / {cal['split']['n_pages']['eval']}.\n")
    T.append("| metric | Voynich FIT | Voynich EVAL | s_m EVAL | own-half z | match allowance |\n|---|---|---|---|---|---|")
    for m in M:
        T.append(f"| {m} | {fm(m, V['fit'][m])} | {fm(m, V['eval'][m])} | {sd['eval'][m]:.4f} | {zs(own['z'][m])} | {max(2, abs(own['z'][m])):.2f} |")
    T.append(f"\nOwn-half joint distance J_own = **{own['J']:.2f}**.\n")

    T.append("## Controls as candidates (EVAL half)\n")
    T.append("| control | " + " | ".join(M) + " | J |\n|---|" + "---|" * (len(M) + 1))
    for nm, r in cal["controls"].items():
        T.append(f"| {nm} | " + " | ".join(f"{fm(m, r['eval']['metrics'][m])} ({zs(r['eval']['z'][m])})" for m in M) + f" | {r['eval']['J']:.2f} |")
    T.append("\nCells: value (z against Voynich EVAL).\n")

    def by(target, lang=None, var=None):
        rs = [r for r in sweep if r["job"][0] == target and (lang is None or r["job"][1] == lang) and (var is None or r["job"][2] == var)]
        return sorted(rs, key=lambda r: r["job"][3])

    def summarize(target, lang, var):
        rs = by(target, lang, var)
        if not rs:
            return None
        best = min(rs, key=lambda r: r["families"]["c"]["selected"]["J_fit"])
        fam = best["families"]
        c, b, a = fam["c"]["selected"], fam["b"]["selected"], fam["a"]
        guard = c["J_eval"] < b["J_eval"]
        rep = c if guard else b
        ae = np.array(a["J_eval_all"])
        own_t = cal["targets"][target]["own_z"]
        match = {m: bool(abs(rep["z_eval"][m]) <= max(2, abs(own_t[m]))) for m in M}
        heldK = min(rs, key=lambda r: r["families"]["c"]["selected"]["J_eval"])["job"][3]
        return {"K": best["job"][3], "K_heldout_argmin": heldK, "family": "c" if guard else "b", "guard_pass": bool(guard),
                "c": c, "b": b, "rep": rep, "match": match,
                "a_null": {"median": float(np.median(ae)), "min": float(ae.min()), "mean": float(ae.mean()), "sd": float(ae.std(ddof=1)),
                           "n_below_c": int((ae < c["J_eval"]).sum()), "z_c": float((c["J_eval"] - ae.mean()) / ae.std(ddof=1))},
                "perK": [{"K": r["job"][3], "a_sel_Jeval": r["families"]["a"]["selected"]["J_eval"], "a_med_Jeval": r["families"]["a"]["J_eval_median"],
                          "b_sel_Jeval": r["families"]["b"]["selected"]["J_eval"], "c_Jfit": r["families"]["c"]["selected"]["J_fit"],
                          "c_Jeval": r["families"]["c"]["selected"]["J_eval"], "c_eval": r["families"]["c"]["selected"]["eval"],
                          "c_groups": r["families"]["c"]["selected"]["groups"]} for r in rs]}

    def category(s):
        mt = s["match"]
        if all(mt[m] for m in C.VERDICT5):
            return "matches the profile"
        if all(mt[m] for m in C.TRIANGLE):
            return "triangle only (fails " + ", ".join(m for m in ("dbl", "F1") if not mt[m]) + ")"
        return "fails the triangle (" + ", ".join(m for m in C.TRIANGLE if not mt[m]) + ")"

    # positive control
    pc = summarize("pc_caesar9", "latin", "plain")
    if pc:
        pc_pass = pc["K"] in (8, 9, 10) and all(pc["match"][m] for m in C.VERDICT5)
        out["positive_control"] = {"K": pc["K"], "K_heldout_argmin": pc["K_heldout_argmin"], "family": pc["family"],
                                   "match": pc["match"], "z_eval": pc["rep"]["z_eval"], "J_eval": pc["rep"]["J_eval"],
                                   "K_ok": pc["K"] in (8, 9, 10), "strong": pc["K"] == 9, "pass": pc_pass,
                                   "true_groups": cal["pc_partition"]["groups"], "found_groups": pc["rep"]["groups"]}
        T.append("## Positive control: known 9-key squeeze of Caesar, searched with Bede\n")
        T.append("| K | (a) sel J_eval | (a) median | (b) sel J_eval | (c) J_fit | (c) J_eval |\n|---|---|---|---|---|---|")
        for p in pc["perK"]:
            T.append(f"| {p['K']} | {p['a_sel_Jeval']:.2f} | {p['a_med_Jeval']:.2f} | {p['b_sel_Jeval']:.2f} | {p['c_Jfit']:.2f} | {p['c_Jeval']:.2f} |")
        T.append(f"\nFIT-selected K = **{pc['K']}** (held-out argmin K = {pc['K_heldout_argmin']}); reported family ({pc['family']}).")
        T.append("| metric | target EVAL | squeeze EVAL | z | target own z | matched |\n|---|---|---|---|---|---|")
        tg = cal["targets"]["pc_caesar9"]
        for m in M:
            T.append(f"| {m} | {fm(m, tg['metrics']['eval'][m])} | {fm(m, pc['rep']['eval'][m])} | {zs(pc['rep']['z_eval'][m])} | {zs(tg['own_z'][m])} | {'yes' if pc['match'][m] else 'no'} |")
        T.append(f"\nPositive control **{'PASS' if pc_pass else 'FAIL'}** (K in 8-10: {out['positive_control']['K_ok']}; five verdict metrics matched: {all(pc['match'][m] for m in C.VERDICT5)}). Held-out J {pc['rep']['J_eval']:.2f} vs Voynich J_own {own['J']:.2f}.\n")

    # main
    T.append("## Voynich: best setting per language x variant (held-out)\n")
    T.append("| language | variant | best K (FIT) | K argmin held-out | family | " + " | ".join(M) + " | J_eval | (b) J_eval | (a) null median / min | c below a-null | category |")
    T.append("|---|---|---|---|---|" + "---|" * len(M) + "---|---|---|---|---|")
    main_rows = {}
    for lang in ("latin", "italian"):
        for var in C.VARIANTS:
            s = summarize("voynich", lang, var)
            if not s:
                continue
            s["category"] = category(s)
            main_rows[f"{lang}|{var}"] = s
            r = s["rep"]
            T.append(f"| {lang} | {var} | {s['K']} | {s['K_heldout_argmin']} | {s['family']}{'' if s['guard_pass'] else ' (guard failed)'} | "
                     + " | ".join(f"{fm(m, r['eval'][m])} ({zs(r['z_eval'][m])}){'*' if s['match'][m] else ''}" for m in M)
                     + f" | {r['J_eval']:.2f} | {s['b']['J_eval']:.2f} | {s['a_null']['median']:.2f} / {s['a_null']['min']:.2f} | {s['a_null']['n_below_c']}/30 | {s['category']} |")
    T.append("\nCells: held-out value (z against Voynich EVAL); * = within max(2, own-half |z|). Voynich EVAL: " + ", ".join(f"{m} {fm(m, V['eval'][m])}" for m in M) + ".\n")

    T.append("### Partitions of the best settings\n")
    for k, s in main_rows.items():
        T.append(f"- {k}, K={s['K']} ({s['family']}): {' / '.join(s['rep']['groups'])}")
    T.append("")

    T.append("## Voynich: per K, (c) optimized held-out values\n")
    for k, s in main_rows.items():
        T.append(f"### {k}\n")
        T.append("| K | (a) sel J_eval | (a) median | (b) sel J_eval | (c) J_fit | (c) J_eval | h2 | wl | ttr | dbl | F1 | edge |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
        for p in s["perK"]:
            e = p["c_eval"]
            T.append(f"| {p['K']} | {p['a_sel_Jeval']:.2f} | {p['a_med_Jeval']:.2f} | {p['b_sel_Jeval']:.2f} | {p['c_Jfit']:.2f} | {p['c_Jeval']:.2f} | "
                     + " | ".join(fm(m, e[m]) for m in ("h2", "wl", "ttr", "dbl", "F1", "edge")) + " |")
        T.append("")

    # best achievable per metric over every evaluated partition (held-out)
    T.append("## Closest held-out value per metric over every evaluated partition (Voynich target)\n")
    T.append("All (a), (b), (c) partitions, every K, variant and language; each metric on its own (a partition close on one metric may be far on others).\n")
    T.append("| metric | Voynich EVAL | min abs z | value | setting | allowance |\n|---|---|---|---|---|---|")
    best_pm = {}
    n_tri = n_five = n_all = 0
    for r in by("voynich"):
        for fam in ("a", "b", "c"):
            zl = r["families"][fam]["z_eval_all"] if fam != "c" else [r["families"]["c"]["selected"]["z_eval"]]
            for i, z in enumerate(zl):
                n_all += 1
                mt = {m: abs(z[m]) <= max(2, abs(own["z"][m])) for m in M}
                n_tri += all(mt[m] for m in C.TRIANGLE)
                n_five += all(mt[m] for m in C.VERDICT5)
                for m in M:
                    if m not in best_pm or abs(z[m]) < abs(best_pm[m][0]):
                        best_pm[m] = (z[m], f"{r['job'][1]} {r['job'][2]} K={r['job'][3]} ({fam})")
    for m in M:
        z, where = best_pm[m]
        T.append(f"| {m} | {fm(m, V['eval'][m])} | {abs(z):.1f} | {fm(m, V['eval'][m] + z * sd['eval'][m])} | {where} | {max(2, abs(own['z'][m])):.2f} |")
    T.append(f"\nPartitions evaluated: {n_all}; matching the triangle (h2, wl, ttr) on held-out: **{n_tri}**; matching all five verdict metrics: **{n_five}**.\n")
    out["any_partition"] = {"n": n_all, "n_triangle": n_tri, "n_five": n_five,
                            "closest": {m: {"abs_z": abs(best_pm[m][0]), "where": best_pm[m][1]} for m in M}}

    # negatives
    T.append("## Negative targets (plain Bede search, same rules)\n")
    T.append("| target | best K (FIT) | " + " | ".join(M) + " | J_eval | target own J | category |\n|---|---|" + "---|" * len(M) + "---|---|---|")
    neg = {}
    for tname in ("n1_shuffled", "n2_timm"):
        s = summarize(tname, "latin", "plain")
        if not s:
            continue
        s["category"] = category(s)
        neg[tname] = s
        r = s["rep"]
        T.append(f"| {tname} | {s['K']} | " + " | ".join(f"{fm(m, r['eval'][m])} ({zs(r['z_eval'][m])}){'*' if s['match'][m] else ''}" for m in M)
                 + f" | {r['J_eval']:.2f} | {cal['targets'][tname]['own_J']:.2f} | {s['category']} |")
    T.append("")

    # line grammar
    if lg:
        T.append("## Best settings through the round-53 line grammar (LG_abbr rules, closed lines; EVAL half)\n")
        keys = list(lg["voynich"]["eval"])
        T.append("| metric | Voynich EVAL | s | own z | " + " | ".join(lg["results"]) + " |\n|---|---|---|---|" + "---|" * len(lg["results"]))
        for k in keys:
            row = f"| {k} | {lg['voynich']['eval'][k]:.3f} | {lg['sd_eval'][k]:.3f} | {zs(lg['own_z'][k])} | "
            row += " | ".join(f"{d['mean'][k]:.3f} ({zs(d['z'][k])}){'*' if d['matched'][k] else ''} [{zs(d['z_no_grammar'][k])}]" for d in lg["results"].values())
            T.append(row + " |")
        T.append("\nCells: mean over 10 seeds (z against Voynich EVAL) [z of the squeezed text on the EVAL skeleton before the line grammar]; * = within max(2, own |z|).\n")
        out["linegrammar"] = {k: {"matched": d["matched"], "z": d["z"]} for k, d in lg["results"].items()}

    # verdict
    pc_ok = out.get("positive_control", {}).get("pass", False)
    cats = {k: s["category"] for k, s in main_rows.items()}
    rank = lambda c: 0 if c.startswith("matches") else (1 if c.startswith("triangle") else 2)
    bestc = min(cats.values(), key=rank) if cats else "none"
    if not pc_ok:
        verdict = "inconclusive as a positive test (positive control failed); best category reached: " + bestc
    else:
        verdict = bestc
    spec = None
    if bestc.startswith("matches"):
        spec = any(n["category"].startswith("matches") for n in neg.values())
    out.update({"categories": cats, "best_category": bestc, "positive_control_pass": pc_ok, "verdict": verdict,
                "not_specific": spec,
                "main": {k: {kk: s[kk] for kk in ("K", "K_heldout_argmin", "family", "guard_pass", "match", "a_null", "category")}
                         | {"z_eval": s["rep"]["z_eval"], "eval": s["rep"]["eval"], "J_eval": s["rep"]["J_eval"], "groups": s["rep"]["groups"],
                            "b_J_eval": s["b"]["J_eval"], "c_J_eval": s["c"]["J_eval"]} for k, s in main_rows.items()},
                "negatives": {k: {"K": s["K"], "match": s["match"], "z_eval": s["rep"]["z_eval"], "J_eval": s["rep"]["J_eval"], "category": s["category"]} for k, s in neg.items()}})
    T.insert(0, f"# Round 76 tables\n\n**Verdict: {verdict}.**\n")
    C.jdump(out, C.RES / "verdict.json")
    open(C.RES / "tables.md", "w").write("\n".join(T) + "\n")
    print("\n".join(T))


if __name__ == "__main__":
    main()
