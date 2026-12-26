#!/usr/bin/env python3
"""Round 28 step 5: the image feature (and the eye labels) against GC's v101 codes, per ZL letter (PREREG28 Q4,
feature check).  A crop gets a v101 code when its line, word and ZL letter identify one paired gallows uniquely.
Writes results28/v101_vs_image.json.
"""
import collections
import json

import numpy as np

import common28 as C
import importlib.util

spec = importlib.util.spec_from_file_location("F", C.BASE / "scripts28" / "282_feature.py")
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)


def cramers_v(a, b):
    n = len(a)
    ra, rb = collections.Counter(a), collections.Counter(b)
    if len(ra) < 2 or len(rb) < 2:
        return 0.0
    obs = collections.Counter(zip(a, b))
    chi = sum((obs.get((x, y), 0) - ra[x] * rb[y] / n) ** 2 / (ra[x] * rb[y] / n) for x in ra for y in rb)
    return float((chi / (n * (min(len(ra), len(rb)) - 1))) ** 0.5)


def main():
    recs = C.records()
    feats = {f["id"]: f for f in json.loads((C.R28 / "features.json").read_text())["records"]}
    pairs = json.loads((C.R28 / "v101_pairs.json").read_text())["rows"]
    idx = collections.defaultdict(list)
    for p in pairs:
        idx[(p["line"], p["word"], p["letter"])].append(p["code"])
    eye = {}
    for name in ("eye_labels_tuning.txt", "eye_labels_heldout.txt"):
        eye.update(F.read_labels(name))
    rng = np.random.default_rng(C.SEED)
    out = {}
    matched = []
    for r in recs:
        codes = idx.get((r["line"], r["word"], r["unit"]), [])
        if len(codes) == 1 and r["unit"] in C.LETTERS:
            matched.append(dict(id=r["id"], letter=r["unit"], code=codes[0], feat=feats[r["id"]].get("left"),
                                eye=eye.get(r["id"], ("-", "-"))[0]))
    for let in C.LETTERS:
        ms = [m for m in matched if m["letter"] == let and m["feat"] is not None]
        if not ms:
            continue
        a = [m["feat"] for m in ms]
        b = [m["code"] for m in ms]
        v = cramers_v(a, b)
        null = []
        bb = list(b)
        for _ in range(C.N_PERM):
            rng.shuffle(bb)
            null.append(cramers_v(a, bb))
        null = np.array(null)
        tab = collections.defaultdict(collections.Counter)
        for x, y in zip(b, a):
            tab[x][y] += 1
        etab = collections.defaultdict(collections.Counter)
        for m in ms:
            if m["eye"] not in ("-", "U"):
                etab[m["code"]][m["eye"]] += 1
        out[let] = dict(n=len(ms), v101_x_feature={k: dict(v_) for k, v_ in tab.items()}, cramers_v=v,
                        null_mean=float(null.mean()), null_sd=float(null.std(ddof=1)),
                        p=float((1 + (null >= v).sum()) / (C.N_PERM + 1)),
                        v101_x_eye={k: dict(v_) for k, v_ in etab.items()})
        print(let, out[let])
    C.dump(C.R28 / "v101_vs_image.json", dict(n_matched=len(matched), by_letter=out, matched=matched))


if __name__ == "__main__":
    main()
