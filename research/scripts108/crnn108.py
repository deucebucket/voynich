"""Round 108 networks, augmentation and greedy decoding.

CRNN(cfg): conv blocks (channels per block; pools (2,2),(2,2),(2,1),(2,1)), BiLSTM, linear output.
  'v1'  = round 46's crnn46.CRNN exactly (32-64-128-128, 2 x 192, dropout 0.25, Dropout2d 0.1)
  'big' = 48-96-192-256, 3 x 256 (prereg component MODEL)
Output frames T = W/4 (frame t covers input columns 4t..4t+3), as in round 46.
"""
import math
import random

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from scipy import ndimage as ND

H = 64
CFG = {"v1": dict(ch=(32, 64, 128, 128), hidden=192, layers=2),
       "big": dict(ch=(48, 96, 192, 256), hidden=256, layers=3)}


class CRNN(nn.Module):
    def __init__(self, n_out, arch="big", n_heads=0):
        super().__init__()
        c = CFG[arch]
        layers, i = [], 1
        for o, p in zip(c["ch"], [(2, 2), (2, 2), (2, 1), (2, 1)]):
            layers += [nn.Conv2d(i, o, 3, padding=1), nn.BatchNorm2d(o), nn.ReLU(), nn.MaxPool2d(p)]
            i = o
        self.conv = nn.Sequential(*layers, nn.Dropout2d(0.1))
        self.rnn = nn.LSTM(i * (H // 16), c["hidden"], num_layers=c["layers"], bidirectional=True,
                           batch_first=True, dropout=0.25)
        self.out = nn.Linear(2 * c["hidden"], n_out)
        self.heads = nn.ModuleDict()            # per-scribe output layers (component HEADS)
        self.arch = arch

    def features(self, x):
        f = self.conv(x)
        n, c, h, w = f.shape
        return self.rnn(f.permute(0, 3, 1, 2).reshape(n, w, c * h))[0]

    def forward(self, x, head=None):
        f = self.features(x)
        if head is not None and head in self.heads:
            return self.heads[head](f)
        return self.out(f)


def save(model, alphabet, path, extra=None):
    torch.save(dict(state=model.state_dict(), alphabet=alphabet, arch=model.arch,
                    heads=list(model.heads.keys()), extra=extra or {}), path)


def load(path):
    d = torch.load(path, weights_only=False)
    m = CRNN(len(d["alphabet"]) + 1, d["arch"])
    for h in d.get("heads", []):
        m.heads[h] = nn.Linear(m.out.in_features, m.out.out_features)
    m.load_state_dict(d["state"])
    m.eval()
    return m, d["alphabet"], d


# ------------------------------------------------------------------ augmentation
def aug_light(a, rng):
    """round 46: contrast x[0.8,1.2], brightness +-0.1, horizontal stretch x[0.9,1.1]."""
    a = np.clip(a * rng.uniform(0.8, 1.2) + rng.uniform(-0.1, 0.1), 0, 1)
    s = rng.uniform(0.9, 1.1)
    return _hstretch(a, s)


def _hstretch(a, s):
    w = max(8, int(a.shape[1] * s))
    t = torch.from_numpy(np.ascontiguousarray(a, dtype=np.float32))[None, None]
    return F.interpolate(t, size=(H, w), mode="bilinear", align_corners=False)[0, 0].numpy()


def aug_v2(a, rng):
    """prereg component AUG: round 46's light augmentation plus, each with p = 0.5, elastic warp,
    stroke-width jitter, fading, paint-wash overlay, slant."""
    a = np.asarray(a, np.float32)
    h, w = a.shape
    if rng.random() < 0.5:                                   # slant (shear about the centre row)
        sh = rng.uniform(-0.15, 0.15)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        a = ND.map_coordinates(a, [yy, xx + sh * (yy - h / 2)], order=1, mode="constant", cval=0)
    if rng.random() < 0.5:                                   # elastic warp
        sig, amp = rng.uniform(4, 8), rng.uniform(1, 3)
        nr = np.random.default_rng(rng.randrange(1 << 30))
        dx = ND.gaussian_filter(nr.standard_normal((h, w)), sig)
        dy = ND.gaussian_filter(nr.standard_normal((h, w)), sig)
        dx *= amp / (np.abs(dx).max() + 1e-6); dy *= amp / (np.abs(dy).max() + 1e-6)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        a = ND.map_coordinates(a, [yy + dy, xx + dx], order=1, mode="constant", cval=0)
    if rng.random() < 0.5:                                   # stroke width: grey dilation / erosion of ink
        a = ND.grey_dilation(a, size=(3, 3)) if rng.random() < 0.5 else ND.grey_erosion(a, size=(3, 3))
    if rng.random() < 0.5:                                   # fading: contrast and gamma
        a = np.clip(a, 0, 1) ** rng.uniform(0.7, 1.5) * rng.uniform(0.4, 1.0)
    if rng.random() < 0.5:                                   # paint wash: smooth grey ellipses
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        for _ in range(rng.randint(1, 3)):
            cx, cy = rng.uniform(0, w), rng.uniform(0, h)
            rx, ry = rng.uniform(20, max(30, w / 3)), rng.uniform(15, 60)
            g = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))
            a = a + rng.uniform(0.05, 0.3) * g
    return aug_light(np.clip(a, 0, 1), rng)


# ------------------------------------------------------------------ loss and decoding
def loss_fn(logits, tg, smooth=0.0, norm=True):
    """CTC (+ label smoothing: (1-e) CTC/len + e * mean frame cross-entropy to uniform).
    norm=False, smooth=0 reproduces round 46 (CTC summed over the line)."""
    lp = logits.log_softmax(2)
    ctc = F.ctc_loss(lp.permute(1, 0, 2), tg[None], torch.tensor([lp.shape[1]]), torch.tensor([len(tg)]),
                     reduction="sum", zero_infinity=True)
    if not norm:
        return ctc
    ctc = ctc / max(1, len(tg))
    if smooth > 0:
        return (1 - smooth) * ctc + smooth * (-lp.mean())
    return ctc


def greedy(probs):
    """probs (T, K) -> [(label, start frame, end frame, max prob)] (blank = 0)."""
    best = probs.argmax(1)
    out, prev, start = [], 0, 0
    for t, b in enumerate(list(best) + [0]):
        if b != prev:
            if prev != 0:
                out.append((int(prev), start, t - 1, float(probs[start:t, prev].max())))
            start = t
        prev = b
    return out
