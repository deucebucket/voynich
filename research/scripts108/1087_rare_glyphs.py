#!/usr/bin/env python3
"""O6: a separate classifier for the odd glyphs (@-codes), trained only on font v3 renderings.

    EVAL_THREADS=2 python3 scripts108/1087_rare_glyphs.py <run used for forced alignment>

Classes: the @-codes whose font v3 glyph is traced (README table: not 'placeholder', not 'alias'), 45.
Training images: each class typed as '@NNN;' in the six families, 64 x 64, with random scale, shift,
rotation, stroke width, blur, fading and paper noise (300 per class and family).
Positive control: trained on Hand1/2/3/5 renderings, tested on the unified family (Hand 4 is the unified
font renamed, so it is left out of that training too).
Real crops: every plain @-code in a ZL label of a mapped line is located by forced CTC alignment with
the given run's model (its frames -> columns of the v2 crop), cut +-6 px around it, height 64, padded
square.  Reported separately for non-training lines (prereg) and for all lines (added: the classifier
never saw any real crop, so training lines are out-of-sample for it as well; only the location used a
model trained on them).  Top-1 / top-5 accuracy against chance.  Writes results108/rare_glyphs108.json
and results108/rare_glyphs_crops.png.
"""
import json
import os
import random
import re
import sys

import numpy as np
import torch
import torch.nn as nn
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ND

import common108 as C
import crnn108 as N
import synth108 as S

torch.set_num_threads(int(os.environ.get("EVAL_THREADS", "2")))
PER = 300


def classes():
    s = (C.BASE / "results95" / "font_v3" / "README.md").read_text()
    rows = re.findall(r"^\| (at\d+) \| odd \((\w+)\) \| `@(\d+);` \| [^|]*\|[^|]*\| ([^|]*)\|", s, re.M)
    return sorted(int(r[2]) for r in rows if "placeholder" not in r[3] and "alias" not in r[3])


def render(code, fam, rng):
    size = rng.randint(90, 130)
    f = ImageFont.truetype(str(S.FONT_DIR / fam / f"{fam}.otf"), size, layout_engine=ImageFont.Layout.RAQM)
    img = Image.new("L", (256, 256), 0)
    ImageDraw.Draw(img).text((128 + rng.randint(-10, 10), 150 + rng.randint(-10, 10)), f"@{code};", font=f,
                             fill=255, anchor="ms")
    img = img.rotate(rng.uniform(-8, 8), resample=Image.BILINEAR)
    a = np.asarray(img, np.float32) / 255
    ys, xs = np.nonzero(a > 0.2)
    if ys.size == 0:
        return None
    a = a[max(0, ys.min() - 8):ys.max() + 8, max(0, xs.min() - 8):xs.max() + 8]
    a = square(a)
    if rng.random() < 0.5:
        a = ND.grey_dilation(a, size=(2, 2)) if rng.random() < 0.5 else ND.grey_erosion(a, size=(2, 2))
    a = ND.gaussian_filter(a, rng.uniform(0.3, 1.2)) * rng.uniform(0.4, 0.9)
    nr = np.random.default_rng(rng.randrange(1 << 30))
    a = a + rng.uniform(0.03, 0.15) + nr.standard_normal(a.shape) * 0.03
    return np.clip(a, 0, 1).astype(np.float32)


def square(a, n=64):
    h, w = a.shape
    s = max(h, w)
    b = np.zeros((s, s), np.float32)
    b[(s - h) // 2:(s - h) // 2 + h, (s - w) // 2:(s - w) // 2 + w] = a
    return np.asarray(Image.fromarray((b * 255).astype(np.uint8)).resize((n, n), Image.LANCZOS), np.float32) / 255


class Net(nn.Module):
    def __init__(self, k):
        super().__init__()
        def blk(i, o):
            return [nn.Conv2d(i, o, 3, padding=1), nn.BatchNorm2d(o), nn.ReLU(), nn.MaxPool2d(2)]
        self.f = nn.Sequential(*blk(1, 32), *blk(32, 64), *blk(64, 128), *blk(128, 128), nn.Flatten(),
                               nn.Dropout(0.3), nn.Linear(128 * 16, k))

    def forward(self, x):
        return self.f(x)


def train(cls, fams, seed):
    rng = random.Random(seed)
    torch.manual_seed(seed)
    X, Y = [], []
    for k, code in enumerate(cls):
        for fam in fams:
            for _ in range(PER // len(fams) * 2):
                a = render(code, fam, rng)
                if a is not None:
                    X.append(a); Y.append(k)
    X = torch.from_numpy(np.stack(X))[:, None]
    Y = torch.tensor(Y)
    net = Net(len(cls))
    opt = torch.optim.AdamW(net.parameters(), 1e-3)
    for ep in range(6):
        perm = torch.randperm(len(Y))
        net.train()
        for i in range(0, len(Y), 64):
            b = perm[i:i + 64]
            loss = nn.functional.cross_entropy(net(X[b]), Y[b])
            opt.zero_grad(); loss.backward(); opt.step()
        print("epoch", ep, float(loss), flush=True)
    net.eval()
    return net


def topk(net, X, Y):
    with torch.no_grad():
        o = net(torch.from_numpy(np.stack(X))[:, None])
    r = o.argsort(1, descending=True)
    y = torch.tensor(Y)
    return float((r[:, 0] == y).float().mean()), float((r[:, :5] == y[:, None]).any(1).float().mean()), r


def forced_align(lp, tg):
    """CTC Viterbi: lp (T, K) log-probs, tg label ids -> list of (start, end) frames per label."""
    T = lp.shape[0]
    ext = [0]
    for t in tg:
        ext += [t, 0]
    S_ = len(ext)
    D = np.full((T, S_), -np.inf)
    B = np.zeros((T, S_), int)
    D[0, 0] = lp[0, 0]
    if S_ > 1:
        D[0, 1] = lp[0, ext[1]]
    for t in range(1, T):
        for s in range(S_):
            c = [(D[t - 1, s], s)]
            if s >= 1:
                c.append((D[t - 1, s - 1], s - 1))
            if s >= 2 and ext[s] != 0 and ext[s] != ext[s - 2]:
                c.append((D[t - 1, s - 2], s - 2))
            v, b = max(c)
            D[t, s] = v + lp[t, ext[s]]
            B[t, s] = b
    s = S_ - 1 if D[T - 1, S_ - 1] >= D[T - 1, S_ - 2] else S_ - 2
    path = [s]
    for t in range(T - 1, 0, -1):
        s = B[t, s]
        path.append(s)
    path = path[::-1]
    spans = {}
    for t, s in enumerate(path):
        if s % 2 == 1:
            k = s // 2
            a, b = spans.get(k, (t, t))
            spans[k] = (min(a, t), max(b, t))
    return [spans.get(k) for k in range(len(tg))]


def real_crops(run, cls):
    model, alpha, _ = N.load(C.VAR / "models" / run / "best.pt")
    c2l = {ch: i + 1 for i, ch in enumerate(alpha)}
    L = json.loads((C.RESULTS / "lines108.json").read_text())["lines"]
    out = []
    for r in L:
        z = r.get("zl")
        if not z or not any(0xE000 <= ord(ch) < 0xE400 for ch in z):
            continue
        a = np.load(C.VAR / "in" / "v2" / f"{r['name']}.npy").astype(np.float32)
        lab = C.map_label(z, alpha)
        units = [ch for ch in lab if ch in c2l]
        orig = [ch for ch in z if ch in c2l or C.odd(ch)]
        if len(units) != len(orig):
            continue
        with torch.no_grad():
            lp = model(torch.from_numpy(a)[None, None]).log_softmax(2)[0].numpy()
        if lp.shape[0] < 2 * len(units) + 1:
            continue
        spans = forced_align(lp, [c2l[ch] for ch in units])
        for k, ch in enumerate(orig):
            if not (0xE000 <= ord(ch) < 0xE400) or spans[k] is None:
                continue
            code = ord(ch) - 0xE000
            s, e = spans[k]
            c0, c1 = max(0, 4 * s - 6), min(a.shape[1], 4 * (e + 1) + 6)
            crop = a[:, c0:c1]
            out.append(dict(line=r["id"], split=r["split"], code=code, in_classes=code in cls, x=[c0, c1],
                            img=square(crop)))
    return out


def main():
    run = sys.argv[1]
    cls = classes()
    rng = random.Random(C.SEED + 9)
    # positive control: unified family held out
    net_pc = train(cls, ["VoynichWorkshop-Hand1", "VoynichWorkshop-Hand2", "VoynichWorkshop-Hand3",
                         "VoynichWorkshop-Hand5"], C.SEED + 10)
    Xh, Yh = [], []
    for k, code in enumerate(cls):
        for _ in range(20):
            a = render(code, "VoynichWorkshop", rng)
            if a is not None:
                Xh.append(a); Yh.append(k)
    pc1, pc5, _ = topk(net_pc, Xh, Yh)
    net = train(cls, S.FAMILIES, C.SEED + 11)
    crops = real_crops(run, cls)
    res = dict(classes=cls, n_classes=len(cls), chance_top1=1 / len(cls), chance_top5=5 / len(cls),
               positive_control=dict(heldout_family="VoynichWorkshop (unified)", top1=pc1, top5=pc5, n=len(Yh)),
               real={})
    for name, sel in (("non_training_lines", lambda c: c["split"] != "train"), ("all_lines", lambda c: True)):
        cc = [c for c in crops if sel(c) and c["in_classes"]]
        if cc:
            t1, t5, r = topk(net, [c["img"] for c in cc], [cls.index(c["code"]) for c in cc])
            items = [dict(line=c["line"], code=c["code"], split=c["split"],
                          top5=[cls[int(j)] for j in r[i, :5]]) for i, c in enumerate(cc)]
        else:
            t1 = t5 = None
            items = []
        res["real"][name] = dict(n=len(cc), n_not_in_classes=sum(1 for c in crops if sel(c) and not c["in_classes"]),
                                 top1=t1, top5=t5, items=items)
    C.dump(C.RESULTS / "rare_glyphs108.json", res)
    cc = [c for c in crops if c["in_classes"]][:60]
    if cc:
        sheet = np.ones((((len(cc) + 9) // 10) * 68, 680))
        for i, c in enumerate(cc):
            y, x = (i // 10) * 68, (i % 10) * 68
            sheet[y:y + 64, x:x + 64] = 1 - c["img"]
        Image.fromarray((sheet * 255).astype(np.uint8)).save(C.RESULTS / "rare_glyphs_crops.png")
    print(json.dumps({k: v for k, v in res.items() if k != "real"}, indent=1),
          {k: (v["n"], v["top1"], v["top5"]) for k, v in res["real"].items()})


if __name__ == "__main__":
    main()
