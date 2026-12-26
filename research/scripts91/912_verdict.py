#!/usr/bin/env python3
"""Round 91 verdict: positive-control gates, negative-control bias flags, plain-language range for
T3b/ISO, Voynich verdict by the prereg rules. Writes results91/verdict.json and results91/tables.md."""
import json
import common91 as C

DESIGNATED = {"K-SUB-S": ["T1a", "T3a"], "K-SUB-L": ["T3b", "ISO"], "K-ALB-S": ["T1a"],
              "K-NUL": ["T5a", "T5b"], "K-TRN-S": ["T6"], "ECHO": ["T4"]}
POSITIVE_DIR = {"T5a": 1, "T4": 1}   # two-sided tests whose designated detection must be positive
INFORM_BY = {"T1a": ["K-SUB-S", "K-ALB-S"], "T3a": ["K-SUB-S"], "T3b": ["K-SUB-L"], "ISO": ["K-SUB-L"],
             "T5a": ["K-NUL"], "T5b": ["K-NUL"], "T6": ["K-TRN-S"], "T4": ["ECHO"]}
PLAIN = ["latin", "italian", "subst_latin"]


def load(name):
    p = C.RES / (name.replace(":", "__") + ".json")
    return json.load(open(p)) if p.exists() else None


def sig(r, t):
    v = r["primary"][t]
    if not v["holm_sig"]:
        return False
    if t in POSITIVE_DIR:
        return v.get("z", 0) * POSITIVE_DIR[t] > 0
    return True


def fmt(v):
    if v is None or v != v:
        return "n/a"
    return "%.3g" % v


P7 = C.NEGATIVES + ["latin:PC-DBL", "italian:PC-DBL", "latin:PC-DBL50", "italian:PC-DBL50", "voynich"]


def part7():
    rows = {}
    for n in P7:
        p = C.RES / ("doubles_" + n.replace(":", "__") + ".json")
        if p.exists():
            rows[n] = json.load(open(p))
    sig7 = lambda r, t: "primary" in r and r["primary"][t]["holm_sig"]  # noqa: E731
    pc = all(sig7(rows[n], t) for n in ("latin:PC-DBL", "italian:PC-DBL") for t in ("T7a", "T7b"))
    biased = {t: [n for n in C.NEGATIVES if n in rows and sig7(rows[n], t)] for t in ("T7a", "T7b")}
    out = {"pc_pass": pc, "biased": biased, "rows": rows}
    v = rows.get("voynich")
    if v is not None and "primary" in v:
        cnt = [t for t in ("T7a", "T7b") if sig7(v, t) and v["primary"][t]["N3_p"] < 0.05 and pc
               and not biased[t]]
        out["voynich_counted"] = cnt
        out["verdict"] = "DOUBLE-KEYED" if cnt else "no opener-to-double link"
    return out


def main():
    R = {n: load(n) for n in C.CONTROLS + ["voynich"]}
    out = {"pc": {}, "biased": {}, "informative": {}, "range": {}}
    # positive controls
    for kind, tests in DESIGNATED.items():
        cell = {}
        for lang in ("latin", "italian"):
            r = R["%s:%s" % (lang, kind)]
            cell[lang] = {t: sig(r, t) for t in tests}
        out["pc"][kind] = {"cells": cell, "pass": all(all(c.values()) for c in cell.values())}
    # T1b T1c T2a T2b: informative if detected on K-SUB-S in both languages
    for t in ["T1b", "T1c", "T2a", "T2b"]:
        ok = all(sig(R["%s:K-SUB-S" % l], t) for l in ("latin", "italian"))
        out["informative"][t] = ok
    for t, kinds in INFORM_BY.items():
        out["informative"][t] = any(out["pc"][k]["pass"] for k in kinds)
    # HEAD classification
    head = {}
    for lang in ("latin", "italian"):
        r = R["%s:HEAD" % lang]
        fired = [t for t in C.OPENER_TESTS if sig(r, t)]
        rng_hit = []
        for t in ("T3b", "ISO"):
            rat = r["primary"][t]["ratio"]
            pr = [R[p]["primary"][t]["ratio"] for p in PLAIN]
            beyond = rat > max(pr) if t == "T3b" else rat < min(pr)
            if beyond and r["primary"][t]["holm_sig"]:
                rng_hit.append(t)
        t4pos = sig(r, "T4")
        head[lang] = {"opener_tests_fired": fired, "range_hits": rng_hit, "T4_positive": t4pos,
                      "classified_heading": not fired and not rng_hit and not t4pos}
    out["pc"]["HEAD"] = {"cells": head, "pass": all(h["classified_heading"] for h in head.values())}
    # negatives
    for t in C.OPENER_TESTS + ["T4"]:
        out["biased"][t] = [n for n in C.NEGATIVES if R[n]["primary"][t]["holm_sig"]]
    v = R["voynich"]
    if v is not None:
        ver = {"positives": {}, "counted": []}
        for t in C.TESTS:
            pv = v["primary"][t]
            entry = {"holm_sig": pv["holm_sig"], "z": pv.get("z"), "p": pv["p"]}
            if t in C.OPENER_TESTS:
                entry["N2_p"] = v["nulls"]["N2"][t]["p"]
                entry["N3_p"] = v["nulls"]["N3"][t]["p"]
                robust = entry["N2_p"] < 0.05 and entry["N3_p"] < 0.05
                entry["counted"] = bool(pv["holm_sig"] and out["informative"].get(t) and not out["biased"][t]
                                        and robust)
            elif t in ("T3b", "ISO"):
                pr = [R[p]["primary"][t]["ratio"] for p in PLAIN]
                beyond = pv["ratio"] > max(pr) if t == "T3b" else pv["ratio"] < min(pr)
                entry["beyond_plain_range"] = bool(beyond)
                entry["counted"] = bool(pv["holm_sig"] and beyond and out["informative"][t])
            else:
                entry["counted"] = bool(pv["holm_sig"])
            ver["positives"][t] = entry
            if entry["counted"]:
                ver["counted"].append(t)
        key = [t for t in ver["counted"] if t in C.OPENER_TESTS]
        per = [t for t in ver["counted"] if t in ("T3b", "ISO")]
        if key:
            ver["verdict"] = "KEY-LIKE"
        elif per:
            ver["verdict"] = "PER-PARAGRAPH ENCODING, NOT LINKED TO THE OPENER"
        else:
            ver["verdict"] = "HEADING-LIKE"
        t4 = v["primary"]["T4"]
        ver["T4_direction"] = ("echo (positive)" if t4["holm_sig"] and t4["z"] > 0 else
                               "avoid (negative)" if t4["holm_sig"] else "no echo effect")
        out["voynich"] = ver
    out["part7"] = part7()
    C.jdump(out, C.RES / "verdict.json")
    # tables
    names = C.CONTROLS + (["voynich"] if v is not None else [])
    L = ["# Round 91 tables (generated by 912_verdict.py)", "",
         "Primary null per test (N1 opener permutation within stratum; token null for T3b and ISO). "
         "Cells: z (Holm-significant marked *).", "",
         "| corpus | " + " | ".join(C.TESTS) + " |", "|---" * (len(C.TESTS) + 1) + "|"]
    for n in names:
        r = R[n]
        cells = []
        for t in C.TESTS:
            p = r["primary"][t]
            cells.append(fmt(p.get("z")) + ("*" if p["holm_sig"] else ""))
        L.append("| %s | %s |" % (n, " | ".join(cells)))
    L += ["", "Observed value / null mean (ratio) for T3b and ISO; share of paragraphs whose best order is "
          "the written one:", "", "| corpus | T3b ratio | ISO ratio | ISO obs | written-order best |",
          "|---|---|---|---|---|"]
    for n in names:
        r = R[n]
        L.append("| %s | %s | %s | %s | %s |" % (n, fmt(r["primary"]["T3b"]["ratio"]),
                                                 fmt(r["primary"]["ISO"]["ratio"]),
                                                 fmt(r["primary"]["ISO"]["obs"]), fmt(r["share_written_best"])))
    if v is not None:
        L += ["", "## Voynich, every null", "",
              "| test | obs | N1 mean | N1 sd | z N1 | p N1 | p Holm | p N2 | p N3 |", "|---" * 10 + "|"]
        for t in C.TESTS:
            p = v["primary"][t]
            n2 = v["nulls"].get("N2", {}).get(t, {}).get("p") if t not in C.TOKEN_NULL else None
            n3 = v["nulls"].get("N3", {}).get(t, {}).get("p") if t not in C.TOKEN_NULL else None
            L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                t + (" (token null)" if t in C.TOKEN_NULL else ""), fmt(p["obs"]), fmt(p.get("null_mean")),
                fmt(p.get("null_sd")), fmt(p.get("z")), fmt(p["p"]), fmt(p["p_holm"]), fmt(n2), fmt(n3)))
        L += ["", "Voynich opener classes: " + ", ".join("%s %d" % (c, s) for c, s in
                                                         zip(v["classes"], v["class_sizes"])),
              "", "Voynich best reading order counts: " + json.dumps(v["best_order_counts"])]
    p7 = out["part7"]
    L += ["", "## Part 7: opener -> doubled word (separate family, Holm over T7a, T7b)", "",
          "| corpus | scored paragraphs | T7a obs | T7a z | T7a p | T7b obs | T7b z | T7b p | Holm sig | N3 p (a, b) |",
          "|---" * 10 + "|"]
    for n, r in p7["rows"].items():
        if "primary" not in r:
            L.append("| %s | %d | %s |||||||" % (n, r["n_scored"], r["status"]))
            continue
        a, b = r["primary"]["T7a"], r["primary"]["T7b"]
        L.append("| %s | %d | %s | %s | %s | %s | %s | %s | %s | %s, %s |" % (
            n, r["n_scored"], fmt(a["obs"]), fmt(a["z"]), fmt(a["p"]), fmt(b["obs"]), fmt(b["z"]), fmt(b["p"]),
            ",".join(t for t in ("T7a", "T7b") if r["primary"][t]["holm_sig"]) or "none",
            fmt(a["N3_p"]), fmt(b["N3_p"])))
    open(C.RES / "tables.md", "w").write("\n".join(L) + "\n")
    print(json.dumps({k: out[k] for k in ("pc", "biased", "informative")}, indent=1))
    if v is not None:
        print(json.dumps(out["voynich"], indent=1))


if __name__ == "__main__":
    main()
