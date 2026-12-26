# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 111 shared code: marks over the bench (PREREG111_BENCH_MARKS.md).

Frames: the round-17 deskewed frame of each page (x' = x cos t + y sin t, y' = -x sin t + y cos t + ty; theta, ty
from results17/cache/dark/<page>.npz). Round-22 boxes are in that frame; stroketrace v2 page traces are in page
pixels and are moved into it. All lengths in the mark rule are in x-height units (xh of the line).

Extraction rule = PREREG111 C1 steps 1-5 (thresholds in RULE; one dev adjustment allowed, logged as a deviation).
Structural only: no reading, no meaning.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import json
import os
import pathlib
import pickle
import sys

import numpy as np
import cv2

BASE = pathlib.Path(__file__).resolve().parent.parent
MAIN = main_root()
RES = BASE / "results111"
WORK = RES / "work"                       # git-ignored intermediates
LOGS = BASE / "scripts111" / "logs"
TRACES = MAIN / "var" / "stroketrace_v2" / "stage" / "results96" / "stroketrace" / "pages"
PARAMS_HASH = "d9231624deddf535"
LINEMAP = BASE / "data96v2" / "line_zl" / "line_zl_map.v1.json"
SEED = 20261122
BENCH = ("ch", "sh")
BENCH_G = ("cth", "ckh", "cph", "cfh")
COMPARE_X = ("e", "i", "o")
COMPARE_G = ("k", "t", "p", "f")
DEV_PAGES = ("f1v", "f2r", "f3r", "f3v", "f4r", "f8r", "f9r", "f11v")

RULE = dict(comp_top=1.5,        # 1a: drop strokes whose component reaches above T - comp_top xh
            band_in=0.2,         # 1b: a point deeper than T + band_in xh ...
            band_x=0.1,          # ... outside [x0 - band_x, x1 + band_x] xh marks a neighbour's stroke
            above=0.15,          # 2: piece points have y' < T - above xh
            xpad=0.2,            # 2: and x in [x0 - xpad, x1 + xpad] xh
            min_piece=0.15,      # 2: pieces shorter than this (xh) are dropped
            min_total=0.3,       # 3: mark present if pieces total >= this (xh)
            g_above=0.8)         # 5: gallows: pieces within this (xh) above the gallows top

sys.path.insert(0, str(BASE / "tools"))
sys.path.insert(0, str(BASE / "scripts95"))


def log(name, msg):
    LOGS.mkdir(parents=True, exist_ok=True)
    with open(LOGS / f"{name}.log", "a") as f:
        f.write(f"{__import__('time').strftime('%H:%M:%S')} {msg}\n")


def dump(p, o):
    p = pathlib.Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(o, indent=1, default=float))


def page_meta():
    import common95
    return common95.page_meta()


def para_first_lines():
    import common95
    return common95.para_first_lines()


# ------------------------------------------------------------------ records
# recs.pkl is this round's own intermediate (written by records() below), never downloaded data.
def records():
    """Round-22 aligned records (unchanged code) + reference word lists, cached."""
    p = WORK / "recs.pkl"
    if p.exists():
        return pickle.load(open(p, "rb"))
    from glyphs import eva_canon as C
    recs, _, _, ref = C.aligned_records_with_index()
    WORK.mkdir(parents=True, exist_ok=True)
    pickle.dump((recs, ref), open(p, "wb"))
    return recs, ref


def linemap():
    return json.loads(LINEMAP.read_text())["pages"]


def line_check(page, line, cy, zm):
    """PREREG C1 line identity check. -> 'ok' | 'page_unmapped' | 'no_ok_rows' | 'far' | 'shifted'."""
    p = zm.get(page)
    if not p or p.get("status") != "mapped":
        return "page_unmapped"
    ok = [v for v in p["lines"].values() if v["status"] == "ok"]
    if not ok:
        return "no_ok_rows"
    near = min(ok, key=lambda v: abs(v["cy"] - cy))
    if abs(near["cy"] - cy) > 0.35 * near["pitch"]:
        return "far"
    try:
        ln = int(str(line).split(":")[-1])
    except ValueError:
        return "shifted"
    return "ok" if near["zl_line"] == ln else "shifted"


def frame(page):
    z = np.load(MAIN / "results17" / "cache" / "dark" / f"{page}.npz")
    return float(z["theta"]), float(z["ty"])


def to_frame(xy, th, ty):
    c, s = np.cos(th), np.sin(th)
    x, y = xy[..., 0], xy[..., 1]
    return np.stack([x * c + y * s, -x * s + y * c + ty], -1)


def to_page(xy, th, ty):
    c, s = np.cos(th), np.sin(th)
    x, y = xy[..., 0], xy[..., 1] - ty
    return np.stack([x * c - y * s, x * s + y * c], -1)


# ------------------------------------------------------------------ strokes
def resample(pts, w, step=1.0):
    pts = np.asarray(pts, float)
    w = np.asarray(w, float)
    if len(pts) < 2:
        return pts, w
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    if d[-1] <= 0:
        return pts[:1], w[:1]
    t = np.arange(0, d[-1] + 1e-9, step)
    if t[-1] < d[-1]:
        t = np.r_[t, d[-1]]
    return np.c_[np.interp(t, d, pts[:, 0]), np.interp(t, d, pts[:, 1])], np.interp(t, d, w)


def load_strokes(page):
    """Stroketrace v2 strokes of a page in the deskewed frame. None if the book run has not done the page."""
    d = None
    # D7: the book run switched to v2.3.1 at 08:49; pages it had not finished in v2.3 were re-traced here with the
    # frozen v2.3 code (var/stroketrace_v2/code_v230) so that every census page has the same tracer version.
    for f in (TRACES / f"{page}.json", WORK / "traces_v230" / "pages" / f"{page}.json"):
        if f.exists():
            dd = json.loads(f.read_text())
            if dd.get("params_hash") == PARAMS_HASH:
                d = dd
                break
    if d is None:
        return None
    th, ty = frame(page)
    out = []
    for s in d["strokes"]:
        P, W = resample(s["pts"], s["w"])
        P = to_frame(P, th, ty)
        out.append(dict(P=P, W=W, comp=s["comp"], closed=bool(s["closed"]), id=s["id"],
                        bb=(P[:, 0].min(), P[:, 1].min(), P[:, 0].max(), P[:, 1].max())))
    comp_top = {}
    for s in out:
        comp_top[s["comp"]] = min(comp_top.get(s["comp"], 1e9), s["bb"][1])
    return dict(strokes=out, comp_top=comp_top, theta=th, ty=ty, summary=d["summary"])


def near_strokes(S, x0, y0, x1, y1):
    return [s for s in S["strokes"] if s["bb"][2] >= x0 and s["bb"][0] <= x1 and s["bb"][3] >= y0 and s["bb"][1] <= y1]


def _runs(mask):
    out, i, n = [], 0, len(mask)
    while i < n:
        if mask[i]:
            j = i
            while j + 1 < n and mask[j + 1]:
                j += 1
            out.append((i, j))
            i = j + 1
        else:
            i += 1
    return out


def plen(P):
    return float(np.hypot(*np.diff(P, axis=0).T).sum()) if len(P) > 1 else 0.0


XBAND = ("o", "a", "e", "ch", "c", "i", "r", "n", "y", "d", "l", "s")


def local_top(recs_line, box, xh, cy):
    """DEVIATION D1 (dev stage): local band top T from the bottoms of x-height glyph boxes on the same line within
    +-5 xh (median bottom = local baseline; T = baseline - xh). Falls back to cy - xh/2."""
    cx = 0.5 * (box[0] + box[2])
    b = [r["box"][3] for r in recs_line if r["unit"] in XBAND and abs(0.5 * (r["box"][0] + r["box"][2]) - cx) <= 5 * xh]
    if len(b) >= 3:
        return float(np.median(b)) - xh
    return cy - xh / 2.0


def extract(S, box, cy, xh, mode="bench", rule=RULE, T=None):
    """PREREG C1 steps 1-5 for one record. mode: bench | detached (bench gallows, @-codes) | gallows.
    Returns dict(present, pieces=[dict(P, W, comp, closed, attached)], ...)."""
    x0, y0, x1, y1 = box
    T = cy - xh / 2.0 if T is None else T
    xa, xb = x0 - rule["xpad"] * xh, x1 + rule["xpad"] * xh
    win = near_strokes(S, x0 - 1.5 * xh, T - 2.6 * xh, x1 + 1.5 * xh, T + 1.6 * xh)
    inbox = lambda P: ((P[:, 0] >= x0 - 0.15 * xh) & (P[:, 0] <= x1 + 0.15 * xh) & (P[:, 1] >= y0 - 0.15 * xh)
                       & (P[:, 1] <= y1 + 0.15 * xh))
    own = [s for s in win if inbox(s["P"]).mean() >= 0.5]
    own_comps = {s["comp"] for s in own}
    gtop = None
    if mode == "gallows":
        pts = [s["P"][inbox(s["P"])] for s in own]
        pts = [p for p in pts if len(p)]
        gtop = float(min(p[:, 1].min() for p in pts)) if pts else T - 1.5 * xh
    pieces, n_excl = [], dict(comp_top=0, neighbour=0)
    for s in win:
        P = s["P"]
        top_ref = T if mode != "gallows" else gtop
        if S["comp_top"][s["comp"]] < top_ref - rule["comp_top"] * xh and not (mode == "gallows" and s["comp"] in own_comps):
            n_excl["comp_top"] += 1
            continue
        if mode in ("detached", "gallows") and s["comp"] in own_comps:
            continue
        deep = (P[:, 1] > T + rule["band_in"] * xh) & (P[:, 1] < T + 1.3 * xh)
        outx = (P[:, 0] < x0 - rule["band_x"] * xh) | (P[:, 0] > x1 + rule["band_x"] * xh)
        if (deep & outx).any():
            n_excl["neighbour"] += 1
            continue
        if mode == "gallows":
            m = (P[:, 1] < gtop) & (P[:, 1] >= gtop - rule["g_above"] * xh)
        else:
            m = (P[:, 1] < T - rule["above"] * xh) & (P[:, 1] > T - rule["comp_top"] * xh)
        m &= (P[:, 0] >= xa) & (P[:, 0] <= xb)
        for i, j in _runs(m):
            Q = P[i:j + 1]
            L = plen(Q)
            if L < rule["min_piece"] * xh:
                continue
            # attached: the stroke continues from the piece into the band inside the box's x range, or the
            # stroke's component also holds a stroke of the glyph itself
            cont = False
            for a, b in ((max(0, i - int(1.2 * xh)), i), (j + 1, min(len(P), j + 1 + int(1.2 * xh)))):
                R = P[a:b]
                if len(R) and ((R[:, 1] > T + 0.1 * xh) & (R[:, 0] >= x0) & (R[:, 0] <= x1)).any():
                    cont = True
            att = bool(cont or (s["comp"] in own_comps and mode == "bench"))
            pieces.append(dict(P=Q, W=s["W"][i:j + 1], comp=s["comp"], closed=bool(s["closed"] and i == 0 and j == len(P) - 1),
                               attached=att, sid=s["id"], L=L))
    tot = sum(p["L"] for p in pieces)
    present = tot >= rule["min_total"] * xh
    return dict(present=bool(present), total=tot / xh, pieces=pieces if present else [], n_excl=n_excl,
                T=T, gtop=gtop, n_own=len(own))


# ------------------------------------------------------------------ features (PREREG C2)
FEATS = ["log_len", "top_h", "width", "cos2t", "sin2t", "straight", "curv", "turn", "base_x", "cent_x", "low_h", "pen_w"]


def turning(P, step=2.0):
    Q, _ = resample(P, np.zeros(len(P)), step)
    if len(Q) < 4:
        return np.zeros(0)
    k = np.ones(3) / 3
    Q = np.c_[np.convolve(Q[:, 0], k, "valid"), np.convolve(Q[:, 1], k, "valid")]
    d = np.diff(Q, axis=0)
    a = np.arctan2(-d[:, 1], d[:, 0])          # y up
    return (np.diff(a) + np.pi) % (2 * np.pi) - np.pi


def mark_features(mk, box, xh):
    x0, _, x1, _ = box
    T = mk["T"]
    pcs = mk["pieces"]
    P = np.vstack([p["P"] for p in pcs])
    W = np.concatenate([p["W"] for p in pcs])
    L = sum(p["L"] for p in pcs)
    lp = max(pcs, key=lambda p: p["L"])
    Q = lp["P"]
    if Q[0, 1] < Q[-1, 1]:                      # run from the lowest point (largest y') upward
        Q = Q[::-1]
    tq = turning(Q)
    tall = np.concatenate([turning(p["P"]) for p in pcs]) if pcs else np.zeros(0)
    C = np.cov((P - P.mean(0)).T) if len(P) > 2 else np.eye(2)
    ev, evec = np.linalg.eigh(C)
    v = evec[:, -1]
    th = np.arctan2(-v[1], v[0])
    bw = max(x1 - x0, 1.0)
    lowest = P[np.argmax(P[:, 1])]
    f = dict(log_len=np.log(L / xh), top_h=(T - P[:, 1].min()) / xh, width=(P[:, 0].max() - P[:, 0].min()) / xh,
             cos2t=np.cos(2 * th), sin2t=np.sin(2 * th), straight=float(np.hypot(*(Q[-1] - Q[0])) / max(plen(Q), 1e-6)),
             curv=float(np.log1p(np.abs(tall).sum() / max(L / xh, 1e-6))), turn=float(tq.sum()) if len(tq) else 0.0,
             base_x=(lowest[0] - x0) / bw, cent_x=(P[:, 0].mean() - x0) / bw, low_h=(T - P[:, 1].max()) / xh,
             pen_w=float(np.median(W)) / xh)
    comps = {p["comp"] for p in pcs}
    disc = dict(n_pieces=len(pcs), n_comp=len(comps), attached=any(p["attached"] for p in pcs),
                closed=any(p["closed"] for p in pcs) or _near_closed(pcs, xh), dot=bool(L / xh < 0.4 and max(
                    P[:, 0].max() - P[:, 0].min(), P[:, 1].max() - P[:, 1].min()) / xh < 0.4))
    pos = "left" if f["base_x"] < 0.4 else ("centre" if f["base_x"] <= 0.6 else "right")
    return {k: float(v) for k, v in f.items()}, disc, pos


def _near_closed(pcs, xh):
    for p in pcs:
        Q = p["P"]
        if len(Q) > 6 and np.hypot(*(Q[0] - Q[-1])) < 0.15 * xh and plen(Q) > 0.6 * xh:
            return True
    return False


def raster(mk, box, xh, nx=24, ny=16, ss=4):
    """PREREG C2 raster: pieces drawn with traced width, x in cx +- 1.5 xh, y in [T - 1.8 xh, T + 0.2 xh]."""
    x0, _, x1, _ = box
    cx = 0.5 * (x0 + x1)
    T = mk["T"]
    big = np.zeros((ny * ss, nx * ss), np.float32)
    sx = nx * ss / (3.0 * xh)
    sy = ny * ss / (2.0 * xh)
    for p in mk["pieces"]:
        for (x, y), w in zip(p["P"], p["W"]):
            u = (x - (cx - 1.5 * xh)) * sx
            v = (y - (T - 1.8 * xh)) * sy
            cv2.circle(big, (int(round(u)), int(round(v))), max(1, int(round(0.5 * w * sx))), 1.0, -1)
    r = cv2.resize(big, (nx, ny), interpolation=cv2.INTER_AREA)
    return cv2.GaussianBlur(r, (0, 0), 1.0)


# ------------------------------------------------------------------ round-112 mess filter (coordinator request, D5)
H112_DROP = ("INTRUSION", "MERGED", "FRAGMENT", "DRAWING", "AMBIGUOUS")


def hygiene112(rows, min_iou=0.3):
    """Attach the round-112 hygiene labels (data112/r22_crosswalk.json + glyph_instances.jsonl.gz) to census rows.
    r['h112'] = dict(id, iou, labels, primary, matched, drop). drop = matched (IoU >= min_iou) and any label in
    H112_DROP. Unmatched rows are kept (counted; a sensitivity run drops them)."""
    import gzip
    cw = json.loads((BASE / "data112" / "r22_crosswalk.json").read_text())["records"]
    key = {(c["page"], c["line"], tuple(int(v) for v in c["box"]), c["unit"]): c for c in cw}
    labs = {}
    with gzip.open(BASE / "data112" / "glyph_instances.jsonl.gz", "rt") as f:
        for line in f:
            d = json.loads(line)
            labs[d["id"]] = (d.get("labels") or {}, d.get("primary"))
    for r in rows:
        c = key.get((r["page"], r["line"], tuple(int(v) for v in r["box"]), r["unit"]))
        if c is None or c.get("id") is None:
            r["h112"] = dict(id=None, iou=None, labels={}, primary=None, matched=False, drop=False)
            continue
        lb, pr = labs.get(c["id"], ({}, c.get("primary")))
        matched = (c.get("iou") or 0) >= min_iou
        r["h112"] = dict(id=c["id"], iou=c.get("iou"), labels=lb, primary=pr, matched=matched,
                         drop=bool(matched and any(k in lb for k in H112_DROP)))
    return rows


# ------------------------------------------------------------------ J1: plume shape (Owner's named comparison, D6)
def plume_shape(pieces, T, xh):
    """Size, curl and a 3-way shape class of a mark, from its stored pieces (dense points in the frame).
    The longest piece is run from its lowest point upward.
      two  ('2'-shaped): total |turning| >= 3.0 rad (curls over by ~170 deg or more) AND after its highest point the
           path goes on for >= 0.25 xh and comes down by >= 0.2 xh (curl + downstroke);
      tick: total |turning| < 1.2 rad and straightness >= 0.85;
      arc:  everything else (a bent stroke or hook without the downstroke).
    Thresholds fixed here before the class is counted on Voynich (dated deviation D6)."""
    lp = max(pieces, key=lambda p: plen(p["P"]))
    Q = np.asarray(lp["P"], float)
    if Q[0, 1] < Q[-1, 1]:
        Q = Q[::-1]
    t = turning(Q)
    tot = float(np.abs(t).sum()) if len(t) else 0.0
    n = len(t)
    end = float(np.abs(t[int(0.6 * n):]).sum()) if n else 0.0
    itop = int(np.argmin(Q[:, 1]))
    after = Q[itop:]
    after_len = plen(after) / xh
    drop = float((after[:, 1].max() - Q[itop, 1]) / xh) if len(after) > 1 else 0.0
    straight = float(np.hypot(*(Q[-1] - Q[0])) / max(plen(Q), 1e-6))
    if tot >= 3.0 and after_len >= 0.25 and drop >= 0.2:
        cls = "two"
    elif tot < 1.2 and straight >= 0.85:
        cls = "tick"
    else:
        cls = "arc"
    P = np.vstack([np.asarray(p["P"], float) for p in pieces])
    return dict(cls=cls, curl_total=tot, curl_end=end, after_top_len=after_len, after_top_drop=drop, straight=straight,
                size_h=float((T - P[:, 1].min()) / xh), size_len=float(sum(plen(p["P"]) for p in pieces) / xh),
                size_w=float((P[:, 0].max() - P[:, 0].min()) / xh))
