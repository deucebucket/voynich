#!/usr/bin/env python3
"""Round 86 Voynich run (prereg scripts86/PREREG86_GAP_CLOSURE.md, issue #325).
Full corpus with page null (+ same-line reference, cells), bifolium null, descriptive edge shares.
-> results86/voynich.json"""
import sys, time, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common86 as C  # noqa: E402
import lib78  # noqa: E402

FIRST_UNITS = ["s", "d", "t", "o", "sh", "ch", "qo", "p", "f", "k", "y"]


def shares(tokens, gaps):
    recs = C.records(tokens, gaps)
    gapr = [r for r in recs if r["type"] == "gap"]
    gap_pages = {r["pg"] for r in gapr}
    after = [r["B"][0] for r in gapr]
    before = [r["A"][-1] for r in gapr]
    first, last, mid = [], [], []
    for l in C.line_list(tokens):
        if l["lt"] != "paragraph" or len(l["words"]) < 2 or l["pg"] not in gap_pages:
            continue
        w = l["words"]
        adj = set()
        for k in gaps.get(l["ln"], set()):
            adj |= {k - 1, k}
        if not l["pi"]:
            first.append(w[0])
        last.append(w[-1])
        mid += [w[j] for j in range(1, len(w) - 1) if j not in adj]
    def fs(ws):
        c = collections.Counter(x[0] for x in ws if not C.has_at(x))
        n = sum(c.values())
        return {u: c[u] / n for u in FIRST_UNITS} | {"n": n}
    def ls(ws):
        c = collections.Counter(x[-1] for x in ws if not C.has_at(x))
        n = sum(c.values())
        return {"m": c["m"] / n, "g": c["g"] / n, "m_or_g": (c["m"] + c["g"]) / n, "n": n}
    return {"first_unit": {"after_gap": fs(after), "line_first_gap_pages": fs(first), "middle_gap_pages": fs(mid)},
            "last_unit": {"before_gap": ls(before), "line_last_gap_pages": ls(last), "middle_gap_pages": ls(mid)}}


def main():
    t0 = time.time()
    voy = C.K.with_par(C.K.voynich())
    gaps, gstats = C.gap_map(voy)
    out = {"gap_extraction": gstats}
    out["page"] = C.analyse(voy, gaps, n_perm=2000, seed=8601, n_ref=10, n_swap=500, n_swap_perm=40,
                            n_draw=2000, cells=True, extra_refs=True)
    out["page"]["class"] = C.classify(out["page"])
    print("page done", round(time.time() - t0), out["page"]["class"]["label"], flush=True)
    bif, _ = lib78.bifolium_map(sorted({t["pg"] for t in voy}))
    out["bifolium"] = C.analyse(voy, gaps, n_perm=2000, seed=8611, n_ref=10, n_swap=200, n_swap_perm=40,
                                n_draw=2000, group_of=bif, edge=False)
    print("bifolium done", round(time.time() - t0), flush=True)
    out["shares"] = shares(voy, gaps)
    # Holm over cells x 5
    fam = {}
    for cell, row in out["page"]["cells"].items():
        if "gap" not in row:
            continue
        for m in C.MEASURES:
            fam[f"{cell}.{m}"] = row["gap"][m]["p"]
        for k in ("start", "end"):
            fam[f"{cell}.{k}"] = row["edge"][k]["p"]
    out["cells_holm"] = C.holm(fam)
    C.jdump(out, C.RES / "voynich.json")
    print("written", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
