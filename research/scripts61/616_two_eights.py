#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 61 EXPLORATORY add-on (requested after PREREG61 was merged; not preregistered).
Owner: [project hypothesis, see Research Questions in the ledger]
Two-loop case: p (and t as comparison) remainders after the round-61 removal rule (full rule, and staff-only),
against pair templates built with the same fitting freedom: two d masters side by side with overlapping lower
circles; two o's; other master pairs; null-script letter pairs.  Positive control: synthetic p = two real d
crops merged + stem + left flourish.  Writes results61/two_eights.json.  CPU only."""
import json, sys
from pathlib import Path
import numpy as np, cv2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib61 as L
import importlib.util
spec = importlib.util.spec_from_file_location("t611b", Path(__file__).resolve().parent / "611_shape_test.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
spec = importlib.util.spec_from_file_location("c610b", Path(__file__).resolve().parent / "610_crops.py")
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)

SEED = 6116
DX = [0.35, 0.5, 0.65, 0.8]
GLYPHS = ["a", "c", "e", "i", "l", "n", "o", "q", "r", "s", "y", "lig_ch"]
H0 = 60


def norm_h(m, h=H0):
    m = L.tight(m, 0); f = h / m.shape[0]
    return cv2.resize(m.astype(np.uint8), (max(1, int(round(m.shape[1] * f))), h), interpolation=cv2.INTER_NEAREST) > 0


def pair(a, b, dx):
    a, b = norm_h(a), norm_h(b)
    off = int(round(dx * a.shape[1]))
    W = max(a.shape[1], off + b.shape[1])
    out = np.zeros((H0, W), bool)
    out[:, :a.shape[1]] |= a; out[:, off:off + b.shape[1]] |= b
    return np.pad(out, 3)


def synthetic_p(d1, d2, rng):
    top = pair(d1, d2, rng.uniform(0.35, 0.8))
    th, tw = top.shape
    w = max(1.5, L.half_width(top))
    Hc = int(th * rng.uniform(2.0, 2.6)); W = tw + 3 * th
    img = np.zeros((Hc, W), np.uint8)
    x0 = int(1.5 * th); img[0:th, x0:x0 + tw] |= top.astype(np.uint8)
    sx = x0 + tw * rng.uniform(0.25, 0.45)
    C.draw_line(img, (sx, Hc - 2), (sx + rng.uniform(-3, 3), th * 0.3), 2 * w)
    yb = th * rng.uniform(0.75, 1.0)                                   # flourish: long stroke leftwards from the loop base
    C.draw_line(img, (sx, yb), (sx - rng.uniform(1.0, 1.6) * th, yb + rng.uniform(-0.2, 0.3) * th), 2 * w)
    return L.tight(img > 0)


def main():
    meta, masks, rems, rems_sb = T.load()
    g28 = {r["id"]: r for r in json.load(open(L.BASE / "results28/gallows_meta.json"))["records"]}
    MM = {m["name"]: m["mask"] for m in L.masters()}
    rng = np.random.default_rng(SEED)
    # ---- templates (each family gets the same dx grid; each template in 8 orientations)
    fam, tm = [], []
    for dx in DX:
        fam.append("dd"); tm.append(dict(name="d+d dx%.2f" % dx, mask=pair(MM["d"], MM["d"], dx)))
        fam.append("oo"); tm.append(dict(name="o+o dx%.2f" % dx, mask=pair(MM["o"], MM["o"], dx)))
        for a in GLYPHS:
            for b in GLYPHS:
                if a == b == "o": continue
                fam.append("glyph_pair"); tm.append(dict(name="%s+%s dx%.2f" % (a, b, dx), mask=pair(MM[a], MM[b], dx)))
    nl = C.null_letters()
    for k in range(120):
        i, j = rng.choice(len(nl), 2, replace=False); dx = DX[k % len(DX)]
        fam.append("null_pair"); tm.append(dict(name="null %s+%s dx%.2f" % (nl[i]["cp"], nl[j]["cp"], dx), mask=pair(nl[i]["mask"], nl[j]["mask"], dx)))
    fam = np.array(fam)
    db = L.MasterDB(tm); print("templates", len(tm), flush=True)

    def score(sh):
        v = db.d8(sh)
        if v is None: return None
        best_dd = v[fam == "dd"].min()
        comp = v[fam != "dd"]
        return dict(best_dd=float(best_dd), frac_closer=float((comp < best_dd).mean()),
                    beats_oo=bool(best_dd < v[fam == "oo"].min()), beats_glyph_pairs=float((v[fam == "glyph_pair"] > best_dd).mean()),
                    beats_null_pairs=float((v[fam == "null_pair"] > best_dd).mean()), nearest=tm[int(np.argmin(v))]["name"])

    groups = {}
    for i, it in enumerate(meta):
        if it["group"] != "gallows" or it["unit"] not in ("p", "t"): continue
        r = g28[it["id"]]
        flourished = it["unit"] == "p" and r["par_first_line"] and r["line_initial_word"] and r["pos"] == 0
        key = "p_paragraph_initial" if flourished else it["unit"] + ("_other" if it["unit"] == "p" else "")
        for var, R in (("full_rule", rems), ("staff_only", rems_sb)):
            if R[i] is None: continue
            s = score(R[i])
            if s: groups.setdefault((key, var), []).append(s)
    dcores = [L.tight(m) for m in []]
    al = json.load(open(L.BASE / "results30/work/aligned.json"))["records"]
    rs = [r for r in al if r["unit"] == "d" and r["op"] == "1:1"]
    cores = []
    for k in rng.choice(len(rs), 300, replace=False):
        mk = C.aligned_job(rs[k])
        if mk is None: continue
        n = cv2.connectedComponentsWithStats(mk.astype(np.uint8), 8)[0]
        if n == 2: cores.append(L.tight(mk, 0))
        if len(cores) >= 160: break
    for k in range(0, len(cores) - 1, 2):
        sp = synthetic_p(cores[k], cores[k + 1], rng)
        for var, kb in (("full_rule", False), ("staff_only", True)):
            st, rem, _ = L.decompose(sp, keep_bar=kb)
            if rem is None: continue
            s = score(rem)
            if s: groups.setdefault(("synthetic_p_two_d", var), []).append(s)
    out = dict(note=__doc__.strip().splitlines()[0] + " EXPLORATORY.", n_templates={f: int((fam == f).sum()) for f in np.unique(fam)}, dx_grid=DX, groups={})
    for (key, var), lst in sorted(groups.items()):
        fc = np.array([s["frac_closer"] for s in lst])
        out["groups"]["%s|%s" % (key, var)] = dict(
            n=len(lst), median_frac_competitors_closer=float(np.median(fc)), mean_frac_competitors_closer=float(fc.mean()),
            share_dd_best_of_all=float(np.mean(fc == 0)), share_beats_oo=float(np.mean([s["beats_oo"] for s in lst])),
            mean_share_glyph_pairs_beaten=float(np.mean([s["beats_glyph_pairs"] for s in lst])),
            mean_share_null_pairs_beaten=float(np.mean([s["beats_null_pairs"] for s in lst])),
            top_nearest=sorted({s["nearest"].split(" dx")[0] for s in lst}, key=lambda n: -sum(s["nearest"].startswith(n + " dx") for s in lst))[:5])
    # p (flourished) vs t, permutation on frac_closer (one-sided lower), both variants
    rngp = np.random.default_rng(SEED + 1)
    for var in ("full_rule", "staff_only"):
        for key in ("p_paragraph_initial", "p_other", "synthetic_p_two_d"):
            a = [s["frac_closer"] for s in groups.get((key, var), [])]; b = [s["frac_closer"] for s in groups.get(("t", var), [])]
            if len(a) >= 5 and len(b) >= 5: out["groups"]["%s|%s" % (key, var)]["vs_t"] = T.perm(a, b, rngp, B=5000)
    json.dump(out, open(L.OUT / "two_eights.json", "w"), indent=1)
    for k, v in out["groups"].items(): print(k, {kk: v[kk] for kk in ("n", "median_frac_competitors_closer", "share_beats_oo")}, v.get("vs_t", {}).get("p"))


if __name__ == "__main__":
    main()
