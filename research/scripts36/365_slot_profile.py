#!/usr/bin/env python3
"""Round 36, descriptive: what makes the Voynich slots differ.  For each section and
absolute slot, the first units, last units and words most over-represented in that slot
relative to all tokens of the same lines (lines n >= 3), with counts.  No test.
Writes results36/slot_profile.json."""
import sys, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common36 as C


def profile(lines):
    out = {}
    for kind in ("first", "last", "word"):
        tot = collections.Counter()
        per = {s: collections.Counter() for s in C.ABS}
        for _, l in lines:
            n = len(l)
            if n < 3:
                continue
            for i, t in enumerate(l):
                c = C.word_class(t, kind)
                tot[c] += 1
                per[C.ABS[C.slot_abs(i, n)]][c] += 1
        N = sum(tot.values())
        res = {}
        for s, cnt in per.items():
            ns = sum(cnt.values())
            rows = []
            for c, k in cnt.items():
                if k < (8 if kind == "word" else 15):
                    continue
                exp = tot[c] / N * ns
                rows.append((c, k, round(k / exp, 2)))
            rows.sort(key=lambda r: -r[2])
            res[s] = {"n": ns, "over": rows[:5],
                      "entropy_bits": round(C.ent_counts(__import__("numpy").array(list(cnt.values()))), 3)}
        out[kind] = res
    return out


def main():
    corp = C.corpora()
    out = {}
    for cell, lines in C.cells_for("voynich", corp["voynich"]).items():
        out[cell] = profile(lines)
    # closest same-page line pairs (k = slots differing among P1 P2 P3 L2 L1), biological
    import itertools
    bio = [(pg, l) for pg, l in C.cells_for("voynich", corp["voynich"])["biological"] if len(l) >= 5]
    pairs = []
    for (pa, la), (pb, lb) in itertools.combinations(bio, 2):
        if pa != pb:
            continue
        k = sum(la[i]["w"] != lb[i]["w"] for i in C.S5)
        if k <= 3:
            pairs.append({"k": k, "a": f"{la[0]['ln']}: " + " ".join(t["w"] for t in la),
                          "b": f"{lb[0]['ln']}: " + " ".join(t["w"] for t in lb)})
    out["_closest_pairs_biological"] = pairs
    C.dump(out, "slot_profile.json")
    for p in pairs[:6]:
        print(p)
    for cell in ("biological",):
        for kind in ("first", "last", "word"):
            for s in C.ABS:
                print(cell, kind, s, out[cell][kind][s]["over"][:4])


if __name__ == "__main__":
    main()
