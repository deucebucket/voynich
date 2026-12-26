#!/usr/bin/env python3
"""Round 93 multiplicity (PREREG93f deviation 3): every family's p-values, Holm within family (as stored)
and Holm over all families together. -> results93/families.json"""
import common93 as C


def main():
    fams = {}
    t = C.load("tests.json")["tests"]
    fams["step3"] = {k: v["p"] for k, v in t.items() if "p" in v}
    c = C.load("counting.json")["tests"]
    fams["step5"] = {k: v["p"] for k, v in c.items()}
    b = C.load("cistercian.json")
    fams["93b"] = {k: b["M1"][k]["p"] for k in b["family"]}
    m = C.load("number_match.json")["tests"]
    fams["93c"] = {f"{k}.{s}": v[s]["p"] for k, v in m.items() if not v.get("skipped") for s in ("exact", "spearman")}
    d = C.load("number_signatures.json")
    fams["93d"] = {f"{mp}.{s}": d[mp][s]["p"] for mp in ("M1", "M2", "M3") for s in ("S1", "S2", "S5", "S4a", "S4b")
                   if s in d[mp]}
    e = C.load("number_word.json")
    fams["93e"] = {k: v["p"] for k, v in e.items() if isinstance(v, dict) and "p_holm" in v}
    # label gates (PREREG93 step 2): a family or test resting on a label that failed its kappa gate is
    # reported as descriptive and kept out of the gated-in Holm
    gate = {k: v["gate"] for k, v in C.load("kappa.json")["labels"].items()}
    need = {"step5": ["LG", "LP", "LE", "BR", "R", "RE", "AT", "BW", "PL", "RL"],
            "93b": ["QTR", "QTL", "QBR", "QBL"], "93d": ["QTR", "QTL", "QBR", "QBL"]}
    gated_out = {f: [l for l in ls if not gate.get(l, False)] for f, ls in need.items()}
    gated_out = {f: v for f, v in gated_out.items() if v}
    n93c_out = []
    for k in list(fams["93c"]):
        nk = k.split("x")[0]
        labs = {"N1": need["93b"], "N2": need["93b"], "N3": need["93b"], "N4": ["LP"],
                "N5": ["LP", "LE", "BR", "R", "RE", "AT", "BW", "PL"]}[nk]
        if not all(gate.get(l, False) for l in labs):
            n93c_out.append(k)
    allk = [(f, k) for f, d_ in fams.items() for k in d_]
    gk = [(f, k) for f, k in allk if f not in gated_out and not (f == "93c" and k in n93c_out)]
    rej_g, adj_g = C.holm([fams[f][k] for f, k in gk])
    rej, adj = C.holm([fams[f][k] for f, k in allk])
    within = {}
    for f, d_ in fams.items():
        ks = list(d_)
        r, a = C.holm([d_[k] for k in ks])
        within[f] = {k: dict(p=d_[k], p_holm_family=aa, sig_family=bool(rr)) for k, aa, rr in zip(ks, a, r)}
    for (f, k), a, r in zip(allk, adj, rej):
        within[f][k].update(p_holm_overall=a, sig_overall=bool(r))
    for (f, k), a, r in zip(gk, adj_g, rej_g):
        within[f][k].update(p_holm_gated_in=a, sig_gated_in=bool(r))
    out = dict(n_total=len(allk), n_gated_in=len(gk), gated_out_families=gated_out, gated_out_93c=n93c_out,
               sig_gated_in={f: [k for k, v in d_.items() if v.get("sig_gated_in")] for f, d_ in within.items()}, n_by_family={f: len(d_) for f, d_ in fams.items()},
               sig_family={f: [k for k, v in d_.items() if v["sig_family"]] for f, d_ in within.items()},
               sig_overall={f: [k for k, v in d_.items() if v["sig_overall"]] for f, d_ in within.items()},
               tests=within)
    C.dump(C.RES / "families.json", out)
    print(out["n_total"], out["n_by_family"], out["sig_family"], out["sig_overall"])


if __name__ == "__main__":
    main()
