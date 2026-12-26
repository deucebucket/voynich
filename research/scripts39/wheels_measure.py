#!/usr/bin/env python3
"""Round 39: curated ring list -> radii, ratios, band ink coverage, overlays, wheels.json.
Inputs: results39/scan/cands.json (from wheels_cands.py), scripts39/wheels_curate.json (hand curation: per wheel keep rule overrides, divisions, kind, centre point, notes).
Rule for automatic ring acceptance: DP-snapped circle fit rms <= 2.4 px and Hough strength >= 0.55 (working px, R_work = 450); candidates within 3% of each other in radius are merged as one 'double rule' (mean radius, both reported). Overrides in the curation file add or drop rings by candidate index (eye check on overlays).
"""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import wheelfit as W
from wheelfit import *
from wheels_table import wheels, SRC, BASE
W.WORK_R = 450
CAND = json.load(open(BASE/'results39/scan/cands.json'))
CUR = json.load(open(BASE/'scripts39/wheels_curate.json')) if (BASE/'scripts39/wheels_curate.json').exists() else {}
OUTD = BASE/'results39/overlays'; OUTD.mkdir(parents=True, exist_ok=True)
RMS, STR, MERGE = 2.4, 0.55, 0.04
out = {}
for w in wheels():
    wid = w['id']; c = CAND[wid]; cur = CUR.get(wid, {})
    cands = c['cands']; WR = c['R_work']
    keep = []
    for k, m in enumerate(cands):
        auto = m['rms'] <= RMS and m['strength'] >= STR
        if k in cur.get('drop', []): continue
        if auto or k in cur.get('add', []): keep.append((k, m))
    # merge double rules
    rings = []
    for k, m in keep:
        if rings and (m['fr']-rings[-1]['r_all'][-1])/m['fr'] < MERGE:
            rings[-1]['r_all'].append(m['fr']); rings[-1]['cands'].append(k)
            rings[-1]['fx'].append(m['fx']); rings[-1]['fy'].append(m['fy'])
        else:
            rings.append(dict(r_all=[m['fr']], cands=[k], fx=[m['fx']], fy=[m['fy']], rms=m['rms']))
    for r in rings:
        r['r'] = float(np.mean(r['r_all']))
    extra = cur.get('extra_rings_frac', [])         # hand-added rings as fraction of the outermost detected radius (eye, labelled)
    if wid in CUR and 'centre_override_work' in cur: pass
    cx = float(np.mean([x for r in rings for x in r['fx']])) if rings else c['centre_work'][0]
    cy = float(np.mean([y for r in rings for y in r['fy']])) if rings else c['centre_work'][1]
    # per-ring centre scatter relative to outer radius
    scat = float(np.max([np.hypot(r['fx'][0]-cx, r['fy'][0]-cy) for r in rings])/rings[-1]['r']) if len(rings) > 1 else None
    radii = [r['r'] for r in rings]
    # work-px -> full-res px
    sc = c['scale']; to_full = lambda v: v/sc
    rec = dict(id=wid, file=w['file'], kind=w['kind'], centre_full=[cx/sc+c['crop_origin'][0], cy/sc+c['crop_origin'][1]],
               n_rings=len(rings), radii_full_px=[round(to_full(r), 1) for r in radii], radii_rel_outer=[round(r/radii[-1], 4) for r in radii] if radii else [],
               ratios_successive=[round(radii[i+1]/radii[i], 4) for i in range(len(radii)-1)],
               double_rules=[[round(to_full(x), 1) for x in r['r_all']] for r in rings if len(r['r_all']) > 1],
               centre_scatter_rel_outer=None if scat is None else round(scat, 4),
               rms_work_px=[round(r['rms'], 2) for r in rings], cand_idx=[r['cands'] for r in rings])
    # band ink coverage (between consecutive rings and inside the innermost / outside the outermost not counted)
    crop, _, _ = W.load_crop(SRC/w['file'], w['cx'] if wid != 'f57v' else 1726, w['cy'] if wid != 'f57v' else 1463, c['est_R_full'], pad=1.3)
    # use the same crop as the scan (centre may have been overridden)
    ovp = BASE/'scripts39/wheels_eye.json'
    if ovp.exists():
        e = json.load(open(ovp)).get(wid, {})
        if e: crop, _, _ = W.load_crop(SRC/w['file'], e.get('cx', w['cx']), e.get('cy', w['cy']), e.get('R', w['R']), pad=1.3)
    g = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY).astype(np.float32)
    bg = cv2.GaussianBlur(g, (0, 0), 20); ink = ((bg-g) > 22).astype(np.uint8)
    yy, xx = np.mgrid[:g.shape[0], :g.shape[1]]; rr = np.hypot(xx-cx, yy-cy)
    bands = []
    for i in range(len(radii)-1):
        lo, hi = radii[i]+5, radii[i+1]-5
        if hi <= lo: bands.append(dict(i=i, ink_frac=None)); continue
        m = (rr >= lo) & (rr <= hi)
        bands.append(dict(i=i, r_in_rel=round(radii[i]/radii[-1], 3), r_out_rel=round(radii[i+1]/radii[-1], 3), width_rel=round((radii[i+1]-radii[i])/radii[-1], 3), ink_frac=round(float(ink[m].mean()), 4)))
    rec['bands'] = bands
    rec['curation'] = {k: v for k, v in cur.items() if k not in ('drop', 'add')}
    rec['curation_drop'] = cur.get('drop', []); rec['curation_add'] = cur.get('add', [])
    out[wid] = rec
    im = crop.copy(); cols = [(0, 0, 255), (255, 0, 0), (0, 150, 0), (255, 0, 255), (0, 170, 170), (0, 120, 255)]
    for i, r in enumerate(rings):
        cv2.circle(im, (int(round(cx)), int(round(cy))), int(round(r['r'])), cols[i % 6], 1)
        cv2.putText(im, f"{r['r']/radii[-1]:.3f}", (int(cx+r['r']*np.cos(i*0.8+0.2)), int(cy+r['r']*np.sin(i*0.8+0.2))), cv2.FONT_HERSHEY_SIMPLEX, 0.5, cols[i % 6], 1)
    cv2.circle(im, (int(round(cx)), int(round(cy))), 3, (0, 0, 255), -1)
    cv2.imwrite(str(OUTD/f'{wid}.png'), cv2.resize(im, (1000, 1000), interpolation=cv2.INTER_AREA))
    print(wid, rec['n_rings'], rec['radii_rel_outer'], [b['ink_frac'] for b in bands])
json.dump(out, open(BASE/'results39/rings_auto.json', 'w'), indent=1)
