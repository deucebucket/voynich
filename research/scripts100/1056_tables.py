"""Round 100: markdown tables for the report from results100/derived/*.json -> results100/derived/tables.md."""
import json
import lib100d as D

O = D.OUT
DATE = {"goth_tex": "modern faces after 15th-c. models", "goth_frak": "modern faces, later tradition", "cappelli": "drawn 1901 after 14th-15th c. MSS",
        "alch_pre": "pre-1450 (Marc. gr. 299, 10th-11th c.)", "alch_later": "later (BnF gr. 2327, 1478)",
        "alch_uni": "post-period form (1620-1720 tables)", "planet_apoth": "modern renderings, undated", "latin_min": "modern font",
        "roman_num": "mixed", "marks_pre": "pre-1450 (deed/seal year)", "marks_later": "later (deed/seal year >= 1450)",
        "masons_pre": "pre-1450 (Rziha style period)", "masons_later": "later (Renaissance)", "runes": "Unicode", "latin_cap": "modern font",
        "greek_min": "modern font", "greek_cap": "modern font", "cipher_pre1450": "pre-1450 (1363-1379, Meister 1906)",
        "lavinde_k03": "pre-1450 (1379)"}


def f(x, n=1): return ("%%.%df" % n) % x


def main():
    fit = json.load(open(O / "fit.json")); L = []
    for fx in sorted(O.glob("fit_extra_*.json")): fit.update(json.load(open(fx)))
    L.append("### Source sets vs Voynich (lambda 20; gain in bits; pooled null B = 1000; coherent = null scripts)\n")
    L.append("| set | family | date of forms | k | gain | null mean (sd) | z | ratio | p | Holm p | coherent rank | coherent max | scrambled mean | grammar (rules used) | beats null |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    keys = [k for k in fit if k.startswith("set|")]
    import importlib.util
    spec = importlib.util.spec_from_file_location("f1053", D.BASE / "scripts100/1053_fit.py"); F = importlib.util.module_from_spec(spec); spec.loader.exec_module(F)
    order = F.PRIMARY + F.SECONDARY + F.EXTRA + ["bastarda_ljs174", "cappelli_verified"]
    for s in order:
        k = "set|" + s
        if k not in fit: continue
        r = fit[k]; fam = "primary" if s in F.PRIMARY else ("secondary" if s in F.SECONDARY else "addendum")
        scr = sum(r["scrambled"].values()) / len(r["scrambled"])
        gram = ", ".join("%s x%d" % (a, b) for a, b in sorted(r["describe"]["rule_use"].items(), key=lambda x: -x[1]))
        L.append("| %s | %s | %s | %d | %s | %s (%s) | %s | %s | %s | %s | %d/%d | %s | %s | %s | %s |" % (
            s, fam, DATE.get(s, ""), r["k"], f(r["obs"][0]), f(r["null_mean"][0]), f(r["null_sd"][0]), f(r["z"][0], 2), f(r["ratio"], 3),
            f(r["p"][0], 3), f(r["holm_p"], 3) if "holm_p" in r else "-", r["coherent_rank"], r["n_coherent"] + 1, f(r["coherent_max"]),
            f(scr), gram, ("yes" if r.get("beats_null") else "no") if fam == "primary" else "-"))
    L.append("\n### Sensitivity (lambda 10 / 40) and X / Y rule contributions (bits; exploratory)\n")
    L.append("| set | gain l10 | p l10 | gain l40 | p l40 | X contribution | p (X) | Y contribution | p (Y) |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for s in order:
        k = "set|" + s
        if k not in fit: continue
        r = fit[k]
        L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (s, f(r["obs"][1]), f(r["p"][1], 3), f(r["obs"][2]), f(r["p"][2], 3),
                                                                   f(r["obs"][3], 2), f(r["p"][3], 3), f(r["obs"][4], 2), f(r["p"][4], 3)))
    L.append("\n### Positive controls\n")
    L.append("| control | target | source | gain | null mean | z | p | coherent rank | grammar recovered | true rules | full recall | modification recall | pass |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for k in sorted(x for x in fit if x.startswith("pc1|")):
        r = fit[k]; g = r["describe"]["grammar"]; tr = r["truth"]["rules"]
        full = sum(t in g for t in tr) / 3; mod = sum(any(x.split("|")[-1] == t.split("|")[1] for x in g) for t in tr) / 3
        ok = r["p"][0] < 0.01 and r["above_all_coherent"]
        L.append("| PC1 seed %s | synthetic cipher (Noto Sans a-z edited) | Latin a-z (Liberation Serif) | %s | %s | %s | %s | %d/%d | %s | %s | %.2f | %.2f | %s |" % (
            k[4:], f(r["obs"][0]), f(r["null_mean"][0]), f(r["z"][0], 2), f(r["p"][0], 3), r["coherent_rank"], r["n_coherent"] + 1,
            ", ".join(g), ", ".join(tr), full, mod, "yes" if ok else "no"))
    for k in sorted(x for x in fit if x.startswith("pc2|")):
        r = fit[k]; ok = r["p"][0] < 0.01 and r["above_all_coherent"]
        L.append("| PC2 | Cherokee (40) | %s | %s | %s | %s | %s | %d/%d | %s | - | - | - | %s |" % (
            k[4:], f(r["obs"][0]), f(r["null_mean"][0]), f(r["z"][0], 2), f(r["p"][0], 3), r["coherent_rank"], r["n_coherent"] + 1,
            ", ".join(r["describe"]["grammar"]), ("yes" if ok else "no") if k.endswith("latin_cap") else "reported"))
    L.append("\n### Negative controls and calibration\n")
    L.append("| target | source | gain | null mean | z | p (B = 200) | coherent rank |")
    L.append("|---|---|---|---|---|---|---|")
    for k in sorted(x for x in fit if x.startswith("neg|")):
        r = fit[k]
        L.append("| %s | Latin a-z (Noto Serif) | %s | %s | %s | %s | %d/%d |" % (k[4:], f(r["obs"][0]), f(r["null_mean"][0]), f(r["z"][0], 2), f(r["p"][0], 3), r["coherent_rank"], r["n_coherent"] + 1))
    cal = [(k[4:], fit[k]["p"][0], fit[k]["z"][0]) for k in fit if k.startswith("cal|")]
    L.append("\nCalibration (each null script as source vs the Voynich targets, scored against the rest of the pool, B = 200): %d of %d scripts at p < 0.05; lowest p: %s." % (
        sum(p < 0.05 for _, p, _ in cal), len(cal), ", ".join("%s %.3f" % (a, b) for a, b, _ in sorted(cal, key=lambda x: x[1])[:5])))
    try:
        g = json.load(open(O / "gallows_family.json"))
        L.append("\n### Gallows / k family (addendum, exploratory)\n")
        L.append("| set | gallows mean D | null mean | p | gallows-minus-rest contrast | null mean (sd) | p |")
        L.append("|---|---|---|---|---|---|---|")
        for s, r in g.items():
            L.append("| %s | %s | %s | %s | %s | %s (%s) | %s |" % (s, f(r["obs_gallows_meanD"], 3), f(r["null_gallows_meanD"], 3), f(r["p_gallows_meanD"], 3),
                                                             f(r["obs_contrast"], 3), f(r["null_contrast_mean"], 3), f(r["null_contrast_sd"], 3), f(r["p_contrast"], 3)))
    except FileNotFoundError: pass
    try:
        n = json.load(open(O / "lavinde_named.json"))
        L.append("\n### Named Lavinde pairings (addendum, exploratory; shape derivation candidates, not readings)\n")
        L.append("| pair | identity D | rot180 D | mirTB D | best rule | best D | null letters mean (sd) | p | rank among 332 cipher signs | percentile among random pairs |")
        L.append("|---|---|---|---|---|---|---|---|---|---|")
        for k, r in n.items():
            if k.startswith("_"): continue
            L.append("| %s | %s | %s | %s | %s | %s | %s (%s) | %s | %d | %s |" % (k, f(r["identity_D"], 3), f(r["rot180_none_D"], 3), f(r["mirTB_none_D"], 3), r["best_rule"], f(r["best_D"], 3),
                                                                  f(r["null_letters"]["mean"], 3), f(r["null_letters"]["sd"], 3), f(r["null_letters"]["p"], 3), r["rank_among_cipher_signs"], f(r["random_pairs"]["percentile_of_this_pair"], 1)))
    except FileNotFoundError: pass
    try:
        g = json.load(open(O / "date_gradient.json"))
        L.append("\n### Date gradient (addendum 2, exploratory): excess gain over the pooled null (B = 200), 95% CI by target bootstrap (Voynich, Latin)\n")
        tiers = list(g["tiers"]); tg = ["voy", "lat", "cherokee", "tgt_ethiopic", "tgt_thai", "tgt_tamil", "tgt_georgian", "tgt_armenian"]
        L.append("| target | " + " | ".join("%s (n=%d)" % (t_, g["tiers"][t_]) for t_ in tiers) + " |")
        L.append("|---|" + "---|" * len(tiers))
        for x in tg:
            cells = []
            for t_ in tiers:
                r = g["results"].get("%s|%s" % (x, t_))
                if not r: cells.append("-"); continue
                ci = " [%s, %s]" % (f(r["ci95"][0]), f(r["ci95"][1])) if r.get("ci95") else ""
                cells.append("%s%s (z %s)" % (f(r["excess"]), ci, f(r["z"], 1)))
            L.append("| %s | %s |" % (x, " | ".join(cells)))
    except FileNotFoundError: pass
    (O / "tables.md").write_text("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()
