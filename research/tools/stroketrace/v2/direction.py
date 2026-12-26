"""v2.5 pen direction: an antisymmetric classifier over physical cues, with abstention.

Cues per traced stroke (oriented start -> end of its centreline; all of them flip sign when the stroke is
reversed, and the model has no intercept, so P(forward | reversed stroke) = 1 - P(forward | stroke)):
  pool_w   : mean width of the first 12 % minus the last 12 %, / body width (ink pools where the pen lands)
  taper    : min width of the last 15 % minus min width of the first 15 %, / body width, negated
             (a lift flick thins the end)
  dark_end : darkness of the first 12 % minus the last 12 %, / mean darkness (pooling, pen-load fading)
  dark_slope: least-squares slope of darkness along the stroke (t in 0..1), / mean darkness, negated
  free     : free end minus free start (a flick ends free; a landing often starts on other ink)
Darkness = 1 - grey / vellum (v1 enhance.background), sampled on the centreline (3 x 3 mean).
Nib-width modulation (width vs stroke angle) is symmetric under reversal (theta and theta + 180 deg give
the same width), so it cannot tell direction by itself and is not used as a cue.
Overlap order at crossings is not used: the synthetic ink model cannot simulate it, and nothing could check
it. Writing-direction habits (e.g. downstrokes) are deliberately excluded. They would be learned from the
synthetic glyph templates, not from the ink.
The model and its abstention margin are fitted on the synthetic "tune" split; see eval_synth.py.
"""
import json
from pathlib import Path

import numpy as np
import cv2

from .. import enhance

MODEL = Path(__file__).with_name("direction_model.json")
NAMES = ["pool_w", "taper", "dark_end", "dark_slope", "free"]


def darkness(rgb, stroke_px=6.0):
    g = rgb.astype(np.float32).mean(2)
    return np.clip(1.0 - g / np.maximum(enhance.background(g, stroke_px), 1.0), 0, 1)


def features(st, dark):
    P = np.asarray(st["dense"], float)
    w = np.asarray(st["dense_w"], float)
    n = len(P)
    if n < 12:
        return None
    H, W = dark.shape
    dm = cv2.blur(dark, (3, 3))
    d = dm[np.clip(P[:, 1].round().astype(int), 0, H - 1), np.clip(P[:, 0].round().astype(int), 0, W - 1)]
    k = max(2, int(round(0.12 * n))); k2 = max(2, int(round(0.15 * n)))
    body = float(np.median(w[k:-k])) if n > 2 * k + 2 else float(np.median(w))
    md = float(d.mean()) + 1e-3
    t = np.linspace(0, 1, n)
    slope = float(np.polyfit(t, d, 1)[0])
    fe = st.get("free_ends", [False, False])
    return np.array([(w[:k].mean() - w[-k:].mean()) / max(body, 1e-3),
                     -(w[-k2:].min() - w[:k2].min()) / max(body, 1e-3),
                     (d[:k].mean() - d[-k:].mean()) / md,
                     -slope / md,
                     float(fe[1]) - float(fe[0])], np.float64)


def fit(F, y, C=1.0):
    """No-intercept logistic regression on antisymmetric features; y = 1 forward, 0 backward. Training set is
    symmetrised (every stroke also enters reversed) so the fit cannot pick up an orientation prior."""
    from sklearn.linear_model import LogisticRegression
    F = np.asarray(F); y = np.asarray(y)
    X = np.vstack([F, -F]); Y = np.concatenate([y, 1 - y])
    mu = np.zeros(F.shape[1]); sc = X.std(0) + 1e-9
    lr = LogisticRegression(C=C, fit_intercept=False, max_iter=2000).fit(X / sc, Y)
    return dict(scale=sc.tolist(), coef=lr.coef_[0].tolist(), names=NAMES)


def prob_forward(f, model):
    z = float(np.dot(np.asarray(f) / np.asarray(model["scale"]), model["coef"]))
    return 1.0 / (1.0 + np.exp(-z))


def choose_margin(p, y, target=0.9, min_n=30):
    """Smallest margin m such that |p - 0.5| >= m gives accuracy >= target (largest coverage)."""
    p = np.asarray(p); y = np.asarray(y)
    best = 0.49
    for m in np.linspace(0.0, 0.49, 99):
        sel = np.abs(p - 0.5) >= m
        if sel.sum() < min_n:
            break
        acc = float(((p[sel] > 0.5) == (y[sel] == 1)).mean())
        if acc >= target:
            best = float(m)
            break
    return best


def load():
    return json.loads(MODEL.read_text()) if MODEL.exists() else None


def annotate(strokes, rgb, model=None):
    """Set st['direction'] ('forward' / 'backward' / 'not determinable') and st['dir_p'] in place."""
    model = model or load()
    if model is None:
        return
    dark = darkness(rgb)
    for st in strokes:
        f = features(st, dark)
        if f is None:
            st["direction"], st["dir_p"] = "not determinable", None
            continue
        p = prob_forward(f, model)
        st["dir_p"] = round(p, 3)
        st["direction"] = ("forward" if p > 0.5 else "backward") if abs(p - 0.5) >= model["margin"] else "not determinable"
