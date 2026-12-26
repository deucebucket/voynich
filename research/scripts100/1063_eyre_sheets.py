"""Addendum Eyre 1392 (dated, exploratory): contact sheets of all Hudd marks, ids only (no dates), for by-eye labelling
of two documented elements (bar with curled/forked ends; 'sign of four').  Pass 1 = all marks, pass 2 = seeded 20% in a different order."""
import json, random
from pathlib import Path
import numpy as np, cv2
BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "results100/eyre_sheets"; OUT.mkdir(parents=True, exist_ok=True)
marks = json.load(open(BASE / "data31/merchant_marks/index.json"))["marks"]
ids = [m["hudd_no"] for m in marks]
def tile(n, S=230):
    im = cv2.imread(str(BASE / ("data31/merchant_marks/marks/%s.png" % n)), cv2.IMREAD_UNCHANGED)
    a = im[..., 3] > 100 if im.shape[2] == 4 else im.mean(-1) < 128
    g = np.where(a, 0, 255).astype(np.uint8)
    ys, xs = np.nonzero(g < 128); g = g[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    s = (S - 50) / max(g.shape); g = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    t = np.full((S, S), 255, np.uint8); y0, x0 = (S - 20 - g.shape[0]) // 2 + 20, (S - g.shape[1]) // 2
    t[y0:y0 + g.shape[0], x0:x0 + g.shape[1]] = g
    cv2.putText(t, "#%s" % n, (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.55, 0, 1); cv2.rectangle(t, (0, 0), (S - 1, S - 1), 150, 1)
    return t
def sheets(lst, prefix, per=24, cols=6):
    out = []
    for k in range(0, len(lst), per):
        ch = lst[k:k + per]; ts = [tile(n) for n in ch]
        while len(ts) % cols: ts.append(np.full_like(ts[0], 255))
        rows = [np.hstack(ts[i:i + cols]) for i in range(0, len(ts), cols)]
        p = OUT / ("%s_%02d.png" % (prefix, k // per)); cv2.imwrite(str(p), np.vstack(rows)); out.append(p.name)
    return out
a = list(ids); random.Random("100b:pass1").shuffle(a)
b = random.Random("100b:blind20").sample(ids, round(0.2 * len(ids))); random.Random("100b:pass2").shuffle(b)
json.dump(dict(pass1=sheets(a, "p1"), pass2=sheets(b, "p2"), pass2_ids=sorted(b)), open(OUT / "manifest.json", "w"))
print(len(a), len(b))
