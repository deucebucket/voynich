#!/usr/bin/env python3
"""Round 39: eye-aid previews. Ruler ticks along the horizontal and vertical axes through the centre, in units of R (0.05 steps).
Usage: wheels_grid.py outdir [ids]. Uses scripts39/wheels_eye.json overrides (cx, cy, R in full-res px) when present."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import wheelfit
from wheelfit import *
from wheels_table import wheels, SRC, BASE
wheelfit.WORK_R = 600
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
ov = {}
p = BASE/'scripts39/wheels_eye.json'
if p.exists(): ov = json.load(open(p))
for w in wheels():
    if len(sys.argv) > 2 and w['id'] not in sys.argv[2:]: continue
    e = ov.get(w['id'], {})
    cx, cy, R = e.get('cx', w['cx']), e.get('cy', w['cy']), e.get('R', w['R'])
    crop, sc, org = wheelfit.load_crop(SRC/w['file'], cx, cy, R, pad=1.2)
    im = crop.copy(); c = (im.shape[1]//2, im.shape[0]//2); W = wheelfit.WORK_R
    for k in range(-24, 25):
        f = k/20
        for ax in (0, 1):
            x = int(c[0]+f*W) if ax == 0 else c[0]; y = c[1] if ax == 0 else int(c[1]+f*W)
            L = 12 if k % 2 == 0 else 6
            cv2.line(im, (x, y-L) if ax == 0 else (x-L, y), (x, y+L) if ax == 0 else (x+L, y), (0, 0, 255), 1)
            if k % 2 == 0 and k != 0:
                cv2.putText(im, f'{abs(f):.1f}', (x-10, y+26) if ax == 0 else (x+14, y+4), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 0, 255), 1)
    cv2.line(im, (c[0]-int(1.2*W), c[1]), (c[0]+int(1.2*W), c[1]), (0, 0, 255), 1)
    cv2.line(im, (c[0], c[1]-int(1.2*W)), (c[0], c[1]+int(1.2*W)), (0, 0, 255), 1)
    cv2.imwrite(str(out/f"{w['id']}.png"), im)
