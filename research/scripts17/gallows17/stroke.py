"""The gallows top structure of the first word of a line.

The 'top stroke' of a gallows is the ink above the x-height band that hangs from its leg(s):
the bar and its loop(s), and, when extended, the long near-horizontal line running right.
One definition serves ordinary and extended gallows alike:

    ascender  = connected ink in the zone above the band that comes down into the first word
    leg       = leftmost column where that ink meets the bottom of the zone
    endpoint  = rightmost ink of the ascender, continued across short breaks along
                near-horizontal ink at the same height (pen lifts, faint ink)
    length    = endpoint - leg
"""
import numpy as np
import cv2
from . import config as C


def _line_kernel(length, deg):
    L = max(5, int(round(length)) | 1)
    k = np.zeros((L, L), np.uint8)
    c = L // 2
    dx, dy = np.cos(np.deg2rad(deg)), -np.sin(np.deg2rad(deg))
    cv2.line(k, (int(round(c - dx * c)), int(round(c - dy * c))), (int(round(c + dx * c)), int(round(c + dy * c))), 1, 1)
    return k


def horizontal_ink(ink, p, length=C.H_KERNEL):
    """Ink that belongs to a near-horizontal stroke at least `length` * p long."""
    u = ink.astype(np.uint8)
    out = np.zeros_like(u)
    for deg in C.H_ANGLES:
        out |= cv2.morphologyEx(u, cv2.MORPH_OPEN, _line_kernel(length * p, deg))
    return out.astype(bool)


def top_stroke(ink, cy, p, w0, w1, top_line=False, chain=True, allow_floating=True, clip=None):
    """Trace the ascender of the gallows expected in the x-window [w0, w1).
    Returns None or a dict (see module docstring); 'mask' is the ascender ink incl. continuation,
    'hmask' its near-horizontal part.  Two kinds of candidate:
      footed    connected ink that comes down to the bottom of the zone inside the window;
      floating  a wide structure (>= FLOAT_MIN_W * p) hanging above the window whose stem is too
                faint to threshold (the stretched loop of f20v is one).
    The leftmost candidate wins; a floating one only if no footed one starts left of it."""
    z0 = max(0, int(round(cy - (C.ASC_TOP + (0.85 if top_line else 0.0)) * p)))
    z1 = int(round(cy - C.ASC_BOT * p))
    clipped = False
    if not top_line and clip is not False:
        # is there writing in the body band of the line above, over the stretch a stroke could cover?
        b0, b1 = int(max(0, cy - 1.2 * p)), int(max(0, cy - 0.8 * p))
        c0, c1 = int(max(0, w0 - 0.5 * p)), int(min(ink.shape[1], w1 + 4.0 * p))
        busy = ink[b0:b1, c0:c1].any(0).mean() if (b1 > b0 and c1 > c0) else 0.0
        if busy >= C.ABOVE_BUSY or clip is True:
            z0 = max(z0, int(round(cy - C.ASC_CLIP * p)))      # look only below that writing
            clipped = True
    if z1 - z0 < 8:
        return None
    zone = np.zeros(ink.shape, np.uint8)
    zone[z0:z1] = ink[z0:z1]
    if not top_line and not clipped:
        zone[line_above_text(zone, cy, p, z1)] = 0
    # connectivity is taken on a copy with short breaks bridged (faint, broken stems)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, C.BRIDGE_PX))
    bridged = cv2.morphologyEx(zone, cv2.MORPH_CLOSE, k)
    n, lab, st, _ = cv2.connectedComponentsWithStats(bridged, 8)
    cand = []
    foot = lab[z1 - 3:z1]                                      # the last rows of the zone
    lo, hi = int(max(0, w0)), int(min(ink.shape[1], max(w0 + 2, w1)))
    footed = set(np.unique(foot).tolist())
    for i in np.unique(foot[:, lo:hi]):
        if i == 0 or st[i, cv2.CC_STAT_HEIGHT] < C.MIN_ASC * p:
            continue
        cols = np.nonzero((foot == i).any(0))[0]
        cols = cols[(cols >= lo) & (cols < hi)]
        cand.append((int(cols.min()), 0, int(i)))
    if allow_floating and not clipped:
        for i in range(1, n):
            x, y, w, h, _ = st[i]
            if i in footed or w < C.FLOAT_MIN_W * p or not (w0 - 0.8 * p <= x <= w1):
                continue
            if not top_line and y + h < cy - 0.75 * p:         # that is the line above
                continue
            m = lab[y:y + h, x:x + w] == i
            tall = np.nonzero(m.sum(0) >= 0.2 * p)[0]          # a vertical piece = the stem side
            cand.append((int(x + (tall[0] if tall.size else 0)), 1, int(i)))
    if not cand:
        return None
    leg, floating, i = min(cand)
    mask = (lab == i) & zone.astype(bool)
    if floating:
        form = dict(legs=[float(leg)], n_legs=0, n_bars=0, bar_rows=[], ext_right=float(np.nonzero(mask.any(0))[0].max() - leg),
                    ext_left=float(leg - np.nonzero(mask.any(0))[0].min()))
    else:
        form = gallows_form(lab == i, foot == i, p)
    H = horizontal_ink(zone.astype(bool), p)
    # short pieces may continue a faint, broken stroke only where no line of writing lies above
    Hs = horizontal_ink(zone.astype(bool), p, C.CHAIN_KERNEL) if top_line else H
    Hc = cv2.morphologyEx(Hs.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((1, max(7, int(C.CHAIN_GAP * p) | 1)), np.uint8))
    nh, hlab, hst, _ = cv2.connectedComponentsWithStats(Hc, 8)
    ys, xs = np.nonzero(mask)
    xr = int(xs.max())
    n_chain = 0
    zb = zone.astype(bool)
    g, dy = max(3, int(C.CHAIN_GAP * p)), max(1, int(C.CHAIN_DY * p / 2))
    kern = np.zeros((2 * dy + 1, 2 * g + 1), np.uint8)
    kern[:, :g + 1] = 1                    # with cv2.dilate this reaches g px to the RIGHT of each ink pixel
    used = set()
    while chain:                                               # continue across short breaks
        reach = cv2.dilate(mask.astype(np.uint8), kern).astype(bool)
        new = [j for j in np.unique(hlab[reach]) if j and j not in used and hst[j][2] >= (C.CHAIN_KERNEL if top_line else C.H_KERNEL) * p]
        added = False
        for j in new:
            used.add(j)
            piece = (hlab == j) & zb
            if not (piece & ~mask).any():
                continue
            ids = np.unique(lab[piece])
            mask = mask | (np.isin(lab, ids[ids > 0]) & zb)
            added = True
            n_chain += 1
        if not added:
            break
    ys, xs = np.nonzero(mask)
    xr = int(xs.max())
    hmask = mask & H
    y_end = float(np.mean(ys[xs >= xr - 3]))
    # angle of the long stroke: slope of the top edge of the near-horizontal part right of the leg
    hy, hx = np.nonzero(hmask)
    ang = None
    if hx.size:
        cols = np.unique(hx[hx >= leg + 0.15 * p])
        if len(cols) >= 0.3 * p:
            topy = np.array([hy[hx == c].min() for c in cols], float)
            ang = float(np.degrees(np.arctan(-np.polyfit(cols, topy, 1)[0])))
    return dict(leg=leg, xl=int(xs.min()), xr=xr, y_top=float(ys.min()), y_end=y_end, length=float(xr - leg),
                width=float(xr - xs.min()), height=float(z1 - ys.min()), angle=ang, n_chain=n_chain,
                touches_zone_top=bool(ys.min() <= z0 + 1), h_len=float(np.ptp(hx)) if hx.size else 0.0,
                mask=mask, hmask=hmask, z0=z0, z1=z1, floating=bool(floating), clipped=clipped,
                noise=zone_noise(ink, mask, leg, xr, z0, z1, p), **end_form(mask, hmask, leg, xr, p), **form)


def line_above_text(zone, cy, p, z1):
    """Ink in the zone that is ordinary text of the line above: components centred on that line's
    x-height band (cy - p, +- 0.30 p) that stay above cy - 0.50 p and are narrower than
    PREV_MAX_W * p.  A stretched gallows top is wider, or hangs from a stem that comes down to
    the current line, so it survives."""
    n, lab, st, cen = cv2.connectedComponentsWithStats(zone, 8)
    drop = np.zeros(n, bool)
    for i in range(1, n):
        x, y, w, h, _ = st[i]
        if abs(cen[i][1] - (cy - p)) <= 0.30 * p and y + h <= cy - 0.50 * p and w < C.PREV_MAX_W * p:
            drop[i] = True
    return drop[lab]


def zone_noise(ink, mask, leg, xr, z0, z1, p):
    """Share of the zone around the structure (0.5 p either side) covered by OTHER ink.
    Paint, stains and drawings give high values; clean parchment with a line of text gives low ones."""
    c0, c1 = int(max(0, leg - 0.5 * p)), int(min(ink.shape[1], xr + 0.5 * p))
    reg = (ink & ~mask)[z0:z1, c0:c1]
    return float(reg.mean()) if reg.size else 0.0


def gallows_form(mask, foot, p):
    """Construction of one gallows ascender (before any chained continuation):
    legs       x of each place where the ascender meets the bottom of the zone (stems)
    n_bars     number of separate horizontal bars through the stems: row bands whose ink run
               through the stem columns is at least max(stem span + 0.10 p, 0.20 p) long
    bar_rows   row of each bar (crop px)
    ext_right  ink beyond the last stem (px);  ext_left  ink before the first stem (px)"""
    cols = np.nonzero(foot.any(0))[0]
    legs = []
    for c in cols:
        if legs and c - legs[-1][1] <= 3:
            legs[-1][1] = c
        else:
            legs.append([c, c])
    legs = [(a + b) / 2.0 for a, b in legs]
    ys, xs = np.nonzero(mask)
    l0, l1 = int(legs[0]), int(legs[-1])
    need = max((l1 - l0) + 0.10 * p, 0.20 * p)
    rows_ok = []
    for y in range(ys.min(), ys.max() + 1):
        row = mask[y]
        if not row[max(0, l0 - 2):l1 + 3].any():
            continue
        # longest run of ink in this row that passes through the stem columns
        x = l0
        while x <= l1 and not row[x]:
            x += 1
        if x > l1:
            continue
        a = x
        while a > 0 and row[a - 1]:
            a -= 1
        b = x
        while b + 1 < row.size and row[b + 1]:
            b += 1
        if b - a + 1 >= need and (l1 == l0 or (a <= l0 + 2 and b >= l1 - 2)):
            rows_ok.append(y)
    bars = []
    for y in rows_ok:
        if bars and y - bars[-1][1] <= 3:
            bars[-1][1] = y
        else:
            bars.append([y, y])
    return dict(legs=[float(v) for v in legs], n_legs=len(legs), n_bars=len(bars),
                bar_rows=[float((a + b) / 2) for a, b in bars],
                ext_right=float(xs.max() - l1), ext_left=float(l0 - xs.min()))


def end_form(mask, hmask, leg, xr, p):
    """Shape of the right end of the structure.
    Reference row = median top edge of the trace over the middle of its run (20% to 70% of the
    way from the leg to the end).  In the last 0.15 p of columns:
        drop = how far ink reaches below the reference row,  rise = how far above  (units of p)
    downturned: drop >= HOOK_DROP;  upturned: rise >= HOOK_RISE;  both;  else plain."""
    ys, xs = np.nonzero(mask)
    L = max(1.0, xr - leg)
    sel = (xs >= leg + 0.2 * L) & (xs <= leg + 0.7 * L)
    if sel.sum() < 5:
        sel = xs >= leg
    cols = np.unique(xs[sel])
    ref = float(np.median([ys[xs == c].min() for c in cols])) if cols.size else float(ys.min())
    end = xs >= xr - 0.15 * p
    drop = float((ys[end].max() - ref) / p)
    rise = float((ref - ys[end].min()) / p)
    d, u = drop >= C.HOOK_DROP, rise >= C.HOOK_RISE
    form = "both" if (d and u) else ("downturned" if d else ("upturned" if u else "plain"))
    return dict(end_form=form, end_drop=drop, end_rise=rise, y_ref=ref)
