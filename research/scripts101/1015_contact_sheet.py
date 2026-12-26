#!/usr/bin/env python3
"""Round 101 helper. Contact sheet: tile images (paths in argv[2:]) into argv[1], labelled, n per row (env N, default 8)."""
import sys, os, cv2, numpy as np
out, fs = sys.argv[1], sys.argv[2:]
N = int(os.environ.get("N", 8)); H = int(os.environ.get("H", 0))
ims = [cv2.imread(f, 0) for f in fs]
if H: ims = [cv2.resize(i, (max(1, int(i.shape[1] * H / i.shape[0])), H)) for i in ims]
h = max(i.shape[0] for i in ims); w = max(i.shape[1] for i in ims)
tiles = []
for f, i in zip(fs, ims):
    t = np.full((h + 22, w + 6), 255, np.uint8); t[:i.shape[0], :i.shape[1]] = i
    cv2.putText(t, os.environ.get('LBL') and os.path.basename(f).rsplit('.', 1)[0].split('.', 2)[-1][-12:] or os.path.basename(f).rsplit('.', 1)[0][-14:], (2, h + 16), 0, 0.45, 0, 1); tiles.append(t)
while len(tiles) % N: tiles.append(np.full_like(tiles[0], 255))
cv2.imwrite(out, np.vstack([np.hstack(tiles[k:k + N]) for k in range(0, len(tiles), N)]))
