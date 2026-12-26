#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 68: crops sheet results68/animals.png from data68/inventory68.json crop boxes (full-resolution page images, not in git)."""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import images_dir  # noqa: E402  (portability: no hard-coded paths)
import json, glob
from pathlib import Path
from PIL import Image, ImageDraw
BASE = Path(__file__).resolve().parent.parent
LIB = BASE/'library/manuscripts/voynich/source'
if not LIB.exists(): LIB = images_dir()
inv = json.load(open(BASE/'data68/inventory68.json'))
OVERRIDE = {'f25v': [0.62, 0.66, 1.0, 0.97]}   # frozen box clipped the dragon's lower body; presentation only
items = [(a['page'], f"tier A: {a['class']} x{a['n_items']}", OVERRIDE.get(a['page'], a['crop_box'])) for a in inv['tierA']]
items += [(b['page'], 'tier B (not tested)', b['crop_box']) for b in inv['tierB_not_tested']['pages'] if b['crop_box']][:2]
W = 760; tiles = []
for pg, lab, b in items:
    im = Image.open(glob.glob(str(LIB/f'*-{pg}.jpg'))[0]).convert('RGB'); w, h = im.size
    c = im.crop((int(b[0]*w), int(b[1]*h), int(b[2]*w), int(b[3]*h))); c = c.resize((W, int(c.height*W/c.width)))
    t = Image.new('RGB', (W, c.height+22), 'white'); t.paste(c, (0, 22)); ImageDraw.Draw(t).text((4, 4), f'{pg}  {lab}', fill=(180, 0, 0)); tiles.append(t)
cols = 2; rows = (len(tiles)+1)//2
rh = [max(t.height for t in tiles[r*2:r*2+2]) for r in range(rows)]
sheet = Image.new('RGB', (cols*W, sum(rh)), 'white'); y = 0
for r in range(rows):
    for k, t in enumerate(tiles[r*2:r*2+2]): sheet.paste(t, (k*W, y))
    y += rh[r]
sheet.save(BASE/'results68/animals.png', optimize=True); print(sheet.size)
