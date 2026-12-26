"""Round 46 line recognizer: a small CNN + BiLSTM + CTC network in plain PyTorch, and its inputs.

Replaces kraken's default VGSL network (see REPORT46 "Deviations"): on this CPU budget the kraken
network did not leave the CTC plateau (ketos itself reached 6.8% accuracy when over-fitting 8
print lines for 320 updates; this network fits the same 8 lines within ~300 updates).

Inputs (identical for training and scoring), height H = 64, ink = 1.0, background = 0.0:
  Voynich  tight band of the round-46 line image (var/round46/lines/<page>_<n>.png, which spans
           cy-1.3p .. cy+0.6p): rows 0.3p .. 1.8p, i.e. cy-1.0p .. cy+0.5p, all columns,
           scaled to height 64 (aspect kept).
  Control  the TextLine polygon of the silver PAGE-XML line, outside the polygon set to white,
           bounding box scaled to height 64.
Output frames: T = W/4; frame t covers input columns 4t .. 4t+3.
"""
import json
import re

import numpy as np
import torch
import torch.nn as nn
from PIL import Image, ImageDraw

import common46 as C

H = 64
CACHE = C.VAR / "cache64"
SILVER = C.BASE / "var" / "ocr-models" / "work" / "train" / "silver"


class CRNN(nn.Module):
    def __init__(self, n_out, hidden=192):
        super().__init__()

        def blk(i, o, pool):
            return [nn.Conv2d(i, o, 3, padding=1), nn.BatchNorm2d(o), nn.ReLU(), nn.MaxPool2d(pool)]
        self.conv = nn.Sequential(*blk(1, 32, (2, 2)), *blk(32, 64, (2, 2)), *blk(64, 128, (2, 1)), *blk(128, 128, (2, 1)),
                                  nn.Dropout2d(0.1))
        self.rnn = nn.LSTM(128 * (H // 16), hidden, num_layers=2, bidirectional=True, batch_first=True, dropout=0.25)
        self.out = nn.Linear(2 * hidden, n_out)

    def forward(self, x):                      # x (N, 1, H, W) -> logits (N, T, n_out)
        f = self.conv(x)
        n, c, h, w = f.shape
        f = f.permute(0, 3, 1, 2).reshape(n, w, c * h)
        return self.out(self.rnn(f)[0])


def save(model, alphabet, path, extra=None):
    torch.save(dict(state=model.state_dict(), alphabet=alphabet, hidden=model.rnn.hidden_size, extra=extra or {}), path)


def load(path):
    d = torch.load(path, weights_only=False)
    m = CRNN(len(d["alphabet"]) + 1, d["hidden"])
    m.load_state_dict(d["state"])
    m.eval()
    return m, d["alphabet"]


# ------------------------------------------------------------------ inputs
def _to_input(gray):
    """PIL L image (dark ink on light) -> float32 (H, W) with ink = 1."""
    w = max(8, int(round(gray.width * H / gray.height)))
    a = np.asarray(gray.resize((w, H), Image.LANCZOS), np.float32) / 255.0
    return 1.0 - a


def voynich_input(name, meta):
    im = Image.open(C.VAR / "lines" / f"{name}.png").convert("L")
    p = meta["box"]["p"]
    r0, r1 = int(round(0.3 * p)), min(im.height, int(round(1.8 * p)))
    return _to_input(im.crop((0, r0, im.width, r1))), im.width


def control_input(name):
    """name = <boo>_<column stem>_<k>; k counts the non-empty TextLines of the column XML."""
    book, rest = name.split("_", 1)
    col, k = rest.rsplit("_", 1)
    t = (SILVER / f"{col}.xml").read_text(encoding="utf-8")
    img = re.search(r'imageFilename="([^"]+)"', t).group(1)
    blks = [b for b in re.findall(r"<TextLine\b.*?</TextLine>", t, re.S)
            if (m := re.search(r"<Unicode>(.*?)</Unicode>", b, re.S)) and m.group(1).strip()]
    b = blks[int(k)]
    pts = [tuple(int(v) for v in q.split(",")) for q in re.search(r'<Coords points="([^"]+)"', b).group(1).split()]
    im = Image.open(img).convert("L")
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    box = (min(xs), min(ys), max(xs) + 1, max(ys) + 1)
    cr = im.crop(box)
    mask = Image.new("L", cr.size, 0)
    ImageDraw.Draw(mask).polygon([(x - box[0], y - box[1]) for x, y in pts], fill=255)
    cr = Image.composite(cr, Image.new("L", cr.size, 255), mask)
    return _to_input(cr), cr.width


def cached(name, kind, meta=None):
    """(array, original width) for a line; cached as .npy."""
    CACHE.mkdir(parents=True, exist_ok=True)
    f, fw = CACHE / f"{name}.npy", CACHE / f"{name}.w"
    if f.exists() and fw.exists():
        return np.load(f), int(fw.read_text())
    a, w = voynich_input(name, meta) if kind == "voy" else control_input(name)
    np.save(f, a)
    fw.write_text(str(w))
    return a, w


def greedy(probs):
    """probs (T, K) softmax -> [(label, start frame, end frame, max prob)] (blank = 0)."""
    best = probs.argmax(1)
    out, prev, start = [], 0, 0
    for t, b in enumerate(list(best) + [0]):
        if b != prev:
            if prev != 0:
                out.append((int(prev), start, t - 1, float(probs[start:t, prev].max())))
            start = t
        prev = b
    return out
