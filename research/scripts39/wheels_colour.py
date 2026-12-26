#!/usr/bin/env python3
"""Round 39: count coloured rays/petals by angular runs of saturated-colour pixels in an annulus.
usage: wheels_colour.py id ra rb  (zone as fraction of R_work=450 about fitted centre). Prints runs per hue class."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import wheelfit as W
from wheelfit import *
from wheels_table import wheels, SRC, BASE
W.WORK_R = 450
def runs(wid, ra, rb, cand=None):
    cand = cand or json.load(open(BASE/'results39/scan/cands.json'))
    w = [x for x in wheels() if x['id'] == wid][0]; c = cand[wid]
    crop, sc, org = W.load_crop(SRC/w['file'], w['cx'], w['cy'], c['est_R_full'], pad=1.3)
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    H, S, V = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    cls = {'blue': (S > 70) & (H >= 85) & (H <= 125), 'red': (S > 80) & ((H <= 8) | (H >= 165)) & (V > 60),
           'green': (S > 60) & (H >= 35) & (H < 85)}
    cc = c['centre_work']; nth = 1440
    th = np.linspace(0, 2*np.pi, nth, endpoint=False); rr = np.arange(int(ra*450), int(rb*450))
    X = (cc[0]+np.outer(rr, np.cos(th))).astype(np.float32); Y = (cc[1]+np.outer(rr, np.sin(th))).astype(np.float32)
    out = {}
    for k, m in cls.items():
        P = cv2.remap(m.astype(np.float32), X, Y, cv2.INTER_LINEAR, borderValue=0).mean(0)
        P = ndi.gaussian_filter1d(P, 3, mode='wrap')
        on = P > 0.25
        # count circular runs
        n = int(np.sum(on & ~np.roll(on, 1)))
        out[k] = (n if on.any() and not on.all() else (0 if not on.any() else 1), float(on.mean()))
    return out
if __name__ == '__main__':
    print(sys.argv[1], runs(sys.argv[1], float(sys.argv[2]), float(sys.argv[3])))
