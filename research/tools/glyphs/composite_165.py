#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Composite test for @165 (exploratory; preregistered in results30/canon/PREREG_composite_165.md; issues #181 #183).

Owner's idea (verbatim): [project hypothesis, see Research Questions in the ledger]  ->  does
[Hudd mark] + [v2 d master rotated / scaled / moved] reproduce the corrected @165 better than chance?

Search per 'base' shape B (a Hudd mark, or a null letter): the 'add' glyph A (v2 d, or a random v2 glyph for null b) is scaled so
its unrotated longest side is s x L(B), s in {.5,.75,1,1.25,1.5}; rotated by theta in 0..355 step 5; its box centre placed at
B's box centre + (dx,dy) x L, dx,dy in {-.75..+.75 step .25}; pixel union; whole composite in the 8 round-45 orientations.
Stage 1 (proxy, vectorised): round-45 symmetric skeleton chamfer from component skeletons in the composite's own 48-grid
normalisation.  Stage 2 (exact): top 20 proxy composites per base rasterised and scored with the full round-45 combined D
(scripts45/451_shape_test.py), clean and fast-hand (tools/glyphs/pair_hudd.py fasthand()).  Score of a base = min exact D.

Usage:  python3 tools/glyphs/composite_165.py [run|sheet]      (CPU, 2 processes; checkpoints in results30/canon/composite_165/work/)
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import importlib.util, json, sys, time
import multiprocessing as mp
from pathlib import Path
import cv2, numpy as np
cv2.setNumThreads(1)
BASE = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE / "scripts45")); sys.path.insert(0, str(BASE / "tools")); sys.path.insert(0, str(BASE / "tools" / "glyphs"))
spec = importlib.util.spec_from_file_location("t451", BASE / "scripts45/451_shape_test.py"); T = importlib.util.module_from_spec(spec); sys.modules["t451"] = T; spec.loader.exec_module(T)
S = T.S; Shape = S.Shape; FR = S.FR; FIT = S.FIT
spec2 = importlib.util.spec_from_file_location("pair_hudd", BASE / "tools/glyphs/pair_hudd.py"); PH = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(PH)
OUT = BASE / "results30/canon/composite_165"; WORK = OUT / "work"
V2 = BASE / "results30/v2/glyphs"
SEED = 20261121
THETAS = np.arange(0, 360, 5); SCALES = np.array([.5, .75, 1., 1.25, 1.5]); OFFS = np.arange(-.75, .76, .25)
NV = len(THETAS) * len(SCALES); NO = len(OFFS) ** 2
VAR = [(t, s) for t in THETAS for s in SCALES]                          # variant index -> (theta, s)
OFF = np.array([(dy, dx) for dy in OFFS for dx in OFFS], np.float32)               # offset index -> (dy, dx) in units of L
PR = 40.0                      # proxy skeleton resolution, px per unit (= round-45 FIT per longest side)
CR = 40; CH = 2.6; CN = int(2 * CH * CR)   # proxy distance canvases: +-2.6 units at 40 px / unit
RR = 120                       # exact raster: px per unit (Shape normalises to the 48 grid afterwards)
CAP_T, CAP_B, CAP_A = 64, 64, 32   # proxy only: skeleton points subsampled evenly to at most this many (target, base, add glyph)
TOPK = 20
PC_N = int(os.environ.get("PC_N", "30"))   # deviation 1: run with PC_N=15 once the gate (>= 24 of 30 in the top 5) could no longer be met in either mode
NPROC = 2
SINGLE_EX = ["at131", "at136", "at137", "at145", "at147", "at153", "at154", "at155", "at156", "at161", "at163", "at166", "at174",
             "at181", "at185", "at186", "at188", "at189", "at200", "at203", "at204", "at244"]
T0 = time.time()
def log(*a): print("[%5.0fs]" % (time.time() - T0), *a, flush=True)
def inv_or(o): return (4 - o) % 4 if o < 4 else o

# ------------------------------------------------------------------ geometry helpers
def crop(mask):
    ys, xs = np.nonzero(mask); return mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

def sub(p, cap):
    if len(p) <= cap: return p, 1.0
    return p[np.round(np.linspace(0, len(p) - 1, cap)).astype(int)], len(p) / cap

def unit_skeleton(mask):
    """-> skeleton points (y,x) in units of the longest side, centred on the ink box; box half-sizes; hull points (units)."""
    m = crop(mask); h, w = m.shape; L = max(h, w); z = PR / L
    nh, nw = max(1, round(h * z)), max(1, round(w * z))
    r = cv2.resize(m.astype(np.uint8) * 255, (nw, nh), interpolation=cv2.INTER_AREA) > 90
    if r.sum() == 0: r[nh // 2, nw // 2] = True
    sk = S.zhang_suen(r)
    if sk.sum() == 0: sk = r
    p = np.argwhere(sk).astype(np.float32)
    p = (p + .5 - np.array([nh / 2, nw / 2], np.float32)) / PR
    m2 = cv2.resize(m.astype(np.uint8) * 255, (max(1, round(w * 100 / L)), max(1, round(h * 100 / L))), interpolation=cv2.INTER_AREA) > 60
    ys, xs = np.nonzero(m2)
    pts = np.stack([ys, xs], 1).astype(np.float32)
    hull = cv2.convexHull(pts[:, ::-1].copy())[:, 0, ::-1] if len(pts) >= 3 else pts
    hull = (hull + .5 - np.array([m2.shape[0] / 2, m2.shape[1] / 2], np.float32)) / 100
    return p, (h / L / 2, w / L / 2), hull.astype(np.float32)

def rot_pts(p, theta, s):
    """same convention as cv2.getRotationMatrix2D(angle=theta): x' = a x + b y, y' = -b x + a y (image coords)."""
    a, b = np.cos(np.radians(theta)) * s, np.sin(np.radians(theta)) * s
    y, x = p[:, 0], p[:, 1]
    return np.stack([-b * x + a * y, a * x + b * y], 1).astype(np.float32)

def dist_canvas(pts):
    c = np.ones((CN, CN), np.uint8)
    q = np.round((pts + CH) * CR).astype(int); ok = (q >= 0).all(1) & (q < CN).all(1)
    c[q[ok, 0], q[ok, 1]] = 0
    return cv2.distanceTransform(c, cv2.DIST_L2, 3) / CR           # units

class AddGlyph:
    """the glyph added to the base (v2 d, or a random v2 glyph): all 360 variants precomputed"""
    def __init__(self, mask):
        self.mask = crop(mask)
        p, _, hull = unit_skeleton(mask)
        ps, wa = sub(p, CAP_A); self.dist_pts = p; p = ps
        n = len(p); self.PD = np.zeros((NV, n, 2), np.float32); self.WD = np.zeros((NV, n), np.float32)
        self.BB = np.zeros((NV, 4), np.float32); self.DT = np.zeros((NV, CN, CN), np.float32)
        for v, (t, s) in enumerate(VAR):
            q = rot_pts(p, t, s); hq = rot_pts(hull, t, s)
            self.PD[v] = q; self.WD[v] = s * wa
            self.BB[v] = [hq[:, 0].min(), hq[:, 0].max(), hq[:, 1].min(), hq[:, 1].max()]
            self.DT[v] = dist_canvas(rot_pts(self.dist_pts, t, s))

class Target:
    def __init__(self, mask, fast_metric):
        self.mask = mask
        self.sh = {False: Shape(mask), True: PH.to_shape(mask, True)}
        self.db = {k: T.DB([v]) for k, v in self.sh.items()}
        self.dt = np.zeros((8, FR, FR), np.float32); self.pts = []
        for o in range(8):
            sh = Shape(T.orient(mask, o)); self.dt[o] = sh.dt; self.pts.append(sub(sh.sk.astype(np.float32), CAP_T)[0])

# ------------------------------------------------------------------ globals for workers (fork)
G = {}

def proxy_base(bmask):
    """-> (8*NV*NO,) proxy chamfer (grid px) for one base shape vs the current target with the current add glyph"""
    A = G["add"]; tg = G["target"]
    PMf, (hy, hx), _ = unit_skeleton(bmask)
    DTM = dist_canvas(PMf); PM, wm = sub(PMf, CAP_B)
    oy, ox = OFF[:, 0], OFF[:, 1]
    ymin = np.minimum(-hy, A.BB[:, 0][:, None] + oy[None]); ymax = np.maximum(hy, A.BB[:, 1][:, None] + oy[None])
    xmin = np.minimum(-hx, A.BB[:, 2][:, None] + ox[None]); xmax = np.maximum(hx, A.BB[:, 3][:, None] + ox[None])
    H = ymax - ymin; W = xmax - xmin; sig = FIT / np.maximum(H, W)                          # (NV, NO) grid px / unit
    offy = (FR - H * sig) / 2; offx = (FR - W * sig) / 2
    # direction A: composite skeleton points -> target dt
    gmy = (PM[None, None, :, 0] - ymin[..., None]) * sig[..., None] + offy[..., None]
    gmx = (PM[None, None, :, 1] - xmin[..., None]) * sig[..., None] + offx[..., None]
    gdy = (A.PD[:, None, :, 0] + oy[None, :, None] - ymin[..., None]) * sig[..., None] + offy[..., None]
    gdx = (A.PD[:, None, :, 1] + ox[None, :, None] - xmin[..., None]) * sig[..., None] + offx[..., None]
    im = (np.clip(np.round(gmy - .5), 0, FR - 1) * FR + np.clip(np.round(gmx - .5), 0, FR - 1)).astype(np.int32)
    idd = (np.clip(np.round(gdy - .5), 0, FR - 1) * FR + np.clip(np.round(gdx - .5), 0, FR - 1)).astype(np.int32)
    wsum = wm * len(PM) + A.WD.sum(1)[:, None]
    out = np.empty((8, NV, NO), np.float32)
    vflat = (np.arange(NV) * CN * CN)[:, None, None]
    for o in range(8):
        tdt = tg.dt[o].ravel()
        a = (wm * tdt[im].sum(-1) + (tdt[idd] * A.WD[:, None, :]).sum(-1)) / wsum
        tp = tg.pts[o]                                                              # (Nt, 2) grid (pixel index)
        uy = (tp[None, None, :, 0] + .5 - offy[..., None]) / sig[..., None] + ymin[..., None]
        ux = (tp[None, None, :, 1] + .5 - offx[..., None]) / sig[..., None] + xmin[..., None]
        iy = np.clip(np.round((uy + CH) * CR), 0, CN - 1).astype(np.int32); ix = np.clip(np.round((ux + CH) * CR), 0, CN - 1).astype(np.int32)
        dm = DTM.ravel()[iy * CN + ix]
        jy = np.clip(np.round((uy - oy[None, :, None] + CH) * CR), 0, CN - 1).astype(np.int32)
        jx = np.clip(np.round((ux - ox[None, :, None] + CH) * CR), 0, CN - 1).astype(np.int32)
        dd = A.DT.ravel()[vflat + jy * CN + jx]
        b = (np.minimum(dm, dd) * sig[..., None]).mean(-1)
        out[o] = 0.5 * (a + b)
    return out.ravel()

_SKC = {}
def add_skeleton(a):
    """skeleton pixels (y, x) of the add glyph's crop, densified (cached)"""
    key = (a.shape, int(a.sum()))
    if key not in _SKC:
        up = cv2.resize(a.astype(np.uint8) * 255, (a.shape[1] * 2, a.shape[0] * 2), interpolation=cv2.INTER_LINEAR) > 127
        _SKC[key] = (np.argwhere(S.zhang_suen(up)).astype(np.float32) + .5) / 2
    return _SKC[key]

def pen_width(m):
    """median stroke width of a binary mask: 2 x distance transform on its skeleton"""
    sk = S.zhang_suen(m)
    dt = cv2.distanceTransform(np.pad(m, 1).astype(np.uint8), cv2.DIST_L2, 3)[1:-1, 1:-1]
    v = dt[sk]
    return float(2 * np.median(v)) if len(v) else 2.0

_BC = {}
def base_raster(bmask):
    key = (bmask.shape, int(bmask.sum()), int(np.flatnonzero(bmask)[:50].sum()))
    if key not in _BC:
        if len(_BC) > 4: _BC.clear()
        b = crop(bmask); h, w = b.shape; L = max(h, w); z = RR / L
        bh, bw = max(1, round(h * z)), max(1, round(w * z))
        br = cv2.resize(b.astype(np.uint8) * 255, (bw, bh), interpolation=cv2.INTER_LINEAR) > 127
        _BC[key] = (br, pen_width(br))
    return _BC[key]

def render(bmask, amask, theta, s, dy, dx, o):
    """exact raster composite (bool), oriented by o"""
    br, pen = base_raster(bmask); bh, bw = br.shape
    # the added glyph is drawn with the base's pen: its skeleton, transformed, dilated to the base's stroke width
    # ("merged" into one drawing; a plain raster scale would also scale d's stroke, e.g. a 1.5x d drawn 1.5x as thick)
    a = amask; ah, aw = a.shape; za = s * RR / max(ah, aw)
    C = int(2 * 2.8 * RR); cy = cx = C / 2
    can = np.zeros((C, C), np.uint8)
    y0, x0 = int(round(cy - bh / 2)), int(round(cx - bw / 2)); can[y0:y0 + bh, x0:x0 + bw] |= br.astype(np.uint8)
    sk = add_skeleton(a)
    q = rot_pts((sk - np.array([ah / 2, aw / 2], np.float32)), theta, za) + np.array([cy + dy * RR, cx + dx * RR], np.float32)
    q = np.round(q).astype(int); ok = (q >= 0).all(1) & (q < C).all(1)
    ar = np.zeros((C, C), np.uint8); ar[q[ok, 0], q[ok, 1]] = 1
    k = max(1, int(round(pen))); ar = cv2.dilate(ar, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))) if k > 1 else ar
    can |= ar
    return T.orient(crop(can > 0), o)

def exact_D(cmask, fast):
    sh = PH.to_shape(cmask, fast)
    if not sh.ok: return np.inf
    hu, ch, dd = G["target"].db[fast].raw(sh, T.descriptor(sh))
    return float(G["M"].combine(hu, ch, dd)[2][0])

def score_base(i):
    bmask = G["bases"][i]
    px = proxy_base(bmask)
    top = np.argpartition(px, TOPK)[:TOPK]
    best = {False: (np.inf, None), True: (np.inf, None)}
    for k in top:
        o, r = divmod(int(k), NV * NO); v, j = divmod(r, NO)
        t, s = VAR[v]; dy, dx = OFF[j]
        cm = render(bmask, G["add"].mask, t, s, dy, dx, inv_or(o))
        for fast in (False, True):
            d = exact_D(cm, fast)
            if d < best[fast][0]: best[fast] = (d, dict(orient=inv_or(o), theta=float(t), s=float(s), dy=float(dy), dx=float(dx), proxy=float(px[k])))
    return best[False][0], best[True][0], best[False][1], best[True][1], float(px.min())

def run_search(name, target_mask, add_mask, bases, base_keys):
    f = WORK / (name + ".json")
    if f.exists(): return json.load(open(f))
    G["target"] = Target(target_mask, None); G["add"] = AddGlyph(add_mask); G["bases"] = bases
    with mp.get_context("fork").Pool(NPROC) as p: res = p.map(score_base, range(len(bases)), chunksize=4)
    out = dict(keys=base_keys, clean=[r[0] for r in res], fast=[r[1] for r in res], clean_params=[r[2] for r in res], fast_params=[r[3] for r in res], proxy_min=[r[4] for r in res])
    f.write_text(json.dumps(out)); log("search", name, "done")
    return out

def single_scores(target_mask, mk8):
    """round-45 single-mark D (8 orientations, no add glyph) per mark, both modes"""
    out = {}
    for fast in (False, True):
        tsh = PH.to_shape(target_mask, fast); db = mk8[fast]
        hu, ch, dd = db.raw(tsh, T.descriptor(tsh)); out[fast] = G["M"].combine(hu, ch, dd)[2].reshape(-1, 8).min(1)
    return out

def rank_of(arr, j): arr = np.asarray(arr); return int((arr < arr[j]).sum()) + 1

def svgm(name, size=1000): return T.svg_mask(V2 / (name + ".svg"), size)

def setup():
    Q = T.load_queries(); Lp = S.letter_pool(); Ldb = T.DB([p["shape"] for p in Lp])
    Qsh = [Shape(q["mask"]) for q in Q]; Qd = [T.descriptor(s) for s in Qsh]
    hus, chs, dds = [], [], []
    for s, d in zip(Qsh, Qd):
        h, c, dd = Ldb.raw(s, d); hus.append(h); chs.append(c); dds.append(dd)
    hus, chs, dds = np.array(hus), np.array(chs), np.array(dds)
    s_k = np.median(dds.reshape(-1, 6), axis=0); s_k[s_k == 0] = dds.reshape(-1, 6).mean(0)[s_k == 0] + 1e-6
    m_str = float(np.median((dds / s_k).mean(-1)))
    G["M"] = T.Metric(float(np.median(hus)), float(np.median(chs)), s_k.astype(np.float32), m_str); log("calibrated")
    R = T.ref_sets()["merchants_all"]; keys = [r["key"] for r in R]; assert len(keys) == 488
    marks = [T.svg_mask(r["path"], 300) for r in R]
    return keys, marks

def plant(marks, seed):
    rng = np.random.default_rng(seed)
    i = int(rng.integers(len(marks))); t = float(rng.uniform(0, 360)); s = float(rng.uniform(.5, 1.5))
    dy, dx = (float(v) for v in rng.uniform(-.75, .75, 2)); o = int(rng.integers(8)); sh = float(rng.choice([-.1, .1]))
    dmask = crop(svgm("d"))
    cm = render(marks[i], dmask, t, s, dy, dx, o)
    im = np.pad((~cm).astype(np.uint8) * 255, 40, constant_values=255)
    W = cv2.warpAffine(im, np.array([[.92, sh, 20], [-sh, .92, 30]], np.float32), (im.shape[1] + 60, im.shape[0] + 60), borderValue=255) < 128
    return i, dict(mark_index=i, theta=t, s=s, dy=dy, dx=dx, orient=o, shear=sh), W

def main():
    OUT.mkdir(parents=True, exist_ok=True); WORK.mkdir(exist_ok=True)
    keys, marks = setup(); j93 = keys.index("hudd.93")
    tgt = svgm("at165"); dmask = svgm("d")
    res = dict(meta=dict(exploratory=True, preregistered="results30/canon/PREREG_composite_165.md", pair_chosen_by_eye_after_looking=True,
                         provenance="results30/canon/PROVENANCE_165.md",
                         grid=dict(theta_step=5, scales=SCALES.tolist(), offsets=OFFS.tolist(), orientations=8, composites_per_base=8 * NV * NO),
                         two_stage=dict(proxy="round-45 symmetric skeleton chamfer from component skeletons, composite's own 48-grid normalisation", topk=TOPK, exact="round-45 combined D, clean and fast-hand"),
                         target="results30/v2/glyphs/at165.svg (corrected, PR #358)", add="results30/v2/glyphs/d.svg (v2 master)", seed=SEED))
    # ---- primary
    main_s = run_search("main_165_d", tgt, dmask, marks, keys)
    mk8 = {fast: T.DB([PH.to_shape(T.orient(m, o), False) if not fast else Shape(T.orient(PH.fasthand(Shape(m).mask), o)) for m in marks for o in range(8)]) for fast in (False, True)}
    G["target"] = Target(tgt, None)
    single165 = single_scores(tgt, mk8)
    prim = {}
    for mode, fast in (("clean", False), ("fast_hand", True)):
        sc = np.array(main_s["clean" if not fast else "fast"])
        order = np.argsort(sc)
        prim[mode] = dict(hudd93_D=float(sc[j93]), hudd93_rank_of_488=rank_of(sc, j93), hudd93_params=main_s["clean_params" if not fast else "fast_params"][j93],
                          best_mark=keys[int(order[0])], best_D=float(sc[order[0]]), top10=[[keys[int(k)], float(sc[k])] for k in order[:10]],
                          single_mark_hudd93_D=float(single165[fast][j93]), single_mark_hudd93_rank=rank_of(single165[fast], j93),
                          single_best_D=float(single165[fast].min()), median_composite_D=float(np.median(sc)))
    res["primary"] = prim; log("primary", json.dumps(prim)[:400])
    # ---- positive control
    pc = []
    for seed in range(1, PC_N + 1):
        i, par, W = plant(marks, seed)
        r = run_search("pc_%02d" % seed, W, dmask, marks, keys)
        pc.append(dict(seed=seed, planted=keys[i], params=par, rank_clean=rank_of(r["clean"], i), rank_fast=rank_of(r["fast"], i)))
        log("pc", seed, pc[-1]["rank_clean"], pc[-1]["rank_fast"])
    res["positive_control"] = dict(plants=pc, top5_clean=sum(p["rank_clean"] <= 5 for p in pc), top5_fast=sum(p["rank_fast"] <= 5 for p in pc), n=len(pc),
                                   pass_clean=sum(p["rank_clean"] <= 5 for p in pc) + (30 - len(pc)) >= 24, pass_fast=sum(p["rank_fast"] <= 5 for p in pc) + (30 - len(pc)) >= 24,
                                   note="gate: >= 24 of 30 in the top 5; pass = still reachable if every unrun plant were a hit; %d plants run (deviation 1)" % len(pc))
    # ---- null (a): letters instead of marks
    NP = T.null_pool(); letters = [p["shape"].mask for p in NP]
    ra = run_search("null_a_letters", tgt, dmask, letters, [p["key"] for p in NP])
    na = {}
    for mode, k in (("clean", "clean"), ("fast_hand", "fast")):
        L = np.array(ra[k]); d93 = prim[mode]["hudd93_D"]; Mk = np.array(main_s[k])
        na[mode] = dict(n_letters=len(L), p_a=float((1 + (L <= d93).sum()) / (1 + len(L))), letters_mean=float(L.mean()), letters_sd=float(L.std()),
                        z_93=float((d93 - L.mean()) / L.std()), ratio_93=float(d93 / L.mean()), best_letter=ra["keys"][int(L.argmin())], best_letter_D=float(L.min()),
                        marks_mean=float(Mk.mean()), marks_median=float(np.median(Mk)), letters_median=float(np.median(L)),
                        hudd93_rank_among_marks_plus_letters=int((np.concatenate([Mk, L]) < d93).sum()) + 1)
    res["null_a_letters"] = na
    # ---- null (b): random v2 glyph instead of d
    gi = json.load(open(V2 / "index.json"))["items"]
    pool = sorted(i["id"] for i in gi if i["status"] in ("good", "fair", "poor") and not i.get("alias_of") and i["id"] not in ("d", "at165", "f57v_l_over_d"))
    rng = np.random.default_rng(SEED); pick = sorted(rng.choice(pool, 30, replace=False).tolist())
    nb = dict(pool_size=len(pool), glyphs=pick, per_glyph={})
    for g in pick:
        # deviation 2: Hudd 93 + g only (p_b needs only D(93+g)); the full 488-mark search per glyph was dropped for run time
        r = run_search("null_b93_" + g, tgt, svgm(g), [marks[j93]], ["hudd.93"])
        nb["per_glyph"][g] = dict(D93_clean=r["clean"][0], D93_fast=r["fast"][0], params_clean=r["clean_params"][0], params_fast=r["fast_params"][0])
    nb["deviation_2"] = "only Hudd 93 + g searched per glyph (not all 488 marks): rank93-with-g and best-any-mark-with-g not computed"
    for mode, k in (("clean", "D93_clean"), ("fast_hand", "D93_fast")):
        v = np.array([nb["per_glyph"][g][k] for g in pick]); d93 = prim[mode]["hudd93_D"]
        nb[mode] = dict(p_b=float((1 + (v <= d93).sum()) / (1 + len(v))), mean=float(v.mean()), sd=float(v.std()), z=float((d93 - v.mean()) / v.std()), ratio=float(d93 / v.mean()),
                        n_glyphs_closer_or_equal=int((v <= d93).sum()), best_glyph=pick[int(v.argmin())], best_glyph_D=float(v.min()))
    res["null_b_glyph_for_d"] = nb
    # ---- amendment 1: the other @165 traces (searched here, before null c; summarised by composite_165_traces.py)
    am = PH.at165_masks()
    for tn, tm in (("head_stem_foot", am["corrected_head_stem_foot"]), ("partial_diagonal_reference", am["without_diagonal"])):
        run_search("trace_" + tn, tm, dmask, marks, keys)
        run_search("null_a_letters_" + tn, tm, dmask, letters, [p["key"] for p in NP])
    # ---- null (c): other single-example targets
    nc = dict(targets=SINGLE_EX, per_target={})
    for tname in ["at165"] + SINGLE_EX:
        tm = svgm(tname)
        r = main_s if tname == "at165" else run_search("null_c_" + tname, tm, dmask, marks, keys)
        G["target"] = Target(tm, None); ss = single_scores(tm, mk8)
        e = {}
        for mode, k, fast in (("clean", "clean", False), ("fast_hand", "fast", True)):
            sc = np.array(r[k]); e[mode] = dict(best_composite=float(sc.min()), best_mark=keys[int(sc.argmin())], best_single=float(ss[fast].min()),
                                                 gain=float(ss[fast].min() - sc.min()), rank93=rank_of(sc, j93), D93=float(sc[j93]))
        nc["per_target"][tname] = e
    for mode in ("clean", "fast_hand"):
        others = [nc["per_target"][t][mode] for t in SINGLE_EX]; me = nc["per_target"]["at165"][mode]; d = {}
        for f, better in (("best_composite", "low"), ("gain", "high"), ("rank93", "low")):
            v = np.array([o[f] for o in others], float)
            pos = int((v < me[f]).sum()) + 1 if better == "low" else int((v > me[f]).sum()) + 1
            d[f] = dict(at165=me[f], others_mean=float(v.mean()), others_sd=float(v.std()), z=float((me[f] - v.mean()) / (v.std() + 1e-12)), at165_position_of_23=pos, better=better)
        nc[mode] = d
    res["null_c_other_targets"] = nc
    # ---- reading rule
    rd = {}
    for mode in ("clean", "fast_hand"):
        pcp = res["positive_control"]["pass_clean" if mode == "clean" else "pass_fast"]
        rd[mode] = dict(pc_pass=pcp, rank_top5pct=prim[mode]["hudd93_rank_of_488"] <= 24, p_a_lt_05=na[mode]["p_a"] < .05, p_b_lt_05=nb[mode]["p_b"] < .05)
        rd[mode]["all"] = all(rd[mode].values())
    rd["verdict"] = "closer than chance (exploratory)" if rd["clean"]["all"] and rd["fast_hand"]["all"] else "not closer than chance"
    res["reading"] = rd
    (OUT / "composite_165.json").write_text(json.dumps(res, indent=1)); log("written", rd["verdict"])
    sheet(keys, marks, main_s, tgt, dmask)

def sheet(keys=None, marks=None, main_s=None, tgt=None, dmask=None):
    from PIL import Image, ImageDraw
    if keys is None:
        R = T.ref_sets()["merchants_all"]; keys = [r["key"] for r in R]; marks = [T.svg_mask(r["path"], 300) for r in R]
        main_s = json.load(open(WORK / "main_165_d.json")); tgt = svgm("at165"); dmask = svgm("d")
    j93 = keys.index("hudd.93"); dmask = crop(dmask)
    def tile(m, label, size=260):
        m = crop(m); h, w = m.shape; z = (size - 40) / max(h, w)
        r = cv2.resize(m.astype(np.uint8) * 255, (max(1, round(w * z)), max(1, round(h * z))), interpolation=cv2.INTER_AREA) > 100
        im = np.full((size + 30, size), 255, np.uint8); y0 = (size - r.shape[0]) // 2; x0 = (size - r.shape[1]) // 2
        im[y0:y0 + r.shape[0], x0:x0 + r.shape[1]][r] = 0
        I = Image.fromarray(im).convert("RGB"); ImageDraw.Draw(I).text((6, size + 6), label, fill=(0, 0, 0)); return I
    tiles = [tile(tgt, "@165 corrected (v2, PR #358)"), tile(marks[j93] , "Hudd 93 alone"), tile(dmask, "v2 d master")]
    for mode, k in (("clean", "clean"), ("fast", "fast")):
        p = main_s[k + "_params"][j93]
        cm = render(marks[j93], dmask, p["theta"], p["s"], p["dy"], p["dx"], p["orient"])
        tiles.append(tile(cm, "Hudd 93 + d, best %s D=%.3f" % (mode, main_s[k][j93])))
        if k == "fast": tiles.append(tile(PH.fasthand(Shape(cm).mask), "  (fast-hand version)"))
        b = int(np.argmin(main_s[k])); p = main_s[k + "_params"][b]
        tiles.append(tile(render(marks[b], dmask, p["theta"], p["s"], p["dy"], p["dx"], p["orient"]), "best any mark (%s): %s D=%.3f" % (mode, keys[b], main_s[k][b])))
    W = sum(t.width for t in tiles); H = max(t.height for t in tiles)
    out = Image.new("RGB", (W, H + 26), "white"); x = 0
    for t in tiles: out.paste(t, (x, 26)); x += t.width
    ImageDraw.Draw(out).text((6, 6), "EXPLORATORY (pair chosen by eye after looking). Composite = Hudd mark + v2 d rotated/scaled/moved; round-45 D vs @165", fill=(160, 0, 0))
    out.save(OUT / "best_93_d_vs_165.png"); log("sheet written")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "sheet": sheet()
    else: main()
