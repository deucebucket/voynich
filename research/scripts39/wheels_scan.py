#!/usr/bin/env python3
"""Round 39: refine centres and list ruled-circle candidates (percentile-ridge profile) for every wheel. Writes preview overlays."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from wheelfit import *
from wheels_table import wheels, SRC, BASE
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else BASE/'results39'/'scan'
OUT.mkdir(parents=True, exist_ok=True)
res = {}
for w in wheels():
    if len(sys.argv) > 2 and w['id'] not in sys.argv[2:]: continue
    crop, sc, org = load_crop(SRC/w['file'], w['cx'], w['cy'], w['R'], pad=1.3)
    g = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY).astype(np.float32)
    c0 = (crop.shape[1]/2, crop.shape[0]/2)
    rmax = int(WORK_R*1.25)
    c, s = centre_refine_ridge(g, c0, int(WORK_R*0.35), int(WORK_R*1.1), span=24, step=6, q=60)
    pr = ridge_profile(g, c, rmax, 60, 1440)
    pk = peaks(pr, int(WORK_R*0.3), 2.0)
    res[w['id']] = dict(centre_work=c, scale=sc, origin=org, peaks=pk, file=w['file'], est_centre_full=[w['cx'], w['cy']], est_R_full=w['R'])
    im = crop.copy()
    cols = [(0, 0, 255), (255, 0, 0), (0, 150, 0), (255, 0, 255), (0, 170, 170)]
    for i, (r, a) in enumerate(pk):
        cv2.circle(im, (int(round(c[0])), int(round(c[1]))), r, cols[i % 5], 1)
        cv2.putText(im, str(r), (int(c[0])+r+2, int(c[1])-2-10*(i % 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.4, cols[i % 5], 1)
    cv2.circle(im, (int(round(c[0])), int(round(c[1]))), 3, (0, 0, 255), -1)
    cv2.imwrite(str(OUT/f"{w['id']}.png"), im)
    print(w['id'], [(r, round(a, 1)) for r, a in pk], 'shift', round(c[0]-c0[0]), round(c[1]-c0[1]), flush=True)
json.dump(res, open(OUT/'scan.json', 'w'), indent=1, default=float)
