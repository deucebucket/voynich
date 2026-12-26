#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 99 addendum B (EXPLORATORY, PREREG99B): zodiac star labels vs handwritten apothecary weight signs (data61), whole word
shapes, 144 mirror x 5-degree transforms on the query, scale free by normalisation.  Baselines: paragraph words of matched
length, labels from non-zodiac pages.  Controls: Owner-style planted words (sign laid into a word), warped whole signs.
Writes results99/labels.json, results99/labels_dist.npz, results99/labels_top.png.  Shapes only; no meanings."""
import importlib.util, json, os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
from multiprocessing import Pool
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib99 as L
spec = importlib.util.spec_from_file_location("m992", Path(__file__).resolve().parent / "992_measure.py")
M992 = importlib.util.module_from_spec(spec); spec.loader.exec_module(M992)

T0 = time.time()
def log(*a): print("[%5.0fs]" % (time.time() - T0), *a, flush=True)
W = L.BASE / "data61/apothecary_hand"; WC = L.BASE / "data99/word_crops"
BINS = [(1, 3), (4, 5), (6, 7), (8, 99)]
def lbin(n): return next(i for i, (a, b) in enumerate(BINS) if a <= n <= b)


READING = np.array([min(a % 180, 180 - a % 180) <= 10 for m, a in L.TRANSFORMS])   # within 10 deg of 0 or 180, mirror or not
CENTRES = {}
for f in sorted((L.BASE / "data64").glob("inventory_*.json")):
    j = json.load(open(f)); CENTRES.setdefault(j["image"], []).append((f.stem.split("_", 1)[1], j["centre"]))


def pca_axis(m):
    ys, xs = np.nonzero(m)
    if len(xs) < 5: return 0.0
    c = np.cov(np.vstack([xs - xs.mean(), ys - ys.mean()])); w, v = np.linalg.eigh(c); vx, vy = v[:, -1]
    return float(np.degrees(np.arctan2(vy, vx))) % 180          # y down: positive = clockwise on the page


def ring_angle(item):
    """clockwise from 12 o'clock about the nearest wheel centre of the same image (None off the zodiac)."""
    img = Path(str(item.get("image", ""))).name
    if img not in CENTRES or not item.get("box"): return None, None
    x0, y0, x1, y1 = item["box"]; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    panel, (wx, wy) = min(CENTRES[img], key=lambda t: (t[1][0] - cx) ** 2 + (t[1][1] - cy) ** 2)
    return float(np.degrees(np.arctan2(cx - wx, wy - cy)) % 360), panel


def adiff(a, b): d = abs(a - b) % 360; return min(d, 360 - d)


def reading_angle(item, m):
    """baseline angle clockwise on the page (direction, 0-360) -> (angle, source, ring angle, panel)."""
    ra, panel = ring_angle(item) if item.get("group") == "zodiac_label" else (None, None)
    if item.get("group") == "para_word": return 0.0, "horizontal", ra, panel
    # data99/word_crops angle_deg is the ink's principal AXIS (folded, no up/down; README), so it is resolved like the PCA axis
    if item.get("angle_deg") is not None: ax, tag = float(item["angle_deg"]) % 180, "axis(index)"
    else: ax, tag = pca_axis(m), "axis(pca)"
    cands = [ax, ax + 180]
    if ra is not None: return min(cands, key=lambda a: adiff(a, ra)) % 360, tag + "+ring", ra, panel
    return min(cands, key=lambda a: adiff(a, 0)) % 360, tag + "+level", ra, panel
    if ra is not None: return min(cands, key=lambda a: adiff(a, ra)) % 360, "pca+ring", ra, panel
    return min(cands, key=lambda a: adiff(a, 0)) % 360, "pca+level", ra, panel


def to_reading(m, ang):
    """turn the crop counter-clockwise by its clockwise baseline angle so the baseline is level, tops up."""
    src = L.L92.prep(m)
    if src is None: return m
    c = (src.shape[1] / 2, src.shape[0] / 2)
    out = cv2.warpAffine(src, cv2.getRotationMatrix2D(c, ang, 1.0), src.shape[::-1], flags=cv2.INTER_LINEAR, borderValue=0) > 110
    return out


_DB = None
def _init(ref_clean, ref_fast):
    global _DB
    _DB = {"clean": L.T.DB(ref_clean), "fast": L.T.DB(ref_fast)}


def _one(args):
    mask, render = args
    Mtr = L.L92.metric(); db = _DB[render]
    src = L.query_src(mask, render == "fast")
    D = np.empty((L.NT, db.n), np.float32)
    for t in range(L.NT):
        q = L.Shape(L.L92.transform(src, t))
        if not q.ok: D[t] = np.inf; continue
        hu, ch, dd = db.raw(q, L.T.descriptor(q)); D[t] = Mtr.combine(hu, ch, dd)[2]
    Dr = np.where(READING[:, None], D, np.inf)
    return D.min(0), D.argmin(0).astype(np.int16), Dr.min(0), Dr.argmin(0).astype(np.int16)


def weight_signs():
    idx = json.load(open(W / "index.json")); idx = idx["items"] if isinstance(idx, dict) else idx
    out = []
    for i in idx:
        dt = i.get("date_text", ""); p = i.get("pre1450")
        sub = "W_pre" if p == "yes" else ("W_later" if "XV f." in dt else "W_xv")
        g = cv2.imread(str(W / "png" / (i["id"] + ".png")), 0)
        out.append(dict(key="W:" + i["id"], set="W", sub=sub, sign=i["sign"], name=i["id"], date=dt, mask=g < 128))
    return out


def plant(word, sign, rng):
    """Owner's construction on an ordinary word: sign scaled to 0.2-0.5 of the word height, turned, laid over the word."""
    H, Wd = word.shape
    s = rng.uniform(0.2, 0.5); m = L.L92.prep(sign)
    ang = int(rng.integers(0, 72)) * 5; mir = rng.random() < 0.5
    t = L.L92.transform(m, L.TRANSFORMS.index((int(mir), ang)))
    ys, xs = np.nonzero(t)
    t = t[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.uint8) * 255
    sh = max(4, int(s * H)); sw = max(3, int(t.shape[1] * sh / t.shape[0]))
    t = cv2.resize(t, (sw, sh), interpolation=cv2.INTER_AREA) > 100
    out = word.copy()
    if sw >= Wd: return out
    y0 = int(rng.integers(0, max(1, H - sh + 1))); x0 = int(rng.integers(0, Wd - sw + 1))
    out[y0:y0 + sh, x0:x0 + sw] |= t
    return out


def main():
    rng = np.random.default_rng(9903)
    idx = json.load(open(WC / "index.json")); idx = idx["items"] if isinstance(idx, dict) else idx
    Q = []
    for i in idx:
        g = cv2.imread(str(WC / "png" / (i["id"] + ".png")), 0)
        if g is None: continue
        m = g < 128
        if m.sum() < 20 or not L.Shape(m).ok: continue
        ang, src, ra, panel = reading_angle(i, m)
        mr = to_reading(m, ang)
        if not L.Shape(mr).ok: continue
        Q.append(dict(i, qgroup=i["group"], baseline_angle=round(ang, 1), angle_source=src, ring_angle=None if ra is None else round(ra, 1),
                      panel=panel, mask=mr))
    WS = weight_signs(); nulls = L.null_letters()
    para = [q for q in Q if q["qgroup"] == "para_word" and q.get("confidence") in ("high", "medium")]
    for k, j in enumerate(rng.choice(len(para), size=min(60, len(para)), replace=False)):
        s = WS[int(rng.integers(0, len(WS)))]
        Q.append(dict(id="plant%02d" % k, qgroup="pc_planted", group="pc_planted", n_chars=para[j]["n_chars"], confidence="high",
                      sign=s["key"], base=para[j]["id"], mask=plant(para[j]["mask"], s["mask"], rng)))
    for k in range(60):
        s = WS[k % len(WS)]; m, ang, mir = L.warp_rotate(s["mask"], rng, pen=True)
        Q.append(dict(id="pcsign%02d" % k, qgroup="pc_sign", group="pc_sign", n_chars=4, confidence="high", sign=s["key"], mask=m))
    # addendum C (exploratory): the four bench gallows (v2 masters) vs the libra forms
    core, _ = L.masters()
    for q in core:
        if q["name"] in ("cth", "ckh", "cph", "cfh"):
            Q.append(dict(id="bench:" + q["name"], qgroup="bench", group="bench", n_chars=1, confidence="high", name=q["name"], mask=q["mask"]))
    refs = WS + nulls
    clean = [L.ref_shapes(r["mask"], False) for r in refs]; fast = [L.ref_shapes(r["mask"], True) for r in refs]
    log("queries", len(Q), "refs", len(refs))
    out = {}
    with Pool(2, initializer=_init, initargs=(clean, fast)) as pool:
        for render in ("clean", "fast"):
            res = pool.map(_one, [(q["mask"], render) for q in Q], chunksize=4)
            out["free_" + render] = np.stack([r[0] for r in res]); out["arg_" + render] = np.stack([r[1] for r in res])
            out["read_" + render] = np.stack([r[2] for r in res]); out["rarg_" + render] = np.stack([r[3] for r in res])
            log("done", render)
    np.savez_compressed(L.OUT / "labels_dist.npz", **out)
    json.dump([{k: v for k, v in q.items() if k != "mask"} for q in Q], open(L.OUT / "labels_queries.json", "w"), indent=0)
    analyse(Q, refs, out)
    sheet(Q, refs, out)


def perm_bins(a, b, la, lb, B, rng):
    """one-sided: mean(a) < mean(b)?  labels permuted within length bins."""
    x = np.concatenate([a, b]); lab = np.r_[np.ones(len(a), bool), np.zeros(len(b), bool)]; bins = np.r_[la, lb]
    obs = a.mean() - b.mean(); nd = np.empty(B)
    for k in range(B):
        lp = lab.copy()
        for c in np.unique(bins):
            ix = np.flatnonzero(bins == c); lp[ix] = rng.permutation(lab[ix])
        nd[k] = x[lp].mean() - x[~lp].mean()
    return dict(mean_a=round(float(a.mean()), 4), mean_b=round(float(b.mean()), 4), diff=round(float(obs), 4), null_mean=round(float(nd.mean()), 4),
                null_sd=round(float(nd.std()), 4), z=round(float((obs - nd.mean()) / (nd.std() + 1e-12)), 3), ratio=round(float(a.mean() / b.mean()), 4),
                p=float((1 + (nd <= obs).sum()) / (B + 1)), n_a=int(len(a)), n_b=int(len(b)), B=B,
                seeds30=dict(mean=round(float(np.mean([nd[i::30].mean() for i in range(30)])), 4), sd=round(float(np.std([nd[i::30].mean() for i in range(30)])), 5)))


def analyse(Q, refs, out):
    rng = np.random.default_rng(9904)
    sets = {"W_all": [i for i, r in enumerate(refs) if r["set"] == "W"]}
    for sub in ("W_pre", "W_xv", "W_later"): sets[sub] = [i for i, r in enumerate(refs) if r.get("sub") == sub]
    nullc = [i for i, r in enumerate(refs) if r["set"] == "N"]
    def S(render, cols, pol="free"): return out[pol + "_" + render][:, cols].min(1)
    g = np.array([q["qgroup"] for q in Q]); conf = np.array([q.get("confidence") for q in Q])
    nb = np.array([lbin(int(q.get("n_chars") or 4)) for q in Q])
    hm = np.isin(conf, ["high", "medium"])
    res = dict(note=__doc__.strip().splitlines()[0], sets={k: [refs[i]["key"] for i in v] for k, v in sets.items()},
               n={k: int(((g == k) & hm).sum()) for k in set(g)}, n_low={k: int(((g == k) & ~hm).sum()) for k in set(g)}, tests={})
    for render, pol in (("clean", "free"), ("clean", "read"), ("fast", "free"), ("fast", "read")):
        for sname, cols in sets.items():
            s = S(render, cols, pol)
            for lab, other in (("T1_zodiac_vs_para", "para_word"), ("T2_zodiac_vs_other_labels", "other_label"),
                               ("PC_planted_vs_para", None), ("PC_sign_vs_para", None)):
                if lab.startswith("PC"):
                    A = (g == ("pc_planted" if "planted" in lab else "pc_sign")); Bm = (g == "para_word") & hm
                else:
                    A = (g == "zodiac_label") & hm; Bm = (g == other) & hm
                if A.sum() == 0 or Bm.sum() == 0: continue
                Bn = 10000 if (render == "clean" and sname == "W_all") else 2000
                if render == "fast" and sname != "W_all": continue
                r = perm_bins(s[A], s[Bm], nb[A], nb[Bm], Bn, rng)
                if lab.startswith("PC"): r["gate_pass"] = bool(r["p"] < 0.01)
                res["tests"]["%s|%s|%s|%s" % (lab, sname, render, pol)] = r
            if render == "clean":   # low-confidence included (secondary)
                A = g == "zodiac_label"; Bm = g == "para_word"
                res["tests"]["T1_all_confidence|%s|clean|%s" % (sname, pol)] = perm_bins(s[A], s[Bm], nb[A], nb[Bm], 2000, rng)
    # nearest-is-a-weight-sign share
    wcols = sets["W_all"]
    res["nearest_is_weight_sign_share_read"] = {k: round(float((out["read_clean"][(g == k) & hm][:, wcols].min(1) < out["read_clean"][(g == k) & hm][:, nullc].min(1)).mean()), 4)
                                                for k in ("zodiac_label", "other_label", "para_word", "pc_planted", "pc_sign") if ((g == k) & hm).any()}
    res["angle_sources"] = {k: {src: int(sum(1 for q in Q if q["qgroup"] == k and q.get("angle_source") == src)) for src in ("axis(index)+ring", "axis(pca)+ring", "axis(index)+level", "axis(pca)+level", "horizontal")}
                            for k in ("zodiac_label", "other_label", "para_word")}
    D = out["free_clean"]
    res["nearest_is_weight_sign_share"] = {k: round(float((D[(g == k) & hm][:, wcols].min(1) < D[(g == k) & hm][:, nullc].min(1)).mean()), 4)
                                           for k in ("zodiac_label", "other_label", "para_word", "pc_planted", "pc_sign") if ((g == k) & hm).any()}
    # named case
    nm = [i for i, q in enumerate(Q) if q.get("named")]
    if nm:
        i = nm[0]; s_all = D[:, wcols].min(1)
        onc = [j for j in wcols if refs[j]["key"].endswith("cap424_oncia_xv")]
        para = (g == "para_word") & hm; zod = (g == "zodiac_label") & hm
        jb = wcols[int(np.argmin(D[i, wcols]))]; mt, at = L.TRANSFORMS[int(out["arg_clean"][i, jb])]
        # Owner's transform: vertical flip (= mirror + 180) then 75 deg, either direction
        sh = L.Shape(Q[i]["mask"]); jer = {}
        if onc:
            db = L.T.DB([L.ref_shapes(refs[onc[0]]["mask"], False)]); Mtr = L.L92.metric(); src = L.L92.prep(Q[i]["mask"])
            for lab, a in (("flip+rot75ccw", (180 + 75) % 360), ("flip+rot75cw", (180 - 75) % 360)):
                q = L.Shape(L.L92.transform(src, L.TRANSFORMS.index((1, a))))
                hu, ch, dd = db.raw(q, L.T.descriptor(q)); jer[lab] = round(float(Mtr.combine(hu, ch, dd)[2][0]), 4)
        Rr = out["read_clean"]; jr = wcols[int(np.argmin(Rr[i, wcols]))]; mr_, ar_ = L.TRANSFORMS[int(out["rarg_clean"][i, jr])]
        s_read = Rr[:, wcols].min(1)
        read_part = dict(S_W_all=round(float(s_read[i]), 4), best_sign=refs[jr]["key"], best_transform=L.L92.describe_transform(mr_, ar_),
                         D_oncia_best=round(float(Rr[i, onc].min()), 4) if onc else None,
                         percentile_among_para_words=round(float((s_read[para] < s_read[i]).mean()), 4),
                         percentile_among_zodiac_labels=round(float((s_read[zod] < s_read[i]).mean()), 4),
                         null_letters_closer_frac=round(float((Rr[i, nullc] < s_read[i]).mean()), 4))
        res["named"] = dict(id=Q[i]["id"], locus=Q[i].get("locus"), zl_text=Q[i].get("zl_text"), baseline_angle_cw=Q[i].get("baseline_angle"),
                            angle_source=Q[i].get("angle_source"), ring_angle=Q[i].get("ring_angle"), reading_policy=read_part,
                            transforms_note="all transforms are of the label, relative to its reading orientation (baseline level, tops up)",
                            S_W_all=round(float(s_all[i]), 4),
                            best_sign=refs[jb]["key"], best_transform=L.L92.describe_transform(mt, at),
                            D_oncia_best=round(float(D[i, onc].min()), 4) if onc else None, D_oncia_at_owner_transform=jer,
                            percentile_among_para_words=round(float((s_all[para] < s_all[i]).mean()), 4),
                            percentile_among_zodiac_labels=round(float((s_all[zod] < s_all[i]).mean()), 4),
                            null_letters_closer_frac=round(float((D[i, nullc] < s_all[i]).mean()), 4))
    # addendum C: bench gallows vs libra forms (PREREG99C): best-of-k against k null letters drawn from the forms' strata
    desc = np.array([L.T.descriptor(L.ref_shapes(r["mask"], False)) for r in refs]); isn = np.array([r["set"] == "N" for r in refs])
    edges = np.quantile(desc[isn, 4], [.2, .4, .6, .8])
    cells = np.array([int(np.digitize(x[4], edges)) * 4 + (1 if x[1] > 0 else 0) * 2 + (1 if x[3] > 0 else 0) for x in desc])
    lib = [i for i, r in enumerate(refs) if r["set"] == "W" and r["sign"] == "libra"]
    nullc_a = np.array(nullc); rows = []
    for render in ("clean", "fast"):
        Dr = out["free_" + render]
        for i in np.flatnonzero(g == "bench"):
            dobs = float(Dr[i, lib].min()); jb = lib[int(np.argmin(Dr[i, lib]))]
            pools = [nullc_a[cells[nullc_a] == cells[c]] if (cells[nullc_a] == cells[c]).sum() >= 5 else nullc_a for c in lib]
            nd = np.array([Dr[i, [rng.choice(p) for p in pools]].min() for _ in range(5000)])
            mt, at = L.TRANSFORMS[int(out["arg_" + render][i, jb])]
            jer = None
            if render == "clean":
                j683 = [c for c in lib if refs[c]["key"].endswith("w683_36r_libra_a")][0]
                db = L.T.DB([L.ref_shapes(refs[j683]["mask"], False)]); Mtr = L.L92.metric(); src = L.L92.prep(Q[i]["mask"])
                q = L.Shape(L.L92.transform(src, L.TRANSFORMS.index((1, 180))))       # query flipped vertically = libra flipped vertically
                hu, ch, dd = db.raw(q, L.T.descriptor(q)); jer = round(float(Mtr.combine(hu, ch, dd)[2][0]), 4)
            rows.append(dict(render=render, query=Q[i]["name"], d_best=round(dobs, 4), best_form=refs[jb]["key"], transform=L.L92.describe_transform(mt, at),
                             null_mean=round(float(nd.mean()), 4), ratio=round(dobs / float(nd.mean()), 3), p=float((1 + (nd <= dobs).sum()) / 5001),
                             null_letters_closer_frac=round(float((Dr[i, nullc_a] < dobs).mean()), 4),
                             rank_of_libra_among_16_weight_signs=int((Dr[i, sets["W_all"]] < dobs).sum()) + 1,
                             D_w683_libra_a_vertical_flip=jer))
    res["bench_vs_libra"] = rows
    json.dump(res, open(L.OUT / "labels.json", "w"), indent=1)
    for r in rows: print(r)
    for k, v in res["tests"].items(): print(k, v["mean_a"], v["mean_b"], v["ratio"], v["p"])
    print("named", res.get("named")); print("nearest share", res["nearest_is_weight_sign_share"])


def sheet(Q, refs, out):
    D = out["free_clean"]; A = out["arg_clean"]
    wcols = [i for i, r in enumerate(refs) if r["set"] == "W"]
    g = np.array([q["qgroup"] for q in Q])
    zod = [i for i in np.flatnonzero(g == "zodiac_label") if Q[i].get("confidence") in ("high", "medium")]
    s = D[:, wcols].min(1); top = sorted(zod, key=lambda i: s[i])[:24]
    nm = [i for i, q in enumerate(Q) if q.get("named")]
    pick = nm + [i for i in top if i not in nm]
    C = 110; img = Image.new("L", (4 * 3 * C + 30, 30 + ((len(pick) + 3) // 4) * (C + 28)), 255); d = ImageDraw.Draw(img)
    f = ImageFont.truetype(L.S.font_for("NotoSans-Regular.ttf"), 11)
    d.text((6, 6), "Round 99B (exploratory): zodiac labels with the lowest distance to a handwritten weight sign; label | label turned as matched | sign. First tile = named case if present.", fill=0, font=f)
    def tile(m):
        m = m.astype(np.uint8) * 255; ys, xs = np.nonzero(m)
        if not len(ys): return np.full((C, C), 255, np.uint8)
        m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; h, w = m.shape; k = (C - 10) / max(h, w)
        m = cv2.resize(m, (max(1, int(w * k)), max(1, int(h * k))), interpolation=cv2.INTER_AREA)
        o = np.full((C, C), 255, np.uint8); y0, x0 = (C - m.shape[0]) // 2, (C - m.shape[1]) // 2; o[y0:y0 + m.shape[0], x0:x0 + m.shape[1]] = 255 - m; return o
    for n, i in enumerate(pick):
        x0 = (n % 4) * (3 * C + 8); y0 = 26 + (n // 4) * (C + 28)
        j = wcols[int(np.argmin(D[i, wcols]))]
        img.paste(Image.fromarray(tile(Q[i]["mask"])), (x0, y0))
        img.paste(Image.fromarray(tile(L.L92.transform(L.L92.prep(Q[i]["mask"]), int(A[i, j])))), (x0 + C, y0))
        img.paste(Image.fromarray(tile(refs[j]["mask"])), (x0 + 2 * C, y0))
        d.text((x0 + 2, y0 + C + 2), "%s %s  %s D%.2f" % (Q[i].get("locus") or Q[i]["id"], (Q[i].get("zl_text") or "")[:10], refs[j]["name"][:16], s[i]), fill=0, font=f)
    img.save(L.OUT / "labels_top.png"); print("sheet", img.size)


if __name__ == "__main__":
    main()
