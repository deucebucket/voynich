#!/usr/bin/env python3
"""Read lines with one model ("reader") and store greedy readings, per-unit confidence and frame
log-probabilities (for the LM decoder).

    python3 scripts108/1083_read.py <reader> [splits]     splits default: test,val

Readers:
  v1pub       round 46's model on round 46's published crops (round-17 rows)         = v1 as published
  v1map       round 46's model on round 46's crop rule at the line-map row          = v1 on corrected lines
  v1map_v2    round 46's model on the v2 crops (descriptive)
  <run>       a round-108 run (VAR/models/<run>/best.pt) on its own crop kind
  <run>+heads the same with per-scribe heads (VAR/models/<run>/heads.pt)
Writes VAR/read/<reader>/<split>.json (+ .npz log-probs).  Test pages are read, never trained on.
"""
import json
import os
import sys

import numpy as np
import torch

import common108 as C
import crnn108 as N

torch.set_num_threads(int(os.environ.get("EVAL_THREADS", "2")))
V1 = C.DATA_ROOT / "var" / "round46" / "models_crnn" / "voy" / "best.pt"


def model_of(reader):
    """-> (model, alphabet, crop kind, use_heads)"""
    if reader.startswith("v1"):
        sys.path.insert(0, str(C.BASE / "scripts46"))
        import crnn46 as N46
        m, alpha = N46.load(V1)
        crop = {"v1pub": "pub46", "v1map": "r46", "v1map_v2": "v2"}[reader]
        return m, alpha, crop, False
    run, heads = reader.split("+")[0], reader.endswith("+heads")
    tr = __import__("1082_train")
    cfg = tr.cfg_of(run)
    m, alpha, _ = N.load(C.VAR / "models" / run / ("heads.pt" if heads else "best.pt"))
    return m, alpha, cfg["crop"], heads


def arr(crop, name):
    if crop == "pub46":
        return np.load(C.DATA_ROOT / "var" / "round46" / "cache64" / f"{name}.npy")
    return np.load(C.VAR / "in" / crop / f"{name}.npy").astype(np.float32)


def main():
    reader = sys.argv[1]
    splits = (sys.argv[2] if len(sys.argv) > 2 else "test,val").split(",")
    model, alpha, crop, heads = model_of(reader)
    l2c = {i + 1: c for i, c in enumerate(alpha)}
    L = json.loads((C.RESULTS / "lines108.json").read_text())["lines"]
    od = C.VAR / "read" / reader
    od.mkdir(parents=True, exist_ok=True)
    for sp in splits:
        if sp == "book":
            rows = [r for r in L if r["split"] not in ("train",)] + [r for r in L if r["split"] == "train"]
        else:
            rows = [r for r in L if r["split"] == sp]
        out, lps = [], {}
        with torch.no_grad():
            for r in rows:
                a = arr(crop, r["name"])
                head = r["hand"] if heads else None
                lg = model(torch.from_numpy(np.ascontiguousarray(a, dtype=np.float32))[None, None], head=head) \
                    if not reader.startswith("v1") else model(torch.from_numpy(a)[None, None])
                lp = lg.log_softmax(2)[0].numpy()
                pr = np.exp(lp)
                units = [dict(u=l2c[l], s=s, e=e, conf=round(cf, 4)) for l, s, e, cf in N.greedy(pr)]
                out.append(dict(id=r["id"], name=r["name"], page=r["page"], hand=r["hand"], split=r["split"],
                                status=r["status"], hyp="".join(u["u"] for u in units), units=units,
                                width=int(a.shape[1]), zl=r.get("zl"), rf=r.get("rf"), zl_kinds=r.get("zl_kinds")))
                if sp != "book":
                    lps[r["name"]] = lp.astype(np.float16)
        C.dump(od / f"{sp}.json", dict(reader=reader, crop=crop, alphabet=alpha, lines=out))
        if lps:
            np.savez_compressed(od / f"{sp}_lp.npz", **lps)
        print(reader, sp, len(out))


if __name__ == "__main__":
    main()
