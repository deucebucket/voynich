#!/usr/bin/env python3
"""Round 39: radial-line (spoke) counter. For a wheel (id) and a zone [ra, rb] given as fractions of R_work (450 px) about the fitted centre,
average the thin-ridge response along radius for each angle, find peaks (min separation 3 deg).
usage: wheels_spokes.py id ra rb [thr] -> prints count and angles; writes overlay to argv[5] if given"""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import wheelfit as W
from wheelfit import *
from wheels_table import wheels, SRC, BASE
W.WORK_R = 450
def spokes(wid, ra, rb, thr=0.35, cand=None, ov=None):
    cand = cand or json.load(open(BASE/'results39/scan/cands.json'))
    w = [x for x in wheels() if x['id'] == wid][0]; c = cand[wid]
    crop, sc, org = W.load_crop(SRC/w['file'], w['cx'], w['cy'], c['est_R_full'], pad=1.3)
    e = (json.load(open(BASE/'scripts39/wheels_eye.json')).get(wid) if (BASE/'scripts39/wheels_eye.json').exists() else None)
    if e: crop, sc, org = W.load_crop(SRC/w['file'], e.get('cx', w['cx']), e.get('cy', w['cy']), e.get('R', w['R']), pad=1.3)
    g = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY).astype(np.float32)
    gs = cv2.GaussianBlur(g, (0, 0), 1.0); bg = cv2.GaussianBlur(g, (0, 0), 4.0)
    ridge = np.clip(bg-gs, 0, 5.0)
    cc = c['centre_work']; nth = 3600
    th = np.linspace(0, 2*np.pi, nth, endpoint=False); rr = np.arange(int(ra*450), int(rb*450))
    X = (cc[0]+np.outer(rr, np.cos(th))).astype(np.float32); Y = (cc[1]+np.outer(rr, np.sin(th))).astype(np.float32)
    P = cv2.remap(ridge, X, Y, cv2.INTER_LINEAR, borderValue=0)
    prof = P.mean(0)
    prof = ndi.gaussian_filter1d(prof, 4, mode='wrap'); base = ndi.uniform_filter1d(prof, 200, mode='wrap')
    n = prof-base
    pk = []
    for i in range(nth):
        if n[i] > thr*max(n.max(), 1e-6)*0+thr and n[i] >= n[(i-1) % nth] and n[i] >= n[(i+1) % nth]:
            pk.append((i/10.0, float(n[i])))
    # min sep 3 deg
    pk.sort(key=lambda t: -t[1]); kept = []
    for a, s in pk:
        if all(min(abs(a-b), 360-abs(a-b)) >= 3 for b, _ in kept): kept.append((a, s))
    kept.sort()
    return kept, crop, cc, (ra, rb)
if __name__ == '__main__':
    wid, ra, rb = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); thr = float(sys.argv[4]) if len(sys.argv) > 4 else 0.12
    k, crop, cc, z = spokes(wid, ra, rb, thr)
    print(wid, len(k), [round(a) for a, _ in k])
    if len(sys.argv) > 5:
        im = crop.copy()
        for a, s in k:
            t = np.deg2rad(a); p0 = (int(cc[0]+z[0]*450*np.cos(t)), int(cc[1]+z[0]*450*np.sin(t))); p1 = (int(cc[0]+z[1]*450*np.cos(t)), int(cc[1]+z[1]*450*np.sin(t)))
            cv2.line(im, p0, p1, (0, 0, 255), 2)
        cv2.imwrite(sys.argv[5], cv2.resize(im, (900, 900), interpolation=cv2.INTER_AREA))
