#!/usr/bin/env python3
"""Round 20: summary tables from results20/genre_tests.json, results20/crossline.json and the round-19 Voynich/Bede results."""
import json, pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
R20, R19 = BASE / "results20", BASE / "results19"
gt = json.load(open(R20 / "genre_tests.json"))
cl = json.load(open(R20 / "crossline.json"))
vd = json.load(open(R19 / "doubling_voynich.json")); vl = json.load(open(R19 / "lineend_voynich.json"))
dc = json.load(open(R19 / "doubling_controls.json")); lc = json.load(open(R19 / "lineend_controls.json"))


def f(x, d=2):
    return "n/a" if x is None else f"{x:.{d}f}"


def row(name, n, dbl, le, crl=None):
    s = dbl["stats"]; D = s["n_doubles"]
    b = le["T2b_refrain"]["R"]; t = le["T2c_template"]
    s1, s2 = t["S1"]["within_line_null"], t["S2"]["line_order_null"]
    lf = le["T2a_line_final"]
    top = ", ".join(f"{r['word']}({r['O']}/{r['n']},z{r['z']:.0f})" for r in lf["enriched"][:3])
    over = ", ".join(f"{r['word']}({r['O']} v {r['E_pagelocal']:.1f})" for r in dbl["selectivity"]["over"][:3])
    return {"name": name, "tokens": n, "dbl": f"{D['real']:.0f} v {f(D['null_mean'],1)}", "dbl_ratio": f(D["ratio"]), "dbl_z": f(D["z"], 1),
            "p3_2": f(s["p3_given_2"]["real"], 3), "near_around": f"{f(s['near_around_doubles']['real'],3)} ({f(s['near_around_doubles']['z'],1)})",
            "pos": f"{s['pos_init_only']['real']:.0f}/{s['pos_mid']['real']:.0f}/{s['pos_final_only']['real']:.0f}", "over": over or "-",
            "n_enr": lf["n_enriched"], "enr_top": top or "-", "R": f"{f(b['ratio'])} (z {f(b['z'],1)})", "R_verdict": le["T2b_verdict"],
            "S1": f"{f(s1['ratio'])} (z {f(s1['z'],1)})", "S2": f"{f(s2['ratio'])} (z {f(s2['z'],1)})", "tpl": le["T2c_verdict"],
            "cross": (f"{crl['cross_line_pairs']['real']:.0f} v {f(crl['cross_line_pairs']['null_mean'],1)} (z {f(crl['cross_line_pairs']['z'],1)})" if crl else "n/a"),
            "same_lines": crl["identical_consecutive_lines"] if crl else "n/a"}


rows = [row("VOYNICH", 35070, vd, vl, cl["voynich"])]
for k in ("latin_bede", "italian_dante"):
    for seg in ("pseudo", "natural"):
        key = f"{k}:{seg}"
        if key in lc["texts"] and k in dc["texts"] and seg == "pseudo":
            rows.append(row(key + " (r19)", dc["texts"][k]["n_tokens"], dc["texts"][k], lc["texts"][key], cl.get(key)))
for k, v in gt.items():
    if "error" in v:
        print("ERR", k); continue
    rows.append(row(k, v["n_tokens"], v["doubling"], v["lineend"], cl.get(k)))
json.dump(rows, open(R20 / "summary_rows.json", "w"), indent=1)
cols = [("name", "text"), ("tokens", "tok"), ("dbl", "doubles (obs v null)"), ("dbl_ratio", "ratio"), ("dbl_z", "z"), ("p3_2", "P(3+|2+)"), ("pos", "init/mid/final"),
        ("near_around", "near-copy around doubles (z)"), ("over", "words over-doubled"), ("cross", "cross-line repeats"), ("same_lines", "identical consecutive lines")]
cols2 = [("name", "text"), ("n_enr", "n line-final enriched"), ("enr_top", "top enriched"), ("R", "refrain R ratio"), ("R_verdict", "refrain"), ("S1", "S1"), ("S2", "S2"), ("tpl", "template")]
out = []
for cs in (cols, cols2):
    out.append("| " + " | ".join(c[1] for c in cs) + " |")
    out.append("|" + "---|" * len(cs))
    for r in rows:
        out.append("| " + " | ".join(str(r[c[0]]) for c in cs) + " |")
    out.append("")
(R20 / "summary_tables.md").write_text("\n".join(out))
print("\n".join(out))
