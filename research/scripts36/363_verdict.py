#!/usr/bin/env python3
"""Round 36: apply the preregistered gates and verdict rule to results36/t1_t2_t4.json and
results36/t3_labels.json.  Writes results36/verdict.json and prints the tables.

Gate (prereg): a test is informative only if every positive control (sim in the same
section, litany) passes and every negative control (Timm in the same section, Bede and
Italian bio-size slice and whole text) fails.  T1 "pass" = at least one real slot
(Holm p < 0.01) in every deciding cell.  T2 primary = suffix classes on (P1,P2,L2,L1);
A1 = suffix classes on (P1,P3,L1), used when the primary is uninformative.
"""
import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common36 as C

R = json.load(open(C.RES / "t1_t2_t4.json"))
T3 = json.load(open(C.RES / "t3_labels.json"))


def passed(r, test):
    if r is None:
        return None
    if test.startswith("T1"):
        return r["n_real"] > 0
    return bool(r["pass"])


def cell_pass(name, se, test):
    cells = [c for c in R[name] if c.split(":")[0] == se]
    split = [c for c in cells if ":" in c]
    dec = split if split else [se]
    vals = [passed(R[name][c].get(test), test) for c in dec if c in R[name]]
    vals = [v for v in vals if v is not None]
    return all(vals) if vals else None


def control_status(se, test):
    pos = {"sim": cell_pass("sim", se, test), "litany": passed(R["litany"]["all"].get(test), test)}
    neg = {"timm": cell_pass("timm", se, test)}
    for n in ("bede", "italian"):
        for c in ("bio_slice", "all"):
            neg[f"{n}:{c}"] = passed(R[n][c].get(test), test)
    ok = all(v is True for v in pos.values()) and all(v is False for v in neg.values())
    return {"positive": pos, "negative": neg, "informative": ok}


def main():
    tests = ["T1_fl", "T1_word", "T2_last", "T2_first", "T2A1_last", "T2A1_first", "T4"]
    sections = list(dict.fromkeys(c.split(":")[0] for c in R["voynich"]))
    out = {"sections": {}, "comparator_bede_nat": {t: passed(R["bede_nat"]["all"].get(t), t)
                                                    for t in tests}}
    for se in sections:
        row = {}
        for t in tests:
            cs = control_status(se, t)
            row[t] = {"voynich_pass": cell_pass("voynich", se, t), **cs}
        t2key = "T2_last" if row["T2_last"]["informative"] else "T2A1_last"
        t1 = row["T1_fl"]["voynich_pass"] and row["T1_fl"]["informative"]
        t2 = row[t2key]["voynich_pass"] if row[t2key]["informative"] else None
        t4 = row["T4"]["voynich_pass"] if row["T4"]["informative"] else None
        np_ = sum(1 for v in (t2, t4) if v)
        if t2 is None and t4 is None:
            verdict = "undetermined (T2 and T4 uninformative)"
        elif np_ == 2 and t1:
            verdict = "register-like layout supported"
        elif np_ >= 1:
            verdict = "partial"
        else:
            verdict = "not supported"
        if t2 is None:
            verdict += " (T2 uninformative; rests on T4)"
        t3 = T3["voynich"].get(se, {})
        row["_t2_used"] = t2key
        row["_verdict"] = verdict
        row["_T3_pass"] = t3.get("pass")
        out["sections"][se] = row
        print(f"\n== {se}: {verdict}  (T2 used {t2key})")
        for t in tests:
            r = row[t]
            print(f"  {t:12s} voy={r['voynich_pass']!s:5s} informative={r['informative']!s:5s} "
                  f"pos={r['positive']} neg={r['negative']}")
    print("\nbede_nat comparator:", out["comparator_bede_nat"])
    C.dump(out, "verdict.json")


if __name__ == "__main__":
    main()
