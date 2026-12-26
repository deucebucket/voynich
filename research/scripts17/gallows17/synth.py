"""Synthetic overlines painted into the darkness map of a real line crop.

A stem rises from the top of the x-height band at x_start to height h (line heights above the
line centre); a near-horizontal stroke runs to x_end with a small slope and wobble.  Optional:
a stretched closed loop (return line beneath, joined at the right) or a downward end hook.
Ink darkness is a share of this line's own median ink darkness; pen width 3-4 px; the result is
blurred and given parchment-level noise, then composited as the darker of stroke and page."""
import numpy as np
import cv2
from . import config as C


def paint(crop, g, x_start, x_end, h, rng, kind="line", tone=None, slope_deg=None):
    p, cy = g["p"], g["cy"]
    r0, r1 = int(max(0, cy - C.BODY_HALF * p)), int(cy + C.BODY_HALF * p)
    band = crop[r0:r1]
    inkv = band[band > C.T_INK_MAX * 255]
    dark = float(np.median(inkv)) if inkv.size else 90.0
    tone = rng.uniform(0.6, 1.0) if tone is None else tone
    width = int(rng.integers(3, 5))
    slope = np.tan(np.deg2rad(rng.uniform(-3, 3) if slope_deg is None else slope_deg))
    layer = np.zeros(crop.shape, np.float32)
    y0 = cy - h * p
    xs = np.arange(int(x_start), int(x_end) + 1)
    wob = 1.2 * np.sin(np.linspace(0, rng.uniform(1, 3) * np.pi, len(xs)) + rng.uniform(0, 6))
    ys = y0 - slope * (xs - xs[0]) + wob
    pts = np.stack([xs, ys], 1).round().astype(np.int32)
    cv2.polylines(layer, [pts], False, 1.0, width, cv2.LINE_AA)
    cv2.line(layer, (int(x_start), int(cy - C.BODY_HALF * p)), (int(x_start), int(ys[0])), 1.0, width, cv2.LINE_AA)
    y_end = float(ys[-1])
    if kind == "loop":                                         # return line beneath, joined at the right
        d = 0.16 * p
        back = np.stack([xs[len(xs) // 6:], ys[len(xs) // 6:] + d], 1).round().astype(np.int32)
        cv2.polylines(layer, [back], False, 1.0, width, cv2.LINE_AA)
        cv2.ellipse(layer, (int(x_end), int(y_end + d / 2)), (max(2, int(d / 2)), max(2, int(d / 2))), 0, -90, 90, 1.0, width, cv2.LINE_AA)
    elif kind == "hook":
        cv2.line(layer, (int(x_end), int(y_end)), (int(x_end - 0.04 * p), int(y_end + 0.28 * p)), 1.0, width, cv2.LINE_AA)
    layer = cv2.GaussianBlur(layer, (0, 0), 0.8) * dark * tone
    flat = crop[crop < C.T_INK_MIN * 255 * 0.8]
    sd = float(flat.std()) if flat.size else 3.0
    layer = np.clip(layer + rng.normal(0, sd, layer.shape) * (layer > 8), 0, 255)
    out = np.maximum(crop.astype(np.float32), layer)
    true_end = float(x_end + (max(2, int(0.08 * p)) if kind == "loop" else 0))
    return np.clip(out, 0, 255).astype(np.uint8), dict(x_end=true_end, y_end=y_end, y0=float(y0), width=width, tone=float(tone))
