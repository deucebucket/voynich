import sys, numpy as np, cv2
from pathlib import Path
d = Path(sys.argv[1]); out = Path(sys.argv[2]); out.mkdir(exist_ok=True, parents=True)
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
    tiles = []
    for i, (y0, y1) in enumerate(bands(L > 0, 9)):
        if y1 - y0 < 10: continue
        t = 255 - L[max(0, y0-4):y1+5, x0:x1]
        t = cv2.cvtColor(t, cv2.COLOR_GRAY2BGR)
        cv2.putText(t, str(i), (2, 22), cv2.FONT_HERSHEY_SIMPLEX, .8, (0, 0, 255), 2)
        tiles.append(t)
    Hh = sum(t.shape[0] + 6 for t in tiles); sheet = np.full((Hh, x1-x0, 3), 255, np.uint8); y = 0
    for t in tiles: sheet[y:y+t.shape[0]] = t; y += t.shape[0] + 6
    # split sheet into 2 columns if tall
    cv2.imwrite(str(out / (f.stem + "_left.png")), cv2.resize(sheet, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
    print(f.name, len(tiles), sheet.shape)
