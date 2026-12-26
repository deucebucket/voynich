import sys, numpy as np, cv2
from pathlib import Path
d = Path(sys.argv[1]); out = Path(sys.argv[2])
def bands(ink, gap):
    rows = ink.sum(1) > 0; res = []; s = None; last = -999
    for y, r in enumerate(rows):
        if r:
            if s is None: s = y
            last = y
        elif s is not None and y - last > gap: res.append((s, last)); s = None
    if s is not None: res.append((s, last))
    return res
for f in sorted(d.glob("h*.jpg")):
    im = cv2.imread(str(f), 0); H, W = im.shape
    _, b = cv2.threshold(im, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    x0, x1 = int(.05*W), int(.36*W)
    L = np.zeros_like(b); L[int(.07*H):int(.90*H), x0:x1] = b[int(.07*H):int(.90*H), x0:x1]
    info = []
    for i, (y0, y1) in enumerate(bands(L > 0, 9)):
        if y1 - y0 < 10: continue
        xs = np.where(L[y0:y1+1].sum(0) > 0)[0]
        info.append((i, y0, y1, int(xs.min()), int(xs.max())))
    print(f.name, [(a, c - bb, l) for a, bb, c, l, r in info])
