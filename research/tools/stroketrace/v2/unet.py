"""Small U-Net ink segmenter (v2.3): three heads per pixel - ink, centreline band, junction.

Input features (same function for synthetic tiles and real crops):
  flattened R, G, B (image / v1 vellum estimate per channel, clipped to 0..1.5),
  a*, b* relative to the image median, / 25.
Encoder 16-32-64-96 channels, three 2x downsamplings, GroupNorm + ReLU, bilinear upsampling.
~0.25 M parameters; CPU inference ~1-2 s per 1024 x 1024 window with 2 threads.
Weights: tools/stroketrace/v2/unet_weights.pt (trained by tools/stroketrace/v2/train.py on synthetic tiles).
"""
from pathlib import Path

import numpy as np
import cv2

from .. import enhance

WEIGHTS = Path(__file__).with_name("unet_weights.pt")
_MODEL = {}


def features(rgb, stroke_px=6.0):
    f = rgb.astype(np.float32)
    out = []
    for c in range(3):
        bg = enhance.background(f[..., c], stroke_px)
        out.append(np.clip(f[..., c] / np.maximum(bg, 1.0), 0, 1.5))
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    for c in (1, 2):
        out.append((lab[..., c] - np.median(lab[::4, ::4, c])) / 25.0)
    return np.stack(out, 0).astype(np.float32)


def build(ch=(16, 32, 64, 96), cin=5, cout=3):
    import torch
    import torch.nn as nn
    import torch.nn.functional as F

    def block(a, b):
        return nn.Sequential(nn.Conv2d(a, b, 3, padding=1, bias=False), nn.GroupNorm(8, b), nn.ReLU(inplace=True),
                             nn.Conv2d(b, b, 3, padding=1, bias=False), nn.GroupNorm(8, b), nn.ReLU(inplace=True))

    class UNet(nn.Module):
        def __init__(self):
            super().__init__()
            self.e = nn.ModuleList([block(cin, ch[0])] + [block(ch[i - 1], ch[i]) for i in range(1, len(ch))])
            self.d = nn.ModuleList([block(ch[i] + ch[i - 1], ch[i - 1]) for i in range(len(ch) - 1, 0, -1)])
            self.head = nn.Conv2d(ch[0], cout, 1)

        def forward(self, x):
            skips = []
            for i, b in enumerate(self.e):
                x = b(x if i == 0 else F.max_pool2d(x, 2))
                skips.append(x)
            for j, b in enumerate(self.d):
                s = skips[-2 - j]
                x = F.interpolate(x, size=s.shape[-2:], mode="bilinear", align_corners=False)
                x = b(torch.cat([x, s], 1))
            return self.head(x)
    return UNet()


def load(weights=None):
    import torch
    w = Path(weights or WEIGHTS)
    key = str(w)
    if key not in _MODEL:
        torch.set_num_threads(2)
        m = build()
        sd = torch.load(w, map_location="cpu", weights_only=True)
        m.load_state_dict(sd["model"] if "model" in sd else sd)
        m.eval()
        _MODEL[key] = m
    return _MODEL[key]


def predict(rgb, weights=None, tile=512, overlap=48):
    """-> dict(unet=ink prob, centre=centreline prob, junc=junction prob), float32 HxW."""
    import torch
    m = load(weights)
    X = features(rgb)
    C, H, W = X.shape
    out = np.zeros((3, H, W), np.float32)
    cnt = np.zeros((H, W), np.float32)
    step = tile - 2 * overlap
    ys = list(range(0, max(1, H - 2 * overlap), step)) or [0]
    xs = list(range(0, max(1, W - 2 * overlap), step)) or [0]
    with torch.no_grad():
        for y in ys:
            for x in xs:
                y0, x0 = min(y, max(0, H - tile)), min(x, max(0, W - tile))
                patch = X[:, y0:y0 + tile, x0:x0 + tile]
                ph, pw = patch.shape[1:]
                padh, padw = (-ph) % 8, (-pw) % 8
                t = torch.from_numpy(np.pad(patch, ((0, 0), (0, padh), (0, padw)), mode="reflect"))[None]
                o = torch.sigmoid(m(t))[0, :, :ph, :pw].numpy()
                wy = np.minimum(np.arange(ph) + 1, np.arange(ph)[::-1] + 1).clip(max=overlap).astype(np.float32)
                wx = np.minimum(np.arange(pw) + 1, np.arange(pw)[::-1] + 1).clip(max=overlap).astype(np.float32)
                wgt = np.outer(wy, wx)
                out[:, y0:y0 + ph, x0:x0 + pw] += o * wgt
                cnt[y0:y0 + ph, x0:x0 + pw] += wgt
    out /= np.maximum(cnt, 1e-6)
    return dict(unet=out[0], centre=out[1], junc=out[2])
