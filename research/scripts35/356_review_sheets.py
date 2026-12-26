#!/usr/bin/env python3
"""Round 35 helper: review sheets for the eye check (not results): every odd-glyph crop ordered by
code (results35/work/review/odd_NN.png) and the reference sample (ref_NN.png)."""
import json

import numpy as np

import common35 as C
import importlib.util

spec = importlib.util.spec_from_file_location("c353", C.BASE / "scripts35" / "353_cluster.py")
c353 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c353)


def main():
    z = np.load(C.R35 / "crops.npz")
    views = z["views"]
    meta = json.loads((C.R35 / "crops_meta.json").read_text())["records"]
    out = C.R35 / "work" / "review"
    out.mkdir(parents=True, exist_ok=True)
    odd = sorted([i for i, m in enumerate(meta) if m["source"] == "odd"],
                 key=lambda i: (int(meta[i]["code"][1:]), meta[i]["id"]))
    ref = [i for i, m in enumerate(meta) if m["source"] == "ref"]
    for name, lst in (("odd", odd), ("ref", ref)):
        for k in range(0, len(lst), 24):
            chunk = lst[k:k + 24]
            for i in chunk:
                meta[i]["_n"] = i
            c353.sheet(chunk, [dict(m, locus=f"{m['locus']} #{m.get('_n', '')}") for m in meta], views,
                       f"{name} {k // 24}", "", out / f"{name}_{k // 24:02d}.png", cols=6)
    print(len(odd), len(ref))


if __name__ == "__main__":
    main()
