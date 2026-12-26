"""Round 61c shared code: calibrated analysis by synthesis for the one-legged gallows (issues #181, #169).

Builds on round 61b (scripts61b/lib61b.py: the generative model core + staff + bar/hook, the chamfer cost and the
fitter are reused unchanged).  New here:
  * a page split (calibration / held-out), stratified by hand;
  * real-crop templates: d_real and o_real, each the registered pixel majority ("registered median") of real
    1:1 crops from calibration pages, built with round 30's canon routine (tools/glyphs/eva_canon.build_master),
    so the d and o cores come from the same pipeline (same ink weight and stroke width);
  * a generic two-lobe core (two equal circles stacked, touching; same 5 core parameters as d);
  * synthetic composites (d, o, generic two-lobe) built per split from that split's own crops;
  * the decision score m = ln(min(C_o_real, C_loop, C_two_lobe) / C_d_real).
CPU only.  No meanings are assigned to any glyph."""
import json, sys, importlib.util
from pathlib import Path
import numpy as np, cv2

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "results61c"; OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(BASE / "scripts61b")); sys.path.insert(0, str(BASE / "tools"))
import lib61b as LB                      # fitter, cost, Target, templates of round 61b
L61 = LB.L61
EF = L61.EF
XH = EF.XH

SEED_SPLIT = 61201      # page split
SEED_POOL = 61202       # order in which real d / o crops are drawn per split
SEED_COMP = 61203       # held-out and calibration composites
SEED_PILOT = 61290      # pilot composites (not part of any control)
N_TPL_CAND = 200        # calibration-page crops offered to the template builder (it keeps the best 20-50)
N_COMP = 100            # composites per kind (d, o, two-lobe) per split
N_PILOT = 20            # pilot composites per kind


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m


# ------------------------------------------------------------------ page split
def page_split():
    """pages of the round-28 gallows records and the round-30 aligned records, split in half within each hand
    (hand = the most common hand of the page's gallows records; '?' if none), seeded."""
    g28 = json.load(open(BASE / "results28/gallows_meta.json"))["records"]
    al = json.load(open(BASE / "results30/work/aligned.json"))["records"]
    from collections import Counter, defaultdict
    hands = defaultdict(Counter)
    for r in g28: hands[r["page"]][r["hand"]] += 1
    pages = sorted(set(r["page"] for r in g28) | set(r["page"] for r in al))
    strata = defaultdict(list)
    for p in pages: strata[hands[p].most_common(1)[0][0] if hands[p] else "?"].append(p)
    rng = np.random.default_rng(SEED_SPLIT)
    split = {}
    for h in sorted(strata):
        ps = sorted(strata[h]); o = rng.permutation(len(ps))
        for r, i in enumerate(o): split[ps[i]] = "cal" if r < (len(ps) + 1) // 2 else "held"
    return split


# ------------------------------------------------------------------ real d / o crops
def _crop_job(r):
    c = EF.crop_aligned(r)
    if c is None or c.max() <= 0: return None
    m = L61.to_bool(EF.clean_patch(c))
    if m.sum() < 20: return None
    n, _, _, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
    if n != 2: return None                                       # one clean component (round-61 rule)
    t = L61.tight(m, 0)
    if not (0.5 * XH <= t.shape[0] <= 1.6 * XH and 0.4 * XH <= t.shape[1] <= 1.6 * XH): return None
    return c.astype(np.float32), t


def core_pool(unit, split, which, n_need, pool):
    """first n_need good crops of `unit` (1:1 aligned records) on pages of split `which`, in a seeded order."""
    al = json.load(open(BASE / "results30/work/aligned.json"))["records"]
    rs = [r for r in al if r["unit"] == unit and r["op"] == "1:1" and split.get(r["page"]) == which]
    rng = np.random.default_rng(SEED_POOL + (0 if unit == "d" else 1) + (0 if which == "cal" else 10))
    order = rng.permutation(len(rs))
    out = []
    for a in range(0, len(order), 64):
        batch = [rs[i] for i in order[a:a + 64]]
        for r, res in zip(batch, pool.map(_crop_job, batch)):
            if res is not None: out.append(dict(page=r["page"], line=r["line"], box=r["box"], canvas=res[0], mask=res[1]))
            if len(out) >= n_need: return out, len(rs)
    return out, len(rs)


# ------------------------------------------------------------------ templates
def build_real_template(crops):
    """round-30 canon routine, two passes: pass 1 ranks crops without a reference shape; pass 2 ranks them by
    agreement with the pass-1 master.  Returns (master float canvas, info)."""
    C = _load("eva_canon61c", BASE / "tools/glyphs/eva_canon.py")
    cand = [(c["canvas"], dict(page=c["page"], line=c["line"], box=c["box"])) for c in crops]
    m1, _, _ = C.build_master(cand, None)
    m2, ex, info = C.build_master(cand, (m1 >= 0.5).astype(np.float32))
    return m2, info


def template_pts_from_mask(mask, step=1 / 70.0):
    return LB._skel_pts(L61.tight(mask, 2), step)


def two_lobe_pts(n=110):
    """two equal circles (diameter 0.5) stacked vertically and touching at the origin; total height 1."""
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    c = np.stack([0.25 * np.cos(t), 0.25 * np.sin(t)], 1)
    return np.concatenate([c - [0, 0.25], c + [0, 0.25]])


def templates61c(tpl_npz=None):
    """d_real, o_real (from results61c/templates.npz), loop, two_lobe; plus the 61b masters d_master / o_master."""
    z = np.load(tpl_npz or OUT / "templates.npz")
    T = dict(d_real=template_pts_from_mask(z["d_real"] >= 0.5), o_real=template_pts_from_mask(z["o_real"] >= 0.5),
             loop=LB.ellipse_pts(), two_lobe=two_lobe_pts())
    m = LB.templates(); T["d_master"] = m["d"]; T["o_master"] = m["o"]
    return T


# ------------------------------------------------------------------ synthetic glyphs
def two_lobe_raster(ref_mask, rng):
    """a generic two-lobed shape with the size and stroke width of a real d crop: two ellipses stacked
    vertically (upper:lower height U(0.6, 1.0), widths U(0.7, 1.0) of the crop width, horizontal offset
    U(-0.15, 0.15) of the width, overlap U(-0.05, 0.10) of the height), drawn with the crop's stroke width."""
    H, W = ref_mask.shape
    w = max(1.0, L61.half_width(ref_mask))
    r = rng.uniform(0.6, 1.0); ov = rng.uniform(-0.05, 0.10)
    inner = H - 2 * w
    hl = inner / (1 + r - ov); hu = r * hl
    wu, wl = rng.uniform(0.7, 1.0, 2) * (W - 2 * w)
    off = rng.uniform(-0.15, 0.15) * W
    S = 4
    img = np.zeros((int(H + 4 * w) + 4, int(W + abs(off) + 4 * w) + 4), np.uint8)
    cx = img.shape[1] / 2.0
    cyl = img.shape[0] - 2 * w - 2 - hl / 2
    cyu = cyl - hl / 2 - hu / 2 + ov * hl
    for (x, y, a, b) in ((cx - off / 2, cyu, wu / 2, hu / 2), (cx + off / 2, cyl, wl / 2, hl / 2)):
        cv2.ellipse(img, (int(round(x * S)), int(round(y * S))), (max(1, int(round(a * S))), max(1, int(round(b * S)))),
                    0, 0, 360, 1, max(1, int(round(2 * w))), cv2.LINE_AA, shift=2)
    return L61.tight(img > 0, 0)


def make_composites(cores_d, cores_o, rng, n, comp_fn):
    """n of each: real d + staff + bar/hook, real o + staff + bar/hook, generic two-lobe (sized on a real d) +
    staff + bar/hook.  bar / hook alternate."""
    out = []
    for kind_core, pool in (("d", cores_d), ("o", cores_o), ("two_lobe", cores_d)):
        for i in range(n):
            c = pool[i % len(pool)]
            core = c["mask"] if kind_core != "two_lobe" else two_lobe_raster(c["mask"], rng)
            kind = "bar" if i % 2 == 0 else "hook"
            out.append(dict(core=kind_core, kind=kind, src_page=c["page"], mask=L61.tight(comp_fn(core, rng, kind))))
    return out


# ------------------------------------------------------------------ fitting
SINGLE61C = ("d_real", "o_real", "loop", "two_lobe")


def fit_models(mask, seed, tpls, models):
    """same seeded draws as lib61b.fit_all for the single-core family (seed), shared by every template."""
    t = LB.Target(mask)
    rng = np.random.default_rng(seed); X1 = LB.random_inits(t, False, rng, LB.N_RAND)
    out = {}
    for k in models:
        c, x = LB.fit(t, tpls[k], False, X1); out[k] = dict(cost=c, theta=x.tolist())
    out["n_target_pts"] = int(len(t.pts))
    return out


def score_m(c):
    """decision score: positive = the real-d core re-draws the glyph better than the best of o_real, loop and
    the generic two-lobe core."""
    return float(np.log(min(c["o_real"], c["loop"], c["two_lobe"]) / c["d_real"]))


def pack(lst):
    shapes = np.array([(a.shape if a is not None else (0, 0)) for a in lst], np.int32)
    flat = np.concatenate([a.ravel() for a in lst if a is not None]).astype(np.uint8)
    return shapes, np.packbits(flat)
