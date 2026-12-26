"""Round 61 shared code: crop loaders (round 28/30 functions imported), the preregistered staff/bar removal
rule, and the round-45 metric (imported, round-45 calibration constants).  CPU only.  No meanings."""
import importlib.util, json, sys
from pathlib import Path
import numpy as np, cv2

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "results61"; OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(BASE / "tools")); sys.path.insert(0, str(BASE / "scripts45"))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m


EF = _load("eva_font61", BASE / "tools/glyphs/eva_font.py")          # crop_gallows, crop_aligned, clean_patch, _stem_cols
S45 = _load("s451_61", BASE / "scripts45/451_shape_test.py")         # Shape, descriptor, DB, Metric, orient, svg_mask
S27 = S45.S

PAR = json.load(open(BASE / "results45/set_tests.json"))["params"]
METRIC = S45.Metric(PAR["m_hu"], PAR["m_ch"], np.array(PAR["s_k"], np.float32), PAR["m_str"])

EXCL = set("k t p f p_flatbar p_hook p_mixed f_flatbar f_hook t_flatbar t_hook lig_cth lig_ckh lig_cph lig_cfh f57v_l_over_d".split())


def lines22():
    out = {}
    for pg in json.loads((BASE / "results22/transcription_auto.json").read_text())["pages"]:
        for ln in pg["lines"]:
            out[ln["line"]] = (float(ln["cy"]), float(ln["xh"]))
    return out


def masters():
    gt = {g["name"]: g for g in json.load(open(BASE / "results30/v2/glyph_table.json"))["glyphs"]}
    out = []
    for n, g in sorted(gt.items()):
        if g["status"] == "untraced" or n in EXCL: continue
        p = BASE / "results30/v2/glyphs" / (n + ".svg")
        if not p.exists(): continue
        mk = S45.svg_mask(str(p), 300)
        if mk.sum() < 30: continue
        out.append(dict(name=n, status=g["status"], mask=mk))
    return out


class MasterDB:
    """masters in 8 orientations; D8(remainder) -> (n_masters,) min over orientations, argmin orientation."""
    def __init__(self, ms):
        self.names = [m["name"] for m in ms]
        shapes = []
        for m in ms:
            for o in range(8): shapes.append(S27.Shape(S45.orient(m["mask"], o)))
        assert all(s.ok for s in shapes)
        self.db = S45.DB(shapes)

    def d8(self, mask):
        sh = S27.Shape(mask)
        if not sh.ok: return None
        hu, ch, dd = self.db.raw(sh, S45.descriptor(sh))
        D = METRIC.combine(hu, ch, dd)[2].reshape(len(self.names), 8)
        return D.min(1)


def to_bool(canvas):
    return np.asarray(canvas) > 0.5


# ------------------------------------------------------------------ preregistered removal rule
def _bbox(m):
    ys, xs = np.nonzero(m)
    return ys.min(), ys.max(), xs.min(), xs.max()


def half_width(m):
    sk = S27.zhang_suen(m)
    dt = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 3)
    v = dt[sk]
    return float(np.median(v)) if v.size else 1.0


def find_stems(m):
    """-> list of stems dict(a, b, top, bot, w) with x = a + b*y (rows y), in the coordinates of m."""
    r0, r1, c0, c1 = _bbox(m)
    H = r1 - r0 + 1
    w = half_width(m)
    stems = []
    for g0, g1 in EF._stem_cols(m, 0.4):
        if g1 - g0 + 1 > 3 * (2 * w) + 2: continue
        ys, xs = [], []
        for y in range(int(r1 - 0.4 * H), r1 + 1):
            row = m[y]
            seg = np.nonzero(row[max(0, g0 - 1):g1 + 2])[0]
            if not seg.size: continue
            # the ink run in this row that overlaps the group
            x = max(0, g0 - 1) + seg
            lo, hi = x.min(), x.max()
            while lo - 1 >= 0 and row[lo - 1]: lo -= 1
            while hi + 1 < m.shape[1] and row[hi + 1]: hi += 1
            if hi - lo + 1 > 4 * (2 * w) + 2: continue
            ys.append(y); xs.append(0.5 * (lo + hi))
        if len(ys) < 3: continue
        b, a = np.polyfit(ys, xs, 1)
        # trace upward from the bottom
        gap, top, maxgap = 0, r1, max(2, int(0.1 * H))
        for y in range(r1, r0 - 1, -1):
            x = a + b * y
            lo, hi = int(np.floor(x - w - 1)), int(np.ceil(x + w + 1))
            if m[y, max(0, lo):max(0, hi + 1)].any():
                top, gap = y, 0
            else:
                gap += 1
                if gap > maxgap: break
        if r1 - top + 1 >= 0.6 * H:
            stems.append(dict(a=float(a), b=float(b), top=int(top), bot=int(r1), w=w, H=int(H)))
    return stems


def remove(m, stems, keep_bar=False):
    """apply steps 3-5 of the rule; returns remainder mask (same shape) or None if empty."""
    out = m.copy()
    Hh, Ww = m.shape
    X = np.arange(Ww)[None, :]
    Y = np.arange(Hh)[:, None]
    r0, r1, c0, c1 = _bbox(m)
    H = r1 - r0 + 1
    for s in stems:
        line = s["a"] + s["b"] * Y
        band = (np.abs(X - line) <= s["w"] + 1.5) & (Y >= s["top"] - s["w"]) & (Y <= r1)
        out[band] = False
    if not keep_bar and stems:
        ymid = 0.5 * (r0 + r1)
        left = min(stems, key=lambda s: s["a"] + s["b"] * ymid)
        out[X < (left["a"] + left["b"] * Y) - (left["w"] + 1.5)] = False
    n, lab, st, _ = cv2.connectedComponentsWithStats(out.astype(np.uint8), 8)
    keep = np.zeros_like(out)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= 0.005 * H * H: keep |= lab == i
    if keep.sum() < 0.02 * H * H: return None
    return keep


def decompose(m, keep_bar=False):
    """-> (status, remainder, stems)"""
    if m is None or m.sum() < 20: return "no_ink", None, []
    st = find_stems(m)
    if not st: return "no_stem", None, []
    r = remove(m, st, keep_bar=keep_bar)
    if r is None: return "empty", None, st
    return "ok", r, st


def tight(m, pad=3):
    r0, r1, c0, c1 = _bbox(m)
    return np.pad(m[r0:r1 + 1, c0:c1 + 1], pad)
