#!/usr/bin/env python3
"""Round 70r step 3: gates, Holm families, replication, verdict (prereg rules) -> results70r/eval_70r.json, tables.md."""
import json
import pathlib
import statistics as stt
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common70r as C  # noqa: E402
from lib_r10 import nulls as N, power as P  # noqa: E402
from lib_r10.gates import GateSet  # noqa: E402

RES = C.RES
if "--dir" in sys.argv:
    RES = __import__("pathlib").Path(sys.argv[sys.argv.index("--dir") + 1])
STRIP = [f"{op}.{m}" for op in C.STRIP_OPS for m in C.MEASURES]
ALLT = [f"{op}.{m}" for op in C.OPS for m in C.MEASURES]
PRIM = [s[2] for s in C.PRIMARY_STRATA]
BLOCK_FILES = ["zl_split", "zl_merge", "it_split", "rf_split", "gc_split", "cd_split", "fg_split"]
EFFECTS = (0.02, 0.05, 0.10, 0.25, 0.50)


def load(name):
    with open(RES / name) as f:
        return json.load(f)


def f2(x, d=2):
    return "-" if x is None else f"{x:+.{d}f}"


def main():
    grids = {b: load(f"grid_{b}.json") for b in BLOCK_FILES}
    prose = load("prose_natural.json")["texts"]
    seeded = load("seeded.json")
    cell = {}
    for b, g in grids.items():
        for c in g["cells"]:
            cell[(b, c["stratum"], c["statistic"])] = c
    out = {"round_id": C.ROUND}
    G = GateSet(C.ROUND)

    # ---------------- C1 instrument and T1
    c1 = {}
    for name, r in prose.items():
        t = r["tests"]
        ps = [t[k]["p_emp"] for k in ("S0.G", "S0.P", "S0.W")]
        adj = N.holm(ps)
        ok = any(a <= 0.05 and t[k]["z"] > 0 for a, k in zip(adj, ("S0.G", "S0.P", "S0.W")))
        c1[name] = {"n_breaks": r["n_breaks"], "z": {k: t[k]["z"] for k in ALLT if "z" in t[k]},
                    "holm_S0": dict(zip(("S0.G", "S0.P", "S0.W"), adj)), "pass": ok,
                    "ratio_vs_within": {k: (t[k]["z"] / r["within_ref"][k.split(".")[0]][k.split(".")[1]]["z_mean"]
                                            if r["within_ref"][k.split(".")[0]][k.split(".")[1]]["z_mean"] else None)
                                        for k in ALLT if "z" in t[k]},
                    "within_z": {k: r["within_ref"][k.split(".")[0]][k.split(".")[1]]["z_mean"] for k in ALLT}}
        if name in C.GATED_C1:
            G.record(f"C1 {name}", ok, value={k: round(t[k]["z"], 2) for k in ("S0.G", "S0.P", "S0.W")},
                     threshold="Holm-significant positive S0 test (Holm over 3)", run="2,000 permutations")
    out["C1"] = c1
    tz = cell[("zl_split", "all", "S0.G")]["controls"]["timm_generated"]["z"]
    G.record("T1 timm_generated S0.G", tz < 3, value=tz, threshold="z < 3", run="zl/glyph/all")

    # ---------------- C2 masking / recovery, models A and B
    c2 = {}
    for model in ("C2A", "C2B"):
        for name, seeds in seeded[model].items():
            rows = [s["all"] for s in seeds.values()]
            g_rule = stt.median(r["S0.G"][0] for r in rows)
            g_nat = prose[name]["tests"]["S0.G"]["z"]
            rec = sum(r["any_sig"] for r in rows) / len(rows)
            med = {k: stt.median(r[k][0] for r in rows if r[k][0] is not None) for k in ALLT}
            c2[f"{model} {name}"] = {"n_seeds": len(rows), "S0_G_natural": g_nat, "S0_G_rules_median": g_rule,
                                     "masking": g_rule <= 0.5 * g_nat, "recovery_share": rec,
                                     "recovery": rec >= 0.8, "median_z": med,
                                     "recovery_wilson": P.wilson(sum(r["any_sig"] for r in rows), len(rows))}
            if name in C.C2_GATED:
                G.record(f"{model} masking {name}", g_rule <= 0.5 * g_nat, value=[g_rule, g_nat],
                         threshold="median S0.G z with rules <= 0.5 x natural", run=f"{len(rows)} seeds")
                G.record(f"{model} recovery {name}", rec >= 0.8, value=rec,
                         threshold=">= 80% of seeds with a Holm-significant stripped test", run=f"{len(rows)} seeds")
    out["C2"] = c2

    # ---------------- negatives C3 C4 C5
    neg, dropped = {}, {}
    runs = [("C3", "zl", lab) for lab in PRIM] + [("C3", t, "all") for t in ("it", "rf", "gc")]
    runs += [("C4", t, "all") for t in ("latin_bede", "scribal_latin_prose")] + [("C5", "zl", lab) for lab in PRIM]
    for cond, name, lab in runs:
        rows = [s[lab] for s in seeded[cond][name].values()]
        k = sum(r["any_sig"] for r in rows)
        share = k / len(rows)
        med = {t: stt.median(r[t][0] for r in rows if r[t][0] is not None) for t in STRIP}
        outside = [t for t in STRIP if abs(med[t]) > 1]
        sig_rate = {t: sum(1 for r in rows if r["holm"].get(t, 1) <= 0.05 and (r[t][0] or 0) > 0) / len(rows)
                    for t in STRIP}
        ok = share <= 0.10 and not outside
        key = f"{cond} {name}/{lab}"
        neg[key] = {"n_seeds": len(rows), "share_any_sig": share, "wilson": P.wilson(k, len(rows)),
                    "median_z": med, "outside_1": outside, "holm_sig_rate": sig_rate, "pass": ok}
        G.record(key, ok, value={"share": share, "outside": outside},
                 threshold="share <= 0.10 and every stripped median within +-1", run=f"{len(rows)} seeds")
        if not ok:
            drop = outside if outside else [t for t in STRIP if sig_rate[t] > 0.05]
            dropped[key] = drop
    out["negatives"] = neg
    drop_set = sorted({t for v in dropped.values() for t in v})
    out["dropped_measures"] = {"by_run": dropped, "union": drop_set}

    # ---------------- P1 power curve
    p1 = seeded["P1"]

    def plant(base, e, s):
        return (e, s)

    def detect(d, s):
        r = p1[str(d[0])][str(d[1])]["all"]
        return {"detected": r["any_sig"], "stat": max((r[t][0] or 0) for t in STRIP)}
    n_p1 = len(p1["0.0"])
    curve = P.power_curve(plant, detect, None, EFFECTS, n_seeds=n_p1, seed0=7500)
    rate50 = [r for r in curve["curve"] if r["effect"] == 0.5][0]["rate"]
    G.record("PC P1 planted continuation", rate50 >= 0.9 and curve["false_positive"]["rate"] <= 0.10,
             value={"rate_e0.50": rate50, "fpr": curve["false_positive"]["rate"]},
             threshold="rate >= 0.90 at e = 0.50 and false-positive rate <= 0.10", run=f"{n_p1} seeds")
    p1_detail = {}
    for e, seeds in p1.items():
        rows = [s["all"] for s in seeds.values()]
        p1_detail[e] = {t: stt.median(r[t][0] for r in rows if r[t][0] is not None) for t in ALLT}
    out["P1_median_z"] = p1_detail

    # ---------------- Voynich families
    prim, rob = [], []
    for (b, lab, stat), c in cell.items():
        if stat not in STRIP or "skipped" in c:
            continue
        rec = {"block": b, "stratum": lab, "statistic": stat, "n": c["n_items"], "observed": c["observed"],
               "null_mean": c["null_mean"], "z": c["z"], "p_emp": c["p_emp"], "p_z": c["p_z"],
               "dropped": stat in drop_set, "saturated": c["saturated"]}
        (prim if (b == "zl_split" and lab in PRIM) else rob).append(rec)
    for fam, key in ((prim, "p_emp"), (rob, "p_z")):
        adj = N.holm([r[key] for r in fam])
        for r, a in zip(fam, adj):
            r["p_holm"] = a
            r["holm_family_size"] = len(fam)
            r["holm_on"] = key
    refs = grids["zl_split"]["within_line_reference"]

    def replicates(lab, stat):
        res = {}
        for b in ("it_split", "rf_split", "gc_split"):
            c = cell.get((b, lab, stat))
            ok = c is not None and "skipped" not in c and c["z"] > 0 and c["p_emp"] < 0.05
            res[b] = {"z": None if c is None or "skipped" in c else c["z"],
                      "p": None if c is None or "skipped" in c else c["p_emp"], "ok": ok}
        return all(v["ok"] for v in res.values()), res

    hits = []
    for r in prim:
        if r["dropped"] or not (r["p_holm"] <= 0.05 and r["z"] > 0):
            continue
        rep, detail = replicates(r["stratum"], r["statistic"])
        op, m = r["statistic"].split(".")
        wz = refs.get(r["stratum"], {}).get(op, {}).get(m, {}).get("z_mean")
        hits.append(dict(r, replicates=rep, replication=detail, within_z=wz,
                         ratio=(r["z"] / wz) if wz else None))
    rob_hits = [r for r in rob if not r["dropped"] and r["p_holm"] <= 0.05 and r["z"] > 0]
    pooled = [h for h in hits if h["stratum"] == "all" and h["replicates"]]
    if any(h["ratio"] is not None and h["ratio"] >= 0.25 for h in pooled):
        closure = "closed lines falsified"
    elif pooled:
        closure = "weak carry-over"
    else:
        closure = "closure holds"
    exceptions = [h for h in hits if h["stratum"] != "all" and h["replicates"]]
    gv = G.verdict()
    instrument_fail = [g for g in gv["failed"] if g.startswith(("C1", "C2A", "C2B", "PC", "T1"))]
    if instrument_fail or len(drop_set) == len(STRIP):
        verdict = "BLIND"
    elif closure != "closure holds":
        verdict = "DOES_NOT_REPLICATE"
    elif exceptions or rob_hits:
        verdict = "NARROWER"
    else:
        verdict = "REPLICATES"
    out.update({"primary_family": prim, "robustness_family_hits": rob_hits, "robustness_family_size": len(rob),
                "robustness_min_p_holm": min((r["p_holm"] for r in rob), default=None),
                "primary_min_p_holm": min((r["p_holm"] for r in prim), default=None),
                "hits": hits, "cell_exceptions": exceptions, "closure": closure, "verdict": verdict,
                "instrument_failures": instrument_fail, "within_line_reference": refs})
    doc = C.W.document(C.ROUND, C.PREREG, [], power={"P1_planted_continuation": curve}, gates=gv,
                       config={"inputs": [f"results70r/grid_{b}.json" for b in BLOCK_FILES]
                               + ["results70r/prose_natural.json", "results70r/seeded.json"]},
                       extra={"evaluation": out})
    C.jdump(doc, RES / "eval_70r.json")
    write_tables(out, gv, curve, cell, grids)
    print("verdict", verdict, "| closure", closure, "| gates failed", gv["failed"])


def write_tables(out, gv, curve, cell, grids):
    md = ["# Round 70r tables (generated by rounds_rerun/R70r/scripts/70r3_verdict.py)", ""]
    md += [f"Verdict: **{out['verdict']}** ({out['closure']}). Failed gates: {gv['failed'] or 'none'}. "
           f"Dropped measures: {out['dropped_measures']['union'] or 'none'}.", ""]
    md += ["## Voynich zl / glyph, primary strata (break z; within-line z in brackets)", "",
           "| stratum | n | " + " | ".join(ALLT) + " | min Holm (15 stripped) |", "|---" * (len(ALLT) + 3) + "|"]
    refs = out["within_line_reference"]
    hol = {(r["stratum"], r["statistic"]): r["p_holm"] for r in out["primary_family"]}
    for lab in PRIM:
        row = [lab, str(cell[("zl_split", lab, "S0.G")].get("n_items"))]
        for t in ALLT:
            c = cell[("zl_split", lab, t)]
            op, m = t.split(".")
            wz = refs.get(lab, {}).get(op, {}).get(m, {}).get("z_mean")
            row.append(f"{f2(c.get('z'))} ({f2(wz, 1)})")
        row.append(f"{min(hol.get((lab, t), 1) for t in STRIP):.3f}")
        md.append("| " + " | ".join(row) + " |")
    md += ["", "## Every block, pooled stratum (break z)", "", "| block | n | " + " | ".join(ALLT) + " |",
           "|---" * (len(ALLT) + 2) + "|"]
    for b, g in grids.items():
        c0 = cell.get((b, "all", "S0.G"), {})
        md.append(f"| {b} | {c0.get('n_items')} | " + " | ".join(f2(cell.get((b, 'all', t), {}).get('z'))
                                                                  for t in ALLT) + " |")
    md += ["", "## Per stratum, every block (largest stripped z; Holm on p_z in the robustness family)", "",
           "| block | stratum | n | largest stripped z (test) |", "|---|---|---|---|"]
    for b, g in grids.items():
        labs = sorted({c["stratum"] for c in g["cells"]})
        for lab in labs:
            cs = [(cell[(b, lab, t)].get("z"), t) for t in STRIP if "skipped" not in cell[(b, lab, t)]]
            if cs:
                z, t = max(cs, key=lambda x: x[0] if x[0] is not None else -99)
                md.append(f"| {b} | {lab} | {cell[(b, lab, 'S0.G')].get('n_items')} | {f2(z)} ({t}) |")
    md += ["", "## Natural prose (C1): break z (within-line z)", "",
           "| text | breaks | S0 G | S0 W | Sa G | Sc G | Sc P | Sc W | pass |", "|---|---|---|---|---|---|---|---|---|"]
    for n, r in out["C1"].items():
        md.append(f"| {n} | {r['n_breaks']} | " + " | ".join(
            f"{f2(r['z'].get(t), 1)} ({f2(r['within_z'].get(t), 1)})" for t in ("S0.G", "S0.W", "Sa.G", "Sc.G", "Sc.P", "Sc.W"))
            + f" | {r['pass']} |")
    md += ["", "## C2 masking and recovery", "", "| model / text | seeds | S0 G natural | S0 G rules (median) | masking | recovery share | Sc G median | Sc W median |",
           "|---|---|---|---|---|---|---|---|"]
    for k, r in out["C2"].items():
        md.append(f"| {k} | {r['n_seeds']} | {f2(r['S0_G_natural'], 1)} | {f2(r['S0_G_rules_median'], 1)} | {r['masking']} | "
                  f"{r['recovery_share']:.2f} | {f2(r['median_z']['Sc.G'], 1)} | {f2(r['median_z']['Sc.W'], 1)} |")
    md += ["", "## Negative controls (200 seeds)", "", "| run | seeds | share any Holm-sig (Wilson 95%) | medians outside +-1 | stripped medians range | pass |",
           "|---|---|---|---|---|---|"]
    for k, r in out["negatives"].items():
        ms = list(r["median_z"].values())
        md.append(f"| {k} | {r['n_seeds']} | {r['share_any_sig']:.3f} ({r['wilson'][0]:.3f}-{r['wilson'][1]:.3f}) | "
                  f"{r['outside_1'] or '-'} | {min(ms):+.2f} to {max(ms):+.2f} | {r['pass']} |")
    md += ["", "## P1 planted continuation (zl, 30 seeds per effect)", "", "| effect | detected | rate | Wilson 95% | S0 G median z | Sa G | Sc W |",
           "|---|---|---|---|---|---|---|"]
    for r in [curve["false_positive"]] + curve["curve"]:
        e = str(r["effect"])
        mz = out["P1_median_z"].get(e, {})
        md.append(f"| {r['effect']} | {r['detected']}/{r['n_seeds']} | {r['rate']:.2f} | {r['wilson_lo']:.2f}-{r['wilson_hi']:.2f} | "
                  f"{f2(mz.get('S0.G'), 1)} | {f2(mz.get('Sa.G'), 1)} | {f2(mz.get('Sc.W'), 1)} |")
    md += ["", f"Primary family: {len(out['primary_family'])} tests, smallest Holm p {out['primary_min_p_holm']:.3f}. "
           f"Robustness family: {out['robustness_family_size']} tests (Holm on p_z), smallest {out['robustness_min_p_holm']:.3f}, "
           f"hits: {[(h['block'], h['stratum'], h['statistic'], round(h['z'], 2)) for h in out['robustness_family_hits']] or 'none'}.", ""]
    md += ["## Gates", "", "| gate | status | value |", "|---|---|---|"]
    for g, v in gv["gates"].items():
        md.append(f"| {g} | {v['status']} | {v['values'][0] if v['values'] else ''} |")
    (RES / "tables.md").write_text("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
