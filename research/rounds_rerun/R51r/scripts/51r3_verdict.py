#!/usr/bin/env python3
"""Round 51r step 3: control gates, Holm families, replication, verdicts per constraint (prereg rules), and the
descriptive A1 enrichment counts per Currier language -> results51r/eval_51r.json, results51r/tables.md."""
import json
import pathlib
import statistics as stt
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common51r as C  # noqa: E402
from lib_r10 import nulls as N  # noqa: E402
from lib_r10.gates import GateSet  # noqa: E402

RES = C.RES
BLOCKS = ["zl_glyph_split", "zl_s3_split", "zl_glyph_merge", "it_glyph_split", "it_s3_split", "rf_glyph_split",
          "rf_s3_split", "gc_raw_split"]
REPL = ["it_glyph_split", "rf_glyph_split", "gc_raw_split", "zl_s3_split"]
A3S = ("C1_MI", "C2_join", "C3_copy")
LANG = ["latin_bede", "latin_caesar", "italian_dante", "italian_prose", "latin_encrypted", "timm_generated"]
SIGN = {"ALT1": -1, "PSTRIP": +1}


def load(n):
    with open(RES / n) as f:
        return json.load(f)


def f2(x, d=2):
    return "-" if x is None else f"{x:+.{d}f}"


def vdir_p(rec, stat):
    """One-sided p in the Voynich direction from saved draws."""
    return N.empirical_p(rec["observed"], rec["null_values"], "less" if SIGN.get(stat, 1) < 0 else "greater")


def main():
    grids = {b: load(f"grid_{b}.json") for b in BLOCKS}
    seeded = load("seeded.json")
    cell = {(b, c["stratum"], c["statistic"]): c for b, g in grids.items() for c in g["cells"]}
    G = GateSet(C.ROUND)
    out = {"round_id": C.ROUND}

    # ---------------- control gates (K), Holm over each statistic's control checks in the primary cells
    kchk = {}
    for stat, labs in C.PRIMARY.items():
        checks = []
        for lab in labs:
            c = cell[("zl_glyph_split", lab, stat)]
            for name in LANG:
                r = c["controls"].get(name)
                if r and "skipped" not in r:
                    checks.append((name, lab, r["z"], vdir_p(r, stat)))
        adj = N.holm([p for *_, p in checks])
        for (name, lab, z, p), a in zip(checks, adj):
            kchk.setdefault((name, stat), []).append({"stratum": lab, "z": z, "p_voynich_dir": p, "p_holm": a,
                                                      "fail": a <= 0.05 and z * SIGN[stat] > 0})
    for (name, stat), rows in kchk.items():
        G.record(f"K {name} {stat}", not any(r["fail"] for r in rows),
                 value={r["stratum"]: round(r["z"], 2) for r in rows},
                 threshold="no Voynich-direction effect with Holm p <= 0.05 (Holm over the statistic's control checks)",
                 run="zl/glyph primary strata")
    out["control_checks"] = {f"{n} {s}": v for (n, s), v in kchk.items()}

    # ---------------- SH gate (30 shuffles)
    sh = {}
    for stat, labs in C.PRIMARY.items():
        for lab in labs:
            zp = [s[lab][stat] for s in seeded["SH"].values()]
            hits = sum(1 for z, p in zp if z is not None and p is not None and z * SIGN[stat] > 0 and p < 0.05)
            med = stt.median(z for z, _ in zp if z is not None)
            ok = hits / len(zp) <= 0.10 and abs(med) <= 1
            sh[f"{stat} {lab}"] = {"n_seeds": len(zp), "share_sig": hits / len(zp), "median_z": med,
                                   "z_all": [z for z, _ in zp], "pass": ok}
            G.record(f"SH {stat} {lab}", ok, value={"share": hits / len(zp), "median_z": med},
                     threshold="share p<0.05 in Voynich direction <= 0.10 and |median z| <= 1", run=f"{len(zp)} seeds")
    out["shuffle_gate"] = sh

    # ---------------- power curves
    for name, cv in seeded["curves"].items():
        r50 = [r for r in cv["curve"] if r["effect"] == 0.5][0]["rate"]
        G.record(f"{name}", r50 >= 0.9 and cv["false_positive"]["rate"] <= 0.10,
                 value={"rate_e0.50": r50, "fpr": cv["false_positive"]["rate"], "mde": cv["min_detectable_effect"]},
                 threshold="rate >= 0.90 at e = 0.50, false-positive rate <= 0.10", run=f"{cv['n_seeds']} seeds")
        if "NC-LEX" in cv.get("negatives", {}):
            lr = cv["negatives"]["NC-LEX"]["rate"]
            G.record(f"NC-LEX {name.split('/')[1]}", lr <= 0.10, value=lr, threshold="detection rate <= 0.10",
                     run=f"{cv['n_seeds']} seeds")
    out["curves"] = seeded["curves"]

    # ---------------- Voynich families
    prim, grid_rest, a3 = [], [], []
    for (b, lab, stat), c in cell.items():
        if "skipped" in c:
            continue
        rec = {"block": b, "stratum": lab, "statistic": stat, "n": c["n_items"], "observed": c["observed"],
               "null_mean": c["null_mean"], "z": c["z"], "ratio": c["ratio"], "p_emp": c["p_emp"], "p_z": c["p_z"],
               "direction": c["direction"], "saturated": c["saturated"]}
        if stat in A3S:
            a3.append(rec)
        elif b == "zl_glyph_split" and lab in C.PRIMARY.get(stat, []):
            prim.append(rec)
        else:
            grid_rest.append(rec)
    for fam, key in ((prim, "p_emp"), (a3, "p_emp"), (grid_rest, "p_z")):
        adj = N.holm([r[key] for r in fam])
        for r, a in zip(fam, adj):
            r["p_holm"], r["holm_family_size"], r["holm_on"] = a, len(fam), key

    def repl(lab, stat):
        d = {}
        for b in REPL:
            c = cell.get((b, lab, stat))
            ok = c is not None and "skipped" not in c and c["z"] * SIGN[stat] > 0 and c["p_emp"] < 0.05
            d[b] = {"z": None if not c or "skipped" in c else c["z"],
                    "p": None if not c or "skipped" in c else c["p_emp"], "ok": ok}
        return all(v["ok"] for v in d.values()), d

    verdicts = {}
    gv = G.verdict()
    for stat, cname in (("ALT1", "C3c"), ("PSTRIP", "C3a")):
        rows = {r["stratum"]: r for r in prim if r["statistic"] == stat}
        st = {}
        for lab in C.PRIMARY[stat]:
            r = rows[lab]
            sig = r["p_holm"] <= 0.05 and r["z"] * SIGN[stat] > 0
            rep, det = repl(lab, stat)
            st[lab] = dict(r, holm_sig=sig, replicates=rep, replication=det, holds=sig and rep)
        gfail = [g for g in gv["failed"] if (stat in g) or (stat == "ALT1" and g.startswith("PC-ALT"))
                 or (stat == "PSTRIP" and (g.startswith("PC-PSTRIP") or g.startswith("NC-LEX")))]
        if gfail:
            v = "BLIND"
        elif not st["all"]["holds"]:
            v = "DOES_NOT_REPLICATE"
        elif all(st[l]["holds"] for l in C.PRIMARY[stat]):
            v = "REPLICATES"
        else:
            v = "NARROWER"
        verdicts[cname] = {"statistic": stat, "verdict": v, "failed_gates": gfail, "strata": st,
                           "not_holding": [l for l in C.PRIMARY[stat] if not st[l]["holds"]]}
    a3hits = [r for r in a3 if r["p_holm"] <= 0.05 and r["z"] > 0]
    c1z = {b: cell[(b, "all", "C1_MI")]["z"] for b in ("zl_glyph_split", "it_glyph_split", "rf_glyph_split", "gc_raw_split")}
    verdicts["C1_break_null"] = {"verdict": "break null replicated" if not a3hits and all(abs(z) < 2 for z in c1z.values())
                                 else "hit", "a3_hits": a3hits, "C1_MI_z_pooled": c1z}
    out.update({"primary_family": prim, "a3_family": a3, "grid_family_size": len(grid_rest),
                "grid_hits": [r for r in grid_rest if r["p_holm"] <= 0.05], "verdicts": verdicts})

    # ---------------- descriptive A1 enrichment (round-19 rule) per Currier language
    a1 = {}
    for carving in ("glyph", "s3"):
        voy = C.load_voynich("zl", carving)
        for axis, value, lab in (("all", None, "all"), ("currier", "A", "currier=A"), ("currier", "B", "currier=B")):
            e = C.A.enrich(C.S.select(voy, axis, value), "eligible")
            a1[f"zl/{carving}/{lab}"] = {"n_enriched": e["n_enriched"], "false_flags": e["false_flags"],
                                         "types": [x["word"] for x in e["enriched"]]}
    out["A1_enrichment"] = a1
    doc = C.W.document(C.ROUND, C.PREREG, [], gates=gv, power=seeded["curves"],
                       config={"inputs": [f"results51r/grid_{b}.json" for b in BLOCKS] + ["results51r/seeded.json"]},
                       extra={"evaluation": out})
    C.jdump(doc, RES / "eval_51r.json")
    tables(out, gv, cell, grids)
    print({k: v["verdict"] for k, v in verdicts.items()}, "| failed gates:", gv["failed"])


def tables(out, gv, cell, grids):
    md = ["# Round 51r tables (generated by rounds_rerun/R51r/scripts/51r3_verdict.py)", ""]
    for k, v in out["verdicts"].items():
        md.append(f"- **{k}**: {v['verdict']}" + (f" (not holding: {v['not_holding']})" if v.get("not_holding") else "")
                  + (f" (failed gates: {v['failed_gates']})" if v.get("failed_gates") else ""))
    md += ["", "## Primary family (zl / glyph / split; Holm over 11 on p_emp, 2,000 permutations)", "",
           "| statistic | stratum | n | observed | null mean | z | p_emp | p_holm | it z | rf z | gc z | zl/s3 z | holds |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for cname in ("C3c", "C3a"):
        v = out["verdicts"][cname]
        for lab, r in v["strata"].items():
            rp = r["replication"]
            md.append(f"| {v['statistic']} | {lab} | {r['n']} | {r['observed']:.4f} | {r['null_mean']:.4f} | {f2(r['z'])} | "
                      f"{r['p_emp']:.4f} | {r['p_holm']:.4f} | " + " | ".join(f2(rp[b]['z']) for b in REPL)
                      + f" | {r['holds']} |")
    md += ["", "## Every block x stratum (z; ALT1 ALT2 PSTRIP VNEW PLINE)", "",
           "| block | stratum | n lines | ALT1 | ALT2 | PSTRIP | VNEW | PLINE |", "|---|---|---|---|---|---|---|---|"]
    for b, g in grids.items():
        for lab in sorted({c["stratum"] for c in g["cells"]}):
            zs = [cell.get((b, lab, s), {}) for s in ("ALT1", "ALT2", "PSTRIP", "VNEW", "PLINE")]
            md.append(f"| {b} | {lab} | {zs[2].get('n_items')} | " + " | ".join(f2(z.get('z')) for z in zs) + " |")
    md += ["", "## Secondary ALT statistics, zl / glyph", "", "| stratum | ALT1_pi | ALT1_noexc | ALT1_rem |",
           "|---|---|---|---|"]
    for lab in sorted({c["stratum"] for c in grids["zl_glyph_split"]["cells"]}):
        md.append(f"| {lab} | " + " | ".join(f2(cell.get(("zl_glyph_split", lab, s), {}).get("z"))
                                             for s in ("ALT1_pi", "ALT1_noexc", "ALT1_rem")) + " |")
    md += ["", "## A3 break family (separate; Holm on p_emp)", "", "| block | stratum | n | C1 MI z | C2 join z | C3 copy z | min Holm |",
           "|---|---|---|---|---|---|---|"]
    a3 = {(r["block"], r["stratum"], r["statistic"]): r for r in out["a3_family"]}
    for (b, lab) in sorted({(r["block"], r["stratum"]) for r in out["a3_family"]}):
        rs = [a3.get((b, lab, s)) for s in A3S]
        md.append(f"| {b} | {lab} | {rs[0]['n']} | " + " | ".join(f2(r['z']) for r in rs)
                  + f" | {min(r['p_holm'] for r in rs):.3f} |")
    md += ["", "## Controls in the primary cells (z)", "", "| statistic | stratum | " + " | ".join(LANG) + " | shuffled (30-seed median) |",
           "|---" * (len(LANG) + 3) + "|"]
    for stat, labs in C.PRIMARY.items():
        for lab in labs:
            c = cell[("zl_glyph_split", lab, stat)]
            md.append(f"| {stat} | {lab} | " + " | ".join(f2(c['controls'].get(n, {}).get('z')) for n in LANG)
                      + f" | {f2(out['shuffle_gate'][f'{stat} {lab}']['median_z'])} |")
    md += ["", "## Power curves (30 seeds per effect)", "", "| curve | e=0 | .02 | .05 | .10 | .25 | .50 | MDE | NC-LEX |",
           "|---|---|---|---|---|---|---|---|---|"]
    for name, cv in out["curves"].items():
        rates = [cv["false_positive"]["rate"]] + [r["rate"] for r in cv["curve"]]
        lex = cv.get("negatives", {}).get("NC-LEX", {}).get("rate")
        md.append(f"| {name} | " + " | ".join(f"{x:.2f}" for x in rates) + f" | {cv['min_detectable_effect']} | "
                  + ("-" if lex is None else f"{lex:.2f}") + " |")
    md += ["", "## A1 enriched line-initial types (round-19 rule, descriptive)", ""]
    for k, v in out["A1_enrichment"].items():
        md.append(f"- {k}: {v['n_enriched']} ({', '.join(v['types'])})")
    md += ["", "## Gates", "", "| gate | status | value |", "|---|---|---|"]
    for g, v in gv["gates"].items():
        md.append(f"| {g} | {v['status']} | {v['values'][0] if v['values'] else ''} |")
    md += ["", f"Full-grid family (Holm on p_z): {out['grid_family_size']} tests; "
           f"Holm-significant: {len(out['grid_hits'])}."]
    (RES / "tables.md").write_text("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
