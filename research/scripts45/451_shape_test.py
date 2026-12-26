#!/usr/bin/env python3
"""Round 45 measurement (see PREREG45_SCRIPT_SHAPES.md). Writes results45/*.json, per-glyph tables and nearest.png.
CPU only.  Usage: python3 scripts45/451_shape_test.py [--quick]  (quick = 200 permutations, for debugging)"""
import csv, glob, json, os, sys, time, unicodedata
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib45 import BASE, D45, load271, raster_svg, svg_wrap
S = load271()
Shape, to_mask, FR, FIT, THR = S.Shape, S.to_mask, S.FR, S.FIT, S.THR
OUT = BASE / "results45"; OUT.mkdir(exist_ok=True)
QUICK = "--quick" in sys.argv
B_PRIMARY = 200 if QUICK else 2000
B_CAL = 100 if QUICK else 500
B_SEC = 100 if QUICK else 400
SEED = 20261121
ORI = ["r0", "r90", "r180", "r270", "m0", "m90", "m180", "m270"]
T0 = time.time()
def log(*a): print("[%5.0fs]" % (time.time() - T0), *a, flush=True)

def orient(mask, o):
    m = mask[:, ::-1] if o >= 4 else mask
    return np.ascontiguousarray(np.rot90(m, o % 4))

def build_shape(mask): return Shape(mask)
def build_all(masks):
    with Pool(15) as p: return p.map(build_shape, masks, chunksize=32)

# --------------------------------------------------------------- descriptor
def descriptor(sh):
    m = sh.mask.astype(np.uint8)
    ncomp = cv2.connectedComponents(m, connectivity=8)[0] - 1
    cs, hier = cv2.findContours(np.pad(m, 1), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    holes = sum(1 for i, c in enumerate(cs) if hier[0][i][3] != -1 and cv2.contourArea(c) >= 3)
    sk = np.zeros((FR, FR), np.uint8); sk[sh.sk[:, 0], sh.sk[:, 1]] = 1
    nb = cv2.filter2D(sk, -1, np.ones((3, 3), np.float32), borderType=cv2.BORDER_CONSTANT) - sk
    ends = int(((sk == 1) & (nb == 1)).sum())
    jn = ((sk == 1) & (nb >= 3)).astype(np.uint8)
    njunc = cv2.connectedComponents(jn, connectivity=8)[0] - 1
    ys, xs = np.where(sh.mask)
    asp = np.log((xs.max() - xs.min() + 1) / (ys.max() - ys.min() + 1))
    return np.array([ncomp, holes, ends, njunc, len(sh.sk) / FIT, asp], np.float32)

class DB:
    """stacked oriented shapes for vectorised distance to one query"""
    def __init__(self, shapes):
        self.n = len(shapes)
        self.hu = np.array([s.hu for s in shapes], np.float32)
        self.dt = np.stack([s.dt for s in shapes]).astype(np.float32)
        lens = np.array([len(s.sk) for s in shapes]); self.lens = lens
        self.starts = np.concatenate([[0], np.cumsum(lens)[:-1]])
        self.sk_all = np.concatenate([s.sk for s in shapes])
        self.desc = np.array([descriptor(s) for s in shapes], np.float32)
    def raw(self, q, qdesc):
        hu = np.abs(self.hu - q.hu).sum(1)
        ab = self.dt[:, q.sk[:, 0], q.sk[:, 1]].mean(1)
        vals = q.dt[self.sk_all[:, 0], self.sk_all[:, 1]]
        ba = np.add.reduceat(vals, self.starts) / self.lens
        ch = 0.5 * (ab + ba) / FR
        return hu, ch, np.abs(self.desc - qdesc)             # (n,), (n,), (n,6)

class Metric:
    def __init__(self, m_hu, m_ch, s_k, m_str): self.m_hu, self.m_ch, self.s_k, self.m_str = m_hu, m_ch, s_k, m_str
    def combine(self, hu, ch, dd):
        dsh = 0.5 * (hu / self.m_hu + ch / self.m_ch); dst = (dd / self.s_k).mean(-1) / self.m_str
        return dsh.astype(np.float32), dst.astype(np.float32), (0.5 * (dsh + dst)).astype(np.float32)

# --------------------------------------------------------------- data loading
def svg_mask(path_or_text, size=300, is_text=False):
    t = path_or_text if is_text else Path(path_or_text).read_text()
    return to_mask(raster_svg(t, size))

def load_queries():
    out = []
    gt = {g["name"]: g for g in json.load(open(BASE / "results30/glyph_table.json"))["glyphs"]}
    for f in sorted(glob.glob(str(BASE / "results30/glyphs/*.svg"))):
        n = Path(f).stem
        if gt.get(n, {}).get("status") == "untraced": continue        # placeholder boxes with the @-code number, not a traced glyph (prereg deviation 5)
        out.append(dict(id="g:" + n, group="glyph", status=gt.get(n, {}).get("status"), kind=gt.get(n, {}).get("kind"), svg=f))
    for f in sorted(glob.glob(str(BASE / "results30/parts/*.svg"))):
        out.append(dict(id="part:" + Path(f).stem, group="part", status="part", kind="part", svg=f))
    qs = []
    for q in out:
        mk = svg_mask(q["svg"], 1000)
        if mk.sum() < 30: continue
        q["mask"] = mk; qs.append(q)
    return qs

def ref_sets():
    """-> dict set_id -> list of dict(key, svg path, meaning, ...)"""
    R = {}
    def add(sid, key, path, **kw): R.setdefault(sid, []).append(dict(key=key, path=str(path), **kw))
    for sid in ["gothic_textura_fonts", "gothic_fraktur_fonts", "cappelli_abbrev_signs", "neumes_square_greciliae", "neumes_adiastematic", "freemasonic_later"]:
        for i in json.load(open(D45 / sid / "index.json")):
            add(sid, i["id"], D45 / i["svg_path"], meaning=i.get("meaning"), name=i["name"], date=i["date"], pre1450=i["pre1450"])
    for p in sorted(glob.glob(str(BASE / "data32/scribal_abbreviation/svg/*.svg")) + glob.glob(str(BASE / "data32/tironian/svg/*.svg"))):
        add("abbrev_unicode", "abbrev_unicode." + Path(p).stem, p, name=Path(p).stem, pre1450="yes")
    for p in sorted(glob.glob(str(BASE / "data32/cistercian/svg/*.svg"))):
        add("cistercian", "cistercian." + Path(p).stem, p, name=Path(p).stem, pre1450="yes")
    mi = {i["id"]: i for i in json.load(open(BASE / "data32/masons_marks/index.json"))["items"]}
    for p in sorted(glob.glob(str(BASE / "data32/masons_marks/svg/*.svg"))):
        i = mi[Path(p).stem]
        add("masons_all", i["id"], p, name=i["id"], place=i["place"], period=i["date"]["text"], pre1450=i["pre1450"])
        if i["pre1450"] == "yes": add("masons_pre1450", i["id"], p, name=i["id"], place=i["place"], period=i["date"]["text"], pre1450="yes")
    gi = json.load(open(BASE / "data32/masons_grids/index.json")); gi = gi["items"] if isinstance(gi, dict) else gi
    for p in sorted(glob.glob(str(BASE / "data32/masons_grids/svg/*.svg"))):
        add("masons_grids", Path(p).stem, p, name=Path(p).stem, place="Rziha Taf. 68 General-Schluessel", period="19th-c. reconstruction", pre1450="unverified")
    hm = {str(m["hudd_no"]): m for m in json.load(open(BASE / "data31/merchant_marks/index.json"))["marks"]}
    for p in sorted(glob.glob(str(BASE / "data31/merchant_marks/marks/*.svg"))):
        m = hm.get(Path(p).stem, {}); pre = str(m.get("pre1450")).lower() in ("true", "yes")
        add("merchants_all", "hudd." + Path(p).stem, p, name="Hudd " + Path(p).stem, period=m.get("date_text"), year=m.get("year"), pre1450="yes" if pre else "unverified")
        if pre: add("merchants_pre1450", "hudd." + Path(p).stem, p, name="Hudd " + Path(p).stem, period=m.get("date_text"), year=m.get("year"), pre1450="yes")
    # derived groups (no new glyphs): abbreviation union, gothic union
    return R

def cistercian99():
    a = open(BASE / "data32/cistercian/svg/9.svg").read(); b = open(BASE / "data32/cistercian/svg/90.svg").read()
    import re
    pa = re.findall(r"<path[^>]*>", a); pb = re.findall(r"<path[^>]*>", b)
    return a.split("<path")[0] + "".join(pa + pb) + "</svg>"

def null_pool():
    P = S.script_pool(cap=36)
    return [dict(key="null:%s:%s" % (p["script"], hex(ord(p["ch"]))), script=p["script"], ch=p["ch"], shape=p["shape"]) for p in P]

def rank_of(x, arr): return int((arr < x).sum()) + 1

# --------------------------------------------------------------- permutation test
def cell_of(sh, edges):
    d = sh.desc if hasattr(sh, "desc") else None
    return None

def perm_test(D, idxR, idxN, cells, B, rng, strat):
    """D: (nQ, nCols) distances; idxR/idxN: column index arrays; cells: per column stratum id (array). strat: bool."""
    Tobs = float(D[:, idxR].min(1).mean())
    pool = np.concatenate([idxR, idxN]); cpool = cells[pool] if strat else np.zeros(len(pool), int)
    groups = {}
    for c in np.unique(cpool): groups[c] = pool[cpool == c]
    need = {c: int(np.isin(groups[c], idxR).sum()) for c in groups}
    Ts = np.empty(B)
    for b in range(B):
        sel = np.concatenate([rng.choice(groups[c], size=need[c], replace=False) for c in groups if need[c] > 0])
        Ts[b] = D[:, sel].min(1).mean()
    return dict(T=Tobs, null_mean=float(Ts.mean()), null_sd=float(Ts.std()), z=float((Tobs - Ts.mean()) / (Ts.std() + 1e-12)),
                ratio=float(Tobs / Ts.mean()), p=float((1 + (Ts <= Tobs).sum()) / (B + 1)), B=B, nR=int(len(idxR)), nN=int(len(idxN)))

def holm(ps):
    order = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0
    for r, i in enumerate(order):
        run = max(run, (m - r) * ps[i]); adj[i] = min(1.0, run)
    return adj

# --------------------------------------------------------------- main
def main():
    rng = np.random.default_rng(SEED)
    Q = load_queries(); log("queries", len(Q), "empty skipped")
    V22 = S.load_voynich(); log("round-22 prototypes", len(V22))
    R = ref_sets(); log({k: len(v) for k, v in R.items()})
    NP = null_pool(); log("null pool", len(NP), "scripts", len({p["script"] for p in NP}))

    # unique glyph entries (key -> path); sets reference keys
    glyphs = {}
    for sid, items in R.items():
        for it in items: glyphs.setdefault(it["key"], it)
    extra = {"est_divide": None}
    # division sign (est) reference drawn from a font
    from fontTools.ttLib import TTFont
    sys.path.insert(0, str(Path(__file__).resolve().parent)); import importlib
    b450 = importlib.import_module("450_build_refsets")
    fp = S.font_for("LiberationSerif-Regular.ttf"); ft = TTFont(fp); div_svg = b450.glyph_svg(ft, ft.getBestCmap()[0xF7])
    glyphs["est_divide"] = dict(key="est_divide", path=None, svg_text=div_svg, name="division sign (est)")
    c99 = cistercian99(); glyphs["cistercian.99"] = dict(key="cistercian.99", path=None, svg_text=c99, name="Cistercian 99 (9+90)")

    # ---- masks for all reference glyphs
    keys = list(glyphs); masks8 = []; gmeta = []
    for k in keys:
        g = glyphs[k]; mk = svg_mask(g["svg_text"] if g.get("path") is None else g["path"], 300, is_text=g.get("path") is None)
        if mk.sum() < 20: continue
        gmeta.append(k)
        for o in range(8): masks8.append(orient(mk, o))
    log("reference glyphs", len(gmeta), "oriented", len(masks8))
    shp = build_all(masks8)
    ok = [s.ok for s in shp]; assert all(ok), "empty shapes"
    # null pool shapes in 8 orientations: need masks; rebuild from rendering (pool has Shape only) -> render again
    npm = []
    spec_pool = S.script_pool  # shapes already built upright; rebuild masks via stored shape.mask (48x48 normalised) rotated
    for p in NP:
        base = p["shape"].mask
        for o in range(8): npm.append(orient(np.pad(base, 0), o))
    nshp = build_all(npm)
    log("shapes built")
    allshapes = shp + nshp
    colkey = [(k, o) for k in gmeta for o in range(8)] + [(p["key"], o) for p in NP for o in range(8)]
    db = DB(allshapes); log("db", db.n)
    nG = len(gmeta); nN = len(NP); gi = {k: i for i, k in enumerate(gmeta)}
    # ---- metric calibration, as round 27: medians over Voynich x Latin/Greek letters
    Lp = S.letter_pool(); Ldb = DB([p["shape"] for p in Lp])
    Qsh = [Shape(q["mask"]) for q in Q]; Qd = [descriptor(s) for s in Qsh]
    hus, chs, dds = [], [], []
    for s, d in zip(Qsh, Qd):
        h, c, dd = Ldb.raw(s, d); hus.append(h); chs.append(c); dds.append(dd)
    hus, chs, dds = np.array(hus), np.array(chs), np.array(dds)
    s_k = np.median(dds.reshape(-1, 6), axis=0); s_k[s_k == 0] = dds.reshape(-1, 6).mean(0)[s_k == 0] + 1e-6
    m_str = float(np.median((dds / s_k).mean(-1)))
    M = Metric(float(np.median(hus)), float(np.median(chs)), s_k.astype(np.float32), m_str)
    log("calibration m_hu %.3f m_ch %.4f m_str %.3f s_k %s" % (M.m_hu, M.m_ch, m_str, np.round(s_k, 3)))

    def dist_rows(shapes):
        Dsh = np.empty((len(shapes), db.n), np.float32); Dst = np.empty_like(Dsh); Dc = np.empty_like(Dsh)
        for i, s in enumerate(shapes):
            hu, ch, dd = db.raw(s, descriptor(s)); Dsh[i], Dst[i], Dc[i] = M.combine(hu, ch, dd)
        return Dsh, Dst, Dc
    DV = dist_rows(Qsh); log("voynich distances", DV[0].shape)
    Q22 = [v["shape"] for v in V22]; DV22 = dist_rows(Q22); log("v22 distances")
    # null pool as queries (combined only, all columns) -- upright query shapes
    Nsh = [p["shape"] for p in NP]
    DN = dist_rows(Nsh)[2]; log("null-as-query distances", DN.shape)

    # reshape to (nQ, nG+nN, 8)
    def split(D):
        D = D.reshape(D.shape[0], nG + nN, 8)
        return D[:, :nG], D[:, nG:]
    def modes(D, which):  # returns upright and eight-orientation arrays, plus argmin orientation for 8
        Dg, Dn = split(D)
        return dict(up=(Dg[:, :, 0], Dn[:, :, 0]), e8=(Dg.min(2), Dn.min(2)), arg8=Dg.argmin(2))
    METRICS = ["shape", "structure", "combined"]
    DVm = {m: modes(DV[i], m) for i, m in enumerate(METRICS)}
    DV22m = {m: modes(DV22[i], m) for i, m in enumerate(METRICS)}
    DNm = modes(DN, "combined")
    # strata: skeleton-length quintiles from the null pool (upright) x hole x junction
    npdesc = np.array([descriptor(s) for s in Nsh])
    edges = np.quantile(npdesc[:, 4], [.2, .4, .6, .8])
    def cell(d): return int(np.digitize(d[4], edges)) * 4 + (1 if d[1] > 0 else 0) * 2 + (1 if d[3] > 0 else 0)
    gdesc = np.array([descriptor(shp[gi[k] * 8]) for k in gmeta])
    cell_g = np.array([cell(d) for d in gdesc]); cell_n = np.array([cell(d) for d in npdesc])
    cells_cols = np.concatenate([cell_g, cell_n])
    qcell = np.array([cell(d) for d in Qd])
    log("cells", len(np.unique(cells_cols)))

    # ---- sets
    sets = {sid: [gi[it["key"]] for it in items if it["key"] in gi] for sid, items in R.items()}
    sets["gothic_all"] = sets["gothic_textura_fonts"] + sets["gothic_fraktur_fonts"]
    sets["abbrev_all"] = sets["cappelli_abbrev_signs"] + sets["abbrev_unicode"]
    ORDER = ["gothic_textura_fonts", "gothic_fraktur_fonts", "gothic_all", "cappelli_abbrev_signs", "abbrev_unicode", "abbrev_all", "neumes_square_greciliae", "neumes_adiastematic",
             "masons_all", "masons_pre1450", "masons_grids", "merchants_all", "merchants_pre1450", "cistercian", "freemasonic_later"]
    MARKISH = {"masons_all", "masons_pre1450", "masons_grids", "merchants_all", "merchants_pre1450", "cistercian", "freemasonic_later"}
    PRIMARY_SETS = ORDER[:]            # 15 tests; gothic_all etc. overlap but are pre-registered
    nullcols = np.arange(nG, nG + nN)
    results = {}
    def run_set(Dd, qlabel, B, modes_, metrics_, sids):
        res = {}
        for sid in sids:
            idxR = np.array(sets[sid])
            for mode in modes_:
                for metric in metrics_:
                    Dg, Dn = Dd[metric][mode]
                    Dfull = np.hstack([Dg, Dn])
                    for strat in (False, True):
                        is_prim = (metric == "combined" and strat and mode == ("e8" if sid in MARKISH else "up"))
                        r = perm_test(Dfull, idxR, nullcols, cells_cols, B if is_prim else B_SEC, rng, strat)
                        res["%s|%s|%s|%s" % (sid, mode, metric, "matched" if strat else "plain")] = r
            log("  set", sid, qlabel)
        return res
    log("running secondary + primary set tests (V30)")
    res30 = run_set(DVm, "V30", B_PRIMARY, ["up", "e8"], METRICS, ORDER)
    # primary family and Holm
    prim_keys = []
    for sid in PRIMARY_SETS:
        mode = "e8" if sid in MARKISH else "up"; prim_keys.append("%s|%s|combined|matched" % (sid, mode))
    ps = np.array([res30[k]["p"] for k in prim_keys]); adj = holm(ps)
    for k, a in zip(prim_keys, adj): res30[k]["primary"] = True; res30[k]["p_holm"] = float(a)
    log("running round-22 prototype robustness (primary combos only)")
    res22 = {}
    for sid in PRIMARY_SETS:
        mode = "e8" if sid in MARKISH else "up"
        Dfull = np.hstack(DV22m["combined"][mode])
        res22["%s|%s|combined|matched" % (sid, mode)] = perm_test(Dfull, np.array(sets[sid]), nullcols, cells_cols, B_PRIMARY, rng, True)
    json.dump(dict(params=dict(B=B_PRIMARY, seed=SEED, m_hu=M.m_hu, m_ch=M.m_ch, m_str=M.m_str, s_k=s_k.tolist(), n_queries=len(Q), n_null=nN, edges=edges.tolist()),
                   sets={k: len(v) for k, v in sets.items()}, V30=res30, V22=res22), open(OUT / "set_tests.json", "w"), indent=1)


    # ---- DEVIATION (exploratory, added after the null-as-set calibration showed the pooled-label null is conservative):
    # coherent null = whole scripts. T_k(X) = mean over 300 random k-subsets of X of mean_v min D; compare R with each of the 37 scripts.
    log("coherent-script null (deviation)")
    def tk(Dm, cols, k, draws=300):
        cols = np.asarray(cols); k = min(k, len(cols)); vals = np.empty(draws)
        for b in range(draws):
            sel = rng.choice(cols, size=k, replace=False); vals[b] = Dm[:, sel].min(1).mean()
        return float(vals.mean())
    coh = {}
    scr_cols = {sc: np.array([nG + i for i, p in enumerate(NP) if p["script"] == sc]) for sc in sorted({p["script"] for p in NP})}
    for sid in ORDER:
        mode = "e8" if sid in MARKISH else "up"; Dfull = np.hstack(DVm["combined"][mode]); k = min(20, len(sets[sid]))
        tR = tk(Dfull, sets[sid], k); ts = np.array([tk(Dfull, c, k) for c in scr_cols.values()])
        coh[sid] = dict(mode=mode, k=k, T_R=tR, scripts_mean=float(ts.mean()), scripts_sd=float(ts.std()), z=float((tR - ts.mean()) / ts.std()), n_scripts_closer_or_equal=int((ts <= tR).sum()), rank_among_38=int((ts < tR).sum()) + 1)
    json.dump(coh, open(OUT / "coherent_null.json", "w"), indent=1); log("coherent done")

    # ---- null-as-set calibration (primary combination, upright and e8 per set kind not applicable: use e8 for masks-like? use both)
    log("null-as-set calibration")
    scripts = sorted({p["script"] for p in NP}); cal = []
    for sc in scripts:
        idxR = np.array([nG + i for i, p in enumerate(NP) if p["script"] == sc]); idxN = np.array([c for c in nullcols if c not in set(idxR)])
        row = dict(script=sc, n=len(idxR))
        for mode in ("up", "e8"):
            Dfull = np.hstack(DVm["combined"][mode])
            row["p_" + mode] = perm_test(Dfull, idxR, idxN, cells_cols, B_CAL, rng, True)["p"]
        cal.append(row)
    fpr = {m: float(np.mean([c["p_" + m] < 0.05 for c in cal])) for m in ("up", "e8")}
    log("calibration FPR", fpr)

    # ---- controls
    log("controls")
    controls = dict(calibration=dict(rows=cal, fpr_p_lt_005=fpr, n_scripts=len(cal)))
    # latin letters as queries
    LET = []
    for fn in ["LiberationSerif-Regular.ttf", "NotoSerif-Regular.ttf", "STIXTwoText-Regular.otf"]:
        fpth = S.font_for(fn)
        if not fpth: continue
        for ch in "abcdefghijklmnopqrstuvwxyz":
            sh = Shape(to_mask(S.render_char(ch, fpth)))
            if sh.ok: LET.append((ch, fn, sh))
    DL = dist_rows([x[2] for x in LET]); DLm = {m: modes(DL[i], m) for i, m in enumerate(METRICS)}
    tex = np.array(sets["gothic_textura_fonts"]); tex_ch = [R["gothic_textura_fonts"][i]["meaning"] for i in range(len(tex))]
    letters_in_tex = {k for k in tex_ch}
    hits = 0; n = 0; chance = []
    Dg = DLm["combined"]["up"][0]
    for qi, (ch, fn, sh) in enumerate(LET):
        j = int(np.argmin(Dg[qi, tex])); n += 1; hits += int(tex_ch[j] == ch)
        chance.append(sum(1 for c in tex_ch if c == ch) / len(tex_ch))
    controls["latin_to_textura_same_letter_top1"] = dict(hits=hits, n=n, rate=hits / n, chance_mean=float(np.mean(chance)))
    controls["latin_to_textura_set_test"] = perm_test(np.hstack(DLm["combined"]["up"]), tex, nullcols, cells_cols, B_PRIMARY, rng, True)
    # fraktur letters (UnifrakturCook, Pirata, Fruktur) -> textura same letter
    fr = [i for i, it in enumerate(R["gothic_fraktur_fonts"])]
    frq = [shp[gi[R["gothic_fraktur_fonts"][i]["key"]] * 8] for i in fr]
    DF = dist_rows(frq); DFg = split(DF[2])[0][:, :, 0]
    hits = 0; chance = []
    for qi, i in enumerate(fr):
        ch = R["gothic_fraktur_fonts"][i]["meaning"]; j = int(np.argmin(DFg[qi, tex])); hits += int(tex_ch[j] == ch)
        chance.append(sum(1 for c in tex_ch if c == ch) / len(tex_ch))
    controls["fraktur_to_textura_same_letter_top1"] = dict(hits=hits, n=len(fr), rate=hits / len(fr), chance_mean=float(np.mean(chance)))
    controls["fraktur_to_textura_set_test"] = perm_test(np.hstack(split(DF[2])[0:2][0:1] + [split(DF[2])[1][:, :, 0]]) if False else np.hstack([DFg, split(DF[2])[1][:, :, 0]]), tex, nullcols, cells_cols, B_PRIMARY, rng, True)
    # p, q, r -> abbreviation signs
    ab = {R["abbrev_unicode"][i]["key"].split(".")[-1]: gi[R["abbrev_unicode"][i]["key"]] for i in range(len(R["abbrev_unicode"]))}
    fam = {"p": ["uA751", "uA753"], "q": ["uA757", "uA759"], "r": ["uA75B", "uA75D"]}
    abc = np.array(list(ab.values())); abn = list(ab.keys()); h = 0; nq = 0; ch_ = 0.0; det = []
    Dga = DLm["combined"]["up"][0]
    for qi, (ch, fn, sh) in enumerate(LET):
        if ch in fam:
            j = int(np.argmin(Dga[qi, abc])); hit = abn[j] in fam[ch]; nq += 1; h += int(hit); ch_ += len(fam[ch]) / len(abn); det.append((ch, fn, abn[j], bool(hit)))
    controls["latin_pqr_to_abbrev_signs"] = dict(hits=h, n=nq, chance_expected_hits=ch_, detail=det)
    # planting (up and e8)
    def planted(sid, mode, n_plant=30):
        pl = rng.choice(len(Qsh), size=min(n_plant, len(Qsh)), replace=False); out = []
        warped = []
        for qi in pl:
            im = Image.fromarray(np.where(Q[qi]["mask"], 0, 255).astype(np.uint8))
            w = im.transform(im.size, Image.AFFINE, (0.9, 0.12, 40, -0.12, 0.9, 30), resample=Image.BILINEAR, fillcolor=255).rotate(6, fillcolor=255)
            sh = Shape(to_mask(np.array(w)))
            if mode == "e8": sh = Shape(orient(sh.mask, 1))   # rotated 90 deg: must be recovered by the orientation search
            warped.append(sh)
        DW = dist_rows(warped)[2]
        Dgw = DW.reshape(DW.shape[0], nG + nN, 8)
        # planted glyph columns: distance from query qi to its own warped copy, taking the oriented min
        selfd = []
        for k, qi in enumerate(pl):
            hu, ch, dd = db.raw(Qsh[qi], Qd[qi])           # not used; compute directly:
            pass
        # build D with extra columns = distance(query, warped copy)
        Dq = DVm["combined"][mode]
        Dfull = np.hstack(Dq)
        extra = np.empty((len(Qsh), len(warped)), np.float32)
        wdb = DB([w for w in warped] if mode != "e8" else [Shape(orient(w.mask, o)) for w in warped for o in range(8)])
        for qi in range(len(Qsh)):
            hu, ch, dd = wdb.raw(Qsh[qi], Qd[qi]); _, _, dc = M.combine(hu, ch, dd)
            extra[qi] = dc if mode != "e8" else dc.reshape(len(warped), 8).min(1)
        D2 = np.hstack([Dfull, extra]); idxR = np.concatenate([np.array(sets[sid]), np.arange(Dfull.shape[1], D2.shape[1])])
        # planted glyphs are given the cell of the query they came from
        cells2 = np.concatenate([cells_cols, qcell[pl]])
        r = perm_test(D2, idxR, nullcols, cells2, B_CAL, rng, True)
        r["n_planted"] = len(warped); return r
    controls["planting"] = {sid + "|" + mode: planted(sid, mode) for sid, mode in [("gothic_textura_fonts", "up"), ("neumes_square_greciliae", "up"), ("masons_all", "e8"), ("merchants_all", "e8"), ("cistercian", "e8")]}
    json.dump(controls, open(OUT / "controls.json", "w"), indent=1)
    log("controls done")

    # ---- per-glyph tables: best mark in masons (all 8 orientations) and chance
    def nulls_best(sid, mode="e8"):
        cols = np.array(sets[sid]); Dn_g = DNm[mode][0][:, cols]; return Dn_g.min(1)       # best distance of each null glyph (as query) to the set
    def per_glyph(sid, mode="e8"):
        cols = np.array(sets[sid]); Dg = DVm["combined"][mode][0][:, cols]; best = Dg.min(1); arg = Dg.argmin(1)
        nb = nulls_best(sid, mode); rows = []
        for qi, q in enumerate(Q):
            same = nb[cell_n == qcell[qi]] if (cell_n == qcell[qi]).sum() >= 15 else nb
            p = float((1 + (same <= best[qi]).sum()) / (1 + len(same)))
            j = cols[arg[qi]]; k = gmeta[j]; it = glyphs[k]
            o = int(DVm["combined"]["arg8"][qi, j]) if mode == "e8" else 0
            rows.append(dict(query=q["id"], status=q["status"], best=k, orientation=ORI[o], D=float(best[qi]), p_chance=p, n_matched_null=int(len(same)),
                             place=it.get("place"), period=it.get("period"), second=gmeta[cols[np.argsort(Dg[qi])[1]]] if len(cols) > 1 else None))
        return rows
    pg = {sid: per_glyph(sid) for sid in ["masons_all", "masons_pre1450", "masons_grids", "merchants_all", "merchants_pre1450"]}
    pg_up = {sid: per_glyph(sid, "up") for sid in ["masons_all", "merchants_all"]}
    cal_p = {}
    for sid in ["masons_all", "merchants_all"]:
        # false-positive calibration: null glyph as query, chance computed against other null glyphs of the same cell
        nb = nulls_best(sid); ps_ = []
        for i in range(nN):
            same = nb[(cell_n == cell_n[i])]; same = same[np.arange(len(nb))[(cell_n == cell_n[i])] != i]
            ps_.append(float((1 + (same <= nb[i]).sum()) / (1 + len(same))))
        cal_p[sid] = float(np.mean(np.array(ps_) < 0.05))
    summ_pg = {sid: dict(n=len(r), n_p_lt_005=int(sum(x["p_chance"] < 0.05 for x in r)), expected_005=0.05 * len(r),
                         null_glyphs_p_lt_005=cal_p.get(sid)) for sid, r in pg.items()}
    json.dump(dict(summary=summ_pg, per_glyph=pg, per_glyph_upright=pg_up), open(OUT / "marks_per_glyph.json", "w"), indent=1)
    for sid in ["masons_all", "merchants_all"]:
        with open(OUT / ("per_glyph_%s.csv" % sid), "w", newline="") as f:
            w = csv.writer(f); w.writerow(["query", "status", "best_mark", "orientation", "D", "p_chance", "place", "period", "second_best"])
            for x in pg[sid]: w.writerow([x["query"], x["status"], x["best"], x["orientation"], round(x["D"], 3), round(x["p_chance"], 4), x["place"], x["period"], x["second"]])
    log("per-glyph done", summ_pg)

    # ---- specific pairings
    qi_of = {q["id"]: i for i, q in enumerate(Q)}
    capt = {it["key"]: it for it in R["cappelli_abbrev_signs"]}
    er_keys = [k for k, it in capt.items() if it.get("meaning") and "er" in it["meaning"].lower().replace("oCR gloss: ".lower(), "")]
    q_keys = [k for k, it in capt.items() if it.get("meaning") and ("qu" in it["meaning"].lower())]
    p_keys = [k for k, it in capt.items() if it.get("meaning") and ("pr" in it["meaning"].lower() or "per" in it["meaning"].lower())]
    GROUPS = {"er_hooks_cappelli": er_keys, "q_forms": q_keys + ["abbrev_unicode.uA757", "abbrev_unicode.uA759"], "p_forms": p_keys + ["abbrev_unicode.uA751", "abbrev_unicode.uA753"]}
    def group_cols(keys): return np.array([gi[k] for k in keys if k in gi])
    PAIRS = [
        ("g:y", "abbrev_unicode.uA770", "up", "y vs ꝰ (-us)"),
        ("part:four_head", "group:q_forms", "up", "EVA 4 head vs q-forms"),
        ("g:p_flatbar", "group:p_forms", "up", "p_flatbar vs p-forms with bars"),
        ("g:k", "group:p_forms", "up", "gallows k vs p-forms"),
        ("g:t", "group:p_forms", "up", "gallows t vs p-forms"),
        ("g:p", "group:p_forms", "up", "gallows p vs p-forms"),
        ("g:f", "group:p_forms", "up", "gallows f vs p-forms"),
        ("g:lig_ckh", "group:p_forms", "up", "ckh vs p-forms"),
        ("g:lig_cth", "group:p_forms", "up", "cth vs p-forms"),
        ("g:plume", "group:er_hooks_cappelli", "up", "plume vs er-hook signs"),
        ("g:lig_sh", "group:er_hooks_cappelli", "up", "sh vs er-hook signs"),
        ("part:plume", "group:er_hooks_cappelli", "up", "plume part vs er-hook signs"),
        ("part:f57v_d_part", "rziha.t58.06", "e8", "f57v d part vs Rziha Taf.58 no.6"),
        ("g:at196", "hudd.211", "e8", "@196 vs Hudd 211"),
        ("g:at132", "hudd.211", "e8", "@132 vs Hudd 211"),
        ("g:f_flatbar", "hudd.161", "e8", "f_flatbar vs Hudd 161"),
        ("g:t_hook", "cistercian.99", "e8", "t_hook vs Cistercian 99"),
        ("g:t_hook", "cistercian.99", "up", "t_hook vs Cistercian 99 (upright)"),
    ]
    SETOF = {"abbrev_unicode.uA770": "abbrev_unicode", "hudd.211": "merchants_all", "hudd.161": "merchants_all", "rziha.t58.06": "masons_all", "cistercian.99": "cistercian"}
    # cistercian.99 and est_divide are extra glyphs; their set for ranking is cistercian (+99)
    sets_cist99 = np.array(sets["cistercian"] + [gi["cistercian.99"]])
    pair_rows = []
    for qid, tgt, mode, label in PAIRS:
        if qid not in qi_of: pair_rows.append(dict(label=label, error="query missing: " + qid)); continue
        qi = qi_of[qid]; Dg = DVm["combined"][mode][0]; Dn = DNm[mode][0]
        if tgt.startswith("group:"):
            cols = group_cols(GROUPS[tgt[6:]]); setcols = cols; tname = tgt
        else:
            cols = np.array([gi[tgt]]); setcols = sets_cist99 if tgt == "cistercian.99" else np.array(sets[SETOF[tgt]]); tname = tgt
        d_t = float(Dg[qi, cols].min()); d_row = Dg[qi, setcols]
        rank = rank_of(d_t, d_row)
        same = (cell_n == qcell[qi]); nsame = Dn[:, cols].min(1)[same] if same.sum() >= 15 else Dn[:, cols].min(1)
        p_pair = float((1 + (nsame <= d_t).sum()) / (1 + len(nsame)))
        nbest = Dn[:, setcols].min(1); nbest = nbest[same] if same.sum() >= 15 else nbest
        best = float(d_row.min()); p_best = float((1 + (nbest <= best).sum()) / (1 + len(nbest)))
        pair_rows.append(dict(label=label, query=qid, target=tname, mode=mode, D_target=d_t, rank_of_target_in_set=rank, set_size=int(len(setcols)), D_best_in_set=best,
                              best_in_set=gmeta[setcols[int(np.argmin(d_row))]], p_pair_chance=p_pair, p_best_of_set_chance=p_best, n_matched_null=int(len(nsame)),
                              verdict="closer than null (p<0.05)" if p_pair < 0.05 else "not closer than null", group_members=[gmeta[c] for c in cols][:12]))
    # reverse: est divide as query vs voynich glyphs (as references)
    jd = gi["est_divide"]; ddiv = np.array([DVm["combined"]["up"][0][i, jd] for i in range(len(Q))]); nd = DNm["up"][0][:, jd]
    # for est: distance of Voynich queries to the divide sign (upright), versus null glyphs to the divide sign
    qbest = int(np.argmin(ddiv)); same = nd[cell_n == qcell[qbest]] if (cell_n == qcell[qbest]).sum() >= 15 else nd
    pair_rows.append(dict(label="÷ (est) vs Voynich glyphs", query="est_divide (reference)", nearest_voynich=Q[qbest]["id"], D=float(ddiv[qbest]), rank_nearest=1,
                          p_pair_chance=float((1 + (same <= ddiv[qbest]).sum()) / (1 + len(same))), n_matched_null=int(len(same)),
                          top5=[(Q[i]["id"], float(ddiv[i])) for i in np.argsort(ddiv)[:5]],
                          verdict="closer than null (p<0.05)" if (1 + (same <= ddiv[qbest]).sum()) / (1 + len(same)) < 0.05 else "not closer than null"))
    json.dump(dict(pairs=pair_rows, groups={k: v for k, v in GROUPS.items()}, n_pairs=len(pair_rows)), open(OUT / "pairs.json", "w"), indent=1, ensure_ascii=False)
    log("pairs done")

    # ---- ascender/descender descriptive table
    asc = {}
    gtab = {g["name"]: g for g in json.load(open(BASE / "results30/glyph_table.json"))["glyphs"]}
    z = 1000 / 3100; basey = 2500 * z; xh = 400 * z
    vrows = []
    for q in Q:
        if q["group"] != "glyph" or gtab.get(q["id"][2:], {}).get("kind") != "base": continue
        ys = np.where(q["mask"].any(1))[0]; vrows.append((ys.min() < basey - 1.9 * xh, ys.max() > basey + 0.25 * xh))
    asc["voynich_base_glyphs"] = dict(n=len(vrows), ascender=float(np.mean([a for a, d in vrows])), descender=float(np.mean([d for a, d in vrows])))
    grows = []
    for fid, (sid, path, disp, note) in b450.FONTS.items():
        if sid != "gothic_textura_fonts": continue
        ft2 = TTFont(b450.CACHE / (fid + ".ttf")); gs = ft2.getGlyphSet(); cm = ft2.getBestCmap(); from fontTools.pens.boundsPen import BoundsPen
        def bnd(ch):
            bp = BoundsPen(gs); gs[cm[ord(ch)]].draw(bp); return bp.bounds
        xh2 = bnd("x")[3]
        for ch in "abcdefghijklmnopqrstuvwxyz":
            b_ = bnd(ch)
            if b_: grows.append((b_[3] > 1.45 * xh2, b_[1] < -0.25 * xh2))
    asc["gothic_textura_latin_lowercase"] = dict(n=len(grows), ascender=float(np.mean([a for a, d in grows])), descender=float(np.mean([d for a, d in grows])))
    json.dump(asc, open(OUT / "asc_desc.json", "w"), indent=1)

    # ---- nearest contact sheet (V30 glyphs/parts): best per family, 8-orientation for marks
    families = [("gothic", ["gothic_all"], "up"), ("abbrev", ["abbrev_all"], "up"), ("neume", ["neumes_square_greciliae", "neumes_adiastematic"], "up"),
                ("masons", ["masons_all"], "e8"), ("merchants", ["merchants_all"], "e8")]
    def tile(mask, size=54):
        ys, xs = np.where(mask)
        a = mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; h, w = a.shape; s = (size - 6) / max(h, w)
        img = cv2.resize(a.astype(np.uint8) * 255, (max(1, round(w * s)), max(1, round(h * s))), interpolation=cv2.INTER_AREA)
        c = np.full((size, size), 255, np.uint8); y0, x0 = (size - img.shape[0]) // 2, (size - img.shape[1]) // 2
        c[y0:y0 + img.shape[0], x0:x0 + img.shape[1]] = 255 - img; return c
    cols_f = {}
    for name, sl, mode in families:
        cols_f[name] = np.concatenate([np.array(sets[s]) for s in sl])
    rowh = 58; W = 100 + 6 * 118 + 10; H = 60 + len(Q) * rowh
    im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
    fnt = ImageFont.truetype(S.font_for("NotoSans-Regular.ttf"), 10)
    d.text((6, 4), "Round 45: nearest reference glyph per family (combined D: 1.0 = typical random Voynich-letter pair; lower = closer). Marks columns use the best of 8 orientations (shown as matched).", font=fnt, fill="black")
    d.text((6, 18), "Descriptive contact sheet. Per-family set-level verdicts are in REPORT45; a near neighbour here is not a match unless the set-level test says so.", font=fnt, fill="#444")
    for k, nm in enumerate(["Voynich"] + [f[0] for f in families]): d.text((100 + (k - 1) * 118 if k else 6, 40), nm, font=fnt, fill="#7a1f1f")
    for qi, q in enumerate(Q):
        y = 56 + qi * rowh
        im.paste(Image.fromarray(tile(q["mask"])).convert("RGB"), (6, y)); d.text((62, y + 4), q["id"][:12], font=fnt, fill="#7a1f1f"); d.text((62, y + 16), str(q["status"])[:8], font=fnt, fill="#888")
        for k, (name, sl, mode) in enumerate(families):
            cols = cols_f[name]; Dg = DVm["combined"][mode][0][qi, cols]; j = int(np.argmin(Dg)); gcol = cols[j]; key = gmeta[gcol]
            o = int(DVm["combined"]["arg8"][qi, gcol]) if mode == "e8" else 0
            mk = shp[gcol * 8 + o].mask
            x = 100 + k * 118
            im.paste(Image.fromarray(tile(mk)).convert("RGB"), (x, y)); d.text((x + 56, y + 4), "D %.2f" % Dg[j], font=fnt, fill="black"); d.text((x + 56, y + 16), key.split(".")[-1][:9], font=fnt, fill="#1f3a7a")
            if mode == "e8": d.text((x + 56, y + 28), ORI[o], font=fnt, fill="#888")
    im.save(OUT / "nearest.png")
    log("done")

if __name__ == "__main__":
    main()
