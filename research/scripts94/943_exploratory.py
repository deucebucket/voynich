#!/usr/bin/env python3
"""Round 94 exploratory (NOT preregistered, labelled so in the report): is the paragraph-final
word set closer to ordinary mid-line words than ordinary line-final words are?

X1  PF vs MID word types (G, PF label permuted within bifolium among PF+MID), Voynich and controls.
X2  LF vs MID word types, same null (size of the ordinary line-end effect).
X3  per-word rates: PF, LF, MID for the closer-enrichment words.
Writes results94/exploratory.json.
"""
import collections
import numpy as np
import common94 as C


def gtest(D, name, a_mask, b_mask, test):
    T = D.T
    idx = np.nonzero(a_mask | b_mask)[0]
    lab = a_mask[idx].astype(np.int64)
    c = collections.Counter(T[i]["w"] for i in idx)
    val = [T[i]["w"] if c[T[i]["w"]] >= 5 else "<other>" for i in idx]
    v, nv = C.codes(val)
    z = np.zeros(len(idx), np.int64)
    r = C.perm_test(name, test, lab, lambda l: C.gstat3(z, l, v, 1, 2, nv), [D.bif[i] for i in idx])
    r["n_a"], r["n_b"] = int(lab.sum()), int(len(lab) - lab.sum())
    return r


def main():
    out = {}
    for name in ("voynich", "latin", "italian", "shuffled_voynich", "timm"):
        D = C.Data(name, C.build(name))
        o = {"X1_PF_vs_MID": gtest(D, name, D.PF, D.MID, "X1"),
             "X2_LF_vs_MID": gtest(D, name, D.LF, D.MID, "X2")}
        if name == "voynich":
            T = D.T
            rates = {}
            for lab, m in (("PF", D.PF), ("LF", D.LF), ("MID", D.MID)):
                idx = np.nonzero(m)[0]
                cc = collections.Counter(T[i]["w"] for i in idx)
                rates[lab] = (cc, len(idx))
            ws = ["daiin", "shedy", "chedy", "chey", "qokeey", "cheody", "okain", "okaiin", "olor", "odaiin",
                  "dy", "am", "dal", "dar", "aiin"]
            o["X3_rates"] = {w: {lab: rates[lab][0][w] / rates[lab][1] for lab in rates} for w in ws}
            o["X3_counts"] = {w: {lab: rates[lab][0][w] for lab in rates} for w in ws}
        out[name] = o
        print(name, {k: (round(v["z"], 1), v["p"]) for k, v in o.items() if k.startswith("X1") or k.startswith("X2")})
    C.jdump(out, C.RES / "exploratory.json")


if __name__ == "__main__":
    main()
