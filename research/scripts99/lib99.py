"""Round 99 shared code: Voynich query shapes, alchemical reference sets, null letters, query-side transforms.

Metric: round-45 combined distance (scripts45/451_shape_test.py), constants from scripts92/lib92.metric().
Transforms (mirror x 5-degree rotations, 144) are applied to the QUERY only; references and null letters stay upright,
so every reference faces the same 144 versions of a query (PREREG99).  Shapes only; no meaning is assigned to any glyph.
"""
import json, os, re, sys
from pathlib import Path
import numpy as np, cv2

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts92"))
import lib92 as L92                                   # noqa: E402  (loads 451_shape_test, pair_hudd, 271_shape_sheet)
T, S, PH, Shape = L92.T, L92.S, L92.PH, L92.Shape
OUT = BASE / "results99"; OUT.mkdir(exist_ok=True)
D99 = BASE / "data99" / "alchemical_dated"
TRANSFORMS, NT, ALLOWED = L92.TRANSFORMS, L92.NT, L92.ALLOWED
UPRIGHT = np.array([(m == 0) and (min(a, 360 - a) <= 10) for m, a in TRANSFORMS])   # slant only, no mirror
SEED = 99

CORE = ["a", "c", "d", "e", "f", "g", "h", "i", "k", "l", "m", "n", "o", "p", "q", "r", "s", "t", "v", "x", "y",
        "lig_ch", "lig_sh", "lig_cth", "lig_ckh", "lig_cph", "lig_cfh"]
METAL_PLANETS = {"u2609": "Sun (gold)", "u263D": "Moon (silver)", "u2640": "Venus (copper)", "u2642": "Mars (iron)",
                 "u2643": "Jupiter (tin)", "u2644": "Saturn (lead)", "u263F": "Mercury (quicksilver)"}


# ------------------------------------------------------------------ queries
def _frame_mask(name):
    return T.svg_mask(L92.V2 / "glyphs" / (name + ".svg"), 1000)


def _cols(m):
    xs = np.nonzero(m.any(0))[0]; return m[:, xs.min():xs.max() + 1]


def row_of(names, gap_of=None, gap=0.15):
    """v2 masters side by side in their common frame (ink columns only); gap = `gap` x the width of glyph `gap_of`."""
    ms = [_cols(_frame_mask(n)) for n in names]
    ref = ms[names.index(gap_of)] if gap_of else ms[-1]
    g = np.zeros((ms[0].shape[0], max(1, int(round(gap * ref.shape[1])))), bool)
    out = []
    for i, m in enumerate(ms):
        out.append(m)
        if i < len(ms) - 1: out.append(g)
    return np.hstack(out)


def split_openers():
    """exploratory GUM case (PREREG99 2b): whole split-bench openers cut from the page images + the @132+s+@133 composite."""
    idx = json.load(open(BASE / "data99/split_openers/index.json"))["items"]
    out = []
    for i in idx:
        g = cv2.imread(str(BASE / "data99/split_openers/png" / (i["id"] + ".png")), 0)
        out.append(dict(id="split:" + i["locus"], name="split opener " + i["locus"], quality=i["quality"], group="split", mask=g < 128))
    out.append(dict(id="split:composite_132_s_133", name="@132 + s + @133 (v2 at132, s, at196)", quality="composite", group="split",
                    mask=row_of(["at132", "s", "at196"], gap_of="s")))
    return out


def qo_mask():
    """v2 q and o masters side by side in their common frame: q ink columns, gap 0.15 x o width, o ink columns."""
    q, o = _frame_mask("q"), _frame_mask("o")
    def cols(m):
        xs = np.nonzero(m.any(0))[0]; return m[:, xs.min():xs.max() + 1]
    qc, oc = cols(q), cols(o)
    gap = np.zeros((q.shape[0], max(1, int(round(0.15 * oc.shape[1])))), bool)
    return np.hstack([qc, gap, oc])


def masters():
    """-> (core list, extended list) of dict(id, name, group, mask). Core = 27 round-92 glyphs + qo unit."""
    allm = L92.voynich_masters()
    by = {m["name"]: m for m in allm}
    core = [dict(id="m:" + n, name=L92.label(n), group="masters", status=by[n]["status"], mask=by[n]["mask"]) for n in CORE if n in by]
    core.append(dict(id="m:qo", name="qo", group="masters", status="composite (q + o masters)", mask=qo_mask()))
    ext = [dict(id="x:" + m["name"], name=L92.label(m["name"]), group="extended", status=m["status"], mask=m["mask"]) for m in allm]
    ext.append(dict(id="x:qo", name="qo", group="extended", status="composite (q + o masters)", mask=qo_mask()))
    return core, ext


def ring_signs():
    z = np.load(BASE / "results26/f57v_symbols/crops.npz")
    seq = json.load(open(BASE / "results26/f57v_symbols/positions.json"))["seq"]
    out = []
    for r in range(1, 5):
        for i, code in enumerate(seq):
            k = "f57v.3|r%d|%d|m" % (r, i)
            if k not in z: continue
            m = z[k] > 0
            if m.sum() < 10: continue
            out.append(dict(id="ring:r%d:p%02d" % (r, i + 1), name="ring %s (pos %d, rep %d)" % (code, i + 1, r), code=code,
                            position=i + 1, repeat=r, group="ring", mask=m))
    return out


def f1r_red():
    out = []
    for oid, nm in (("f1r_02", "f1r red V (curled arms)"), ("f1r_04", "f1r red V (pointed arms)"), ("f1r_03", "f1r red wavy stroke")):
        out.append(dict(id="f1r:" + oid, name=nm, group="f1r_red", mask=T.svg_mask(BASE / "data56/objects/svg" / (oid + ".svg"), 1000)))
    return out


def latin_lower():
    fp = S.font_for("NotoSans-Regular.ttf")
    return [dict(id="latin:" + c, name=c, group="latin_neg", mask=S.to_mask(S.render_char(c, fp))) for c in "abcdefghijklmnopqrstuvwxyz"]


# ------------------------------------------------------------------ references
def unicode_set():
    items = []
    idx = json.load(open(BASE / "data32/alchemical/index.json")); idx = idx if isinstance(idx, list) else idx["items"]
    for i in idx:
        cp = i["id"].split(".")[-1]
        items.append(dict(key="U:" + cp, set="U", sign=i["meaning"], name=i["name"], cp=cp,
                          svg=str(BASE / "data32/alchemical/svg" / (cp + ".svg"))))
    for cp, nm in METAL_PLANETS.items():
        items.append(dict(key="U:" + cp, set="U", sign=nm, name=nm, cp=cp, svg=str(BASE / "data32/planetary_zodiac/svg" / (cp + ".svg"))))
    return items


def dated_sets():
    idx = json.load(open(D99 / "index.json")); idx = idx if isinstance(idx, list) else idx["items"]
    out = []
    for i in idx:
        if re.match(r"^a\d+_", i["id"]): continue      # Berthelot's apparatus FIGURES (drawings of stills), not signs (PREREG99)
        p = str(i.get("pre1450")).lower()
        s = "Dpre" if p == "yes" else ("Dlater" if p == "no" else "Dpartly")
        out.append(dict(key="%s:%s" % (s, i["id"]), set=s, sign=i.get("sign"), name="%s (%s, %s)" % (i.get("sign"), i.get("manuscript_or_print", ""), i.get("date_text", "")),
                        svg=str(D99 / "svg" / (i["id"] + ".svg")), png=str(D99 / "png" / (i["id"] + ".png")), id=i["id"]))
    return out


def ref_mask(item):
    if item.get("png") and Path(item["png"]).exists():
        g = cv2.imread(item["png"], 0); return g < 128
    return T.svg_mask(item["svg"], 300)


def null_letters(cap=36):
    """round-27/45 null pool as upright masks (lib92.null_scripts, rotation sources -> identity transform)."""
    ns = L92.null_scripts(cap)
    out = []
    for sc, (names, srcs) in ns.items():
        for n, s in zip(names, srcs):
            out.append(dict(key="N:%s:%s" % (sc, n.split()[-1]), set="N", script=sc, sign=n, name=n, mask=L92.transform(s, 0)))
    return out


# ------------------------------------------------------------------ shapes
def ref_shapes(mask, fast):
    sh = Shape(mask)
    if fast and sh.ok:
        f = Shape(PH.fasthand(sh.mask))
        if f.ok: return f
    return sh


def query_src(mask, fast):
    return L92.fast_src(mask) if fast else L92.prep(mask)


def warp_rotate(mask, rng, pen=True):
    """PC1/PC2/PC3 derived copy: round-45 warp (scale 0.9, shear 0.12, rotate 6), then a random rotation 0-355 and
    a mirror with probability 0.5, then (pen=True) the fast-hand pen.  -> (mask, angle, mirror)."""
    src = L92.prep(mask)
    h, w = src.shape; c = (w / 2, h / 2)
    A = np.array([[0.9, 0.12, 0], [-0.12, 0.9, 0]], np.float32)
    A[:, 2] = np.array(c) - A[:, :2] @ np.array(c)
    img = cv2.warpAffine(src, A, (w, h), flags=cv2.INTER_LINEAR, borderValue=0)
    img = cv2.warpAffine(img, cv2.getRotationMatrix2D(c, 6, 1.0), (w, h), flags=cv2.INTER_LINEAR, borderValue=0)
    mir = int(rng.random() < 0.5); ang = int(rng.integers(0, 72)) * 5 + int(rng.integers(0, 5))
    if mir: img = img[:, ::-1]
    img = cv2.warpAffine(np.ascontiguousarray(img), cv2.getRotationMatrix2D(c, ang, 1.0), (w, h), flags=cv2.INTER_LINEAR, borderValue=0) > 110
    if pen:
        sh = Shape(img)
        if sh.ok:
            f = PH.fasthand(sh.mask)
            if f.sum() > 5: img = f
    return img, ang, mir


def descriptor(sh): return T.descriptor(sh)


def holm(ps):
    ps = np.asarray(ps, float); order = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0
    for r, i in enumerate(order):
        run = max(run, (m - r) * ps[i]); adj[i] = min(1.0, run)
    return adj
