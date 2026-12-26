"""Round 166 shared code (Proposal Y): sign registry, query transforms, distance engine, set statistics.
Shape metric is imported from round 27 (Shape) and round 45 (descriptor, DB, Metric, svg rasteriser); nothing re-implemented.
Prereg: scripts166/PREREG166_PROPOSAL_Y_CIPHER_GLYPH_SHAPES.md"""
import glob, json, math, os, sys, time, unicodedata
from pathlib import Path
import numpy as np, cv2
cv2.setNumThreads(0)                # avoid fork-after-thread deadlocks in Pool workers
from scipy.optimize import linear_sum_assignment
from scipy import ndimage
from scipy.stats import norm

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts45"))
from lib45 import raster_svg                                          # noqa: E402
import importlib.util                                                          # noqa: E402
import multiprocessing as _mp                                                  # noqa: E402
_spec = importlib.util.spec_from_file_location("s451", BASE / "scripts45/451_shape_test.py")
R45 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R45)
S = R45.S                     # the single loaded round-27 module (sys.modules['s271'])
CTX = _mp.get_context("fork")
Shape, to_mask, FR = S.Shape, S.to_mask, S.FR
descriptor, DB, Metric = R45.descriptor, R45.DB, R45.Metric

OUT = BASE / "results166"; OUT.mkdir(exist_ok=True)
WORK = OUT / "work"; WORK.mkdir(exist_ok=True)
K = 20; B_TARGET = 200; B_NULL = 100; CELL_EPS = 0.01; DEDUP_IOU = 0.90
TILTS = (-15.0, 0.0, 15.0)
SHEARS = (-25.0, -12.5, 0.0, 12.5, 25.0)
MORPHS = ("id", "close", "fill", "uniform")
CAN = 300; FIT_HI = 240
ORI = ["r0", "r90", "r180", "r270", "m0", "m90", "m180", "m270"]
T0 = time.time()
def log(*a): print("[%6.0fs]" % (time.time() - T0), *a, flush=True)

# ------------------------------------------------------------------ masks
def hires(mask):
    """bool mask of any size -> 300x300 bool, glyph bbox scaled to 240 max-dim and centred"""
    m = np.asarray(mask).astype(bool)
    ys, xs = np.where(m)
    if len(ys) == 0: return None
    m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.uint8) * 255
    h, w = m.shape; s = FIT_HI / max(h, w)
    nh, nw = max(1, round(h * s)), max(1, round(w * s))
    r = cv2.resize(m, (nw, nh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR) > 110
    out = np.zeros((CAN, CAN), bool); y0, x0 = (CAN - nh) // 2, (CAN - nw) // 2
    out[y0:y0 + nh, x0:x0 + nw] = r
    return out

def svg_hires(path=None, text=None, size=600):
    t = text if text is not None else Path(path).read_text()
    return hires(to_mask(raster_svg(t, size)))

def orient(mask, o):
    m = mask[:, ::-1] if o >= 4 else mask
    return np.ascontiguousarray(np.rot90(m, o % 4))

def _pad(m, p=70): return np.pad(m, p)

def rotate(m, deg):
    if deg == 0: return m
    a = _pad(m).astype(np.uint8) * 255; h, w = a.shape
    M = cv2.getRotationMatrix2D((w / 2, h / 2), deg, 1.0)
    return cv2.warpAffine(a, M, (w, h), flags=cv2.INTER_LINEAR) > 110

def shear(m, deg):
    if deg == 0: return m
    a = _pad(m, 100).astype(np.uint8) * 255; h, w = a.shape; t = math.tan(math.radians(deg))
    M = np.float32([[1, t, -t * h / 2], [0, 1, 0]])
    return cv2.warpAffine(a, M, (w, h), flags=cv2.INTER_LINEAR) > 110

def disk(r): return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))

def morph(m, kind):
    if kind == "id": return m
    a = _pad(m, 20).astype(np.uint8)
    if kind == "close": return cv2.morphologyEx(a, cv2.MORPH_CLOSE, disk(4)) > 0          # 9 px disk
    if kind == "fill": return ndimage.binary_fill_holes(a > 0)
    if kind == "uniform":
        small = cv2.resize(a * 255, (a.shape[1] // 3, a.shape[0] // 3), interpolation=cv2.INTER_AREA) > 60
        sk = S.zhang_suen(small).astype(np.uint8) * 255
        sk = cv2.dilate(sk, disk(1))
        return cv2.resize(sk, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR) > 100
    raise ValueError(kind)

def elastic(m, rng, amp=0.02 * CAN, sigma=30.0):
    a = m.astype(np.uint8) * 255; h, w = a.shape
    dx = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), sigma)
    dy = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), sigma)
    dx *= amp / (np.abs(dx).max() + 1e-9); dy *= amp / (np.abs(dy).max() + 1e-9)
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    return cv2.remap(a, gx + dx, gy + dy, cv2.INTER_LINEAR) > 110

def jitter_copy(m, rng):
    """PC transform: random dihedral element, tilt U(-10,10), elastic warp 2%, stroke width +-0..4 px"""
    o = int(rng.integers(8)); x = orient(m, o)
    x = hires(rotate(x, float(rng.uniform(-10, 10))))
    x = elastic(x, rng)
    r = int(rng.integers(0, 5))
    if r:
        a = x.astype(np.uint8)
        x = (cv2.dilate(a, disk(r // 2 + 1)) if rng.random() < 0.5 else cv2.erode(a, disk(max(1, r // 2)))) > 0
        if x.sum() < 50: x = a > 0
    return hires(x), o

def t1_variants(m): return [rotate(m, t) for t in TILTS]
def t2_variants(m): return [morph(shear(m, s), k) for s in SHEARS for k in MORPHS]

# ------------------------------------------------------------------ synthetic stroke alphabets (F3)
def synth_alphabet(rng, n=40):
    width = int(rng.integers(8, 17)); quant = rng.random() < 0.5; pconn = rng.uniform(0.5, 0.95)
    ploop = rng.uniform(0.0, 0.3); pball = rng.uniform(0.0, 0.2); parc = rng.uniform(0.1, 0.5)
    out = []
    while len(out) < n:
        img = np.zeros((CAN, CAN), np.uint8); pts = []
        ns = int(rng.choice([2, 3, 4], p=[0.35, 0.4, 0.25]))
        for s in range(ns):
            if pts and rng.random() < pconn: p0 = np.array(pts[int(rng.integers(len(pts)))], float)
            else: p0 = rng.uniform(60, 240, 2)
            u = rng.random()
            if u < ploop:
                r = rng.uniform(12, 35); c = p0 + rng.uniform(-r, r, 2)
                cv2.circle(img, tuple(int(v) for v in c), int(r), 255, width); pts += [tuple(c + [0, r]), tuple(c - [0, r])]
            elif u < ploop + pball:
                r = rng.uniform(8, 16); cv2.circle(img, tuple(int(v) for v in p0), int(r), 255, -1); pts.append(tuple(p0))
            elif u < ploop + pball + parc:
                r = rng.uniform(30, 90); a0 = rng.uniform(0, 360); sweep = rng.uniform(90, 270)
                c = p0 - r * np.array([math.cos(math.radians(a0)), math.sin(math.radians(a0))])
                cv2.ellipse(img, tuple(int(v) for v in c), (int(r), int(r)), 0, a0, a0 + sweep, 255, width)
                a1 = math.radians(a0 + sweep); pts += [tuple(p0), tuple(c + r * np.array([math.cos(a1), math.sin(a1)]))]
            else:
                L = rng.uniform(50, 180); ang = rng.uniform(0, 180)
                if quant: ang = 45.0 * round(ang / 45.0)
                d = L * np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))]) * (1 if rng.random() < 0.5 else -1)
                p1 = np.clip(p0 + d, 10, CAN - 10)
                cv2.line(img, tuple(int(v) for v in p0), tuple(int(v) for v in p1), 255, width); pts += [tuple(p0), tuple(p1), tuple((p0 + p1) / 2)]
        h = hires(img > 0)
        if h is not None and h.sum() > 300: out.append(h)
    return out

# ------------------------------------------------------------------ registry
def load_registry():
    """-> list of sign dicts {key, alph, fam, hi}; alph = alphabet id; fam in L,P,H,F1,F2,F3,F4,V,C"""
    R = []
    def add(key, alph, fam, hi, **kw):
        if hi is not None and hi.sum() >= 50: R.append(dict(key=key, alph=alph, fam=fam, hi=hi, **kw))
    # targets
    ci = json.load(open(BASE / "data101/cipher_alphabets_1379_1450/index.json"))["items"]
    for it in ci:
        src = it["id"].split(".")[0]
        fam = {"lavinde1379": "L", "petrus1363": "P", "vatarmc78n6": "H"}[src]
        add(it["id"], src, fam, svg_hires(BASE / "data101/cipher_alphabets_1379_1450" / it["svg"]))
    # Voynich core glyphs
    gt = {g["name"]: g for g in json.load(open(BASE / "results30/glyph_table.json"))["glyphs"]}
    for n in V_CORE:
        assert gt[n]["status"] != "untraced", n
        add("V:" + n, "voynich", "V", svg_hires(BASE / "results30/glyphs" / (n + ".svg"), size=1000))
    # F1 scripts: script_pool with raw mask kept
    orig = S.Shape
    class Keep:
        def __init__(self, mask): self.raw = mask; self.ok = mask.sum() > 0
    S.Shape = Keep
    try: P = S.script_pool(cap=36)
    finally: S.Shape = orig
    for p in P: add("F1:%s:%s" % (p["script"], hex(ord(p["ch"]))), "F1:" + p["script"], "F1", hires(p["shape"].raw))
    # F2 pre-1450 sign systems
    rng = np.random.default_rng(166)
    def sysadd(name, paths):
        paths = sorted(set(paths))
        if len(paths) > 80: paths = [paths[i] for i in sorted(rng.choice(len(paths), 80, replace=False))]
        for p in paths: add("F2:%s:%s" % (name, Path(p).stem), "F2:" + name, "F2", svg_hires(p))
    def items(p):
        d = json.load(open(p)); return d if isinstance(d, list) else (d.get("items") or d.get("marks"))
    sysadd("runes", [BASE / "data32" / i["svg"] for i in items(BASE / "data32/runes/index.json") if i["pre1450"] in ("yes", "partly")])
    sysadd("planetary", [BASE / "data32" / i["svg"] for i in items(BASE / "data32/planetary_zodiac/index.json") if i["pre1450"] in ("yes", "likely")])
    sysadd("cistercian", sorted(glob.glob(str(BASE / "data32/cistercian/svg/*.svg"))))
    mi = items(BASE / "data32/masons_marks/index.json")
    sysadd("masons_pre1450", [BASE / "data32/masons_marks/svg" / (i["id"] + ".svg") for i in mi if i["pre1450"] == "yes"])
    hm = items(BASE / "data31/merchant_marks/index.json")
    sysadd("merchants_pre1450", [BASE / "data31/merchant_marks" / m["files"]["svg"] for m in hm if str(m.get("pre1450")).lower() in ("true", "yes")])
    hh = items(BASE / "data101/hausmarken_homeyer/index.json")
    sysadd("hausmarken_pre1450", [BASE / "data101/hausmarken_homeyer" / i["svg_path"] for i in hh if i["pre1450"] == "yes"])
    sysadd("neumes_adiastematic", [BASE / "data45" / i["svg_path"] for i in json.load(open(BASE / "data45/neumes_adiastematic/index.json"))])
    ga = json.load(open(BASE / "data101/greek_alchemical_signs/symbollab_set.json"))["items"]
    sysadd("greek_alchemical", [BASE / "data101/greek_alchemical_signs/svg" / (i["id"] + ".svg") for i in ga if str(i.get("pre1450", "yes")).lower() in ("yes", "true", "likely")])
    # F3 synthetic
    srng = np.random.default_rng(1660)
    for a in range(60):
        for j, h in enumerate(synth_alphabet(srng)): add("F3:s%02d:%02d" % (a, j), "F3:s%02d" % a, "F3", h)
    # F4 Latin-script repertoire
    for sid in ["gothic_textura_fonts", "gothic_fraktur_fonts"]:
        for i in json.load(open(BASE / "data45" / sid / "index.json")):
            add("F4:%s" % i["id"], "F4:" + i["font"], "F4", svg_hires(BASE / "data45" / i["svg_path"]), letter=i.get("meaning"))
    for i in json.load(open(BASE / "data45/cappelli_abbrev_signs/index.json")):
        add("F4:%s" % i["id"], "F4:cappelli", "F4", svg_hires(BASE / "data45" / i["svg_path"]))
    for p in sorted(glob.glob(str(BASE / "data101/bastarda_ljs174/svg/*.svg"))):
        st = Path(p).stem; letter = st.split(".")[-1].rsplit("_", 1)[0]
        add("F4:" + st, "F4:bastarda_ljs174", "F4", svg_hires(p), letter=letter)
    lower = [chr(c) for c in range(0x61, 0x7B)]
    for fn in S.LETTER_FONTS:
        fp = S.font_for(fn)
        if not fp: continue
        for ch in [chr(c) for c in range(0x41, 0x5B)] + lower:
            add("F4:%s:%s" % (fn, ch), "F4:" + fn, "F4", hires(to_mask(S.render_char(ch, fp))), letter=ch)
    return R

V_CORE = ["a", "c", "d", "e", "f", "g", "h", "i", "k", "l", "m", "n", "o", "p", "q", "r", "s", "t", "v", "x", "y",
          "lig_ch", "lig_sh", "lig_cth", "lig_ckh", "lig_cph", "lig_cfh"]
V_GALLOWS = ["k", "t", "p", "f", "lig_cth", "lig_ckh", "lig_cph", "lig_cfh"]

def dedup(idx, shapes48):
    keep = []
    for i in idx:
        mi = shapes48[i]
        if any((mi & shapes48[j]).sum() / max(1, (mi | shapes48[j]).sum()) >= DEDUP_IOU for j in keep): continue
        keep.append(i)
    return keep

# ------------------------------------------------------------------ engine (module globals set in workers by fork)
G = {}

def build_db(registry, cache=WORK / "db166.npz"):
    """8 orientations of every non-Voynich sign -> R45 DB; also r0 descriptors and 48px masks"""
    masks = [orient(s["hi"], o) for s in registry for o in range(8)]
    with CTX.Pool(15) as p: shp = p.map(Shape, masks, chunksize=64)
    assert all(s.ok for s in shp)
    return shp

def make_metric(db, f1_idx, rng):
    """calibration on random F1 x F1 pairs (upright), as round 45 calibrates on its letter pool"""
    a = rng.choice(f1_idx, 300, replace=False); b = rng.choice(f1_idx, 300, replace=False)
    hus, chs, dds = [], [], []
    for i in a:
        hu, ch, dd = db.raw(G["shapes"][8 * i], db.desc[8 * i]); cols = 8 * b
        hus.append(hu[cols]); chs.append(ch[cols]); dds.append(dd[cols])
    hus, chs, dds = np.array(hus).ravel(), np.array(chs).ravel(), np.array(dds).reshape(-1, 6)
    s_k = np.median(dds, axis=0); s_k[s_k == 0] = dds.mean(0)[s_k == 0] + 1e-6
    m_str = float(np.median((dds / s_k).mean(-1)))
    return Metric(float(np.median(hus)), float(np.median(chs)), s_k.astype(np.float32), m_str)

def query_rows(masks):
    """list of hi-res variant masks for ONE query sign -> (up, e8) arrays over registry signs (min over variants)"""
    db, M, n = G["db"], G["M"], G["nsign"]
    up = np.full(n, np.inf, np.float32); e8 = np.full(n, np.inf, np.float32)
    for m in masks:
        sh = Shape(m)
        if not sh.ok: continue
        hu, ch, dd = db.raw(sh, descriptor(sh)); c = M.combine(hu, ch, dd)[2].reshape(n, 8)
        up = np.minimum(up, c[:, 0]); e8 = np.minimum(e8, c.min(1))
    return up, e8

def _qr(job): return query_rows(job)

def run_queries(jobs, procs=10):
    if not jobs: return []
    with CTX.Pool(procs) as p: return p.map(_qr, jobs, chunksize=4)

# ------------------------------------------------------------------ statistics
def cell_ids(desc, edges):
    holes = np.minimum(desc[:, 1], 2).astype(int)
    j = desc[:, 3]; jb = np.where(j <= 0, 0, np.where(j <= 2, 1, 2))
    sl = np.digitize(desc[:, 4], edges)
    return holes * 9 + jb * 3 + sl

def weights_for(target_idx, alph_idx, cells):
    pt = np.bincount(cells[target_idx], minlength=27) / len(target_idx)
    pa = np.bincount(cells[alph_idx], minlength=27) / len(alph_idx)
    w = (pt[cells[alph_idx]] + CELL_EPS) / (pa[cells[alph_idx]] + CELL_EPS)
    return w / w.sum()

def subsets(idx, B, seed, w=None, k=K):
    rng = np.random.default_rng(seed); idx = np.asarray(idx)
    if len(idx) <= k: return np.tile(idx, (B, 1)) if len(idx) == k else None
    return np.array([idx[rng.choice(len(idx), k, replace=False, p=w)] for _ in range(B)])

def stat_H(D, subs):
    """D: (nq, nsign) one mode; subs (B,k) sign indices -> mean Hungarian matched cost"""
    out = np.empty(len(subs))
    for b, s in enumerate(subs):
        C = D[:, s].T                                   # (k, nq)
        r, c = linear_sum_assignment(C); out[b] = C[r, c].mean()
    return float(out.mean())

def stat_NN(D, subs): return float(D[:, subs].min(2).mean())

def per_glyph(D, subs): return D[:, subs].min(2).mean(1)        # (nq,)

def ztest(t, null):
    null = np.asarray(null, float); mu, sd = float(null.mean()), float(null.std(ddof=1))
    z = (t - mu) / (sd + 1e-12)
    return dict(T=float(t), null_mean=mu, null_sd=sd, n_null=int(len(null)), z=float(z), d=float(-z), ratio=float(t / mu),
                p_norm=float(norm.cdf(z)), p_emp=float((1 + (null <= t).sum()) / (1 + len(null))))

def holm(ps):
    ps = np.asarray(ps, float); m = len(ps); o = np.argsort(ps); out = np.empty(m); run = 0.0
    for r, i in enumerate(o):
        run = max(run, min(1.0, (m - r) * ps[i])); out[i] = run
    return out

class Stats:
    """Holds registry index arrays, cells and cached null subsets per (target-key, alphabet)."""
    def __init__(self, reg, desc, edges):
        self.reg = reg; self.cells = cell_ids(desc, edges)
        self.alph = {}
        for i, s in enumerate(reg): self.alph.setdefault(s["alph"], []).append(i)
        self.alph = {a: np.array(v) for a, v in self.alph.items()}
        self.fam_of = {s["alph"]: s["fam"] for s in reg}
        self._cache = {}
    def family(self, fam, exclude=()):
        return [a for a, f in self.fam_of.items() if f == fam and a not in exclude and len(self.alph[a]) >= K]
    def null_subs(self, tkey, target_idx, a, B=B_NULL):
        key = (tkey, a)
        if key not in self._cache:
            idx = self.alph[a]; w = weights_for(target_idx, idx, self.cells)
            self._cache[key] = subsets(idx, B, _seed(tkey, a), w)
        return self._cache[key]

def _seed(*parts):
    import zlib
    return 166 + zlib.crc32("|".join(map(str, parts)).encode()) % 100000

def set_test(st, D_by_mode, tkey, target_idx, fams, exclude=(), stat="H", target_subs=None):
    """-> {mode: {fam: ztest}}, plus T per mode; D_by_mode: {mode: (nq, nsign)}"""
    f = stat_H if stat == "H" else stat_NN
    if target_subs is None: target_subs = subsets(target_idx, B_TARGET, _seed("target", tkey))
    out = {}
    for mode, D in D_by_mode.items():
        T = f(D, target_subs); res = {}
        for fam in fams:
            vals = [f(D, st.null_subs(tkey, target_idx, a)) for a in st.family(fam, exclude)]
            res[fam] = ztest(T, vals)
        out[mode] = res
    return out

def detect(res_mode, fams=("F1", "F2", "F3"), alpha=0.01 / 12):
    return all(res_mode[f]["p_norm"] < alpha and res_mode[f]["d"] >= 0.8 for f in fams)
