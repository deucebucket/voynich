#!/usr/bin/env python3
"""Round 67 shared code (prereg scripts67/PREREG67_CONCEALMENT.md, issues #95 #173).

Figures: bath (data67/figures_bath_snapshot.json, normalised) + zodiac (data64/inventory_*.json,
pixels), returned in full-resolution pixel coordinates with a stable id.
"""
import glob
import json
import math
import pathlib

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
BASE = pathlib.Path(__file__).resolve().parent.parent
SRC = BASE / "library" / "manuscripts" / "voynich" / "source"
DATA = BASE / "data67"
RES = BASE / "results67"
RES.mkdir(exist_ok=True)

REGIONS = {"head": 0.07, "chest": 0.27, "abdomen": 0.40, "pelvis": 0.52, "thigh": 0.65, "leg": 0.85}
R5 = ["chest", "abdomen", "pelvis", "thigh", "leg"]
PATCH_L, PATCH_W, BG_SHIFT = 0.12, 0.22, 0.55

_size = {}


def image_size(name):
    if name not in _size:
        with Image.open(SRC / name) as im:
            _size[name] = im.size
    return _size[name]


def figures():
    out = []
    snap = json.load(open(DATA / "figures_bath_snapshot.json"))
    for f in snap["figures"]:
        W, H = image_size(f["image"])
        bx = f["box"]
        out.append({"fid": f"{f['page']}_{f['id']}", "section": "bath", "page": f["page"], "image": f["image"],
                    "box": [bx[0] * W, bx[1] * H, bx[2] * W, bx[3] * H],
                    "head": [f["head"][0] * W, f["head"][1] * H], "body": [f["body"][0] * W, f["body"][1] * H]})
    images = {}
    for fn in glob.glob(str(BASE / "data64" / "inventory_*.json")):
        d = json.load(open(fn))
        images[d["panel"]] = d["image"]
    for f in json.load(open(BASE / "results64" / "figures_geom.json")):
        out.append({"fid": f["fid"], "section": "zodiac", "page": f["panel"], "image": images[f["panel"]],
                    "box": [float(v) for v in f["box"]], "head": [float(v) for v in f["head"]],
                    "body": [float(v) for v in f["body"]], "ring": f["ring"], "sign": f["sign"], "pos": f["pos"]})
    return out


def geometry(f):
    H = np.array(f["head"], float)
    B = np.array(f["body"], float)
    d = B - H
    n = float(np.hypot(*d))
    if n < 3:
        d, n = np.array([0.0, 1.0]), max(n, 3.0)
    u = d / np.hypot(*d)
    v = np.array([-u[1], u[0]])
    h = n / 0.43
    T = H - 0.07 * h * u
    return T, u, v, h


def patch_centre(f, region, shift=0.0):
    T, u, v, h = geometry(f)
    return T + REGIONS[region] * h * u + shift * h * v


def sample_coords(f, centre):
    """Pixel coordinates (x, y arrays, shape (nl, nw)) of a patch rectangle at 1 px spacing."""
    T, u, v, h = geometry(f)
    L, Wd = PATCH_L * h, PATCH_W * h
    a = np.arange(-L / 2, L / 2, 1.0)
    b = np.arange(-Wd / 2, Wd / 2, 1.0)
    A, Bm = np.meshgrid(a, b, indexing="ij")
    x = centre[0] + A * u[0] + Bm * v[0]
    y = centre[1] + A * u[1] + Bm * v[1]
    return x, y


def srgb_to_lab(rgb):
    c = rgb.astype(np.float32) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750],
                  [0.0193339, 0.1191920, 0.9503041]], np.float32)
    xyz = c @ M.T
    xyz /= np.array([0.95047, 1.0, 1.08883], np.float32)
    e = 216 / 24389
    k = 24389 / 27
    fx = np.where(xyz > e, np.cbrt(xyz), (k * xyz + 16) / 116)
    L = 116 * fx[..., 1] - 16
    a = 500 * (fx[..., 0] - fx[..., 1])
    b = 200 * (fx[..., 1] - fx[..., 2])
    return np.stack([L, a, b], -1)
