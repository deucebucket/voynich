#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Exploratory pair scoring of a Voynich glyph vs a Hudd merchant mark (round-45 method), clean and 'fast-hand'.
NOT preregistered.  Writes results30/canon/pair_165_hudd93.json and pair_eyre139.json.
Provenance (2026-11-21): @165 vs Hudd 93 ALONE is not Owner's idea (a composite: Hudd 93 merged with a tilted EVA d,
results30/canon/PROVENANCE_165.md); a re-run must keep the "provenance" field of pair_165_hudd93.json.
Method (scripts45/451_shape_test.py, same Shape/DB/Metric code): combined shape+structure distance D, 8 orientations
(4 rotations x mirror), minimum over orientations.  rank = rank of the target among all 488 Hudd marks for the query;
p_query = share of null-script letters (37 scripts, same skeleton/hole/junction cell) whose best of 488 marks is at least
as good as the query's best (round-45 per-glyph chance); p_pair = share of null-script letters whose distance to THIS
target is at least as good as the pair distance.  Fast-hand: every shape (marks, nulls, queries) -> 4x upsample, closing
(merges near-parallel strokes), Zhang-Suen skeleton, spurs < 8% of height removed, one uniform pen width."""
import importlib.util, json, sys
from multiprocessing import Pool
from pathlib import Path
import cv2, numpy as np
BASE = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE / "scripts45")); sys.path.insert(0, str(BASE / "tools"))
spec = importlib.util.spec_from_file_location("t451", BASE / "scripts45/451_shape_test.py"); T = importlib.util.module_from_spec(spec); sys.modules["t451"] = T; spec.loader.exec_module(T)
S = T.S; Shape = S.Shape; FR = S.FR
CANON = BASE / "results30/canon"
import os
ONLY165 = bool(os.environ.get("ONLY165"))        # skip the Eyre 139 part (not affected by the @165 fix)
UP = 4

def prune(sk, min_len):
    sk = sk.copy().astype(np.uint8)
    for _ in range(3):
        nb = cv2.filter2D(sk, -1, np.ones((3, 3), np.float32), borderType=cv2.BORDER_CONSTANT) - sk
        ends = np.argwhere((sk == 1) & (nb == 1))
        changed = False
        for y, x in ends:
            path = [(y, x)]; cur = (y, x); prev = None
            while True:
                ys, xs = cur
                nbrs = [(ys + dy, xs + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy or dx) and 0 <= ys + dy < sk.shape[0] and 0 <= xs + dx < sk.shape[1]
                        and sk[ys + dy, xs + dx] and (ys + dy, xs + dx) not in path]
                if len(nbrs) != 1: break
                cur = nbrs[0]; path.append(cur)
                if len(path) > min_len: break
            if len(path) <= min_len and len(nbrs) >= 2:       # reached a junction within min_len: a spur
                for q in path[:-1]: sk[q] = 0
                changed = True
        if not changed: break
    return sk.astype(bool)

def fasthand(mask48):
    up = cv2.resize(mask48.astype(np.uint8) * 255, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC) > 127
    up = cv2.morphologyEx(up.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * UP + 1, 2 * UP + 1)))
    up = cv2.dilate(up, np.ones((3, 3), np.uint8)); up = cv2.erode(up, np.ones((3, 3), np.uint8))
    sk = S.zhang_suen(up > 0)
    ys, xs = np.nonzero(sk)
    if not len(ys): return mask48
    h = ys.max() - ys.min() + 1
    sk = prune(sk, int(0.08 * h))
    out = cv2.dilate(sk.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * UP + 1, 2 * UP + 1))) > 0   # pen ~2.2 px of the 48 grid
    return out

def at165_masks():
    sys.path.insert(0, str(BASE / "tools" / "glyphs")); sys.path.insert(0, str(BASE / "tools"))
    from glyphs import v2_clipfix as F
    its = {i["id"]: i for i in F.single_items()}
    it = its["at165"]; ds = F.descriptor(it)
    base = dict(F.OVR["at165"], erase_lines=[])           # the pre-fix definitions need the foreign stroke kept / partly erased
    nxt = [[1216, 2786, 1500, 2900], [1216, 2762, 1338, 2900]]
    cur = dict(F.OVR["at165"])                             # corrected: diagonal + '<' erased along their line
    foot = dict(cur, erase=[[1216, 2830, 1500, 2960], [1216, 2750, 1316, 2960], [1352, 2760, 1500, 2960], [1216, 2608, 1500, 2697]],
                margin=(16, 16, 16, 60))                   # keep the stem down to its landing on the 'o' of line 12 and the o's ring
    var = {"with_diagonal": dict(base, erase=nxt, margin=(16, 48, 22, 16)),
           "without_diagonal": dict(base, erase_lines=[(1392, 2674, 1322, 2712, 7)]),
           "corrected_head_stem": cur, "corrected_head_stem_foot": foot}
    out = {}
    for k, ov in var.items():
        c, nb, _ = F.recrop(it, ds, ov); out[k] = (c > 0.5); out[k + "_box"] = nb
    return out

def to_shape(mask, fast):
    sh = Shape(mask)
    if fast and sh.ok: sh = Shape(fasthand(sh.mask))
    return sh

def main():
    import time; t0 = time.time()
    def log(*a): print("[%4.0fs]" % (time.time() - t0), *a, flush=True)
    # ---- metric calibration as round 45 (v1 queries x letter pool)
    Q = T.load_queries(); Lp = S.letter_pool(); Ldb = T.DB([p["shape"] for p in Lp])
    Qsh = [Shape(q["mask"]) for q in Q]; Qd = [T.descriptor(s) for s in Qsh]
    hus, chs, dds = [], [], []
    for s, d in zip(Qsh, Qd):
        h, c, dd = Ldb.raw(s, d); hus.append(h); chs.append(c); dds.append(dd)
    hus, chs, dds = np.array(hus), np.array(chs), np.array(dds)
    s_k = np.median(dds.reshape(-1, 6), axis=0); s_k[s_k == 0] = dds.reshape(-1, 6).mean(0)[s_k == 0] + 1e-6
    m_str = float(np.median((dds / s_k).mean(-1)))
    M = T.Metric(float(np.median(hus)), float(np.median(chs)), s_k.astype(np.float32), m_str); log("calibrated")
    # ---- targets: 488 Hudd marks (mask from svg exactly as round 45), null pool
    R = T.ref_sets()["merchants_all"]; keys = [r["key"] for r in R]; assert len(keys) == 488
    marks = {r["key"]: T.svg_mask(r["path"], 300) for r in R}
    # Hudd 139 without its plate-number label (small separate component)
    def drop_small(m, frac=0.08):
        n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
        keep = np.zeros(m.shape, bool)
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] >= frac * st[1:, cv2.CC_STAT_AREA].max(): keep |= lab == i
        return keep
    m139 = marks["hudd.139"]; m139_nolabel = drop_small(m139)
    # the lower curled bar of 139 (render frame 400: rows 148-220, cols 120-385 of the 400-px raster; 300-px mask here)
    ras = T.raster_svg(open(BASE / "data31/merchant_marks/marks/139.svg").read(), 300)
    part = np.zeros_like(m139); sub = (ras < 170)
    part[int(148 * .75):int(222 * .75), int(120 * .75):int(385 * .75)] = sub[int(148 * .75):int(222 * .75), int(120 * .75):int(385 * .75)]
    NP = T.null_pool(); log("null pool", len(NP), "marks", len(keys))
    nulls_up = [p["shape"].mask for p in NP]
    voy = {}
    for n in (("lig_ch", "lig_cth", "lig_ckh") if not ONLY165 else ()):
        voy[n] = T.svg_mask(BASE / "results30/v2/glyphs" / f"{n}.svg", 1000)
    a165 = at165_masks()
    for _k in ("with_diagonal", "without_diagonal", "corrected_head_stem", "corrected_head_stem_foot"): voy["at165_" + _k] = a165[_k]
    res = {}
    for fast in (False, True):
        tag = "fast_hand" if fast else "clean"
        with Pool(2) as p:
            mk_sh = p.starmap(to_shape, [(marks[k], fast) for k in keys for _ in (0,)])
            # 8 orientations
            mk8 = p.starmap(to_shape, [(T.orient(m.mask, o) if not fast else T.orient(marks[k] if False else m.mask, o), False) for k, m in zip(keys, mk_sh) for o in range(8)])
            nl = p.starmap(to_shape, [(m, fast) for m in nulls_up])
        db = T.DB(mk8); log(tag, "marks built")
        def D_to_all(sh):
            hu, ch, dd = db.raw(sh, T.descriptor(sh)); return M.combine(hu, ch, dd)[2].reshape(len(keys), 8)
        # null letters as queries: best of 488 (e8)
        nd = np.array([T.descriptor(s) for s in nl]); edges = np.quantile(nd[:, 4], [.2, .4, .6, .8])
        cell = lambda d: int(np.digitize(d[4], edges)) * 4 + (1 if d[1] > 0 else 0) * 2 + (1 if d[3] > 0 else 0)
        ncell = np.array([cell(d) for d in nd])
        Dn = np.array([D_to_all(s) for s in nl])                      # (nNull, 488, 8)
        nbest = Dn.min((1, 2))
        res[tag] = {}
        def score(name, qmask, targets):
            sh = to_shape(qmask, fast); d = D_to_all(sh); e8 = d.min(1); order = np.argsort(e8); qc = cell(T.descriptor(sh))
            same = nbest[ncell == qc] if (ncell == qc).sum() >= 15 else nbest
            out = dict(best_mark=keys[int(order[0])], best_D=float(e8[order[0]]), p_query=float((1 + (same <= e8[order[0]]).sum()) / (1 + len(same))), n_matched_null=int(len(same)), targets={})
            for t in targets:
                j = keys.index(t); rank = int((e8 < e8[j]).sum()) + 1
                # null letters' distance to this specific target (e8)
                dnt = Dn[:, j, :].min(1)
                out["targets"][t] = dict(D=float(e8[j]), rank_of_488=rank, best_orientation=int(d[j].argmin()), p_pair=float((1 + (dnt <= e8[j]).sum()) / (1 + len(dnt))),
                                         percentile_of_null_best=float((nbest <= e8[j]).mean()))
            return out
        for name, m in voy.items():
            tg = ["hudd.93"] if name.startswith("at165") else ["hudd.139"]
            res[tag][name] = score(name, m, tg)
        # 139 without label, and the curled bar part, as TARGETS (extra columns computed directly)
        def extra_target(tmask, tname, qname):
            ts = to_shape(tmask, fast); t8 = T.DB([to_shape(T.orient(ts.mask, o), False) for o in range(8)])
            def d_q(sh):
                hu, ch, dd = t8.raw(sh, T.descriptor(sh)); return M.combine(hu, ch, dd)[2]
            sh = to_shape(voy[qname], fast); dq = float(d_q(sh).min())
            dnt = np.array([d_q(s).min() for s in nl])
            e8_all = D_to_all(sh).min(1)
            return dict(D=dq, rank_among_488_marks_plus_it=int((e8_all < dq).sum()) + 1, p_pair=float((1 + (dnt <= dq).sum()) / (1 + len(dnt))))
        if not ONLY165: res[tag]["eyre139_label_removed"] = {q: extra_target(m139_nolabel, "139", q) for q in ("lig_ch", "lig_cth", "lig_ckh")}
        if not ONLY165: res[tag]["eyre139_curled_bar_part"] = {q: extra_target(part, "part", q) for q in ("lig_ch", "lig_cth", "lig_ckh")}
        # positive control: Hudd 93 / 139 warped + rotated 90 deg as query must rank 1
        pc = {}
        for k in ("hudd.93", "hudd.139"):
            im = (~marks[k]).astype(np.uint8) * 255
            w = cv2.warpAffine(im, np.array([[.92, .1, 20], [-.1, .92, 30]], np.float32), im.shape[::-1], borderValue=255)
            q = np.rot90(w < 128)
            pc[k] = score("pc", q, [k])["targets"][k]
        res[tag]["positive_control_warped_rot90_query"] = pc
        # null control: random null letter as the query for 93: fraction ranking <= observed? (covered by p_query)
        log(tag, "scored")
    meta = dict(exploratory=True, preregistered=False, method="round-45 shape+structure metric (scripts45/451_shape_test.py code), 8 orientations, 488 Hudd marks, null = 37 scripts' letters (%d)" % len(NP),
                calibration="metric constants from v1 glyphs x Latin/Greek letters, as round 45; the same constants are used for the clean and the fast-hand run",
                fast_hand="4x upsample of the 48-grid normalised mask, closing, Zhang-Suen skeleton, spurs < 8% of height pruned, one pen width; applied to all 488 marks, all null letters, and the queries",
                at165_masks=dict(with_diagonal_box=a165["with_diagonal_box"], without_diagonal_box=a165["without_diagonal_box"], corrected_head_stem_box=a165["corrected_head_stem_box"], corrected_head_stem_foot_box=a165["corrected_head_stem_foot_box"],
                                 corrected="issue #181: diagonal + '<' (the tail of line 10's y) erased along their line; 'head_stem' = the new v2 @165, 'head_stem_foot' = the same plus the stem's landing on the 'o' of line 12 (one sign over two lines, candidate; the o is ZL ',o,' with uncertain spaces)", note="'with': keeps the long diagonal from the line above (box margin top 48 px) and is cut only from the next line; 'without': the diagonal erased above y=2697 and a 7-px strip erased along its line inside the glyph body (ownership uncertain there)"),
                eyre_note="Hudd 139's svg carries a small separate plate-number label; 'label_removed' drops components < 8% of the mark's largest; the curled bar is rows 148-220, cols 120-385 of a 400-px render (the staff stub through the bar stays in)")
    for name, keysel in ((("pair_165_hudd93.json", [k for k in voy if k.startswith("at165")]),) if ONLY165 else (("pair_165_hudd93.json", [k for k in voy if k.startswith("at165")]), ("pair_eyre139.json", ["lig_ch", "lig_cth", "lig_ckh"]))):
        out = {"meta": meta}
        for tag in res:
            out[tag] = {k: v for k, v in res[tag].items() if k in keysel or (name.startswith("pair_eyre") and k.startswith("eyre139")) or k.startswith("positive")}
        (CANON / name).write_text(json.dumps(out, indent=1))
    log("done")

if __name__ == "__main__":
    main()
