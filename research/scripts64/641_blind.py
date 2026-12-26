#!/usr/bin/env python3
"""Round 64: tagging sheets with random codes (pass 1: all figures, seed 6400; pass 2: random 20%, seed 6401),
parsing of the tag files, and Cohen's kappa.
  python3 641_blind.py sheets   -> results64/sheets/p{1,2}_NN.png, results64/blind_key.json (key NOT given to taggers)
  python3 641_blind.py parse    -> data64/figures_pass1.json, results64/kappa.json"""
import json, random, string, sys
from collections import Counter
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from lib64 import *

VOC = dict(clothing=["nude", "clothed", "unclear"], container=["none", "tub", "other"],
           headwear=["none", "cap", "crown", "band", "unclear"], starlink=["hand", "line", "free", "none"],
           hand=["viewer-left", "viewer-right", "both", "none", "unclear"])
BIN = dict(clothing=("nude", "clothed"), container=("tub", "none"), headwear=(("cap", "crown", "band"), ("none",)),
           starlink=("hand", "line"), hand=("viewer-left", "viewer-right"))

def codes(n, rng):
    s = set()
    while len(s) < n:
        s.add("".join(rng.choice(string.ascii_uppercase) for _ in range(4)))
    return sorted(s, key=lambda _: rng.random())

def sheets():
    figs = json.load(open(OUT / "figures_geom.json"))
    ids = [r["fid"] for r in figs]
    (OUT / "sheets").mkdir(exist_ok=True)
    key = {}
    f = ImageFont.load_default(size=30)
    for pas, seed, sel in ((1, 6400, None), (2, 6401, 0.2)):
        rng = random.Random(seed)
        L = ids[:]
        if sel:
            L = rng.sample(L, round(sel * len(L)))
        rng.shuffle(L)
        cs = codes(len(L), rng)
        key[f"pass{pas}"] = dict(zip(cs, L))
        for s in range(0, len(L), 16):
            sh = Image.new("RGB", (4 * 440, 4 * 480), (128, 128, 128)); dr = ImageDraw.Draw(sh)
            for k, (c, i) in enumerate(zip(cs[s:s + 16], L[s:s + 16])):
                im = Image.open(OUT / "crops" / f"{i}.png")
                x, y = (k % 4) * 440 + 10, (k // 4) * 480 + 45
                sh.paste(im, (x + (420 - im.size[0]) // 2, y + (420 - im.size[1]) // 2))
                dr.text((x, y - 40), c, fill=(255, 255, 255), font=f)
            sh.save(OUT / "sheets" / f"p{pas}_{s // 16 + 1:02d}.png")
    json.dump(key, open(OUT / "blind_key.json", "w"), indent=1)
    print({k: len(v) for k, v in key.items()})

def parse_file(path, key):
    out = {}
    for line in open(path):
        line = line.split("#")[0].strip()
        if not line: continue
        code, _, rest = line.partition(":")
        code = code.strip()
        kv = dict(t.split("=", 1) for t in rest.split())
        assert set(kv) == set(VOC), (code, kv)
        for a, v in kv.items():
            assert v in VOC[a], (code, a, v)
        assert code in key, code
        out[key[code]] = kv
    missing = set(key.values()) - set(out)
    assert not missing, ("missing", len(missing), sorted(missing)[:5])
    return out

def binv(a, v):
    pos, neg = BIN[a]
    pos = pos if isinstance(pos, tuple) else (pos,); neg = neg if isinstance(neg, tuple) else (neg,)
    return 1 if v in pos else (0 if v in neg else None)

def kappa(x, y, cats):
    n = len(x)
    if n == 0: return None
    po = sum(a == b for a, b in zip(x, y)) / n
    cx, cy = Counter(x), Counter(y)
    pe = sum(cx[c] * cy[c] for c in cats) / n / n
    return None if pe == 1 else round((po - pe) / (1 - pe), 3)

def parse():
    key = json.load(open(OUT / "blind_key.json"))
    P1 = parse_file(DAT / "tags_pass1.txt", key["pass1"])
    P2 = parse_file(DAT / "tags_pass2.txt", key["pass2"])
    json.dump(P1, open(DAT / "figures_pass1.json", "w"), indent=1)
    json.dump(P2, open(DAT / "figures_pass2.json", "w"), indent=1)
    ids = sorted(P2)
    res = {}
    for a in VOC:
        x = [P1[i][a] for i in ids]; y = [P2[i][a] for i in ids]
        kf = kappa(x, y, VOC[a])
        bx = [binv(a, v) for v in x]; by = [binv(a, v) for v in y]
        pairs = [(u, v) for u, v in zip(bx, by) if u is not None and v is not None]
        kb = kappa([u for u, _ in pairs], [v for _, v in pairs], [0, 1]) if pairs else None
        res[a] = dict(n=len(ids), agree_full=round(sum(u == v for u, v in zip(x, y)) / len(ids), 3), kappa_full=kf,
                      n_bin=len(pairs), agree_bin=round(sum(u == v for u, v in pairs) / max(len(pairs), 1), 3), kappa_bin=kb,
                      pass1=dict(Counter(x)), pass2=dict(Counter(y)),
                      flag="unreliable" if (kb is None or kb < 0.4) else ("moderate" if kb < 0.6 else "ok"))
    json.dump(res, open(OUT / "kappa.json", "w"), indent=1)
    for a, r in res.items(): print(a, r)

if __name__ == "__main__":
    {"sheets": sheets, "parse": parse}[sys.argv[1]]()
