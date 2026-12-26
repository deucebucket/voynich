"""Round 92 shared code: rotation/mirror twin search with the round-45 shape metric.

Metric: scripts45/451_shape_test.py (Shape / DB / Metric / descriptor), calibrated exactly as tools/glyphs/pair_hudd.py
(v1 glyphs x Latin/Greek letter pool).  Fast-hand: tools/glyphs/pair_hudd.py fasthand() (closing, skeleton, spur prune,
one uniform pen).  Transforms: mirror (left-right flip) or not, then rotation counter-clockwise by 0..355 deg in 5-deg
steps (144 transforms); mirror + rotation covers a reflection across any axis.
Describes shapes only.  No meaning is assigned to any glyph.
"""
import importlib.util, json, os, sys, unicodedata
from pathlib import Path
import cv2, numpy as np

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts45")); sys.path.insert(0, str(BASE / "tools"))
_spec = importlib.util.spec_from_file_location("t451", BASE / "scripts45/451_shape_test.py")
T = importlib.util.module_from_spec(_spec); sys.modules["t451"] = T; _spec.loader.exec_module(T)
S = T.S; Shape = S.Shape
_spec2 = importlib.util.spec_from_file_location("pair_hudd", BASE / "tools/glyphs/pair_hudd.py")
PH = importlib.util.module_from_spec(_spec2); sys.modules["pair_hudd"] = PH; _spec2.loader.exec_module(PH)
T = sys.modules["t451"]; S = sys.modules["s271"]; Shape = S.Shape   # pair_hudd re-loads both; bind the live ones (pickling)

OUT = BASE / "results92"; OUT.mkdir(exist_ok=True)
STEP = 5
ANGLES = list(range(0, 360, STEP))                      # 72
TRANSFORMS = [(m, a) for m in (0, 1) for a in ANGLES]   # 144; index 0 = identity
NT = len(TRANSFORMS)
SRC = 160                                               # source-mask fit (px) before rotation

# ---- pre-registered twin rule (PREREG92 section 3)
MIN_ROT = 25          # pure rotations closer than this to 0 deg are slant, not twins
RATIO = 0.70          # D_best <= RATIO * D_identity
Q_ABS = 0.10          # D_best <= the 10th percentile of all identity pair distances of the same inventory


def inv_index(t):
    m, a = TRANSFORMS[t]
    if m: return t                                     # a reflection is its own inverse
    return ANGLES.index((-a) % 360)


INV = np.array([inv_index(t) for t in range(NT)])
ALLOWED = np.array([(m == 1) or (min(a, 360 - a) >= MIN_ROT) for m, a in TRANSFORMS])


def prep(mask, fit=SRC):
    """crop to ink, fit into `fit` px, pad to a square whose side is the diagonal (rotation never clips)."""
    mask = np.asarray(mask) > 0
    ys, xs = np.nonzero(mask)
    if not len(ys): return None
    m = mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.uint8) * 255
    h, w = m.shape; s = fit / max(h, w)
    m = cv2.resize(m, (max(1, round(w * s)), max(1, round(h * s))), interpolation=cv2.INTER_AREA)
    side = int(np.ceil(np.hypot(*m.shape))) + 6
    out = np.zeros((side, side), np.uint8)
    y0, x0 = (side - m.shape[0]) // 2, (side - m.shape[1]) // 2
    out[y0:y0 + m.shape[0], x0:x0 + m.shape[1]] = m
    return out


def transform(src, t):
    m, a = TRANSFORMS[t]
    img = src[:, ::-1] if m else src
    if a:
        c = (img.shape[1] / 2 - 0.5, img.shape[0] / 2 - 0.5)
        R = cv2.getRotationMatrix2D(c, a, 1.0)                       # positive = counter-clockwise
        img = cv2.warpAffine(np.ascontiguousarray(img), R, img.shape[::-1], flags=cv2.INTER_LINEAR, borderValue=0)
    return np.ascontiguousarray(img) > 110


def fast_src(mask):
    """fast-hand version of a mask (pair_hudd.fasthand on the 48-grid), returned as a rotation source."""
    sh = Shape(mask)
    if not sh.ok: return prep(mask)
    out = prep(PH.fasthand(sh.mask))
    return out if out is not None else prep(mask)      # fast-hand left no ink: keep the clean shape (counted in the log)


def shapes_all_transforms(src):
    return [Shape(transform(src, t)) for t in range(NT)]


_M = None
def metric():
    """round-45 constants, computed as pair_hudd.py does (cached in results92/metric.json)."""
    global _M
    if _M is not None: return _M
    p = OUT / "metric.json"
    if p.exists():
        j = json.loads(p.read_text())
        _M = T.Metric(j["m_hu"], j["m_ch"], np.array(j["s_k"], np.float32), j["m_str"]); return _M
    Q = T.load_queries(); Lp = S.letter_pool(); Ldb = T.DB([q["shape"] for q in Lp])
    hus, chs, dds = [], [], []
    for q in Q:
        s = Shape(q["mask"]); h, c, dd = Ldb.raw(s, T.descriptor(s)); hus.append(h); chs.append(c); dds.append(dd)
    hus, chs, dds = np.array(hus), np.array(chs), np.array(dds)
    s_k = np.median(dds.reshape(-1, 6), axis=0); s_k[s_k == 0] = dds.reshape(-1, 6).mean(0)[s_k == 0] + 1e-6
    m_str = float(np.median((dds / s_k).mean(-1)))
    _M = T.Metric(float(np.median(hus)), float(np.median(chs)), s_k.astype(np.float32), m_str)
    p.write_text(json.dumps(dict(m_hu=_M.m_hu, m_ch=_M.m_ch, s_k=[float(x) for x in s_k], m_str=m_str,
                                 note="round-45 calibration: v1 glyphs x Latin/Greek letter pool (as tools/glyphs/pair_hudd.py)"), indent=1))
    return _M


def cross(allshA, uprightB):
    """allshA: per glyph the list of its NT transformed Shapes; uprightB: list of upright Shapes. -> (nA, NT, nB)."""
    M = metric(); db = T.DB(uprightB)
    out = np.empty((len(allshA), NT, len(uprightB)), np.float32)
    for a, shs in enumerate(allshA):
        for t, q in enumerate(shs):
            hu, ch, dd = db.raw(q, T.descriptor(q)); out[a, t] = M.combine(hu, ch, dd)[2]
    return out


def tensor(srcs, return_shapes=False):
    """srcs: list of rotation sources (one per glyph).  -> Tn (n, NT, n): D(transform_t(glyph a), glyph b upright)."""
    allsh = [shapes_all_transforms(s) for s in srcs]
    Tn = cross(allsh, [sh[0] for sh in allsh])
    return (Tn, allsh) if return_shapes else Tn


def sym(Tn):
    """Dsym[a, b, t] = 0.5 * (D(t(a), b) + D(t^-1(b), a))."""
    A = np.transpose(Tn, (0, 2, 1))                      # (a, b, t)
    B = np.transpose(Tn, (2, 0, 1))[:, :, INV]           # B[a, b, t] = Tn[b, INV[t], a]
    return 0.5 * (A + B)


def twins(Tn, names, family=None, q_abs=Q_ABS, ratio=RATIO, rng=None, Ds=None):
    """apply the pre-registered rule.  family: dict name -> family id (same family = not a distinct pair, not a competitor).
    -> list of all pair rows (dicts) and the list of twin rows."""
    n = len(names)
    if Ds is None: Ds = sym(Tn)
    fam = [family.get(x, x) if family else x for x in names]
    Did = Ds[:, :, 0].copy()
    iu = [(a, b) for a in range(n) for b in range(a + 1, n) if fam[a] != fam[b]]
    if not iu: return [], [], dict(q_abs=None)
    ids = np.array([Did[a, b] for a, b in iu])
    thr = float(np.quantile(ids, q_abs))
    Dal = np.where(ALLOWED[None, None, :], Ds, np.inf)
    rows = []
    for a, b in iu:
        if rng is None: t = int(np.argmin(Dal[a, b]))
        else: t = int(rng.choice(np.flatnonzero(ALLOWED)))     # single-random-transform baseline (PREREG92 sec. 4b)
        db_ = float(Ds[a, b, t])
        comp = [c for c in range(n) if fam[c] not in (fam[a], fam[b])]
        nn_a = float(min(Did[a, c] for c in comp)) if comp else np.inf
        nn_b = float(min(Did[b, c] for c in comp)) if comp else np.inf
        m, ang = TRANSFORMS[t]
        r = dict(a=names[a], b=names[b], D_identity=float(Did[a, b]), D_best=db_, mirror=int(m), angle=int(ang),
                 transform=("mirror+rot%d" % ang if m else "rot%d" % ang), ratio=db_ / float(Did[a, b]),
                 nn_a=nn_a, nn_b=nn_b, abs_thr=thr)
        r["pass_ratio"] = r["ratio"] <= ratio; r["pass_nn"] = db_ < min(nn_a, nn_b); r["pass_abs"] = db_ <= thr
        r["twin"] = bool(r["pass_ratio"] and r["pass_nn"] and r["pass_abs"])
        rows.append(r)
    return rows, [r for r in rows if r["twin"]], dict(q_abs=thr)


def describe_transform(m, ang):
    """plain words: mirror at 0 = left-right; mirror+180 = up-down; rot 180 = half turn."""
    if not m: return "rotated %d deg ccw" % ang
    if ang == 0: return "mirrored left-right"
    if ang == 180: return "mirrored top-bottom"
    return "mirrored, then rotated %d deg ccw" % ang


# ---------------------------------------------------------------- inventories
def latin_sets():
    """positive-control inventories: Latin lower / upper case in the round-27 letter fonts (each font separately)."""
    out = {}
    for fn in S.LETTER_FONTS:
        fp = S.font_for(fn)
        if not fp: continue
        for case, rng in (("lower", range(0x61, 0x7B)), ("upper", range(0x41, 0x5B))):
            names, srcs = [], []
            for c in rng:
                m = S.to_mask(S.render_char(chr(c), fp))
                p = prep(m)
                if p is not None: names.append(chr(c)); srcs.append(p)
            out["latin_%s_%s" % (case, fn.split(".")[0])] = (names, srcs)
    return out


def gothic_sets():
    """data45 Gothic textura typefaces (round 45 reference set), lower and upper case per font."""
    idx = json.loads((BASE / "data45/gothic_textura_fonts/index.json").read_text())
    by = {}
    for i in idx:
        mk = T.svg_mask(BASE / "data45" / i["svg_path"], 300)
        p = prep(mk)
        if p is None: continue
        ch = i["meaning"]; case = "lower" if ch.islower() else "upper"
        by.setdefault("gothic_%s_%s" % (case, i["font"]), ([], []))
        by["gothic_%s_%s" % (case, i["font"])][0].append(ch); by["gothic_%s_%s" % (case, i["font"])][1].append(p)
    return by


def null_scripts(cap=36):
    """the round-27/45 null pool (37 scripts x first 36 letters a free font covers), kept as masks for rotation."""
    spec = importlib.util.spec_from_file_location("n270", BASE / "scripts27/270_numeral_systems.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    m.FONTS = m.font_files()
    out = {}
    for sc, (a, b) in S.SCRIPT_RANGES.items():
        names, srcs = [], []
        for cp in range(a, b + 1):
            ch = chr(cp)
            if unicodedata.category(ch).startswith(("M", "C", "Z")) or "DIGIT" in unicodedata.name(ch, "") or "NUMBER" in unicodedata.name(ch, "") or "NUMERAL" in unicodedata.name(ch, ""): continue
            path, _ = m.find_font(ch, "CJK" if sc in ("katakana", "hiragana") else None)
            if not path: continue
            im = m.render_text(ch, path)
            if im is None: continue
            mk = S.to_mask(np.array(im))
            if not Shape(mk).ok: continue
            names.append("%s U+%04X" % (ch, cp)); srcs.append(prep(mk))
            if len(names) >= cap: break
        if len(names) >= 8: out[sc] = (names, srcs)
    return out


V2 = BASE / "results30/v2"
FAMILIES = {"p": "P", "p_flatbar": "P", "p_hook": "P", "p_mixed": "P", "f": "F", "f_flatbar": "F", "f_hook": "F",
            "t": "T", "t_flatbar": "T", "t_hook": "T"}


def voynich_masters():
    """v2 glyph table -> list of dict(name, tier, status, n_used, mask).  Untraced, aliases and the composite are left out."""
    gt = json.loads((V2 / "glyph_table.json").read_text())["glyphs"]
    out = []
    for g in gt:
        if g["status"] in ("untraced", "alias", "composite"): continue
        f = V2 / "glyphs" / (g["name"] + ".svg")
        if not f.exists(): continue
        mk = T.svg_mask(f, 1000)
        if mk.sum() < 30: continue
        nu = g.get("n_used") or 0
        tier = "derived" if g["status"] == "derived" else ("multi" if nu >= 20 else "single")   # fixed after the run (deviation 4)
        out.append(dict(name=g["name"], kind=g["kind"], status=g["status"], n_used=nu, tier=tier, mask=mk))
    return out


def label(name):
    return ("@" + name[2:]) if name.startswith("at") and name[2:].isdigit() else name.replace("lig_", "")
