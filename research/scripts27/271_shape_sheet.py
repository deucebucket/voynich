#!/usr/bin/env python3
"""Round 27, step 1: descriptive shape sheet, Voynich glyph classes vs collected numeral glyphs.

Inputs : results22/prototypes/c000..c119.png (56x56 grey, ink dark), results22/agreement.json (class -> EVA label),
         data27/glyphs/index.json (+ PNGs) from 270_numeral_systems.py, data10/corpora10b.json (i-run counts).
Outputs: results27/numeral_vs_voynich.png (contact sheet), results27/numeral_vs_voynich.json.
Metric : both glyphs -> ink mask -> bbox crop -> aspect-preserving fit into 40 px, centred in a 48 px frame.
         D_hu    = L1 distance of signed-log10 Hu moments 1-6.
         D_chfr  = symmetric mean chamfer distance between Zhang-Suen skeletons (px of the 48 px frame / 48).
         D       = 0.5 * (D_hu / m_hu + D_chfr / m_ch), m_* = median of the same component over Voynich-vs-LETTER pairs,
                   so D = 1 is a typical random Latin/Greek letter pair and lower is more similar.
Null   : letters (Latin + Greek, upper and lower, in 6 fonts) split into pseudo-systems of the same sizes as the real
         numeral systems; the same top-3-systems statistic; 30 seeds.
Controls: (a) digits 0-9 in two fonts: top-1 retrieval; (b) each Voynich prototype warped (rotate 6 deg, scale 0.9, shear) and
         added as an extra glyph: self top-1 retrieval.
Describes only. No claim about meaning.  CPU only.
"""
import glob, json, os, sys, unicodedata
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts27"))
OUT = BASE / "results27"; OUT.mkdir(exist_ok=True)
D27 = BASE / "data27"
FR = 48; FIT = 40; THR = 170; N_SEEDS = 30; SEED0 = 20261121

# ------------------------------------------------------------------ shape features
def to_mask(arr):
    return (np.asarray(arr) < THR)

def normalise(mask):
    ys, xs = np.where(mask)
    if len(ys) == 0: return None
    m = mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.uint8) * 255
    h, w = m.shape; s = FIT / max(h, w)
    nh, nw = max(1, round(h * s)), max(1, round(w * s))
    r = cv2.resize(m, (nw, nh), interpolation=cv2.INTER_AREA) > 90
    out = np.zeros((FR, FR), bool)
    y0, x0 = (FR - nh) // 2, (FR - nw) // 2
    out[y0:y0 + nh, x0:x0 + nw] = r
    return out

def zhang_suen(img):
    img = img.astype(np.uint8).copy()
    changed = True
    while changed:
        changed = False
        for step in (0, 1):
            P = np.pad(img, 1)
            p2, p3, p4, p5, p6, p7, p8, p9 = (P[:-2, 1:-1], P[:-2, 2:], P[1:-1, 2:], P[2:, 2:], P[2:, 1:-1], P[2:, :-2], P[1:-1, :-2], P[:-2, :-2])
            nb = [p2, p3, p4, p5, p6, p7, p8, p9]
            B = sum(nb)
            seq = nb + [p2]
            A = sum(((seq[i] == 0) & (seq[i + 1] == 1)).astype(np.uint8) for i in range(8))
            if step == 0: c = (p2 * p4 * p6 == 0) & (p4 * p6 * p8 == 0)
            else: c = (p2 * p4 * p8 == 0) & (p2 * p6 * p8 == 0)
            rm = (img == 1) & (B >= 2) & (B <= 6) & (A == 1) & c
            if rm.any(): img[rm] = 0; changed = True
    return img.astype(bool)

class Shape:
    def __init__(self, mask):
        self.mask = normalise(mask)
        self.ok = self.mask is not None
        if not self.ok: return
        sk = zhang_suen(self.mask)
        if sk.sum() == 0: sk = self.mask
        self.sk = np.argwhere(sk)
        self.dt = cv2.distanceTransform((~sk).astype(np.uint8), cv2.DIST_L2, 3)
        hu = cv2.HuMoments(cv2.moments(self.mask.astype(np.uint8), binaryImage=True)).flatten()[:6]
        self.hu = -np.sign(hu) * np.log10(np.abs(hu) + 1e-30)

def pair_components(A, B):
    d_hu = np.abs(A.hu - B.hu).sum()
    ab = B.dt[A.sk[:, 0], A.sk[:, 1]].mean(); ba = A.dt[B.sk[:, 0], B.sk[:, 1]].mean()
    return d_hu, 0.5 * (ab + ba) / FR

def matrix(rows, cols):
    H = np.zeros((len(rows), len(cols))); C = np.zeros_like(H)
    for i, a in enumerate(rows):
        for j, b in enumerate(cols):
            H[i, j], C[i, j] = pair_components(a, b)
    return H, C

# ------------------------------------------------------------------ data
def load_voynich():
    ag = json.load(open(BASE / "results22/agreement.json"))["classes"]
    gl = {c["id"]: c for c in json.load(open(BASE / "results22/glyphs.json"))["classes"]}
    ids = sorted(gl); out = []
    for cid in ids:
        arr = np.array(Image.open(BASE / "results22/prototypes" / (cid + ".png")).convert("L"))
        out.append(dict(id=cid, n=gl[cid]["n"], eva=ag.get(cid, {}).get("label", "?"), eva_share=ag.get(cid, {}).get("share"),
                        arr=arr, shape=Shape(to_mask(arr))))
    return out

def load_numerals():
    idx = json.load(open(D27 / "glyphs/index.json"))
    cat = {s["id"]: s for s in json.load(open(D27 / "numeral_systems.json"))["systems"]}
    out = []
    for g in idx:
        if g["codepoints"] and len(g["codepoints"].split()) > 1: continue          # strings of signs, not primitives
        if g["system"] == "aztec_nahuatl" and g["label"] in {"2", "3", "4", "5"}: continue
        arr = np.array(Image.open(D27 / g["file"]).convert("L"))
        out.append(dict(system=g["system"], label=g["label"], schematic=("schematic" in g["note"]), arr=arr,
                        shape=Shape(to_mask(arr)), file=g["file"], name=cat[g["system"]]["name"]))
    return [o for o in out if o["shape"].ok]

def font_for(name_frag):
    for f in glob.glob("/usr/share/fonts/**/*", recursive=True):
        if os.path.basename(f) == name_frag: return f
    return None

LETTER_FONTS = ["NotoSans-Regular.ttf", "NotoSerif-Regular.ttf", "LiberationSerif-Regular.ttf", "LiberationSans-Regular.ttf",
                "DroidSans.ttf", "STIXTwoText-Regular.otf"]

def render_char(ch, fpath, size=120):
    f = ImageFont.truetype(fpath, size)
    im = Image.new("L", (size * 3, size * 3), 255)
    ImageDraw.Draw(im).text((size, size // 2), ch, font=f, fill=0)
    a = np.array(im); return a

SIMPLE_EXTRA = list("|I.-=/\\+x:ol") + ["\u00b7", "\u2014", "\u2022"]

def letter_pool(extra=False):
    chars = (SIMPLE_EXTRA if extra else []) + [chr(c) for c in list(range(0x41, 0x5B)) + list(range(0x61, 0x7B)) + list(range(0x391, 0x3AA)) + list(range(0x3B1, 0x3CA))
             if c != 0x3A2 and c != 0x3C2]
    pool = []
    for fn in LETTER_FONTS:
        fp = font_for(fn)
        if not fp: continue
        for ch in chars:
            sh = Shape(to_mask(render_char(ch, fp)))
            if sh.ok: pool.append(dict(ch=ch, font=fn, shape=sh))
    return pool

SCRIPT_RANGES = {  # non-numeral letters of many scripts (diversity-matched null); first 36 code points that a free font covers
    "devanagari": (0x915, 0x939), "bengali": (0x995, 0x9B9), "tamil": (0xB95, 0xBB9), "telugu": (0xC15, 0xC39), "kannada": (0xC95, 0xCB9),
    "malayalam": (0xD15, 0xD39), "gujarati": (0xA95, 0xAB9), "gurmukhi": (0xA15, 0xA39), "sinhala": (0xD9A, 0xDC6), "thai": (0xE01, 0xE2E),
    "lao": (0xE81, 0xEAE), "khmer": (0x1780, 0x17A2), "tibetan": (0xF40, 0xF6C), "myanmar": (0x1000, 0x1021), "ethiopic": (0x1200, 0x1248),
    "georgian": (0x10D0, 0x10F0), "armenian": (0x531, 0x556), "hebrew": (0x5D0, 0x5EA), "arabic": (0x627, 0x64A), "syriac": (0x710, 0x72C),
    "gothic": (0x10330, 0x1034A), "glagolitic": (0x2C00, 0x2C2E), "coptic": (0x2C80, 0x2CB0), "cyrillic": (0x410, 0x44F), "cherokee": (0x13A0, 0x13C0),
    "canadian": (0x1401, 0x1420), "runic": (0x16A0, 0x16C0), "ogham": (0x1681, 0x1695), "egyptian": (0x13000, 0x13030), "cuneiform": (0x12000, 0x12030),
    "linearb": (0x10000, 0x10030), "phoenician": (0x10900, 0x10915), "mongolian": (0x1820, 0x1842), "katakana": (0x30A1, 0x30C0), "hiragana": (0x3041, 0x3060),
    "kharoshthi": (0x10A00, 0x10A20), "brahmi": (0x11005, 0x11030),
}

def script_pool(cap=36):
    import importlib.util
    spec = importlib.util.spec_from_file_location("n270", BASE / "scripts27/270_numeral_systems.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    m.FONTS = m.font_files()
    out = []
    for sc, (a, b) in SCRIPT_RANGES.items():
        n = 0
        for cp in range(a, b + 1):
            ch = chr(cp)
            if unicodedata.category(ch).startswith(("M", "C", "Z")) or unicodedata.name(ch, "").find("DIGIT") >= 0 or "NUMBER" in unicodedata.name(ch, "") or "NUMERAL" in unicodedata.name(ch, ""): continue
            path, _ = m.find_font(ch, "CJK" if sc in ("katakana", "hiragana") else None)
            if not path: continue
            im = m.render_text(ch, path)
            if im is None: continue
            sh = Shape(to_mask(np.array(im)))
            if sh.ok: out.append(dict(ch=ch, script=sc, shape=sh)); n += 1
            if n >= cap: break
    return out

# ------------------------------------------------------------------ main
def top3_systems(D, sys_of, k=3):
    """D: (n_voy, n_glyphs); sys_of: list of system ids. Per voynich row: best glyph per system, then k best systems."""
    sysu = sorted(set(sys_of)); cols = {s: [j for j, t in enumerate(sys_of) if t == s] for s in sysu}
    res = []
    for i in range(D.shape[0]):
        best = sorted(((D[i, cols[s]].min(), s, cols[s][int(np.argmin(D[i, cols[s]]))]) for s in sysu))[:k]
        res.append(best)
    return res

def main():
    V = load_voynich(); N = load_numerals(); P = letter_pool()
    print("voynich", len(V), "numeral glyphs", len(N), "letter pool", len(P), flush=True)
    Hn, Cn = matrix([v["shape"] for v in V], [n["shape"] for n in N])
    Hl, Cl = matrix([v["shape"] for v in V], [p["shape"] for p in P])
    m_hu, m_ch = float(np.median(Hl)), float(np.median(Cl))
    Dn = 0.5 * (Hn / m_hu + Cn / m_ch); Dl = 0.5 * (Hl / m_hu + Cl / m_ch)
    sys_of = [n["system"] for n in N]
    top = top3_systems(Dn, sys_of)
    stat_num = np.array([np.mean([b[0] for b in t]) for t in top])
    # null: pseudo-systems with the same sizes as the real systems
    sizes = [sum(1 for s in sys_of if s == u) for u in sorted(set(sys_of))]
    nulls = np.zeros((N_SEEDS, len(V))); null_best1 = np.zeros((N_SEEDS, len(V)))
    for s in range(N_SEEDS):
        rng = np.random.default_rng(SEED0 + s)
        perm = rng.permutation(len(P))[:sum(sizes)]
        lab = np.repeat(np.arange(len(sizes)), sizes)
        sub = Dl[:, perm]
        sysl = [int(x) for x in lab]
        t = top3_systems(sub, sysl)
        nulls[s] = [np.mean([b[0] for b in tt]) for tt in t]
        null_best1[s] = [tt[0][0] for tt in t]
    # complexity-matched null: each numeral glyph is replaced by a pool glyph (letters + a few simple typographic signs)
    # drawn from the same skeleton-length bin, keeping the numeral systems' sizes.  Bins: 6 quantiles of the numeral set.
    PX = P + letter_pool(extra=True)[: 0]
    PE = [p for p in letter_pool(extra=True) if p["ch"] in SIMPLE_EXTRA]
    PA = P + PE
    HlA, ClA = matrix([v["shape"] for v in V], [p["shape"] for p in PE])
    DlE = 0.5 * (HlA / m_hu + ClA / m_ch)
    DlAll = np.hstack([Dl, DlE])
    nl = np.array([len(n["shape"].sk) for n in N]); pl = np.array([len(p["shape"].sk) for p in PA])
    edges = np.quantile(nl, np.linspace(0, 1, 7)[1:-1])
    nb_ = np.digitize(nl, edges); pb_ = np.digitize(pl, edges)
    mnulls = np.zeros((N_SEEDS, len(V)))
    for s in range(N_SEEDS):
        rng = np.random.default_rng(SEED0 + 1000 + s)
        pick = []
        for b in nb_:
            cand = np.where(pb_ == b)[0]
            if len(cand) == 0: cand = np.argsort(np.abs(pb_ - b))[:20]
            pick.append(int(rng.choice(cand)))
        t = top3_systems(DlAll[:, pick], sys_of)
        mnulls[s] = [np.mean([b[0] for b in tt]) for tt in t]
    mseed = mnulls.mean(1)
    # null C: letters of 36 other scripts (no numeral function), diversity-matched; plain and complexity-matched
    S = script_pool()
    HsC, CsC = matrix([v["shape"] for v in V], [p["shape"] for p in S]); DlS = 0.5 * (HsC / m_hu + CsC / m_ch)
    sl = np.array([len(p["shape"].sk) for p in S]); sb_ = np.digitize(sl, edges)
    cn = np.zeros((N_SEEDS, len(V))); cm = np.zeros((N_SEEDS, len(V)))
    for s in range(N_SEEDS):
        rng = np.random.default_rng(SEED0 + 2000 + s)
        pick = [int(x) for x in rng.choice(len(S), size=len(N), replace=len(S) < len(N))]
        cn[s] = [np.mean([b[0] for b in tt]) for tt in top3_systems(DlS[:, pick], sys_of)]
        pick = []
        for b in nb_:
            cand = np.where(sb_ == b)[0]
            if len(cand) == 0: cand = np.argsort(np.abs(sb_ - b))[:20]
            pick.append(int(rng.choice(cand)))
        cm[s] = [np.mean([b[0] for b in tt]) for tt in top3_systems(DlS[:, pick], sys_of)]
    glyph_mean_null = nulls.mean(0); glyph_sd_null = nulls.std(0)
    seed_means = nulls.mean(1)
    real_mean = float(stat_num.mean())
    summ = dict(real_mean_top3=real_mean, null_mean=float(seed_means.mean()), null_sd=float(seed_means.std()),
                z=float((real_mean - seed_means.mean()) / seed_means.std()), ratio=real_mean / float(seed_means.mean()),
                matched_null_mean=float(mseed.mean()), matched_null_sd=float(mseed.std()),
                matched_z=float((real_mean - mseed.mean()) / mseed.std()), matched_ratio=real_mean / float(mseed.mean()),
                matched_null_note="pseudo-numeral glyphs drawn from letters + simple signs (| I . - = / + x : o l and dots) in the same skeleton-length bin as each real numeral glyph; with replacement",
                scripts_null_mean=float(cn.mean(1).mean()), scripts_null_sd=float(cn.mean(1).std()),
                scripts_z=float((real_mean - cn.mean(1).mean()) / cn.mean(1).std()), scripts_ratio=real_mean / float(cn.mean(1).mean()),
                scripts_matched_null_mean=float(cm.mean(1).mean()), scripts_matched_null_sd=float(cm.mean(1).std()),
                scripts_matched_z=float((real_mean - cm.mean(1).mean()) / cm.mean(1).std()), scripts_matched_ratio=real_mean / float(cm.mean(1).mean()),
                scripts_null_note="letters (non-numeral code points) of %d other scripts, %d glyphs; plain = random draw; matched = same skeleton-length bin per numeral glyph" % (len(SCRIPT_RANGES), len(S)),
                n_seeds=N_SEEDS, n_voynich=len(V), n_numeral_glyphs=len(N), n_systems_with_glyphs=len(sizes), n_letter_pool=len(P),
                note="top-3 = mean of D over the 3 best systems (best glyph per system); lower D = more similar; D=1 ~ median random Voynich-letter pair")
    # without schematic redraws
    keep = [j for j, n in enumerate(N) if not n["schematic"]]
    top_ns = top3_systems(Dn[:, keep], [sys_of[j] for j in keep])
    summ["real_mean_top3_without_schematic"] = float(np.mean([np.mean([b[0] for b in t]) for t in top_ns]))
    # which numeral systems are most often among the 3 nearest
    cnt = defaultdict(int); first = defaultdict(int)
    for t in top:
        for r, b in enumerate(t):
            cnt[b[1]] += 1
            if r == 0: first[b[1]] += 1
    summ["system_in_top3_counts"] = dict(sorted(cnt.items(), key=lambda kv: -kv[1]))
    summ["system_nearest_counts"] = dict(sorted(first.items(), key=lambda kv: -kv[1]))
    # per-system best (lowest-D) pair over all classes, and the null for that "best pair" statistic
    best_pairs = []
    for s in sorted(set(sys_of)):
        cols = [j for j, t in enumerate(sys_of) if t == s]
        sub = Dn[:, cols]; i, jj = np.unravel_index(np.argmin(sub), sub.shape)
        best_pairs.append(dict(system=s, glyph=N[cols[jj]]["label"], voynich=V[i]["id"], eva=V[i]["eva"], D=float(sub[i, jj])))
    best_pairs.sort(key=lambda d: d["D"])
    summ["best_pair_per_system"] = best_pairs
    summ["global_best_D_real"] = best_pairs[0]["D"]
    gb_null = null_best1.min(1)
    summ["global_best_D_null_mean"] = float(gb_null.mean()); summ["global_best_D_null_sd"] = float(gb_null.std())

    # --- controls
    ctrl = {}
    fa, fb = font_for("NotoSans-Regular.ttf"), font_for("LiberationSerif-Regular.ttf")
    A = [Shape(to_mask(render_char(str(d), fa))) for d in range(10)]; B = [Shape(to_mask(render_char(str(d), fb))) for d in range(10)]
    H, C = matrix(A, B); Dd = 0.5 * (H / m_hu + C / m_ch)
    hit = int(sum(int(np.argmin(Dd[i])) == i for i in range(10)))
    ctrl["digits_two_fonts_top1"] = dict(hits=hit, n=10, chance=0.1, note="Noto Sans digits 0-9 vs Liberation Serif digits 0-9")
    warped = []
    for v in V:
        im = Image.fromarray(v["arr"])
        w = im.transform(im.size, Image.AFFINE, (0.9, 0.12, 4, -0.12, 0.9, 3), resample=Image.BILINEAR, fillcolor=255).rotate(6, fillcolor=255)
        warped.append(Shape(to_mask(np.array(w))))
    H, C = matrix([v["shape"] for v in V], warped); Dw = 0.5 * (H / m_hu + C / m_ch)
    ctrl["voynich_self_retrieval_warped"] = dict(top1=int(sum(int(np.argmin(Dw[i])) == i for i in range(len(V)))), n=len(V),
                                                 chance=1 / len(V), median_self_D=float(np.median(np.diag(Dw))))
    summ["controls"] = ctrl

    # --- per class records
    rows = []
    for i, v in enumerate(V):
        rows.append(dict(id=v["id"], n=v["n"], eva=v["eva"], eva_share=v["eva_share"],
                         nearest=[dict(system=b[1], glyph=N[b[2]]["label"], D=float(b[0]), file=N[b[2]]["file"], schematic=N[b[2]]["schematic"]) for b in top[i]],
                         top3_mean=float(stat_num[i]), null_mean=float(glyph_mean_null[i]), null_sd=float(glyph_sd_null[i]), matched_null=float(mnulls.mean(0)[i]),
                         z=float((stat_num[i] - glyph_mean_null[i]) / (glyph_sd_null[i] + 1e-9))))
    zs = np.array([r["z"] for r in rows])
    summ["classes_z_below_minus2"] = int((zs < -2).sum()); summ["classes_z_above_plus2"] = int((zs > 2).sum())
    wts = np.array([r["n"] for r in rows], float)
    summ["weighted_real_mean_top3"] = float((stat_num * wts).sum() / wts.sum())
    summ["weighted_null_mean_top3"] = float((glyph_mean_null * wts).sum() / wts.sum())

    # --- descriptive group views: gallows classes vs systems; i classes vs Roman i
    gal = [i for i, v in enumerate(V) if v["eva"] in ("k", "t", "p", "f", "cth", "ckh", "cph", "cfh")]
    oth = [i for i in range(len(V)) if i not in gal]
    sysu = sorted(set(sys_of))
    def sysbest(rows_):
        return {s_: float(np.mean([Dn[i, [j for j, t in enumerate(sys_of) if t == s_]].min() for i in rows_])) for s_ in sysu}
    gb, ob = sysbest(gal), sysbest(oth)
    rank = sorted(gb, key=gb.get)
    summ["gallows_group"] = dict(n_classes=len(gal), classes=[V[i]["id"] + ":" + V[i]["eva"] for i in gal],
                                 mean_best_D_by_system=dict(sorted(gb.items(), key=lambda kv: kv[1])),
                                 cistercian_mean_best_D=gb.get("cistercian"), cistercian_rank=rank.index("cistercian") + 1, n_systems=len(rank),
                                 cistercian_mean_best_D_other_classes=ob.get("cistercian"),
                                 note="best glyph per system per class, averaged over classes; Cistercian marks are wide composites so a stem+loop shape comparison is weak evidence of anything")
    ri = [j for j, n in enumerate(N) if n["system"] == "roman_medieval" and n["label"] in ("1", "5", "10")]
    iv = [i for i, v in enumerate(V) if v["eva"] == "i"]
    summ["i_classes_vs_roman_medieval"] = dict(classes=[V[i]["id"] for i in iv],
                                               best_D_to_roman_i=[float(Dn[i, [j for j, n in enumerate(N) if n["system"] == "roman_medieval" and n["label"] == "1"]].min()) for i in iv],
                                               rank_of_roman_among_systems=[1 + sorted(sysu, key=lambda s_: Dn[i, [j for j, t in enumerate(sys_of) if t == s_]].min()).index("roman_medieval") for i in iv])
    # --- i-runs (descriptive, counts only)
    cp = json.load(open(BASE / "data10/corpora10b.json"))["corpora"]
    iruns = {}
    for nm in ["voynich_running", "voynich_all", "latin_bede", "italian_dante"]:
        if nm not in cp: continue
        runs = defaultdict(int); nxt = defaultdict(lambda: defaultdict(int))
        for t in cp[nm]["tokens"]:
            u = t["u"]; i = 0
            while i < len(u):
                if u[i] == "i":
                    j = i
                    while j < len(u) and u[j] == "i": j += 1
                    runs[j - i] += 1; nxt[j - i][u[j] if j < len(u) else "#"] += 1; i = j
                else: i += 1
        iruns[nm] = {str(k): dict(count=runs[k], followed_by_n=nxt[k].get("n", 0), word_final=nxt[k].get("#", 0)) for k in sorted(runs)}
    summ["i_runs_units"] = iruns

    json.dump(dict(summary=summ, classes=rows, params=dict(FR=FR, FIT=FIT, THR=THR, m_hu=m_hu, m_ch=m_ch, seed0=SEED0)),
              open(OUT / "numeral_vs_voynich.json", "w"), indent=1, ensure_ascii=False)
    sheet(V, N, rows, summ)
    print(json.dumps({k: summ[k] for k in ["real_mean_top3", "null_mean", "null_sd", "z", "ratio", "matched_null_mean", "matched_null_sd", "matched_z", "matched_ratio", "scripts_null_mean", "scripts_null_sd", "scripts_z", "scripts_ratio", "scripts_matched_null_mean", "scripts_matched_null_sd", "scripts_matched_z", "scripts_matched_ratio", "scripts_null_note", "real_mean_top3_without_schematic", "global_best_D_real",
                                           "global_best_D_null_mean", "global_best_D_null_sd", "classes_z_below_minus2", "classes_z_above_plus2", "controls"]}, indent=1))
    print("nearest counts", list(summ["system_nearest_counts"].items())[:12])
    print("top3 counts", list(summ["system_in_top3_counts"].items())[:12])
    print("best pairs", [(b["system"], b["glyph"], b["eva"], round(b["D"], 2)) for b in best_pairs[:12]])

# ------------------------------------------------------------------ contact sheet
def sheet(V, N, rows, summ):
    cell = 52; rowh = 58; ncol = 3; per = (len(V) + ncol - 1) // ncol
    bw = 100 + 3 * 150 + 80
    W, H = ncol * bw + 20, 70 + per * rowh
    im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
    fnt = ImageFont.truetype(font_for("NotoSans-Regular.ttf"), 11); fb = ImageFont.truetype(font_for("NotoSans-Regular.ttf"), 15)
    d.text((10, 6), "Voynich glyph classes (round 22 prototypes) vs nearest numeral glyphs. D: lower = more similar, 1.0 = typical random Latin/Greek letter pair.", font=fb, fill="black")
    d.text((10, 28), "Mean D of 3 nearest systems: real %.3f | null A letters %.3f (sd %.3f, z %+.1f) | null B complexity-matched %.3f (z %+.1f) | null C letters of 37 other scripts %.3f (z %+.1f); %d seeds. Descriptive only. * = schematic."
           % (summ["real_mean_top3"], summ["null_mean"], summ["null_sd"], summ["z"], summ["matched_null_mean"], summ["matched_z"], summ["scripts_null_mean"], summ["scripts_z"], summ["n_seeds"]), font=fnt, fill="black")
    d.text((10, 46), "Row: class id, EVA label of its most frequent unit (round 22 agreement), n tokens | 3 nearest numeral systems (glyph = value) with D | right: this class's top-3 null means (A letters / B matched) and z vs A.", font=fnt, fill="#444")
    def paste(a, x, y, size=cell - 8):
        a = np.asarray(a); ys, xs = np.where(a < THR)
        if len(ys): a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        g = Image.fromarray(np.ascontiguousarray(a)).convert("L"); sc = size / max(g.size); g = g.resize((max(1, round(g.width * sc)), max(1, round(g.height * sc))), Image.LANCZOS)
        im.paste(g.convert("RGB"), (x + (size - g.width) // 2, y + (size - g.height) // 2))
    for k, r in enumerate(rows):
        col, rr = divmod(k, per); x0 = 10 + col * bw; y0 = 70 + rr * rowh
        v = V[k]
        paste(v["arr"], x0, y0 + 2, 36)
        d.text((x0 + 42, y0 + 6), "%s %s" % (r["id"], r["eva"]), font=fnt, fill="#7a1f1f"); d.text((x0 + 42, y0 + 22), "n=%d" % r["n"], font=fnt, fill="#666")
        for j, nb in enumerate(r["nearest"]):
            x = x0 + 100 + j * 150
            n = next(n for n in N if n["file"] == nb["file"])
            paste(n["arr"], x, y0 + 2, 40)
            nm = nb["system"].replace("_", " ")[:14] + ("*" if nb["schematic"] else "")
            d.text((x + 42, y0 + 6), nm, font=fnt, fill="#1f3a7a"); d.text((x + 42, y0 + 22), "%s  D %.2f" % (nb["glyph"], nb["D"]), font=fnt, fill="black")
        d.text((x0 + 100 + 450, y0 + 6), "null %.2f/%.2f" % (r["null_mean"], r["matched_null"]), font=fnt, fill="#666"); d.text((x0 + 100 + 450, y0 + 22), "z %+.1f" % r["z"], font=fnt, fill="#666")
        d.line([(x0, y0 + rowh - 1), (x0 + bw - 10, y0 + rowh - 1)], fill="#ddd")
    im.save(OUT / "numeral_vs_voynich.png")

if __name__ == "__main__":
    main()
