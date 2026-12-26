"""Round 100 (derived-script grammar) shared code: stroke graphs, the typed edit vocabulary, the uniform pen, the
round-45 distance, and the MDL grammar fit (PREREG100 sections 1-4).  Shapes only; no meaning is assigned to any glyph.
"""
import json, os, sys
from pathlib import Path
import numpy as np, cv2

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts99"))
import lib99 as L99                                     # noqa: E402  (loads lib92 -> 451_shape_test, pair_hudd, 271)
L92, T, S, Shape = L99.L92, L99.T, L99.S, L99.Shape
OUT = BASE / "results100" / "derived"; OUT.mkdir(parents=True, exist_ok=True)
CACHE = OUT / "cache"; CACHE.mkdir(exist_ok=True)       # large arrays, not committed

CAN, FITPX, PEN = 160, 80, 5
ORIENTS = ["id", "rot90", "rot180", "rot270", "mirLR", "mirTB", "transpose", "antitranspose"]
MODS = ["none", "drop_short", "drop_long", "add_loop", "add_bar", "add_plume", "add_tail", "add_fork", "add_cross",
        "close_bowl", "open_bowl", "straighten", "curl", "simplify"]
VRULES = [(o, m) for m in MODS for o in ORIENTS]         # 112 variant rules; index 0 = (id, none)
MERGES = ["merge", "merge_Y", "merge_X"]
RULES = ["%s|%s" % r for r in VRULES] + MERGES            # 115
NR = len(RULES)
X_RULES = [i for i, r in enumerate(RULES) if r.endswith("|add_cross") or r == "merge_X"]
Y_RULES = [i for i, r in enumerate(RULES) if r.endswith("|add_fork") or r == "merge_Y"]
C_G = float(np.log2(NR) + 3)


# ------------------------------------------------------------------ stroke graph
NB8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def fit_canvas(mask):
    mask = np.asarray(mask) > 0
    ys, xs = np.nonzero(mask)
    if not len(ys): return None
    m = mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.uint8) * 255
    h, w = m.shape; s = FITPX / max(h, w)
    m = cv2.resize(m, (max(1, round(w * s)), max(1, round(h * s))), interpolation=cv2.INTER_AREA) > 90
    out = np.zeros((CAN, CAN), bool)
    y0, x0 = (CAN - m.shape[0]) // 2, (CAN - m.shape[1]) // 2
    out[y0:y0 + m.shape[0], x0:x0 + m.shape[1]] = m
    return out


def degree(sk):
    k = np.ones((3, 3), np.float32); k[1, 1] = 0
    return (cv2.filter2D(sk.astype(np.float32), -1, k, borderType=cv2.BORDER_CONSTANT) * sk).astype(int)


def crossings(sk):
    """crossing number (0->1 transitions around the 8-neighbourhood): 1 = end, 2 = line (also staircases), >=3 = junction."""
    P = np.pad(sk.astype(np.uint8), 1)
    seq = [P[:-2, 1:-1], P[:-2, 2:], P[1:-1, 2:], P[2:, 2:], P[2:, 1:-1], P[2:, :-2], P[1:-1, :-2], P[:-2, :-2]]
    A = sum(((seq[i] == 0) & (seq[(i + 1) % 8] == 1)).astype(int) for i in range(8))
    return A * sk


def branches(sk):
    """-> list of (path [(y,x)...], kind) where kind in {'terminal','internal','loop','isolated'}; terminal = one end is an end point."""
    A = crossings(sk); deg = np.where(A == 1, 1, np.where(A >= 3, 3, 2)) * sk
    node = sk & ((deg == 1) | (deg >= 3))
    pix = set(map(tuple, np.argwhere(sk)))
    seen = set(); out = []
    def nbrs(p):
        y, x = p
        return [(y + dy, x + dx) for dy, dx in NB8 if (y + dy, x + dx) in pix]
    for start in map(tuple, np.argwhere(node)):
        for n in nbrs(start):
            if (start, n) in seen: continue
            path = [start, n]; seen.add((start, n)); seen.add((n, start)); prev, cur = start, n
            while not node[cur]:
                cand = [q for q in nbrs(cur) if q != prev and (cur, q) not in seen and q not in path[-3:]]
                if not cand: break
                cand.sort(key=lambda q: (not node[q], abs(q[0] - cur[0]) + abs(q[1] - cur[1])))   # prefer nodes, 4-neighbours
                nxt = cand[0]; seen.add((cur, nxt)); seen.add((nxt, cur)); path.append(nxt); prev, cur = cur, nxt
            ends = [deg[path[0]], deg[path[-1]]]
            kind = "isolated" if ends == [1, 1] else ("terminal" if 1 in ends else "internal")
            if kind == "internal" and len(path) <= 3: continue          # inside a junction cluster
            out.append((path, kind))
    used = set(p for path, _ in out for p in path)
    rest = pix - used
    if rest:                                            # closed loops without nodes (o, 0): ordered by the component contour
        m = np.zeros(sk.shape, np.uint8)
        for q in rest: m[q] = 1
        n, lab = cv2.connectedComponents(m, connectivity=8)
        for i in range(1, n):
            comp = (lab == i).astype(np.uint8)
            if comp.sum() <= 3: continue
            cs, _ = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            c = max(cs, key=len).reshape(-1, 2)[:, ::-1]
            out.append(([tuple(map(int, q)) for q in c[::2]], "loop"))
    return out


def blen(path): return len(path)


def prune(sk, minlen):
    for _ in range(3):
        bs = [(p, k) for p, k in branches(sk) if k == "terminal" and blen(p) < minlen]
        if not bs: break
        A = crossings(sk)
        for p, k in bs:
            for q in p:
                if A[q] < 3: sk[q] = False
        sk = S.zhang_suen(sk)
    return sk


def skeleton(mask):
    c = fit_canvas(mask)
    if c is None: return None
    sk = S.zhang_suen(c)
    H = ink_h(sk)
    return prune(sk, max(2, int(0.08 * H)))


def ink_h(sk):
    ys = np.nonzero(sk.any(1))[0]; xs = np.nonzero(sk.any(0))[0]
    return max(1, ys.max() - ys.min() + 1, (xs.max() - xs.min() + 1) // 2) if len(ys) else 1


def endpoints(sk): return [tuple(p) for p in np.argwhere(sk & (crossings(sk) == 1) & (degree(sk) <= 2))]


def top_point(sk):
    e = endpoints(sk)
    if e: return min(e, key=lambda p: (p[0], p[1]))
    a = np.argwhere(sk); return tuple(a[np.argmin(a[:, 0])])


def draw_line(img, p, q):
    cv2.line(img, (int(p[1]), int(p[0])), (int(q[1]), int(q[0])), 1, 1)


def complexity(sk): return int(sk.sum())


# ------------------------------------------------------------------ modifications (on the skeleton; source frame)
def m_drop(sk, longest):
    bs = [p for p, k in branches(sk) if k == "terminal"]
    if not bs: return sk
    p = (max if longest else min)(bs, key=blen)
    out = sk.copy(); A = crossings(sk)
    for q in p:
        if A[q] < 3: out[q] = False
    return out


def m_add(sk, kind):
    H = ink_h(sk); out = sk.astype(np.uint8).copy()
    y, x = top_point(sk)
    if kind == "loop":
        r = max(2, int(round(0.12 * H))); cv2.circle(out, (int(x), int(y - r)), r, 1, 1)
    elif kind == "bar":
        xs = np.nonzero(sk.any(0))[0]; ymin = np.nonzero(sk.any(1))[0].min()
        cv2.line(out, (int(xs.min()), int(ymin)), (int(xs.max()), int(ymin)), 1, 1)
    elif kind == "plume":
        r = max(2, int(round(0.2 * H))); cv2.ellipse(out, (int(x + r), int(y)), (r, r), 0, 180, 360, 1, 1)
    elif kind == "tail":
        a = np.argwhere(sk); yb, xb = a[np.argmax(a[:, 0])]; r = max(2, int(round(0.2 * H)))
        cv2.ellipse(out, (int(xb - r), int(yb)), (r, r), 0, 0, 180, 1, 1)
    elif kind == "fork":
        L = 0.25 * H; s, c = np.sin(np.radians(30)), np.cos(np.radians(30))
        draw_line(out, (y, x), (y - L * c, x - L * s)); draw_line(out, (y, x), (y - L * c, x + L * s))
    elif kind == "cross":
        ys = np.nonzero(sk.any(1))[0]; yc = int(ys.min() + 0.3 * H)
        row = np.nonzero(sk[max(0, yc - 2):yc + 3].any(0))[0]
        xc = int(np.median(row)) if len(row) else int(np.median(np.nonzero(sk.any(0))[0]))
        d = 0.35 * H / 2 / np.sqrt(2)
        draw_line(out, (yc - d, xc - d), (yc + d, xc + d)); draw_line(out, (yc - d, xc + d), (yc + d, xc - d))
    return out > 0


def m_close(sk):
    e = endpoints(sk)
    if len(e) < 2: return sk
    best = min(((a, b) for i, a in enumerate(e) for b in e[i + 1:]), key=lambda ab: (ab[0][0] - ab[1][0]) ** 2 + (ab[0][1] - ab[1][1]) ** 2)
    out = sk.astype(np.uint8).copy(); draw_line(out, *best); return out > 0


def m_open(sk):
    pen = cv2.dilate(sk.astype(np.uint8), np.ones((3, 3), np.uint8))
    n, lab = cv2.connectedComponents((1 - pen).astype(np.uint8), connectivity=4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
    holes = [(int((lab == i).sum()), i) for i in range(1, n) if i not in border]
    if not holes: return sk
    _, i = max(holes); ys, xs = np.nonzero(lab == i); j = np.argmin(ys); ty, tx = ys[j], xs[j]
    H = ink_h(sk); r = max(2, int(round(0.06 * H)))
    out = sk.copy(); out[max(0, ty - 2 * r):ty + 1, max(0, tx - r):tx + r + 1] = False; return out


def _redraw(sk, f):
    out = np.zeros_like(sk, np.uint8)
    for p, k in branches(sk):
        P = np.array(p, np.float32)
        Q = f(P, k == "loop")
        for a, b in zip(Q[:-1], Q[1:]): draw_line(out, a, b)
        if k == "loop" and len(Q) > 2: draw_line(out, Q[-1], Q[0])
    return out > 0 if out.any() else sk


def m_straighten(sk):
    eps = 0.06 * ink_h(sk)
    def f(P, closed):
        c = cv2.approxPolyDP(P[:, ::-1].reshape(-1, 1, 2), eps, closed).reshape(-1, 2)[:, ::-1]
        return c
    return _redraw(sk, f)


def m_curl(sk):
    def f(P, closed):
        n = len(P); w = max(3, n // 4)
        if n < 5: return P
        if closed:
            Pp = np.concatenate([P[-w:], P, P[:w]]); k = np.ones(w) / w
            return np.stack([np.convolve(Pp[:, 0], k, "same"), np.convolve(Pp[:, 1], k, "same")], 1)[w:-w]
        k = np.ones(w) / w; Pp = np.concatenate([np.repeat(P[:1], w, 0), P, np.repeat(P[-1:], w, 0)])
        Q = np.stack([np.convolve(Pp[:, 0], k, "same"), np.convolve(Pp[:, 1], k, "same")], 1)[w:-w]
        Q[0], Q[-1] = P[0], P[-1]; return Q
    return _redraw(sk, f)


def m_simplify(sk):
    H = ink_h(sk); out = prune(sk.copy(), max(2, int(0.2 * H)))
    e = endpoints(out); img = out.astype(np.uint8)
    lim = (0.12 * H) ** 2
    for i, a in enumerate(e):
        for b in e[i + 1:]:
            if (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 < lim: draw_line(img, a, b)
    return img > 0


def modify(sk, m):
    if m == "none": return sk
    if m == "drop_short": return m_drop(sk, False)
    if m == "drop_long": return m_drop(sk, True)
    if m.startswith("add_"): return m_add(sk, m[4:])
    if m == "close_bowl": return m_close(sk)
    if m == "open_bowl": return m_open(sk)
    if m == "straighten": return m_straighten(sk)
    if m == "curl": return m_curl(sk)
    if m == "simplify": return m_simplify(sk)
    raise KeyError(m)


def orient(img, o):
    if o == "id": return img
    if o == "rot90": return np.rot90(img, 1)
    if o == "rot180": return np.rot90(img, 2)
    if o == "rot270": return np.rot90(img, 3)
    if o == "mirLR": return img[:, ::-1]
    if o == "mirTB": return img[::-1]
    if o == "transpose": return img.T
    if o == "antitranspose": return np.rot90(img, 2).T
    raise KeyError(o)


def pen(sk):
    return cv2.dilate(sk.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (PEN, PEN))) > 0


def variants(sk):
    """-> list of 112 pen masks, VRULES order (orientation applied after the modification)."""
    out = []
    mods = {m: pen(modify(sk, m)) for m in MODS}
    for o, m in VRULES:
        out.append(np.ascontiguousarray(orient(mods[m], o)))
    return out


def cut_halves(pmask):
    """merge targets: cut at the lowest-ink column between 30% and 70% of the ink width -> (left, right) masks."""
    xs = np.nonzero(pmask.any(0))[0]; x0, x1 = xs.min(), xs.max()
    a, b = int(x0 + 0.3 * (x1 - x0)), int(x0 + 0.7 * (x1 - x0)) + 1
    col = pmask[:, a:b].sum(0); c = a + int(np.argmin(col)) if b > a else (x0 + x1) // 2
    L, R = pmask.copy(), pmask.copy(); L[:, c:] = False; R[:, :c] = False
    return L, R


def part_mask(which):
    img = np.zeros((CAN, CAN), np.uint8); cx, top, H = CAN // 2, 40, 80
    if which == "Y":
        draw_line(img, (top + 0.4 * H, cx), (top + H, cx))
        draw_line(img, (top + 0.4 * H, cx), (top, cx - 0.35 * H)); draw_line(img, (top + 0.4 * H, cx), (top, cx + 0.35 * H))
    else:
        draw_line(img, (top, cx - 0.4 * H), (top + H, cx + 0.4 * H)); draw_line(img, (top, cx + 0.4 * H), (top + H, cx - 0.4 * H))
    return pen(img > 0)


def scramble(sk, seed):
    """shuffled-glyph control: each branch cut out, rotated about its centre by a random angle, shifted by <= 0.2 H."""
    rng = np.random.default_rng(seed); H = ink_h(sk); out = np.zeros_like(sk, np.uint8)
    for p, k in branches(sk):
        P = np.array(p, float); c = P.mean(0); a = rng.uniform(0, 2 * np.pi)
        R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        Q = (P - c) @ R.T + c + rng.uniform(-0.2 * H, 0.2 * H, 2)
        for u, v in zip(Q[:-1], Q[1:]):
            if abs(u - v).max() < 3: draw_line(out, u, v)
            else: out[int(np.clip(round(u[0]), 0, CAN - 1)), int(np.clip(round(u[1]), 0, CAN - 1))] = 1
    return out > 0 if out.any() else sk


# ------------------------------------------------------------------ distance
_M = None
def metric():
    global _M
    if _M is None: _M = L92.metric()
    return _M


class TargetDB:
    def __init__(self, masks):
        self.shapes = [Shape(m) for m in masks]
        assert all(s.ok for s in self.shapes)
        self.db = T.DB(self.shapes)

    def dist(self, mask):
        q = Shape(mask)
        if not q.ok: return np.full(self.db.n, 3.0, np.float32)
        h, c, d = self.db.raw(q, T.descriptor(q)); return metric().combine(h, c, d)[2]


# ------------------------------------------------------------------ MDL fit (PREREG100 section 3)
def pair_bits(Dv, DL, DR, DpY, DpX, lam):
    """Dv (k, 112, n) variant distances to targets; DL/DR (k, n): (id,none) variant vs left/right target halves;
    DpY/DpX (2, n): fixed part vs left/right halves. -> B (k, 115, n) bits without the log2|G| term, and argmin partner."""
    k, _, n = Dv.shape; lk = np.log2(k)
    B = np.empty((k, NR, n), np.float32)
    B[:, :112] = lk + lam * Dv
    mrg = 0.5 * (DL[:, None, :] + DR[None, :, :])        # (s_left, s_right, n)
    B[:, 112] = 2 * lk + lam * mrg.min(1)
    B[:, 113] = lk + lam * np.minimum(0.5 * (DL + DpY[1][None]), 0.5 * (DR + DpY[0][None]))
    B[:, 114] = lk + lam * np.minimum(0.5 * (DL + DpX[1][None]), 0.5 * (DR + DpX[0][None]))
    return B


def fit(B, K, allowed=None, capacity=2, return_detail=False):
    """greedy grammar on the uncapacitated objective, then capacitated assignment. B (k, NR, n) -> (L, G, detail)."""
    from scipy.optimize import linear_sum_assignment
    k, nr, n = B.shape
    Bmin = B.min(0).T                                    # (n, NR)
    allowed = np.ones(nr, bool) if allowed is None else allowed
    G = [0]
    def cost(Gl):
        return C_G * (len(Gl) - 1) + np.minimum(K, np.log2(len(Gl)) + Bmin[:, Gl].min(1)).sum()
    cur = cost(G)
    while True:
        cand = [r for r in range(nr) if allowed[r] and r not in G]
        if not cand: break
        best = None
        # vectorised trial: grammar G + r
        cm = Bmin[:, G].min(1)
        lg = np.log2(len(G) + 1)
        trial = C_G * len(G) + np.minimum(K, lg + np.minimum(cm[:, None], Bmin[:, cand])).sum(0)
        j = int(np.argmin(trial))
        if trial[j] < cur - 1e-9: G.append(cand[j]); cur = float(trial[j])
        else: break
    lg = np.log2(len(G))
    Bs = B[:, G, :]                                      # (k, |G|, n)
    pc = Bs.min(1).T + lg                                # (n, k)
    pr = np.array(G)[Bs.argmin(1).T]                     # (n, k) rule used
    Cm = np.concatenate([np.repeat(pc, capacity, 1), np.full((n, n), K)], 1)
    ri, ci = linear_sum_assignment(Cm)
    L = C_G * (len(G) - 1) + float(Cm[ri, ci].sum())
    if not return_detail: return L, G, None
    det = []
    for v, c in zip(ri, ci):
        if c < capacity * k:
            s = c // capacity; det.append(dict(target=int(v), source=int(s), rule=RULES[int(pr[v, s])], bits=float(Cm[v, c])))
        else: det.append(dict(target=int(v), source=None, rule=None, bits=float(K)))
    return L, G, det


def holm(ps): return L99.holm(ps)
