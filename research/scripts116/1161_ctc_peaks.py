#!/usr/bin/env python3
"""Round 116 step 1: glyph-agnostic CTC peak positions per mapped line (prereg section 2b).

v2: round 108 OCR v2 greedy reading (book_reading108.json, reader v1map_v2): the centre of each unit's frame box,
    mapped into the line frame.  Unit labels are discarded.
v1: round 46's CRNN greedy decode of round 108's r46 inputs: for each run of non-blank, non-space frames the frame
    of maximum probability; column c0 + (4t + 2) * (c1 - c0) / W (round 112's mapping).  Labels are discarded.
Output: var/round116/peaks/<page>.json  {line: {"v2": [x...], "v1": [x...], "v1_space": [x...]}} (resumable).
"""
import json
import sys
import time

import numpy as np
import torch

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib116 as L  # noqa: E402
import crnn46 as N  # noqa: E402

torch.set_num_threads(2)
OUT = L.VAR / "peaks"


def main():
    reading = json.loads(L.READING108.read_text())
    r108 = {}
    for page, lns in reading["pages"].items():
        for ln in lns:
            if ln["kind"] == "zl_line":
                r108[f"{page}:{ln['n']}"] = ln
    model, alpha = N.load(L.MODEL46)
    model.eval()
    sp = alpha.index(" ") + 1
    lines = L.load_lines()
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    for pi, page in enumerate(sorted(lines)):
        f = OUT / f"{page}.json"
        if f.exists():
            continue
        res = {}
        for r in lines[page]:
            lid = r["id"].replace(".", ":")
            d = dict(v2=[], v1=[], v1_space=[])
            rl = r108.get(lid)
            if rl:
                P = np.array([[(u["box"][0] + u["box"][2]) / 2, (u["box"][1] + u["box"][3]) / 2] for u in rl["units"]
                              if u["u"] != " "]).reshape(-1, 2)
                if len(P):
                    d["v2"] = [round(float(x), 1) for x in sorted(L.to_frame(P, r["theta"], r["ty"])[:, 0])]
            npy = L.IN_R46 / f"{r['name']}.npy"
            if npy.exists() and r.get("r46"):
                a = np.load(npy).astype(np.float32)
                with torch.no_grad():
                    pr = model(torch.from_numpy(a)[None, None]).softmax(2)[0].numpy()
                best = pr.argmax(1)
                c0, c1 = r["r46"]["c0"], r["r46"]["c1"]
                sx = (c1 - c0) / a.shape[1]
                t = 0
                T = len(best)
                while t < T:
                    b = best[t]
                    if b == 0:
                        t += 1
                        continue
                    u = t
                    while u + 1 < T and best[u + 1] == b:
                        u += 1
                    tm = t + int(pr[t:u + 1, b].argmax())
                    x = round(float(c0 + (4 * tm + 2) * sx), 1)
                    (d["v1_space"] if b == sp else d["v1"]).append(x)
                    t = u + 1
            res[lid] = d
        L.dump(f, res)
        L.log("1161_ctc_peaks", f"{page} {len(res)} lines ({pi + 1}/{len(lines)}, {time.time() - t0:.0f}s)")
    L.log("1161_ctc_peaks", "DONE")


if __name__ == "__main__":
    main()
