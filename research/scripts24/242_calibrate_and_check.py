#!/usr/bin/env python3
"""Round 24 calibration of the pigment threshold (chroma_min) and summary of the paint map.  Data only.
Negatives: pages of the 'stars' section (f103r-f116r: text, red star marks, few or no paint areas).
Positives: 12 herbal pages with large painted areas.  Output: data24/paint_calibration.json"""
import sys, json, pathlib, glob, copy
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import paintlib24 as P
B = P.BASE
rows = [json.loads(l) for l in open(B / "data" / "eva_words.jsonl")]
stars = sorted({r["page_id"] for r in rows if r["section"] == "stars"})
pos = ["f25v", "f88r", "f9v", "f33r", "f16r", "f2v", "f5v", "f21r", "f27r", "f43r", "f47r", "f52r"]
def path(l):
    g = glob.glob(str(P.SRC / f"*-{l}.jpg"))
    return g[0] if g else None
res = {}
for cm in (6.0, 9.0, 12.0, 15.0):
    cfg = copy.deepcopy(P.CFG); cfg["chroma_min"] = cm
    neg, pg = [], []
    for l in stars:
        if path(l):
            sh, _ = P.shares(P.classify(P.load_rgb(path(l)), cfg)["cls"]); neg.append(sum(sh[k] for k in ("green", "blue", "red_brown", "yellow_ochre", "other_pigment")))
    for l in pos:
        if path(l):
            sh, _ = P.shares(P.classify(P.load_rgb(path(l)), cfg)["cls"]); pg.append(sum(sh[k] for k in ("green", "blue", "red_brown", "yellow_ochre", "other_pigment")))
    res[str(cm)] = dict(negatives_n=len(neg), negatives_mean_paint_share=round(float(np.mean(neg)), 4), negatives_max=round(float(np.max(neg)), 4),
                        positives_n=len(pg), positives_mean_paint_share=round(float(np.mean(pg)), 4), positives_min=round(float(np.min(pg)), 4))
    print(cm, res[str(cm)], flush=True)
json.dump(dict(chosen_chroma_min=P.CFG["chroma_min"], sweep=res, negatives=stars, positives=pos,
               note="Negatives still contain red-painted star marks, stains and red-ink text, so their paint share is an upper bound on false positives."),
          open(B / "data24" / "paint_calibration.json", "w"), indent=1)
