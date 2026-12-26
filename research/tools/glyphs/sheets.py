"""Contact sheets: one PNG per class (prototype first, then members), and one overview sheet."""
import numpy as np
import cv2
from . import font


def _tile(img, scale=2, border=1):
    t = 255 - cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_NEAREST)
    return cv2.copyMakeBorder(t, border, border, border, border, cv2.BORDER_CONSTANT, value=200)


def class_sheet(proto_mean, members, path, cols=16, max_n=160, seed=0):
    rng = np.random.default_rng(seed)
    idx = np.arange(len(members))
    if len(idx) > max_n:
        idx = np.sort(rng.choice(idx, max_n, replace=False))
    pm = np.clip(proto_mean / max(proto_mean.max(), 1e-6) * 255, 0, 255).astype(np.uint8)
    tiles = [_tile(pm)] + [_tile(members[i]) for i in idx]
    th, tw = tiles[0].shape
    tiles[0][:3, :] = 0
    tiles[0][-3:, :] = 0
    tiles[0][:, :3] = 0
    tiles[0][:, -3:] = 0
    rows = int(np.ceil(len(tiles) / cols))
    sheet = np.full((rows * th, cols * tw), 255, np.uint8)
    for i, t in enumerate(tiles):
        r, c = divmod(i, cols)
        sheet[r * th:(r + 1) * th, c * tw:(c + 1) * tw] = t
    cv2.imwrite(str(path), sheet)


def overview(protos, counts, path, cols=12, scale=3, labels=None):
    """All class prototypes (mean images) with id, count and an optional label."""
    keys = sorted(protos)
    sz = next(iter(protos.values())).shape[0]
    cell_w, cell_h = sz * scale + 8, sz * scale + 34
    rows = int(np.ceil(len(keys) / cols))
    sheet = np.full((rows * cell_h, cols * cell_w), 255, np.uint8)
    for i, c in enumerate(keys):
        r, q = divmod(i, cols)
        pm = protos[c]
        pm = np.clip(pm / max(pm.max(), 1e-6) * 255, 0, 255).astype(np.uint8)
        t = 255 - cv2.resize(pm, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
        y, x = r * cell_h, q * cell_w + 4
        sheet[y + 30:y + 30 + t.shape[0], x:x + t.shape[1]] = t
        cv2.putText(sheet, "%s n=%d" % (font.glyph_name(c), counts.get(c, 0)), (x, y + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.36, 0, 1, cv2.LINE_AA)
        if labels and c in labels:
            cv2.putText(sheet, str(labels[c])[:22], (x, y + 26), cv2.FONT_HERSHEY_SIMPLEX, 0.36, 90, 1, cv2.LINE_AA)
    cv2.imwrite(str(path), sheet)
