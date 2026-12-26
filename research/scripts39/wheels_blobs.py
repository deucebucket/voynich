#!/usr/bin/env python3
"""Round 39: count coloured blobs (green tips, blue bars) in a polar zone with circular connected components; annotated strip for eye check.
usage: wheels_blobs.py id ra rb class(green|blue|red|any) minarea out.png"""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import wheelfit as W
from wheelfit import *
from wheels_table import wheels, SRC, BASE
W.WORK_R = 450
def blobs(wid, ra, rb, klass, minarea, width=1800, cand=None):
    cand = cand or json.load(open(BASE/'results39/scan/cands.json'))
    w = [x for x in wheels() if x['id'] == wid][0]; c = cand[wid]
    crop, sc, org = W.load_crop(SRC/w['file'], w['cx'], w['cy'], c['est_R_full'], pad=1.3)
    cc = c['centre_work']
    th = np.linspace(0, 2*np.pi, width, endpoint=False); rr = np.arange(int(ra*450), int(rb*450))
    X = (cc[0]+np.outer(rr, np.cos(th))).astype(np.float32); Y = (cc[1]+np.outer(rr, np.sin(th))).astype(np.float32)
    P = np.stack([cv2.remap(crop[..., i], X, Y, cv2.INTER_LINEAR, borderValue=255) for i in range(3)], -1)
    hsv = cv2.cvtColor(P, cv2.COLOR_BGR2HSV); H, S, V = [hsv[..., i].astype(int) for i in range(3)]
    m = {'green': (S > 70) & (H >= 40) & (H < 85) & (V < 190), 'blue': (S > 70) & (H >= 85) & (H <= 125), 'red': (S > 80) & ((H <= 8) | (H >= 165)),
         'any': (S > 70) & (V < 200)}[klass].astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    # wrap: tile 3x horizontally
    m3 = np.concatenate([m, m, m], 1)
    n, lab, st, cen = cv2.connectedComponentsWithStats(m3)
    found = []
    for i in range(1, n):
        x, y, wd, ht, a = st[i]
        cx_ = cen[i][0]
        if a >= minarea and width <= cx_ < 2*width: found.append((float((cx_-width)/width*360), int(a), float(cen[i][1]/P.shape[0])))
    found.sort()
    return found, P
if __name__ == '__main__':
    f, P = blobs(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], int(sys.argv[5]))
    print(sys.argv[1], sys.argv[4], len(f), [round(a) for a, _, _ in f])
    im = P[::-1].copy(); h = im.shape[0]
    for a, ar, y in f:
        x = int(a/360*im.shape[1]); cv2.circle(im, (x, int((1-y)*h)), 6, (0, 0, 255), 2)
    hw = im.shape[1]//2
    cv2.imwrite(sys.argv[6], np.concatenate([im[:, :hw], im[:, hw:]], 0))
