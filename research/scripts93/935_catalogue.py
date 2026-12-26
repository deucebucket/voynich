#!/usr/bin/env python3
"""Round 93 step 2: merge primary labels (A) into the paragraph table -> results93/catalogue.json;
blind second labeller (B) agreement -> results93/kappa.json (Cohen's kappa per categorical label,
Spearman for roof length, gate kappa >= 0.60 / Spearman >= 0.70)."""
import json, glob, collections
import numpy as np
from scipy.stats import spearmanr
import common93 as C

import os
LABDIR = os.environ.get("LABELS93", "labels")
CAT = ["F", "LG", "LE", "R", "RE", "RG", "AT", "BR", "BW", "PL", "H8", "QTR", "QTL", "QBR", "QBL"]
NUM = ["RL", "RS_g", "RS_w", "LP"]


def load_labels(prefix):
    out = {}
    for f in sorted(glob.glob(str(C.WORK / LABDIR / f"{prefix}*.json"))):
        d = json.load(open(f))
        for k, v in d.items():
            if k.startswith("C" if prefix == "A" else "B"):
                out[k] = v
    return out


def kappa(a, b):
    cats = sorted(set(map(str, a)) | set(map(str, b)))
    if len(cats) < 2:
        return None
    ix = {c: i for i, c in enumerate(cats)}
    M = np.zeros((len(cats), len(cats)))
    for x, y in zip(a, b):
        M[ix[str(x)], ix[str(y)]] += 1
    n = M.sum()
    po = np.trace(M) / n
    pe = (M.sum(0) * M.sum(1)).sum() / n ** 2
    return float((po - pe) / (1 - pe)) if pe < 1 else None


def main():
    rows = C.load("paragraphs.json")["rows"]
    loc = C.load("located.json")["meta"]
    key = C.load("work/sheet_key.json")
    A, B = load_labels("A"), load_labels("B")
    # primary label files are named A*.json and hold C-ids; second-labeller files B*.json hold B-ids
    inv = {p: cid for cid, p in key["A"].items()}
    cat = []
    for r in rows:
        r = dict(r)
        r["loc"] = loc.get(r["par"], {"located": False})
        cid = inv.get(r["par"])
        r["crop_id"] = cid
        r["lab"] = A.get(cid) if cid else None
        cat.append(r)
    C.dump(C.RES / "catalogue.json", dict(note="one row per paragraph; lab = primary eye labels (LABEL_BRIEF.md)",
                                          n=len(cat), n_labelled=sum(1 for r in cat if r["lab"]), rows=cat))
    # agreement
    pairs = []
    for bid, p in key["B"].items():
        a = A.get(inv.get(p)); b = B.get(bid)
        if a and b:
            pairs.append((p, a, b))
    res = dict(n_pairs=len(pairs), labels={})
    for lab in CAT:
        xs = [(a.get(lab), b.get(lab)) for _, a, b in pairs if a.get(lab) is not None and b.get(lab) is not None]
        k = kappa([x for x, _ in xs], [y for _, y in xs]) if xs else None
        agree = float(np.mean([str(x) == str(y) for x, y in xs])) if xs else None
        res["labels"][lab] = dict(n=len(xs), kappa=k, agreement=agree, gate=(k is not None and k >= 0.60))
    for lab in NUM:
        xs = [(float(a.get(lab) or 0), float(b.get(lab) or 0)) for _, a, b in pairs
              if a.get(lab) is not None and b.get(lab) is not None]
        rho = float(spearmanr([x for x, _ in xs], [y for _, y in xs])[0]) if len(xs) > 5 else None
        mad = float(np.median([abs(x - y) for x, y in xs])) if xs else None
        res["labels"][lab] = dict(n=len(xs), spearman=rho, median_abs_diff=mad, gate=(rho is not None and rho >= 0.70))
    # F collapsed to the four letters + other, as a sensitivity view
    C.dump(C.RES / "kappa.json", res)
    for k, v in res["labels"].items():
        print(k, v)


if __name__ == "__main__":
    main()
