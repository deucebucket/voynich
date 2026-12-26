#!/usr/bin/env python3
"""Assemble rerun 49r: results49r/work/jobs.jsonl -> results49r/eval_49r.json (lib_r10 schema) and
results49r/tables_49r.md.  Applies the prereg's (and addendum A's) gates and decision rules."""
import collections
import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parents[1]
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(HERE))
from lib_r10 import nulls as N, results as W  # noqa: E402
from lib_r10.gates import GateSet  # noqa: E402
import r49r_run as RR  # noqa: E402

WORK = BASE / "results49r" / "work"
OUT = BASE / "results49r" / "eval_49r.json"
TAB = BASE / "results49r" / "tables_49r.md"
FAMS = RR.WORD_FAMS
LANG4 = ("latin_bede", "latin_caesar", "italian_dante", "italian_prose")


def phi(z):
    return 0.5 * math.erfc(-z / math.sqrt(2))


def main():
    rows = collections.defaultdict(list)
    for line in open(RR.JOBS):
        if line.strip():
            r = json.loads(line)
            rows[tuple(r["job"][:3])].append(r)
    G = GateSet("49r")
    cells, extra = [], {"pc": {}, "nc_lang": {}, "power": {}, "own_shuffle": {}, "families": {}}
    zl_primary, zl_worse = [], []
    for tid in RR.TIDS:
        for sn in RR.strata_of(tid):
            voy = rows[("voy", tid, sn)][0]
            sh = sorted(rows[("shuf", tid, sn)], key=lambda r: r["job"][3])
            tm = sorted(rows[("timm", tid, sn)], key=lambda r: r["job"][3])
            assert len(sh) == RR.N_NULL and len(tm) == RR.N_NULL, (tid, sn, len(sh), len(tm))
            n = voy["n_tokens"]
            # own-shuffle nwce of the transcribed order (C10 nwce per stratum)
            own = voy["own_nwce"]
            c = {"transcription": tid, "carving": "glyph", "spaces": "split", "view": "running", "stratum": sn,
                 "statistic": "nwce_vs_within_page_shuffle", "n_items": n}
            c.update(own)
            cells.append(c)
            extra["own_shuffle"][f"{tid}/{sn}"] = {"ratio": own["ratio"], "z": own["z"]}
            ncs = {name: sorted([r for r in rows.get(("nc", tid, sn), []) if r["job"][3] == name],
                          key=lambda r: r["job"][4]) for name in RR.NC_NAMES}
            for fam in FAMS:
                gv = voy["res"]["fam"][fam]["gain"]
                gs = [r["res"]["fam"][fam]["gain"] for r in sh]
                gt = [r["res"]["fam"][fam]["gain"] for r in tm]
                rs = N.summarize(gv, gs, "greater", "search_on_within_page_shuffle", 49000, min_draws=200)
                rt = N.summarize(gv, gt, "greater", "search_on_timm", 49100, min_draws=200)
                zs, zt = rs["z"], rt["z"]
                p_f = 1 - phi(min(zs, zt))
                q_f = phi(max(zs, zt))
                c = {"transcription": tid, "carving": "glyph", "spaces": "split", "view": "running", "stratum": sn,
                     "statistic": f"gain_{fam}", "n_items": n}
                c.update(rs)
                c["best_order"] = voy["res"]["fam"][fam]["best"]
                c["z_shuffled"], c["z_timm"] = zs, zt
                c["p_family"], c["q_worse"] = p_f, q_f
                c["p_emp_timm"] = rt["p_emp"]
                c["controls"] = {"timm_generated": rt}
                for name in RR.NC_NAMES:
                    if ncs[name]:
                        rc = N.summarize(ncs[name][0]["res"]["fam"][fam]["gain"], gs, "greater",
                                         "control_gain_vs_shuffled_voynich_search_null", 49000, min_draws=200)
                        c["controls"][name] = rc
                if tid == "zl":
                    zl_primary.append(len(cells))
                cells.append(c)
                extra["families"][f"{tid}/{sn}/{fam}"] = {
                    "gain": gv, "best": c["best_order"], "shuf_mean": rs["null_mean"], "shuf_sd": rs["null_sd"],
                    "shuf_max": rs["null_max"], "timm_mean": rt["null_mean"], "timm_sd": rt["null_sd"],
                    "timm_max": rt["null_max"], "z_s": zs, "z_t": zt, "p_family": p_f, "q_worse": q_f,
                    "rank_s": rs["p_emp"], "rank_t": rt["p_emp"]}
                # NC-LANG (ZL: 30 seeds per language; encrypted Latin identity check)
                if tid == "zl":
                    shows = {}
                    for name in LANG4:
                        k = 0
                        for r in ncs[name]:
                            g = r["res"]["fam"][fam]["gain"]
                            z = (g - rs["null_mean"]) / rs["null_sd"]
                            k += int(g > 0 and z >= 1.645)
                        shows[name] = {"n": len(ncs[name]), "improves": k}
                    biased = any(v["improves"] > 3 for v in shows.values())
                    enc = ncs["latin_encrypted"][0]["res"]["fam"][fam]["gain"]
                    bede0 = ncs["latin_bede"][0]["res"]["fam"][fam]["gain"]
                    shows["latin_encrypted_identity"] = abs(enc - bede0) <= 1e-12
                    G.record(f"NC-LANG {sn} {fam}", not biased, value=shows, threshold="no language improves in > 3/30",
                             run=f"zl/{sn}")
                    G.record(f"NC-ENC identity {sn} {fam}", shows["latin_encrypted_identity"], value=enc - bede0,
                             threshold="|enc - bede| <= 1e-12", run=f"zl/{sn}")
                    extra["nc_lang"][f"{sn}/{fam}"] = {"search_biased": biased, **shows}
            # PCs and power (ZL)
            if tid == "zl":
                pce = collections.defaultdict(list)
                for r in rows[("pcE", tid, sn)]:
                    _, _, _, lang, nlen, s = r["job"]
                    pce[(lang, nlen)].append(r["res"]["ok"])
                pw = collections.defaultdict(list)
                for r in rows[("pw", tid, sn)]:
                    f = r["job"][3]
                    res = r["res"]
                    e = res["fam"]["E_columnar"]
                    zs_ = (e["gain"] - extra["families"][f"{tid}/{sn}/E_columnar"]["shuf_mean"]) / extra["families"][f"{tid}/{sn}/E_columnar"]["shuf_sd"]
                    zt_ = (e["gain"] - extra["families"][f"{tid}/{sn}/E_columnar"]["timm_mean"]) / extra["families"][f"{tid}/{sn}/E_columnar"]["timm_sd"]
                    pw[f].append({"det": bool(zs_ >= 1.645 and zt_ >= 1.645), "gain": e["gain"],
                                  "recovered": bool(e["best"] == "page|5" and e["best_key"] == res["key"])})
                    if f == 1.0:
                        pce[("latin_bede", 5)].append(bool(e["best"] == "page|5" and e["best_key"] == res["key"]))
                pcf = collections.defaultdict(list)
                for r in rows[("pcF", tid, sn)]:
                    lang = r["job"][3]
                    for x in r["res"]:
                        pcf[(x["family"], x["recover"], lang)].append(x["ok"])
                pc_rates = {f"E|{l}|{nlen}": float(np.mean(v)) for (l, nlen), v in pce.items()}
                pc_rates.update({f"{fa}|{rc}|{l}": float(np.mean(v)) for (fa, rc, l), v in pcf.items()})
                inf = {"E_columnar": all(v >= 0.9 for k, v in pc_rates.items() if k.startswith("E|")),
                       "C_every_nth": all(v >= 0.9 for k, v in pc_rates.items() if k.startswith("C_every_nth")),
                       "D_column": all(v >= 0.9 for k, v in pc_rates.items() if k.startswith("D_column")),
                       "A_line": all(v >= 0.9 for k, v in pc_rates.items() if k.startswith("A_line"))}
                for k, v in pc_rates.items():
                    G.record(f"PC {sn} {k}", v >= 0.9, value=v, threshold=">= 0.90 of 30 seeds", run=f"zl/{sn}")
                extra["pc"][sn] = {"rates": pc_rates, "informative": inf,
                                   "n": {k: len(v) for k, v in list(pce.items()) + list(pcf.items())}.__repr__()}
                curve = {str(f): {"detect": float(np.mean([x["det"] for x in v])),
                                  "recovered": float(np.mean([x["recovered"] for x in v])),
                                  "mean_gain": float(np.mean([x["gain"] for x in v])), "n_seeds": len(v)}
                         for f, v in sorted(pw.items())}
                extra["power"][sn] = curve
                G.record(f"P-E {sn}", curve["1.0"]["detect"] >= 0.9, value=curve["1.0"]["detect"],
                         threshold=">= 0.90 at f = 1.0", run=f"zl/{sn}")
    # Holm (two families over ZL 24 cells)
    for key, fam_list in (("p_family", zl_primary), ("q_worse", zl_primary)):
        adj = N.holm([cells[i][key] for i in fam_list])
        for i, a in zip(fam_list, adj):
            cells[i][key + "_holm"] = a
            cells[i]["holm_family_size"] = len(fam_list)
    verdict = G.verdict()
    extra["verdict"] = decide(cells, extra, verdict)
    doc = W.document("49r", "rounds_rerun/R49r/PREREG49R_READ_ORDER_PER_HAND.md", cells,
                     config={"transcriptions": RR.TIDS, "strata": {t: RR.strata_of(t) for t in RR.TIDS},
                             "n_null": RR.N_NULL, "n_ctrl": RR.N_CTRL, "addendum": "ADDENDUM49R_A.md"},
                     power=extra["power"], gates=verdict, extra=extra,
                     notes=["p_family = 1 - Phi(min(z_s, z_t)) (round-49 rule, parametric); p_emp = rank among 200 "
                            "shuffled-null search gains; p_emp_timm the same against Timm."])
    W.write(OUT, doc, overwrite="--overwrite" in sys.argv)
    tables(cells, extra)
    print("wrote", OUT)


def decide(cells, extra, verdict):
    gates = {g: v["passed"] for g, v in verdict["gates"].items()}
    by = {(c["transcription"], c["stratum"], c["statistic"]): c for c in cells}
    out = {"strata": {}}
    for sn in RR.strata_of("zl"):
        inf = extra["pc"][sn]["informative"]
        st = {"finds_order": [], "worse_holm": {}, "it_agrees": {}}
        for fam in FAMS:
            c = by[("zl", sn, f"gain_{fam}")]
            biased = extra["nc_lang"][f"{sn}/{fam}"]["search_biased"]
            finds = inf[fam] and not biased and c["p_family_holm"] < 0.05 and c["observed"] > 0
            if finds:
                st["finds_order"].append(fam)
            st["worse_holm"][fam] = c["q_worse_holm"] < 0.05
            ci = by.get(("it", sn, f"gain_{fam}"))
            if ci is not None:
                st["it_agrees"][fam] = bool(np.sign(ci["observed"] - ci["null_mean"]) == np.sign(c["observed"] - c["null_mean"])
                                            and ci["q_worse"] < 0.05) if fam != "A_line" else None
        st["powered_E"] = gates.get(f"P-E {sn}", False)
        st["informative"] = inf
        out["strata"][sn] = st
    ok = all(not v["finds_order"] for v in out["strata"].values())
    worse = all(v["worse_holm"][f] for v in out["strata"].values() for f in ("C_every_nth", "D_column", "E_columnar"))
    it_ok = all(v["it_agrees"].get(f) for v in out["strata"].values() for f in ("C_every_nth", "D_column", "E_columnar")
                if f in v["it_agrees"])
    if not ok:
        v = "DOES_NOT_REPLICATE"
    elif worse and it_ok:
        v = "REPLICATES"
    else:
        v = "NARROWER"
    out["verdict"] = v
    out["no_order_found_any_stratum"] = ok
    out["worse_all_strata_CDE"] = worse
    out["it_agrees_all"] = it_ok
    return out


def f3(x, nd=4):
    return "n/a" if x is None else f"{x:.{nd}f}"


def tables(cells, extra):
    L = ["# 49r tables", "", "## Best-order gain per stratum and family (gain = ratio(original) - ratio(best order))", "",
         "| tr | stratum | family | best order | gain | shuffled null mean (sd), max | z_s | Timm null mean (sd), max | z_t | p_family Holm | q_worse Holm |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, v in extra["families"].items():
        tid, sn, fam = k.split("/")
        c = next(c for c in cells if c["transcription"] == tid and c["stratum"] == sn and c["statistic"] == f"gain_{fam}")
        L.append(f"| {tid} | {sn} | {fam} | {v['best']} | {v['gain']:+.4f} | {v['shuf_mean']:+.4f} ({v['shuf_sd']:.4f}), {v['shuf_max']:+.4f} | "
                 f"{v['z_s']:.1f} | {v['timm_mean']:+.4f} ({v['timm_sd']:.4f}), {v['timm_max']:+.4f} | {v['z_t']:.1f} | "
                 f"{f3(c.get('p_family_holm'), 3)} | {f3(c.get('q_worse_holm'), 3)} |")
    L += ["", "## Own-shuffle nwce ratio of the transcribed order (200 within-page shuffles)", "", "| tr/stratum | ratio | z |", "|---|---|---|"]
    for k, v in extra["own_shuffle"].items():
        L.append(f"| {k} | {v['ratio']:.4f} | {v['z']:.1f} |")
    L += ["", "## Positive controls (ZL, recovery rate over 30 seeds)", ""]
    for sn, v in extra["pc"].items():
        L.append(f"- {sn}: " + ", ".join(f"{k} {r:.2f}" for k, r in sorted(v["rates"].items())) + f"; informative {v['informative']}")
    L += ["", "## Power (ZL, Bede with a length-5 columnar key on a fraction f of pages; detection = z >= 1.645 vs both nulls)", "",
          "| stratum | " + " | ".join(f"f={f}" for f in RR.PW_FRACTIONS) + " |", "|---|" + "---|" * len(RR.PW_FRACTIONS)]
    for sn, cv in extra["power"].items():
        L.append(f"| {sn} | " + " | ".join(f"{cv[str(f)]['detect']:.2f} (rec {cv[str(f)]['recovered']:.2f})" for f in RR.PW_FRACTIONS) + " |")
    L += ["", "## Language search null (ZL, seeds showing improvement of 30)", ""]
    for k, v in extra["nc_lang"].items():
        L.append(f"- {k}: biased={v['search_biased']}, " + ", ".join(f"{n} {v[n]['improves']}/{v[n]['n']}" for n in LANG4)
                 + f", encrypted identity {v['latin_encrypted_identity']}")
    L += ["", f"## Verdict: {extra['verdict']['verdict']}", "", "```", json.dumps(extra["verdict"], indent=1), "```"]
    TAB.write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
