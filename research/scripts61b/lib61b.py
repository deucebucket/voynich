"""Round 61b shared code: analysis by synthesis for the one-legged gallows.  Each whole glyph (no erasure) is
re-drawn by a generative model = core template under an affine map + a straight stem + a parametric bar/hook
stroke, and the model is fitted by minimising a symmetric centre-line chamfer distance.  The models differ only
in the core template (d master, o master, generic ellipse; or two copies of one sharing a base).  CPU only.
No meanings are assigned to any glyph."""
import json, sys, importlib.util
from pathlib import Path
import numpy as np, cv2
from scipy.optimize import minimize
from scipy.spatial import cKDTree

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "results61b"; OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(BASE / "scripts61"))
import lib61 as L61                      # round-61 loaders (crop functions, masters, half_width, find_stems)

S27 = L61.S27; S45 = L61.S45
HN = 64          # normalised glyph height (px)
PAD = 12
TAU = 12.0       # chamfer truncation (px)
N_RAND = 300     # random initial parameter draws per model (same draws for every core model of a family)
N_LOCAL = 3      # Powell refinements from the best draws
MAXFEV = 1500


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m


# ------------------------------------------------------------------ data
def unpack(shapes, bits):
    flat = np.unpackbits(bits)
    out, k = [], 0
    for h, w in shapes:
        if h == 0: out.append(None); continue
        out.append(flat[k:k + h * w].reshape(h, w).astype(bool)); k += h * w
    return out


def load61():
    z = np.load(BASE / "results61/remainders.npz")
    meta = json.load(open(BASE / "results61/crops_meta.json"))["items"]
    return meta, unpack(z["ms"], z["mb"])


# ------------------------------------------------------------------ templates (centre lines, bbox height 1, centred)
def _skel_pts(mask, step):
    sk = S27.zhang_suen(mask).astype(bool)
    ys, xs = np.nonzero(sk)
    pts = np.stack([xs, ys], 1).astype(float)
    r0, r1 = ys.min(), ys.max(); c0, c1 = xs.min(), xs.max()
    h = float(r1 - r0 + 1)
    pts -= [(c0 + c1) / 2.0, (r0 + r1) / 2.0]
    pts /= h
    # thin to a grid of `step` (in template units) so the density is about one point per pixel at the fitted scale
    key = np.round(pts / step).astype(int)
    _, idx = np.unique(key, axis=0, return_index=True)
    return pts[np.sort(idx)]


def master_pts(name, step=1 / 70.0):
    mk = S45.svg_mask(str(BASE / "results30/v2/glyphs" / (name + ".svg")), 300)
    return _skel_pts(mk, step)


def ellipse_pts(n=220):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.stack([0.5 * np.cos(t), 0.5 * np.sin(t)], 1)     # unit-height circle; the affine makes it any ellipse


def templates():
    return dict(d=master_pts("d"), o=master_pts("o"), loop=ellipse_pts())


# ------------------------------------------------------------------ target preparation
def normalise(mask):
    m = L61.tight(mask, 0).astype(np.float32)
    f = HN / m.shape[0]
    w = max(3, int(round(m.shape[1] * f)))
    r = cv2.resize(m, (w, HN), interpolation=cv2.INTER_AREA) > 0.4
    return np.pad(r, PAD)


class Target:
    def __init__(self, mask):
        self.mask = normalise(mask)
        self.H, self.W = self.mask.shape
        sk = S27.zhang_suen(self.mask).astype(bool)
        ys, xs = np.nonzero(sk)
        self.pts = np.stack([xs, ys], 1).astype(float)
        img = np.full(self.mask.shape, 255, np.uint8); img[sk] = 0
        self.dt = np.minimum(cv2.distanceTransform(img, cv2.DIST_L2, 5), TAU).astype(np.float32)
        self.w = L61.half_width(self.mask)
        self.stems = L61.find_stems(self.mask)

    def dt_at(self, p):
        x, y = p[:, 0], p[:, 1]
        ok = (x >= 0) & (y >= 0) & (x <= self.W - 1.001) & (y <= self.H - 1.001)
        out = np.full(len(p), TAU, np.float32)
        if ok.any():
            xo, yo = x[ok], y[ok]
            x0, y0 = np.floor(xo).astype(int), np.floor(yo).astype(int)
            fx, fy = xo - x0, yo - y0
            d = self.dt
            out[ok] = (d[y0, x0] * (1 - fx) * (1 - fy) + d[y0, x0 + 1] * fx * (1 - fy) +
                       d[y0 + 1, x0] * (1 - fx) * fy + d[y0 + 1, x0 + 1] * fx * fy)
        return out


# ------------------------------------------------------------------ the generative model
# parameter vector (13 single-core, 14 two-core):
#   core:  s (height, px), theta (rad), h (shear), cx, cy        [5]
#   stem:  xb, yb, xt, yt                                         [4]
#   bar:   u (fraction up the stem), phi (start heading, rad, pi = due left), ell (length, px), beta (total turn, rad)  [4]
#   two-core only: dx (offset of the 2nd copy, in core heights along the template x axis)  [1]
def bounds(t, two):
    H, W = t.H, t.W
    b = [(0.15 * HN, 1.0 * HN), (-np.pi / 3, np.pi / 3), (-0.6, 0.6), (0, W - 1), (0, H - 1),
         (0, W - 1), (PAD + 0.4 * HN, H - 1), (0, W - 1), (0, PAD + 0.6 * HN),
         (0.0, 1.0), (0.55 * np.pi, 1.45 * np.pi), (0.05 * HN, 0.9 * HN), (-np.pi, np.pi)]
    if two: b.append((0.2, 1.0))
    return np.array(b, float)


def _seg(p0, p1):
    n = max(2, int(np.hypot(p1[0] - p0[0], p1[1] - p0[1])) + 1)
    s = np.linspace(0, 1, n)[:, None]
    return p0[None, :] * (1 - s) + p1[None, :] * s


def render_pts(theta, tpl, two):
    s, th, h, cx, cy, xb, yb, xt, yt, u, phi, ell, beta = theta[:13]
    A = s * np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]]) @ np.array([[1.0, h], [0.0, 1.0]])
    P = tpl
    if two:
        dx = theta[13]
        P = np.concatenate([tpl - [dx / 2, 0], tpl + [dx / 2, 0]])
    core = P @ A.T + [cx, cy]
    b, t_ = np.array([xb, yb]), np.array([xt, yt])
    stem = _seg(b, t_)
    st = b + u * (t_ - b)
    n = max(2, int(ell) + 1)
    hd = phi + beta * np.linspace(0, 1, n)
    step = ell / (n - 1)
    bar = st + np.cumsum(np.stack([np.cos(hd), np.sin(hd)], 1) * step, 0) - np.array([np.cos(hd[0]), np.sin(hd[0])]) * step
    return core, stem, bar


def cost(theta, t, tpl, two):
    core, stem, bar = render_pts(theta, tpl, two)
    P = np.concatenate([core, stem, bar])
    m2t = float(t.dt_at(P).mean())
    d, _ = cKDTree(P).query(t.pts, distance_upper_bound=TAU)
    t2m = float(np.minimum(d, TAU).mean())
    return 0.5 * (m2t + t2m)


def random_inits(t, two, rng, n):
    """seeded draws used identically for every core template of a family (only the template differs)."""
    B = bounds(t, two)
    X = B[:, 0] + rng.random((n, len(B))) * (B[:, 1] - B[:, 0])
    # stem draws: half from the round-61 stem finder when it found a stem, half free
    if t.stems:
        s0 = t.stems[0]
        for i in range(0, n, 2):
            yb = s0["bot"]; yt = s0["top"]
            X[i, 5:9] = [s0["a"] + s0["b"] * yb + rng.normal(0, 1), yb + rng.normal(0, 1),
                         s0["a"] + s0["b"] * yt + rng.normal(0, 1), yt + rng.normal(0, 1)]
    # core draws: near the upper half of the ink, scale 0.3-0.7 HN, small rotation/shear
    ys, xs = np.nonzero(t.mask)
    up = ys < PAD + 0.6 * HN
    X[:, 0] = rng.uniform(0.3, 0.7, n) * HN
    X[:, 1] = rng.normal(0, 0.35, n); X[:, 2] = rng.normal(0, 0.2, n)
    j = rng.integers(0, up.sum(), n)
    X[:, 3] = xs[up][j]; X[:, 4] = ys[up][j]
    return np.clip(X, B[:, 0], B[:, 1])


def fit(t, tpl, two, X0):
    B = bounds(t, two)
    c0 = np.array([cost(x, t, tpl, two) for x in X0])
    best = (np.inf, None)
    for i in np.argsort(c0)[:N_LOCAL]:
        r = minimize(cost, X0[i], args=(t, tpl, two), method="Powell", bounds=B,
                     options=dict(maxfev=MAXFEV, xtol=1e-2, ftol=1e-4))
        if r.fun < best[0]: best = (float(r.fun), r.x)
    return best


SINGLE = ("d", "o", "loop")
TWO = ("two_d", "two_o", "two_loop")


def fit_all(mask, seed, tpls, do_two=True):
    t = Target(mask)
    out = {}
    rng = np.random.default_rng(seed); X1 = random_inits(t, False, rng, N_RAND)
    for k in SINGLE:
        c, x = fit(t, tpls[k], False, X1); out[k] = dict(cost=c, theta=x.tolist())
    if do_two:
        rng = np.random.default_rng(seed + 1); X2 = random_inits(t, True, rng, N_RAND)
        for k in TWO:
            c, x = fit(t, tpls[k[4:]], True, X2); out[k] = dict(cost=c, theta=x.tolist())
    out["n_target_pts"] = int(len(t.pts))
    return out


def raster(theta, tpl, two, t, width=None):
    w = int(round(2 * (width or t.w))) or 1
    img = np.zeros((t.H, t.W), np.uint8)
    for part in render_pts(np.asarray(theta), tpl, two):
        p = np.round(part).astype(int)
        for a, b in zip(p[:-1], p[1:]):
            if np.abs(a - b).max() <= 3: cv2.line(img, tuple(a), tuple(b), 1, max(1, w))
    return img > 0
