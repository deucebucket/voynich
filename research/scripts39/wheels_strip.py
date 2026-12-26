#!/usr/bin/env python3
"""Round 39: unwrapped colour strips of an annulus for counting by eye. usage: wheels_strip.py id ra rb out.png  (zone as fractions of R_work=450)
x = angle (0..360 cw from +x, ticks every 30), y = radius (outer at top)."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import wheelfit as W
from wheelfit import *
from wheels_table import wheels, SRC, BASE
W.WORK_R = 450
def strip(wid, ra, rb, width=1800, cand=None, boost=True):
    cand = cand or json.load(open(BASE/'results39/scan/cands.json'))
    w = [x for x in wheels() if x['id'] == wid][0]; c = cand[wid]
    crop, sc, org = W.load_crop(SRC/w['file'], w['cx'], w['cy'], c['est_R_full'], pad=1.3)
    cc = c['centre_work']
    th = np.linspace(0, 2*np.pi, width, endpoint=False); rr = np.arange(int(ra*450), int(rb*450))
    X = (cc[0]+np.outer(rr, np.cos(th))).astype(np.float32); Y = (cc[1]+np.outer(rr, np.sin(th))).astype(np.float32)
    P = np.stack([cv2.remap(crop[..., i], X, Y, cv2.INTER_LINEAR, borderValue=255) for i in range(3)], -1)[::-1]
    P = cv2.resize(P, (width, P.shape[0]*2), interpolation=cv2.INTER_LINEAR)
    pad = np.full((24, width, 3), 255, np.uint8)
    for a in range(0, 360, 30):
        x = int(a/360*width); cv2.line(pad, (x, 0), (x, 24), (0, 0, 255), 1); cv2.putText(pad, str(a), (x+2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
    return np.concatenate([pad, P], 0)
if __name__ == '__main__':
    s = strip(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]))
    h = s.shape[1]//2
    cv2.imwrite(sys.argv[4], np.concatenate([s[:, :h], np.full((6, h, 3), 255, np.uint8), s[:, h:]], 0))
