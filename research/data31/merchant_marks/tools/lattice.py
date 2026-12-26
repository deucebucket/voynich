import cv2, numpy as np

def load_ink(path, thr=150):
    g = cv2.imread(path, 0)
    return g, (g < thr).astype(np.uint8)

def big_components(ink, lo=400, hi=570):
    n, l, st, c = cv2.connectedComponentsWithStats(ink, connectivity=8)
    out = []
    for k in range(1, n):
        x, y, w, h, a = st[k]
        if lo < w < hi and lo < h < 900 and abs(w - h) < 45: out.append((k, x + w / 2, y + h / 2, w, h))
    return np.array(out), l

def fit_lattice(cent, ncols=5, nrows=9):
    """Affine lattice fit to circle centres: p = b + col*u + row*v."""
    cent = np.asarray(cent, float)
    xs = np.sort(cent[:, 0]); ys = np.sort(cent[:, 1])
    # initial spacing: median gap of sorted unique-ish coords
    dx = 561.0
    dy = dx
    b = np.array([xs.min(), ys.min()]); u = np.array([dx, 0.]); v = np.array([0., dy])
    for _ in range(6):
        M = np.array([u, v]).T
        ij = np.round(np.linalg.solve(M, (cent - b).T).T)
        A = np.c_[np.ones(len(ij)), ij]
        sol, *_ = np.linalg.lstsq(A, cent, rcond=None)
        b, u, v = sol[0], sol[1], sol[2]
    return b, u, v, ij
