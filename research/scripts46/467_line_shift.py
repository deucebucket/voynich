#!/usr/bin/env python3
"""Line-mapping check found by the recognizer (descriptive, after the preregistered scoring).

For every page of the 90 (train, validation and test), the model's reading of each line image is
scored against ZL line n (as mapped by round 17) and against ZL lines n-1 and n+1 of the same page.
A page is flagged "shifted" when the summed CER against a neighbouring line is lower than against
the mapped line by > 0.15.  Writes results46/line_shift46.json.
Run with the kraken venv python (torch).
"""
import collections
import json
import os
import sys

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common46 as C
import crnn46 as N

torch.set_num_threads(int(os.environ.get("EVAL_THREADS", "2")))


def main():
    LN = json.loads((C.RESULTS / "lines46.json").read_text())["lines"]
    model, alphabet = N.load(C.VAR / "models_crnn" / "voy" / "best.pt")
    l2c = {i + 1: c for i, c in enumerate(alphabet)}
    split = {}
    for nm in ("train", "val", "test"):
        for f in (C.VAR / "splits" / f"voy_{nm}.lst").read_text().split():
            split[os.path.basename(f)[:-4]] = nm
    by_page = collections.defaultdict(list)
    for l in LN:
        by_page[l["page"]].append(l)
    out = {}
    for page, ls in by_page.items():
        ls.sort(key=lambda l: int(l["id"].split(".")[1]))
        hyps = []
        for l in ls:
            a, _ = N.cached(l["name"], "voy", l)
            with torch.no_grad():
                pr = model(torch.from_numpy(a)[None, None]).softmax(2)[0].numpy()
            hyps.append("".join(l2c[x] for x, *_ in N.greedy(pr)))
        res = {}
        for k in (-1, 0, 1):
            e = n = 0
            for i, h in enumerate(hyps):
                j = i + k
                if 0 <= j < len(ls):
                    e += C.lev(h, ls[j]["zl"]); n += len(ls[j]["zl"])
            res[k] = e / max(1, n)
        best = min(res, key=res.get)
        out[page] = dict(split=collections.Counter(split.get(l["name"], "dropped") for l in ls).most_common(1)[0][0],
                         hd=ls[0]["hd"], se=ls[0]["se"], n_lines=len(ls), cer_shift={str(k): round(v, 4) for k, v in res.items()},
                         shifted=bool(best != 0 and res[0] - res[best] > 0.15), best_shift=best)
    flagged = {p: v for p, v in out.items() if v["shifted"]}
    C.dump(C.RESULTS / "line_shift46.json", dict(rule="flag if CER vs ZL line n+-1 beats line n by > 0.15", n_pages=len(out),
                                                 flagged=flagged, pages=out))
    print(len(flagged), "flagged:", {p: (v["split"], v["best_shift"], v["cer_shift"]) for p, v in flagged.items()})


if __name__ == "__main__":
    main()
