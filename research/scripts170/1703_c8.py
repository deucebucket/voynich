#!/usr/bin/env python3
"""Round 170 Arm C: C8 section contrast inside each hand (R134 omnibus, scripts134/common134.analyze_omnibus).

Within-hand section pairs only (H1 herbal_A|pharmaceutical_A, H2 biological_B|herbal_B; H3 has one cell).
Also tabulates which hand each R134-certified pair belongs to.  Design: PREREG170 section 5.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import collections
import json
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "scripts134"))
import lib170 as X  # noqa: E402
import common134 as K  # noqa: E402

L = X.L
PAIRS = {"H1": ("herbal_A", "pharmaceutical_A"), "H2": ("biological_B", "herbal_B")}


def hand_of(u):
    return collections.Counter(t["hd"] for t in u["toks"]).most_common(1)[0][0]


def main():
    vu = K.C77.voynich_units()
    comp = collections.defaultdict(lambda: [0, 0])
    for u in vu:
        c = comp[(u["cell"], hand_of(u))]
        c[0] += len(u["toks"])
        c[1] += 1
    out = {"cell_by_hand": {f"{k[0]}|H{k[1]}": v for k, v in comp.items()}, "real": {}, "nc": {}, "pc": {}}
    for h, (a, b) in PAIRS.items():
        units = [u for u in vu if hand_of(u) == h[1] and u["cell"] in (a, b)]
        res = K.analyze_omnibus(units, 1000, [(a, b)], b=1, R=1000, d_win=6, seed=170800)
        out["real"][h] = {"units": {c: sum(1 for u in units if u["cell"] == c) for c in (a, b)},
                          "result": res["pairs"][f"{a}|{b}"]}
        print(h, res["pairs"][f"{a}|{b}"]["T_omnibus"], res["pairs"][f"{a}|{b}"]["z_M"],
              res["pairs"][f"{a}|{b}"]["p_emp"], flush=True)
        # controls: random bipartition into pseudo-cells of the same bifolium counts
        n_a = sum(1 for u in units if u["cell"] == a)
        for kind in ("NC", "PC"):
            hits = 0
            rows = []
            for s in range(30):
                rng = random.Random(170810 + s)
                idx = list(range(len(units)))
                rng.shuffle(idx)
                lab = {i: ("pcA" if k < n_a else "pcB") for k, i in enumerate(idx)}
                nu = []
                for i, u in enumerate(units):
                    toks = u["toks"]
                    if kind == "PC" and lab[i] == "pcB":
                        toks = L.L.shuffle_tokens(toks, "glyph_within_word", 170820 + s)
                    nu.append({"id": u["id"], "toks": toks, "cell": lab[i]})
                r = K.analyze_omnibus(nu, 1000, [("pcA", "pcB")], b=1, R=1000, d_win=6, seed=170830 + s)
                pr = r["pairs"]["pcA|pcB"]
                rows.append({"p": pr["p_emp"], "z": pr["z_M"]})
                hits += int(pr["p_emp"] < 0.05)
            out[kind.lower()][h] = {"hits_p05": hits, "n": 30, "rows": rows}
            print(h, kind, hits, "/30", flush=True)
    X.save_json(out, X.RES / "c8_within_hand.json")


if __name__ == "__main__":
    main()
