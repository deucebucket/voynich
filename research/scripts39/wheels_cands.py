#!/usr/bin/env python3
"""Round 39: ring candidates for each wheel.
1. Capped-ridge circle-mean profile over a grid of centres (+-9% R); centre = sharpest profile.
2. Peaks of the profile (above its 21-px running mean) are candidate ruled circles.
3. Each candidate is snapped by a dynamic-programming path in a +-8 px window and a circle is fitted to the path (own centre, radius, rms, support).
Writes cands.json and numbered overlays. Candidates are curated by eye in scripts39/wheels_curate.json.
usage: wheels_cands.py outdir [ids]"""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import wheelfit as W
from wheelfit import *
from wheels_table import wheels, SRC, BASE
W.WORK_R = 450
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
ov = {}
p = BASE/'scripts39/wheels_eye.json'
if p.exists(): ov = json.load(open(p))
NTH = 1440
res = {}

def ridge_img(g):
    gs = cv2.GaussianBlur(g, (0, 0), 1.0); bg = cv2.GaussianBlur(g, (0, 0), 4.0)
    return np.clip(bg-gs, 0, 5.0)

def circ_profile(ridge, c, rmax, nth=720):
    th = np.linspace(0, 2*np.pi, nth, endpoint=False); rr = np.arange(0, rmax)
    X = (c[0]+np.outer(rr, np.cos(th))).astype(np.float32); Y = (c[1]+np.outer(rr, np.sin(th))).astype(np.float32)
    return cv2.remap(ridge, X, Y, cv2.INTER_LINEAR, borderValue=0)

def snap(g, c, r_init, halfw=8):
    r0s, best, nul, state = dp_scan(g, c, int(r_init), int(r_init), halfw, nth=NTH, step=1)
    path = dp_path(state, 0)
    fx, fy, fr, rms = fit_path_circle(path, c, NTH)
    # support: fraction of theta where path sits on a visible ridge
    return fx, fy, fr, rms, float(best[0])

for w in wheels():
    if len(sys.argv) > 2 and w['id'] not in sys.argv[2:]: continue
    e = ov.get(w['id'], {})
    cx, cy, R = e.get('cx', w['cx']), e.get('cy', w['cy']), e.get('R', w['R'])
    crop, sc, org = W.load_crop(SRC/w['file'], cx, cy, R, pad=1.3)
    g = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY).astype(np.float32)
    ridge = ridge_img(g)
    c0 = np.array([crop.shape[1]/2, crop.shape[0]/2]); WR = W.WORK_R
    rmax = int(WR*1.15); span = int(0.09*WR); lo = int(0.3*WR)
    def sharp(prof):
        n = prof-ndi.uniform_filter1d(prof, 21); return float(np.sum(np.clip(n[lo:], 0, None)**2))
    best = (-1, None)
    for dx in range(-span, span+1, 4):
        for dy in range(-span, span+1, 4):
            c = c0+[dx, dy]; s = sharp(circ_profile(ridge, c, rmax, 360).mean(1))
            if s > best[0]: best = (s, c)
    cc = best[1]
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            c = best[1]+[dx, dy]; s = sharp(circ_profile(ridge, c, rmax, 360).mean(1))
            if s > best[0]: best = (s, c); cc = c
    prof = circ_profile(ridge, cc, rmax, 720).mean(1); n = prof-ndi.uniform_filter1d(prof, 21)
    pk = [i for i in range(lo, rmax-9) if n[i] > n[i-1] and n[i] >= n[i+1] and n[i] > 0.25]
    cands = []
    for i in pk:
        fx, fy, fr, rms, sc_ = snap(g, tuple(cc), i)
        cands.append(dict(r_hough=i, strength=float(n[i]), fx=fx, fy=fy, fr=fr, rms=rms, dp_score=sc_))
    # dedupe by fitted radius
    cands.sort(key=lambda d: -d['strength']); mer = []
    for cd in cands:
        if all(abs(cd['fr']-m['fr']) > 6 for m in mer): mer.append(cd)
    mer.sort(key=lambda d: d['fr'])
    res[w['id']] = dict(file=w['file'], crop_origin=org, scale=sc, crop_shape=crop.shape[:2], centre_work=[float(cc[0]), float(cc[1])],
                        centre_shift_work=[float(cc[0]-c0[0]), float(cc[1]-c0[1])], R_work=WR, est_R_full=R, est_centre_full=[cx, cy], cands=mer)
    im = crop.copy()
    cols = [(0, 0, 255), (255, 0, 0), (0, 150, 0), (255, 0, 255), (0, 170, 170), (0, 120, 255)]
    for k, m in enumerate(mer):
        col = cols[k % 6]
        cv2.circle(im, (int(round(m['fx'])), int(round(m['fy']))), int(round(m['fr'])), col, 1)
        a = (k*0.9+0.3)
        cv2.putText(im, f"{k}", (int(m['fx']+m['fr']*np.cos(a)), int(m['fy']+m['fr']*np.sin(a))), cv2.FONT_HERSHEY_SIMPLEX, 0.55, col, 2)
    cv2.circle(im, (int(cc[0]), int(cc[1])), 3, (0, 0, 255), -1)
    cv2.imwrite(str(out/f"{w['id']}.png"), cv2.resize(im, (1000, 1000), interpolation=cv2.INTER_AREA))
    print(w['id'], 'shift', [round(v) for v in res[w['id']]['centre_shift_work']], [(k, round(m['fr']/WR, 3), round(m['strength'], 2), round(m['rms'], 1)) for k, m in enumerate(mer)], flush=True)
json.dump(res, open(out/'cands.json', 'w'), indent=1, default=float)
