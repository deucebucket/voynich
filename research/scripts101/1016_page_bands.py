#!/usr/bin/env python3
"""Round 101 helper: list the ink-row bands of a 500 dpi page render and draw their indices on a reduced
overview, so a cipher key's plaintext row and cipher row can be named by band index in 1017_meister_ciphers.py.
The band rule (rows with >2 ink px at grey<140, gaps <8 px merged) is the same as band() in 1017.
Usage: 1016_page_bands.py page.png overview_out.png"""
import sys, cv2, numpy as np
g = cv2.imread(sys.argv[1], 0); ink = (g < 140).astype(np.uint8)
on = ink.sum(1) > 2; bands = []; y = 0
while y < len(on):
    if on[y]:
        y0 = y
        while y < len(on) and on[y]: y += 1
        bands.append([y0, y])
    y += 1
mb = []
for b in bands:
    if mb and b[0] - mb[-1][1] < 8: mb[-1][1] = b[1]
    else: mb.append(b)
s = 0.32
v = cv2.cvtColor(cv2.resize(g, None, fx=s, fy=s), cv2.COLOR_GRAY2BGR)
v = np.hstack([np.full((v.shape[0], 40, 3), 255, np.uint8), v])
for i, (a, b) in enumerate(mb):
    if b - a < 10: continue
    xs = np.nonzero(ink[a:b].sum(0))[0]
    print(i, a, b, xs.min(), xs.max())
    cv2.putText(v, str(i), (2, int((a + b) / 2 * s) + 5), 0, 0.45, (0, 0, 255), 1)
    cv2.line(v, (36, int(a * s)), (36, int(b * s)), (255, 0, 0), 1)
cv2.imwrite(sys.argv[2], v)
