"""Multi-contrast ensemble: many views of one page image, fused into a per-pixel ink probability.

The "document scanner" idea, done many ways at once:
1. flatten the background: per channel, background = grey closing (removes strokes narrower than the
   kernel) then a median at quarter resolution; flat = image / background (vellum -> 1.0);
2. build views, each an "inkness" map (larger = more ink-like): RGB, Lab, HSV channels, PCA
   components, decorrelation stretch, CLAHE at several clip limits, unsharp masks, gamma levels,
   black top-hats (local contrast);
3. binary votes: each continuous view thresholded by Otsu inside the page, plus adaptive thresholds
   (Sauvola / Niblack at several windows) and global Otsu;
4. fuse: (a) unweighted vote fraction ("stable across views"), (b) a small L2 logistic regression
   over standardized views + votes (weights learned on synthetic tiles, see validate.py).

Nothing here knows about any particular manuscript. All sizes are in pixels and scale with
`stroke_px` (typical stroke width of the script at the image resolution).
"""
import numpy as np
import cv2

cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)


def _odd(k):
    k = int(round(k))
    return k + 1 - (k % 2)


def background(chan, stroke_px=6.0):
    """Per-channel vellum estimate: closing wider than a stroke, then median at 1/4 resolution."""
    k = _odd(max(9, 4 * stroke_px))
    se = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    c = cv2.morphologyEx(chan, cv2.MORPH_CLOSE, se)
    h, w = chan.shape
    sm = cv2.resize(c, (max(8, w // 4), max(8, h // 4)), interpolation=cv2.INTER_AREA)
    mk = _odd(max(5, 6 * stroke_px / 4))
    sm = cv2.medianBlur(np.clip(sm, 0, 255).astype(np.uint8), min(mk, 255)).astype(np.float32)
    sm = cv2.GaussianBlur(sm, (0, 0), 2)
    return np.maximum(cv2.resize(sm, (w, h), interpolation=cv2.INTER_LINEAR), 8.0)


def page_region(gray, edge_frac=0.0):
    """Bool mask of the page (vellum) area: largest bright component, holes filled, slightly eroded."""
    h, w = gray.shape
    s = 8
    sm = cv2.resize(gray, (max(8, w // s), max(8, h // s)), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(sm, (0, 0), 2)
    m = (sm > 60).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    if n > 1:
        m = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
    ff = m.copy()
    inv = (1 - m).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(inv, 4)
    for k in range(1, n):
        x, y, ww, hh, _a = st[k]
        if x > 0 and y > 0 and x + ww < m.shape[1] and y + hh < m.shape[0]:
            ff[lab == k] = 1
    ff = cv2.erode(ff, np.ones((3, 3), np.uint8))
    if edge_frac > 0:                 # stay off the vellum edge (cockling, shadows, binding)
        k = max(1, int(round(edge_frac * min(ff.shape))))
        ff = cv2.erode(ff, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1)))
    return cv2.resize(ff, (w, h), interpolation=cv2.INTER_NEAREST).astype(bool)


def _subsample(v, mask, n=300000):
    k = max(1, v.size // n)
    vv = v.ravel()[::k]
    if mask is not None:
        mm = mask.ravel()[::k]
        if mm.any():
            vv = vv[mm]
    return vv


def _norm01(v, mask):
    lo, hi = np.percentile(_subsample(v, mask), [1, 99.7])
    out = np.subtract(v, lo, dtype=np.float32)
    out *= np.float32(1.0 / max(hi - lo, 1e-6))
    np.clip(out, 0, 1, out=out)
    return out


def _otsu01(v, mask):
    vals = (np.clip(_subsample(v, mask), 0, 1) * 255).astype(np.uint8)
    t, _ = cv2.threshold(vals.reshape(-1, 1), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return v > np.float32(t / 255.0)


def _local_mean_std(x, win):
    m = cv2.boxFilter(x, cv2.CV_32F, (win, win), borderType=cv2.BORDER_REFLECT)
    m2 = cv2.boxFilter(x * x, cv2.CV_32F, (win, win), borderType=cv2.BORDER_REFLECT)
    return m, np.sqrt(np.maximum(m2 - m * m, 0))


def sauvola(gray01, win, k=0.2, R=0.5):
    """Ink = True. gray01: brightness in 0..1 (ink dark)."""
    m, s = _local_mean_std(gray01, _odd(win))
    return gray01 < m * (1 + k * (s / R - 1))


def niblack(gray01, win, k=-0.2):
    m, s = _local_mean_std(gray01, _odd(win))
    return gray01 < m + k * s


def decorrelation_stretch(rgb_flat, mask):
    """DStretch-style: whiten the colour covariance inside the page, rescale to unit spread."""
    X = rgb_flat.reshape(-1, 3).astype(np.float32)
    mk = mask.ravel()
    S = X[mk][:: max(1, mk.sum() // 300000)]
    mu = S.mean(0)
    C = np.cov((S - mu).T)
    ev, V = np.linalg.eigh(C)
    ev = np.maximum(ev, 1e-8)
    T = (V @ np.diag(1.0 / np.sqrt(ev)) @ V.T).astype(np.float32)
    Y = (X - mu.astype(np.float32)) @ T.T
    return Y.reshape(rgb_flat.shape).astype(np.float32), (ev, V)


def views(rgb, stroke_px=6.0, mask=None):
    """-> (names, list of float32 inkness maps in ~0..1, list of names of binary votes, list of bool votes, aux).

    rgb: HxWx3 uint8. All views are computed at the input resolution."""
    rgb = rgb.astype(np.float32)
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    if mask is None:
        mask = page_region(gray)
    bgs = [background(rgb[..., c], stroke_px) for c in range(3)]
    flat = np.stack([np.clip(rgb[..., c] / bgs[c], 0, 1.25) for c in range(3)], -1)   # vellum ~1
    flat8 = np.clip(flat * 0.8 * 255, 0, 255).astype(np.uint8)                            # vellum ~204
    bgg = background(gray, stroke_px)
    fg = np.clip(gray / bgg, 0, 1.25)                                                     # flattened gray
    names, V = [], []

    def add(n, v, normalize=True):
        names.append(n)
        V.append(_norm01(v, mask) if normalize else np.clip(v, 0, 1).astype(np.float32))

    # flattened channel darkness
    for c, n in enumerate("rgb"):
        add(f"dark_{n}", 1 - flat[..., c])
    add("dark_gray", 1 - fg)
    # Lab on the flattened image: lightness drop, chroma change, b* (brown ink is yellower than paint washes of blue/green)
    lab = cv2.cvtColor(flat8.astype(np.float32) / 255.0, cv2.COLOR_RGB2Lab)
    add("lab_L", -lab[..., 0])
    add("lab_a", lab[..., 1])
    add("lab_b", lab[..., 2])
    hsv = cv2.cvtColor(flat8, cv2.COLOR_RGB2HSV).astype(np.float32)
    add("hsv_V", -hsv[..., 2])
    add("hsv_S", hsv[..., 1])
    # PCA of the flattened darkness channels inside the page; PC1 signed to agree with gray darkness
    D = (1 - flat).reshape(-1, 3)
    S = D[mask.ravel()][:: max(1, int(mask.sum()) // 300000)]
    mu = S.mean(0).astype(np.float32)
    ev, Vec = np.linalg.eigh(np.cov((S - mu).T))
    Vec = Vec.astype(np.float32)
    order = np.argsort(ev)[::-1]
    for i, j in enumerate(order):
        pc = ((D - mu) @ Vec[:, j]).reshape(gray.shape)
        if i == 0 and np.corrcoef(pc[mask][::97], (1 - fg)[mask][::97])[0, 1] < 0:
            pc = -pc
        add(f"pca{i + 1}", pc if i == 0 else np.abs(pc))
    # decorrelation stretch: distance from the vellum colour in whitened space, and its darkness axis
    ds, _ = decorrelation_stretch(flat, mask)
    add("dstretch_dist", np.sqrt((ds ** 2).sum(-1)))
    add("dstretch_dark", -ds.sum(-1))
    # CLAHE at several clip limits on the flattened gray
    g8 = np.clip(fg * 0.8 * 255, 0, 255).astype(np.uint8)
    for clip in (1.0, 2.5, 5.0):
        cl = cv2.createCLAHE(clipLimit=clip, tileGridSize=(16, 16)).apply(g8)
        add(f"clahe{clip:g}", 255 - cl.astype(np.float32))
    # unsharp masks
    for s in (1.5 * stroke_px / 6, 4 * stroke_px / 6):
        bl = cv2.GaussianBlur(fg, (0, 0), s)
        add(f"unsharp{s:.1f}", 1 - np.clip(fg + 1.5 * (fg - bl), 0, 1.5))
    # gamma levels
    for gm in (0.5, 2.0, 4.0):
        add(f"gamma{gm:g}", 1 - np.power(np.clip(fg, 0, 1), gm))
    # black top-hats (local contrast; flat paint washes are wider than the kernel and vanish)
    for kk in (2, 3):
        k = _odd(kk * stroke_px)
        se = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
        add(f"tophat{k}", cv2.morphologyEx(fg, cv2.MORPH_CLOSE, se) - fg)
    # binary votes
    vnames, votes = [], []
    for n, v in zip(names, V):
        if n in ("lab_a", "lab_b", "hsv_S", "pca2", "pca3", "dstretch_dist"):
            continue                      # colour-change maps: they also fire on paint, kept as features only
        vnames.append("otsu_" + n)
        votes.append(_otsu01(v, mask))
    g01 = np.clip(fg, 0, 1).astype(np.float32)
    for win in (4, 8, 16):
        for k in (0.2, 0.35):
            vnames.append(f"sauvola{win}x{k:g}")
            votes.append(sauvola(g01, win * stroke_px, k))
    for win in (8, 16):
        vnames.append(f"niblack{win}")
        votes.append(niblack(g01, win * stroke_px, -0.2))
    for v in votes:
        v &= mask
    aux = dict(mask=mask, flat=flat, fg=fg)
    return names, V, vnames, votes, aux


def vote_fraction(votes):
    acc = np.zeros(votes[0].shape, np.float32)
    for v in votes:
        acc += v
    return acc / len(votes)


def feature_stack(V, votes, vf):
    return np.concatenate([np.stack(V, -1), np.stack(votes, -1).astype(np.float32), vf[..., None]], -1)


def lr_prob(feats, model):
    """Logistic regression in float32, chunked. model: dict(mean, scale, coef, intercept)."""
    H, W, F = feats.shape
    X = feats.reshape(-1, F)
    out = np.empty(X.shape[0], np.float32)
    mu = np.asarray(model["mean"], np.float32)
    sc = np.asarray(model["scale"], np.float32)
    w = np.asarray(model["coef"], np.float32)
    b = np.float32(model["intercept"])
    step = 1 << 20
    for i in range(0, X.shape[0], step):
        z = ((X[i:i + step] - mu) / sc) @ w + b
        out[i:i + step] = 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))
    return out.reshape(H, W)


def lr_sum(V, votes, vf, model):
    """Same as lr_prob(feature_stack(...)) but accumulated channel by channel (no feature stack)."""
    mu = np.asarray(model["mean"], np.float32)
    sc = np.asarray(model["scale"], np.float32)
    w = np.asarray(model["coef"], np.float32)
    k = w / sc
    z = np.full(vf.shape, np.float32(model["intercept"]) - np.float32((w * mu / sc).sum()), np.float32)
    chans = list(V) + list(votes) + [vf]
    assert len(chans) == len(w), "model feature count does not match the views"
    for c, ki in zip(chans, k):
        if c.dtype == bool:
            z[c] += ki
        else:
            z += ki * c
    np.clip(z, -30, 30, out=z)
    np.negative(z, out=z)
    np.exp(z, out=z)
    z += 1
    np.reciprocal(z, out=z)
    return z


def ink_probability(rgb, stroke_px=6.0, model=None, mask=None, return_all=False):
    """Fused ink probability. With `model` (a trained LR dict) the learned fusion, else the vote fraction."""
    names, V, vnames, votes, aux = views(rgb, stroke_px, mask)
    vf = vote_fraction(votes)
    if model is not None:
        p = lr_sum(V, votes, vf, model)
    else:
        p = vf
    p = np.where(aux["mask"], p, 0).astype(np.float32)
    if return_all:
        return p, dict(names=names, V=V, vnames=vnames, votes=votes, vf=vf, **aux)
    return p


def feature_names(names, vnames):
    return list(names) + list(vnames) + ["vote_fraction"]


def page_probability(rgb, stroke_px=6.0, model=None, tile=1536, overlap=96, return_vote=False):
    """Fused ink probability of a whole page, computed in overlapping tiles (bounded memory; view
    statistics such as Otsu thresholds and PCA axes are per tile). Returns (prob, page mask), or
    (prob, vote fraction, page mask) with return_vote."""
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    mask = page_region(gray, edge_frac=0.012)
    H, W = gray.shape
    out = np.zeros((H, W), np.float32)
    vout = np.zeros((H, W), np.float32) if return_vote else None
    step = tile - 2 * overlap
    for y in range(0, H, step):
        for x in range(0, W, step):
            ya, xa = max(0, y - overlap), max(0, x - overlap)
            yb, xb = min(H, y + step + overlap), min(W, x + step + overlap)
            mk = mask[ya:yb, xa:xb]
            if mk.mean() < 0.02:
                continue
            p, aux = ink_probability(rgb[ya:yb, xa:xb], stroke_px, model=model, mask=mk, return_all=True)
            y0, x0 = y - ya, x - xa
            sl = (slice(y, min(H, y + step)), slice(x, min(W, x + step)))
            inner = (slice(y0, y0 + min(step, H - y)), slice(x0, x0 + min(step, W - x)))
            out[sl] = p[inner]
            if return_vote:
                vout[sl] = np.where(mk, aux["vf"], 0)[inner]
    return (out, vout, mask) if return_vote else (out, mask)
