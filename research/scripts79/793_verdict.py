#!/usr/bin/env python3
"""Round 79 verdict (prereg scripts79/PREREG79_ISOLATING_PROFILE.md): own-half calibration,
per-measure and overall profile distances, controls, decision rule.
results79/profile.json + results79/lines.json -> results79/verdict.json, results79/tables.md
"""
import sys, json, math, pathlib
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
RES = BASE / "results79"
MEAS = ["F1", "LEN", "TTR", "HAP", "H2IN", "EDGE", "SLOT"]
GROUP = {"pinyin_bible_num": "ISO", "pinyin_bible_marks": "ISO", "pinyin_bible_plain": "ISO",
         "pinyin_classical_num": "ISO", "jyutping_bible": "ISO", "viet_tone": "ISO", "viet_marks": "ISO",
         "viet_plain": "ISO", "thai_rtgs": "ISO", "burmese_rom": "ISO", "yoruba_tone": "TON",
         "yoruba_plain": "TON", "ewe": "TON", "turkish": "AGG", "finnish": "AGG", "latin_bede": "INF",
         "japanese_mora": "SYL"}
GROUPS = ["ISO", "TON", "AGG", "INF", "SYL"]


def js(p, q):
    p, q = np.asarray(p), np.asarray(q)
    m = (p + q) / 2
    def kl(a, b):
        nz = a > 0
        return float((a[nz] * np.log2(a[nz] / b[nz])).sum())
    return 0.5 * kl(p, m) + 0.5 * kl(q, m)


def raw(a, b, m):
    return js(a["LEN"], b["LEN"]) if m == "LEN" else abs(a[m] - b[m])


def main():
    P = json.load(open(RES / "profile.json"))
    C = P["corpora"]
    prof = {k: v["profile"] for k, v in C.items()}
    seeds = sorted({int(n[3:7]) for n in prof if n.startswith("V_s79")})
    own = [(prof[f"V_s{s}a"], prof[f"V_s{s}b"]) for s in seeds]
    halves = [prof[f"V_s{s}{h}"] for s in seeds for h in "ab"]
    own_raw = {m: np.array([raw(a, b, m) for a, b in own]) for m in MEAS}
    scale = {}
    dev = []
    for m in MEAS:
        s = float(np.median(own_raw[m]))
        if s <= 0:
            s2 = float(np.mean(own_raw[m]))
            dev.append(f"scale for {m}: own-pair median is 0, mean {s2:.4g} used")
            s = s2
        scale[m] = s

    def dvec(a, b):
        return {m: raw(a, b, m) / scale[m] for m in MEAS}

    def D(a, b, meas=MEAS, cap=None):
        d = dvec(a, b)
        return float(np.mean([min(d[m], cap) if cap else d[m] for m in meas]))

    own_d = {m: np.array([dvec(a, b)[m] for a, b in own]) for m in MEAS}
    own_D = np.array([D(a, b) for a, b in own])
    T95 = float(np.percentile(own_D, 95))
    pct95_m = {m: float(np.percentile(own_d[m], 95)) for m in MEAS}
    T_AB = D(prof["V_A"], prof["V_B"])
    T_12 = D(prof["V_first"], prof["V_second"])
    noTTR = [m for m in MEAS if m != "TTR"]
    own_D_cap = np.array([D(a, b, cap=10) for a, b in own])
    own_D_noTTR = np.array([D(a, b, noTTR) for a, b in own])

    def to_V(p):
        dm = {m: float(np.mean([dvec(p, h)[m] for h in halves])) for m in MEAS}
        return {"D": float(np.mean([D(p, h) for h in halves])),
                "D_cap10": float(np.mean([D(p, h, cap=10) for h in halves])),
                "D_noTTR": float(np.mean([D(p, h, noTTR) for h in halves])),
                "d": dm, "matched": {m: bool(dm[m] <= pct95_m[m]) for m in MEAS},
                "n_matched": int(sum(dm[m] <= pct95_m[m] for m in MEAS))}

    names = P["langs"] + P["controls"]
    rows = {n: to_V(prof[n]) for n in names}
    for n in names:
        rows[n]["group"] = GROUP.get(n, "CTRL")
        rows[n]["within_T95"] = rows[n]["D"] <= T95
    # groups
    langs = P["langs"]
    grp = {}
    for g in GROUPS:
        ds = sorted((rows[n]["D"], n) for n in langs if GROUP[n] == g)
        grp[g] = {"min_D": ds[0][0], "nearest": ds[0][1], "median_D": float(np.median([d for d, _ in ds])),
                  "n": len(ds)}
    nearest = min(langs, key=lambda n: rows[n]["D"])
    iso_pref = GROUP[nearest] == "ISO" and all(grp["ISO"]["median_D"] < grp[g]["median_D"] for g in GROUPS if g != "ISO")
    within = rows[nearest]["D"] <= T95
    per_meas = {}
    for m in MEAS:
        nm = min(langs, key=lambda n: rows[n]["d"][m])
        per_meas[m] = {"nearest": nm, "group": GROUP[nm], "d": rows[nm]["d"][m], "matched": rows[nm]["matched"][m],
                       "voynich_obs": prof["voynich"][m] if m != "LEN" else prof["voynich"]["mean_len"]}
    # robustness: nearest under capped / noTTR
    rob = {k: min(langs, key=lambda n: rows[n][k]) for k in ("D_cap10", "D_noTTR")}

    # ---- controls
    src, sub = prof["pinyin_bible_num"], prof["pinyin_sub"]
    pc1_eq = {m: (abs(src[m] - sub[m]) if m != "LEN" else js(src["LEN"], sub["LEN"])) for m in MEAS}
    pc1 = all(pc1_eq[m] <= 1e-9 for m in ["F1", "LEN", "TTR", "HAP", "H2IN", "EDGE"]) and pc1_eq["SLOT"] <= 0.02
    vb = prof["pinyin_verbose"]
    vb_d = sorted((D(vb, prof[n]), n) for n in langs if n != "pinyin_bible_num")
    pc2 = GROUP[vb_d[0][1]] == "ISO"
    pc3_f1 = src["F1"] >= 0.90
    pc3_slot_z = C["pinyin_bible_num"]["null_summary"]["SLOT"]["z"]
    pc3 = pc3_f1 and (pc3_slot_z >= 3 or not math.isfinite(pc3_slot_z) and src["SLOT"] > max(
        x["SLOT"] for x in C["pinyin_bible_num"]["null"]))
    neg1 = rows["voynich_shuffled"]["D"] <= T95
    vnull = []
    for x in C["voynich"]["null"]:
        p = dict(prof["voynich"])
        p.update({k: x[k] for k in ("F1", "H2IN", "EDGE", "SLOT")})
        vnull.append(float(np.mean([D(p, h) for h in halves])))
    neg2_n = int(sum(d > T95 for d in vnull))
    neg2 = neg2_n >= 28
    vf1z = C["voynich"]["null_summary"]["F1"]["z"]
    instrument_ok = pc1 and pc3 and neg1 and neg2 and vf1z >= 3

    rn = rows[nearest]
    if not instrument_ok:
        verdict = "inconclusive (instrument)"
    elif iso_pref and within:
        verdict = (f"Voynich's word-internal profile is within its own-half spread of a romanized isolating language "
                   f"(nearest: {nearest}, D {rn['D']:.2f} <= T95 {T95:.2f}). Profile-compatible; not identification.")
    elif iso_pref:
        verdict = (f"Of the language types tried, romanized isolating languages are nearest, but none is within Voynich's "
                   f"own-half spread (nearest {nearest}, D {rn['D']:.2f} = {rn['D'] / T95:.1f} x T95 {T95:.2f}).")
    else:
        verdict = (f"The isolating profile is not preferred over other language types on the combined measures "
                   f"(nearest: {nearest} in group {GROUP[nearest]}, D {rn['D']:.2f} = {rn['D'] / T95:.1f} x T95 {T95:.2f}).")

    # ---- deviation D1 (secondary, labelled): NEG1 as preregistered compares the shuffled sample (first
    # 11,000 tokens, contiguous, Currier-A heavy) with random page-mixed halves, so it tests sample
    # position, not shuffling.  Direct check: shuffled vs unshuffled sample of the same pages.
    neg1_direct = D(prof["voynich_shuffled"], prof["voynich"])
    rule_v = ("ISO preferred" if iso_pref else "ISO not preferred") + (", within T95" if within else ", outside T95")
    secondary = (f"[D1, not the preregistered verdict] Decision rule applied with NEG1 replaced by the direct check "
                 f"(D shuffled vs unshuffled same pages = {neg1_direct:.2f}): {rule_v}; nearest {nearest} ({GROUP[nearest]}), "
                 f"D {rn['D']:.2f} = {rn['D'] / T95:.1f} x T95 = {rn['D'] / T_AB:.1f} x T_AB (Currier A vs B, {T_AB:.2f}); "
                 f"group medians " + ", ".join(f"{g} {grp[g]['median_D']:.1f}" for g in GROUPS) + ".")
    LANG_OF = {n: n.rsplit("_", 1)[0] if n.split("_")[0] in ("pinyin", "viet", "yoruba") and not n.startswith("pinyin_classical") else n for n in langs}
    best = {}
    for n in langs:
        k = LANG_OF[n]
        if k not in best or rows[n]["D"] < rows[best[k]]["D"]:
            best[k] = n
    grp_best = {g: float(np.median([rows[n]["D"] for n in best.values() if GROUP[n] == g])) for g in GROUPS}
    lines = json.load(open(RES / "lines.json")) if (RES / "lines.json").exists() else None
    out = {"scale": scale, "scale_deviations": dev, "T95": T95, "T_AB": T_AB, "T_first_second": T_12,
           "own_D": own_D.tolist(), "own_D_cap10_T95": float(np.percentile(own_D_cap, 95)),
           "own_D_noTTR_T95": float(np.percentile(own_D_noTTR, 95)), "pct95_per_measure": pct95_m,
           "rows": rows, "groups": grp, "nearest": nearest, "iso_preferred": iso_pref, "within_T95": within,
           "per_measure": per_meas, "robust_nearest": rob,
           "controls": {"pc1_substitution": {"pass": pc1, "abs_diff": pc1_eq},
                        "pc2_verbose": {"pass": pc2, "nearest": vb_d[0][1], "nearest_D": vb_d[0][0],
                                        "D_to_source": D(vb, src), "top5": vb_d[:5]},
                        "pc3": {"pass": pc3, "pinyin_F1": src["F1"], "pinyin_SLOT_null_z": pc3_slot_z},
                        "neg1_shuffled_voynich": {"pass": neg1, "D": rows["voynich_shuffled"]["D"]},
                        "neg2_glyph_shuffled_voynich": {"pass": neg2, "n_above_T95": neg2_n, "D_seeds": vnull},
                        "voynich_F1_null_z": vf1z, "timm_D": rows["timm"]["D"]},
           "instrument_ok": instrument_ok, "verdict": verdict, "lines": lines,
           "deviation_D1": {"neg1_direct_D": neg1_direct, "voynich_sample_D_to_halves": rows["voynich"]["D"],
                            "secondary_verdict": secondary, "best_variant_per_language": best,
                            "group_median_best_variant": grp_best}}
    json.dump(out, open(RES / "verdict.json", "w"), indent=1, default=float)
    write_tables(out, prof, C, langs)
    print(verdict)


def f(x, k=3):
    return "nan" if x is None or (isinstance(x, float) and not math.isfinite(x)) else f"{x:.{k}f}"


def write_tables(o, prof, C, langs):
    T = []
    T.append(f"# Round 79 tables\n\nT95 = {f(o['T95'], 2)} (95th pct of D over 30 random own-half pairs); "
             f"T_AB (Currier A vs B) = {f(o['T_AB'], 2)}; first vs second half = {f(o['T_first_second'], 2)}.\n")
    T.append("Per-measure scale s_m (median own-pair raw distance): " +
             ", ".join(f"{m} {o['scale'][m]:.4g}" for m in MEAS) + "\n")
    if o["scale_deviations"]:
        T.append("Scale deviations: " + "; ".join(o["scale_deviations"]) + "\n")
    T.append("## Raw measures (11,000-token samples)\n")
    T.append("| corpus | group | F1 | mean len | TTR | HAP | H2IN | EDGE | edge tok | SLOT | inventory |")
    T.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for n in langs + o["controls_order"] if "controls_order" in o else langs + ["voynich", "voynich_shuffled", "timm", "pinyin_sub", "pinyin_verbose"]:
        p = prof[n]
        T.append(f"| {n} | {o['rows'][n]['group']} | {f(p['F1'])} | {f(p['mean_len'], 2)} | {f(p['TTR'])} | {f(p['HAP'])} | "
                 f"{f(p['H2IN'])} | {f(p['EDGE'], 2)} | {f(p['edge_tok'], 2)} | {f(p['SLOT'])} | {p['inventory']} |")
    for nm in ("V_A", "V_B", "V_first", "V_second"):
        p = prof[nm]
        T.append(f"| {nm} | own half | {f(p['F1'])} | {f(p['mean_len'], 2)} | {f(p['TTR'])} | {f(p['HAP'])} | "
                 f"{f(p['H2IN'])} | {f(p['EDGE'], 2)} | {f(p['edge_tok'], 2)} | {f(p['SLOT'])} | {p['inventory']} |")
    T.append("\n## Distances to Voynich (mean over the 60 own half-samples; d_m in own-pair median units)\n")
    T.append("| corpus | group | D | D/T95 | within T95 | matched | " + " | ".join(f"d {m}" for m in MEAS) + " | D cap10 | D noTTR |")
    T.append("|---|---|---|---|---|---|" + "---|" * len(MEAS) + "---|---|")
    names = sorted(o["rows"], key=lambda n: o["rows"][n]["D"])
    for n in names:
        r = o["rows"][n]
        T.append(f"| {n} | {r['group']} | {f(r['D'], 2)} | {f(r['D'] / o['T95'], 2)} | {'yes' if r['within_T95'] else 'no'} | "
                 f"{r['n_matched']}/7 | " + " | ".join(f"{r['d'][m]:.1f}{'*' if r['matched'][m] else ''}" for m in MEAS) +
                 f" | {f(r['D_cap10'], 2)} | {f(r['D_noTTR'], 2)} |")
    T.append("\n`*` = within the 95th percentile of that measure's own-pair distances (per-measure 95th pct: " +
             ", ".join(f"{m} {o['pct95_per_measure'][m]:.2f}" for m in MEAS) + ").\n")
    T.append("## Groups\n\n| group | n | nearest | min D | median D |\n|---|---|---|---|---|")
    for g, v in o["groups"].items():
        T.append(f"| {g} | {v['n']} | {v['nearest']} | {f(v['min_D'], 2)} | {f(v['median_D'], 2)} |")
    T.append("\n## Nearest language per measure\n\n| measure | Voynich value | nearest | group | d | matched |\n|---|---|---|---|---|---|")
    for m, v in o["per_measure"].items():
        T.append(f"| {m} | {f(v['voynich_obs'])} | {v['nearest']} | {v['group']} | {f(v['d'], 2)} | {'yes' if v['matched'] else 'no'} |")
    T.append("\n## Own-shuffle nulls (units permuted inside words, 30 seeds): obs / null mean / sd / z / ratio\n")
    T.append("| corpus | F1 | H2IN | EDGE | SLOT |\n|---|---|---|---|---|")
    for n in langs + ["voynich", "voynich_shuffled", "timm", "pinyin_sub", "pinyin_verbose"]:
        ns = C[n]["null_summary"]
        cell = lambda s: f"{f(s['obs'])} / {f(s['null_mean'])} / {f(s['null_sd'])} / {f(s['z'], 1)} / {f(s['ratio'], 2)}"
        T.append(f"| {n} | " + " | ".join(cell(ns[m]) for m in ("F1", "H2IN", "EDGE", "SLOT")) + " |")
    c = o["controls"]
    T.append("\n## Controls\n")
    T.append(f"- PC1 substitution cipher of pinyin_bible_num: {'PASS' if c['pc1_substitution']['pass'] else 'FAIL'} (abs diffs: " +
             ", ".join(f"{m} {v:.2g}" for m, v in c['pc1_substitution']['abs_diff'].items()) + ")")
    T.append(f"- PC2 verbose cipher of pinyin_bible_num: {'PASS' if c['pc2_verbose']['pass'] else 'FAIL'}; nearest {c['pc2_verbose']['nearest']} "
             f"(D {f(c['pc2_verbose']['nearest_D'], 2)}), D to its source {f(c['pc2_verbose']['D_to_source'], 2)}; top 5: " +
             ", ".join(f"{n} {d:.2f}" for d, n in c['pc2_verbose']['top5']))
    T.append(f"- PC3 pinyin F1 {f(c['pc3']['pinyin_F1'])} (>= 0.90), pinyin SLOT null z {f(c['pc3']['pinyin_SLOT_null_z'], 1)}: {'PASS' if c['pc3']['pass'] else 'FAIL'}")
    T.append(f"- NEG1 shuffled Voynich D {f(c['neg1_shuffled_voynich']['D'], 2)} vs T95: {'PASS' if c['neg1_shuffled_voynich']['pass'] else 'FAIL'}")
    T.append(f"- NEG2 glyph-shuffled Voynich above T95 in {c['neg2_glyph_shuffled_voynich']['n_above_T95']}/30 seeds "
             f"(D median {f(float(np.median(c['neg2_glyph_shuffled_voynich']['D_seeds'])), 2)}): {'PASS' if c['neg2_glyph_shuffled_voynich']['pass'] else 'FAIL'}")
    T.append(f"- Voynich F1 own-shuffle z {f(c['voynich_F1_null_z'], 1)}; Timm D {f(c['timm_D'], 2)}")
    T.append(f"\nInstrument OK: {o['instrument_ok']}. Robust nearest: {o['robust_nearest']}.\n\n**Verdict (preregistered):** {o['verdict']}\n")
    d1 = o["deviation_D1"]
    T.append(f"**Secondary:** {d1['secondary_verdict']}\n")
    T.append("Group median D using each language's best variant only: " +
             ", ".join(f"{g} {v:.1f}" for g, v in d1["group_median_best_variant"].items()) + "\n")
    if o["lines"]:
        T.append("## Cross-break (round-70 S0): G break z vs matched within-line z\n")
        T.append("| text | breaks | G break z | G within-line z (mean, sd) | ratio | P break z / within | W break z / within |\n|---|---|---|---|---|---|---|")
        for n, v in o["lines"]["texts"].items():
            T.append(f"| {n} | {v['n_breaks']} | {f(v['G_break']['z'], 2)} | {f(v['G_within_ref']['z_mean'], 1)} ({f(v['G_within_ref']['z_sd'], 1)}) | "
                     f"{f(v['ratio'], 3)} | {f(v['P_break_z'], 1)} / {f(v['P_within_z'], 1)} | {f(v['W_break_z'], 1)} / {f(v['W_within_z'], 1)} |")
    open(RES / "tables.md", "w").write("\n".join(T) + "\n")


if __name__ == "__main__":
    main()
