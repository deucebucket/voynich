#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 95 / font v3, step 1: second-pass crops, unified and per-scribe masters, completeness check, scribe test.

Owner (verbatim): [project hypothesis, see Research Questions in the ledger]

Stages (python3 scripts95/951_masters.py [crops] [masters] [summary]):
  crops    every round-22 aligned spot of the common units on all 90 aligned pages (hand-balanced sample, at most
           CAP per hand and unit), taken with its OWN ink (common95.crop_own: tails from other lines and neighbours'
           strokes removed; clipped / interline / joined / box-cut flagged), plus the round-28 eye/feature-labelled
           gallows variants and paragraph-initial gallows (wide window, for the roof).  -> results95/work/crops/*.pkl
  masters  per glyph: quality score of every crop (shape vs the v2 master, skeleton coverage = complete strokes,
           ink outside the expected shape = foreign ink, flags); unified master = registered mean of the best
           20-60 clean crops with a per-hand quota; COMPLETENESS check (every stroke present in >= 70% of the top
           crops must be in the master; strokes supported by < 40% are extra) with automatic fix; every clean crop
           registered to the master; per-hand masters (>= MIN_HAND clean crops); nearest-hand-master classifier
           (train half of each hand's pages, test the other half; page-level label-permutation null, 30 seeds;
           planted-shear positive control; unplanted same-hand split negative control), on all pages and on herbal
           pages only.  -> results95/work/masters/<glyph>.npz + .json
  summary  results95/font_v3/masters.json, hand_test.json
CPU only, <= 3 processes, no network.
"""
import collections
import json
import pickle
import sys
import multiprocessing as mp
from pathlib import Path

import numpy as np
import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common95 as K  # noqa: E402
from common95 import E, C, XH, CH, CW, BASE_ROW  # noqa: E402

CAP = 160               # crops per hand and unit (hand-balanced sample)
MIN_UNITS = 20          # units with fewer aligned spots are not mastered here (they keep v2 shapes)
KEEP_MIN, KEEP_MAX = 20, 60
MIN_HAND = 8            # clean crops a hand needs for its own master
REG_PER_HAND = 150
NULL_SEEDS = 30
WORKERS = 3
CROPS = K.WORK / "crops"
MAST = K.WORK / "masters"
VARIANT_NAMES = ("p_flatbar", "p_hook", "f_flatbar", "f_hook", "t_flatbar", "t_hook")


# ------------------------------------------------------------------ crops
def _crop_job(args):
    page, items = args
    cv2.setNumThreads(1)
    out = []
    for name, r, extra in items:
        try:
            if name.startswith("para_"):
                c = K.crop_gallows_wide(r)
                fl = dict(clipped=False, interline=False, joined=False, foreign=0.0, boxcut=False)
            elif name in VARIANT_NAMES:
                c = E.crop_gallows(r)
                fl = dict(clipped=False, interline=False, joined=False, foreign=0.0, boxcut=False)
            else:
                c, fl = K.crop_any(r)
        except Exception as ex:                       # a broken box: skip, count it
            c, fl = None, dict(error=str(ex)[:80])
        if c is None or c.max() <= 0:
            continue
        meta = dict(page=page, line=r.get("line"), box=[int(v) for v in r["box"]], hand=extra["hand"],
                    section=extra["section"], src=extra["src"])
        out.append((name, K.pack(c), meta, fl))
    return out


def stage_crops():
    pm = K.page_meta()
    pfl = K.para_first_lines()
    rp = K.WORK / "recs.pkl"                   # own intermediate (round-22 alignment, ~1 min to recompute)
    if rp.exists():
        recs = pickle.load(open(rp, "rb"))
    else:
        recs, _, _, _ = C.aligned_records_with_index()
        K.WORK.mkdir(parents=True, exist_ok=True)
        pickle.dump(recs, open(rp, "wb"))
    rng = np.random.default_rng(K.SEED)
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    para = collections.defaultdict(list)
    for r in recs:
        u = r["unit"]
        if u.startswith("@") or u in ("b", "j", "c", "h", "'", "x", "v"):
            continue
        hand = pm.get(r["page"], ("?",))[0]
        by[u][hand].append(r)
        if u in "kptf" and r["uidx"] == 0 and r["line"] in pfl:
            para[u].append(r)
    jobs = collections.defaultdict(list)
    plan = {}
    for u, hs in by.items():
        if sum(len(v) for v in hs.values()) < MIN_UNITS:
            continue
        name = K.UNIT_NAME.get(u, u)
        plan[name] = {}
        for h, rs in hs.items():
            if len(rs) > CAP:
                rs = [rs[i] for i in sorted(rng.choice(len(rs), CAP, replace=False))]
            plan[name][h] = len(rs)
            for r in rs:
                jobs[r["page"]].append((name, r, dict(hand=h, section=pm.get(r["page"], ("?", "?"))[1], src="r22-aligned")))
    for u, rs in para.items():
        plan["para_" + u] = {"all": len(rs)}
        for r in rs:
            jobs[r["page"]].append(("para_" + u, r, dict(hand=pm.get(r["page"], ("?",))[0],
                                                         section=pm.get(r["page"], ("?", "?"))[1], src="r22-para-initial")))
    # round-28 gallows variants (eye labels first, then the round-28 automatic left-element feature)
    meta = json.loads((E.R28 / "gallows_meta.json").read_text())["records"]
    eye = {}
    for f in ("eye_labels_tuning.txt", "eye_labels_heldout.txt"):
        p = E.R28 / f
        if p.exists():
            for line in p.read_text().splitlines():
                q = line.split()
                if len(q) >= 3 and q[0].isdigit():
                    eye[int(q[0])] = (q[1], q[2])
    feat = {r["id"]: r for r in json.loads((E.R28 / "features.json").read_text())["records"]}
    lines22 = {}
    for pg in json.loads((E.R22 / "transcription_auto.json").read_text())["pages"]:
        for ln in pg["lines"]:
            lines22[ln["line"]] = (float(ln["cy"]), float(ln["xh"]))
    for name in VARIANT_NAMES:
        letter, kind = name.split("_")
        want = {"flatbar": "bar", "hook": "hook"}[kind]
        ids = [(i, "r28-eye") for i, (le, _) in eye.items() if meta[i]["unit"] == letter and le == want]
        ids += [(i, "r28-feature") for i, f in feat.items() if meta[i]["unit"] == letter and f.get("left") == want and i not in eye]
        plan[name] = {"eye": sum(s == "r28-eye" for _, s in ids), "feature": sum(s == "r28-feature" for _, s in ids)}
        for i, src in ids:
            m = meta[i]
            if m["line"] not in lines22:
                continue
            cy, xh = lines22[m["line"]]
            r = dict(page=m["page"], line=m["line"], box=m["box"], cy=cy, xh=xh, unit=letter)
            jobs[m["page"]].append((name, r, dict(hand=pm.get(m["page"], ("?",))[0],
                                                  section=pm.get(m["page"], ("?", "?"))[1], src=src)))
    CROPS.mkdir(parents=True, exist_ok=True)
    allc = collections.defaultdict(list)
    with mp.Pool(WORKERS) as pool:
        for res in pool.imap_unordered(_crop_job, sorted(jobs.items()), chunksize=1):
            for name, pk, meta_, fl in res:
                allc[name].append((pk, meta_, fl))
    for name, items in allc.items():
        with open(CROPS / f"{name}.pkl", "wb") as fh:
            pickle.dump(items, fh)
    K.dump(K.WORK / "crop_plan.json", dict(plan=plan, got={n: len(v) for n, v in allc.items()}))
    print("crops:", {n: len(v) for n, v in sorted(allc.items())})


# ------------------------------------------------------------------ masters
def v2_ref(name):
    z = np.load(E.OUT / "canon" / "v2_shapes.npz")
    key = {"lig_" + u: u for u in E.LIGS}.get(name, name)
    if name.startswith("para_"):
        key = name[5:]
    if key in z.files:
        return K.v2_to_canvas(z[key]) > 0.5
    return None


def score_crop(m, c, fl, ref, ref_sk, ref_far):
    """m: clean mask of crop c.  Returns (score, parts, dx, dy)."""
    if ref is None:
        ink = m > 0.5
        return 0.5, dict(ncc=None, coverage=None, extra=None), 0, 0
    dx, dy, ncc = K.best_shift(cv2.GaussianBlur(ref.astype(np.float32), (0, 0), 2), cv2.GaussianBlur(m, (0, 0), 2), sh=30)
    ms = K.shift_img(m, dx, dy) > 0.5
    cov = float((ref_sk & K.dil(ms, 3)).sum() / max(ref_sk.sum(), 1))
    extra = float((ms & ~ref_far).sum() / max(ms.sum(), 1))
    contrast = float(np.clip(c[m > 0.5].mean(), 0, 1)) if (m > 0.5).any() else 0
    pen = 0.3 * fl.get("clipped", False) + 0.3 * fl.get("interline", False) + 0.15 * fl.get("boxcut", False) + \
        0.05 * fl.get("joined", False) + 0.5 * fl.get("foreign", 0.0)
    s = 0.35 * ncc + 0.35 * cov + 0.15 * (1 - min(1.0, extra * 2)) + 0.05 * contrast + 0.1 - pen
    return float(s), dict(ncc=round(ncc, 3), coverage=round(cov, 3), extra=round(extra, 3)), dx, dy


def register(ref, masks, scales=(0.94, 1.0, 1.06)):
    al = [C.ecc_align(ref, m, scales=scales) for m in masks]
    return np.array([a for a, _ in al], np.float32), [c for _, c in al]


def _holes(m, min_area=None):
    """number of enclosed background regions (loops / bowls) of at least (0.12 x-height)^2."""
    min_area = min_area or (0.12 * XH) ** 2
    inv = (~m).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(inv, 4)
    H, W = m.shape
    return int(sum(1 for i in range(1, n) if st[i, 4] >= min_area and st[i, 0] > 0 and st[i, 1] > 0
                   and st[i, 0] + st[i, 2] < W and st[i, 1] + st[i, 3] < H))


def _gaps(req, M, r, min_len):
    """gap detector: pieces of the consensus centre line (support >= 0.7) of >= min_len px not within r px of M."""
    miss = req & ~K.dil(M, r)
    n, lab, st, _ = cv2.connectedComponentsWithStats(K.dil(miss, 1).astype(np.uint8), 8)
    return int(sum(1 for i in range(1, n) if ((lab == i) & miss).sum() >= min_len))


def completeness(M0, P, regs, r=3, min_len=None):
    """Skeleton-coverage completeness of a master against its registered top crops, with automatic fix.
    support D = share of crops with ink within r px.  Required strokes = skeleton of D >= 0.7; a required
    piece of >= min_len skeleton px not within r px of the master is a MISSING stroke: filled from the crops'
    own mean (P >= 0.3 near it), else drawn at the master's pen width.  Master skeleton with D < 0.4 is EXTRA:
    a master component whose mean support is < 0.4 is removed, other extra pieces are listed."""
    min_len = min_len or int(0.15 * XH)
    D = np.mean([K.dil(m > 0.5, r) for m in regs], 0)
    req = K.thin(D >= 0.7)
    covered0 = req & K.dil(M0, r)
    cov0 = float(covered0.sum() / max(req.sum(), 1))
    # pen width of the crops themselves (median), not of the averaged master, which is thinner where crops disagree
    pens = [K.pen_width(m > 0.5) for m in regs[:20]]
    pen = max(2.0, float(np.median([p_ for p_ in pens if p_ > 0])) if any(p_ > 0 for p_ in pens) else K.pen_width(M0))
    gaps_before = _gaps(req, M0, r, min_len)
    holes_crops = [_holes(m > 0.5) for m in regs]
    h_maj = max([h for h in range(0, 6) if np.mean([x >= h for x in holes_crops]) >= 0.7] or [0])
    holes_before = _holes(M0)
    # stroke-preserving master: the pixel majority PLUS the crops' consensus centre line (support >= 0.6) re-inked at
    # the crops' median pen width, so a thin stroke or a loop that the misaligned average thins away stays continuous
    M = M0 | K.dil(K.thin(D >= 0.6), pen / 2)
    miss = req & ~K.dil(M0, r)
    n, lab, st, _ = cv2.connectedComponentsWithStats(K.dil(miss, 1).astype(np.uint8), 8)
    missing = []
    for i in range(1, n):
        piece = (lab == i) & miss
        L = int(piece.sum())
        if L < min_len:
            continue
        ys, xs = np.nonzero(piece)
        fill = (P >= 0.3) & K.dil(piece, pen)
        M |= fill
        if not (piece & K.dil(M, r)).sum() >= 0.8 * L:
            M |= K.dil(piece, pen / 2)
        missing.append(dict(len_px=L, box=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]))
    # extras
    removed = []
    n, lab, st, _ = cv2.connectedComponentsWithStats(M.astype(np.uint8), 8)
    for i in range(1, n):
        comp = lab == i
        if D[comp].mean() < 0.4 and comp.sum() < 0.5 * M.sum():
            M &= ~comp
            ys, xs = np.nonzero(comp)
            removed.append(dict(area=int(comp.sum()), box=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]))
    sk = K.thin(M)
    unsup = sk & (D < 0.4)
    n, lab, st, _ = cv2.connectedComponentsWithStats(K.dil(unsup, 1).astype(np.uint8), 8)
    extra = []
    for i in range(1, n):
        piece = (lab == i) & unsup
        if piece.sum() >= min_len:
            ys, xs = np.nonzero(piece)
            extra.append(dict(len_px=int(piece.sum()), box=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]))
    cov1 = float((req & K.dil(M, r)).sum() / max(req.sum(), 1))
    sk_sup = float((sk & (D >= 0.4)).sum() / max(sk.sum(), 1))
    holes_after = _holes(M)
    if holes_after < h_maj:                        # a loop most crops close is still open: close it at pen width
        Mc = cv2.morphologyEx(M.astype(np.uint8), cv2.MORPH_CLOSE, K.disk(max(1, pen / 2))) > 0
        if _holes(Mc) >= h_maj:
            M = Mc
            holes_after = _holes(M)
    gaps_after = _gaps(req, M, r, min_len)
    return M, dict(n_crops=len(regs), required_px=int(req.sum()), coverage_before=round(cov0, 3), coverage_after=round(cov1, 3),
                   gaps_before=gaps_before, gaps_after=gaps_after, loops_in_70pct_of_crops=h_maj, loops_master_before=holes_before,
                   loops_master_after=holes_after, loop_closed=bool(holes_after >= h_maj), crops_pen_px=round(pen, 2),
                   missing_strokes_fixed=missing, extra_components_removed=removed, extra_strokes_flagged=extra,
                   master_skeleton_supported=round(sk_sup, 3), pen_px=round(pen, 2),
                   passed=bool(cov1 >= 0.95 and not extra))


def quotas(by_hand, k):
    hs = [h for h, v in by_hand.items() if len(v) >= 3]
    if not hs:
        return {}
    w = {h: np.sqrt(len(by_hand[h])) for h in hs}
    tot = sum(w.values())
    q = {h: min(len(by_hand[h]), int(round(k * w[h] / tot))) for h in hs}
    return q


def ncc_small(a, b):
    a = a - a.mean()
    b = b - b.mean()
    return float((a * b).sum() / max(np.sqrt((a * a).sum() * (b * b).sum()), 1e-9))


def _prep(m):
    return cv2.resize(cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.0), (CW // 2, CH // 2), interpolation=cv2.INTER_AREA)


def classify_eval(items, rng, min_train=MIN_HAND, min_test=5, label_perm=None, require=None):
    """items: list of (prepped registered mask, hand, page, score).  Page-half split per hand; masters = mean of
    the train crops (best 40 by score); test crops -> highest NCC master.  Returns dict or None."""
    pages_by_hand = collections.defaultdict(set)
    for _, h, p, _ in items:
        pages_by_hand[h].add(p)
    lab_of_page = {}
    for h, ps in pages_by_hand.items():
        for p in ps:
            lab_of_page[p] = h
    if label_perm is not None:              # null: hand labels permuted among pages (page counts per hand kept)
        ps = sorted(lab_of_page)
        labs = [lab_of_page[p] for p in ps]
        labs = list(label_perm.permutation(labs))
        lab_of_page = dict(zip(ps, labs))
        pages_by_hand = collections.defaultdict(set)
        for p, h in lab_of_page.items():
            pages_by_hand[h].add(p)
    train_pages = set()
    for h, ps in sorted(pages_by_hand.items()):
        ps = sorted(ps)
        if len(ps) < 2:
            continue
        sel = rng.permutation(len(ps))[: len(ps) // 2]
        train_pages |= {ps[i] for i in sel}
    tr = collections.defaultdict(list)
    te = collections.defaultdict(list)
    for x, _, p, s in items:
        h = lab_of_page[p]
        (tr if p in train_pages else te)[h].append((s, x))
    hands = sorted(h for h in tr if len(tr[h]) >= min_train and len(te.get(h, [])) >= min_test)
    if len(hands) < 2 or (require is not None and hands != list(require)):
        return None                       # a null draw must test the same set of hands as the real split (same chance)
    masters = {h: np.mean([x for _, x in sorted(tr[h], key=lambda t: -t[0])[:40]], 0) for h in hands}
    per = {}
    for h in hands:
        ok = 0
        for _, x in te[h]:
            pred = max(hands, key=lambda g: ncc_small(x, masters[g]))
            ok += pred == h
        per[h] = (ok, len(te[h]))
    bal = float(np.mean([a / b for a, b in per.values()]))
    return dict(hands=hands, balanced_acc=bal, chance=1 / len(hands), per_hand={h: dict(correct=a, n=b) for h, (a, b) in per.items()})


def hand_tests(regs, hands_, pages, scores, sections, seed):
    """the scribe classifier on one glyph: all pages, herbal only; null; positive / negative controls."""
    out = {}
    prepped = [_prep(m) for m in regs]
    for scope in ("all", "herbal"):
        items = [(x, h, p, s) for x, h, p, s, se in zip(prepped, hands_, pages, scores, sections)
                 if h in K.HANDS and (scope == "all" or se == "herbal")]
        real = [classify_eval(items, np.random.default_rng(seed + i)) for i in range(5)]   # 5 page splits
        real = [r for r in real if r]
        if not real:
            out[scope] = None
            continue
        acc = float(np.mean([r["balanced_acc"] for r in real]))
        nulls, tries = [], 0
        while len(nulls) < NULL_SEEDS and tries < 400:
            r = classify_eval(items, np.random.default_rng(seed + 100 + tries), label_perm=np.random.default_rng(seed + 1000 + tries),
                              require=real[0]["hands"])
            tries += 1
            if r:
                nulls.append(r["balanced_acc"])
        mu, sd = (float(np.mean(nulls)), float(np.std(nulls, ddof=1))) if len(nulls) > 2 else (None, None)
        out[scope] = dict(hands=real[0]["hands"], balanced_acc=round(acc, 3), chance=round(real[0]["chance"], 3),
                          per_hand=real[0]["per_hand"], n_splits=len(real),
                          null=dict(kind="hand labels permuted among pages; draws kept only when the same hands pass the crop minimums (same chance level)",
                                    seeds=len(nulls), draws_tried=tries, mean=round(mu, 3) if mu else None,
                                    sd=round(sd, 4) if sd else None,
                                    z=round((acc - mu) / sd, 2) if sd else None, ratio=round(acc / mu, 2) if mu else None))
    # controls on hand-1 crops only: split its pages in two; B sheared (planted) vs not (unplanted)
    h1 = [(x, p, s, m) for x, h, p, s, m in zip(prepped, hands_, pages, scores, regs) if h == "1"]
    if len(h1) >= 30:
        ps = sorted({p for _, p, _, _ in h1})
        rng = np.random.default_rng(seed + 7)
        B = {ps[i] for i in rng.permutation(len(ps))[: len(ps) // 2]}
        Msh = np.array([[1, 0.18, -0.18 * BASE_ROW], [0, 1, 0]], np.float32)
        planted, unplanted = [], []
        for x, p, s, m in h1:
            lab = "B" if p in B else "A"
            unplanted.append((x, lab, p, s))
            if lab == "B":
                ms = cv2.warpAffine(m.astype(np.float32), Msh, (CW, CH))
                planted.append((_prep(ms), lab, p, s))
            else:
                planted.append((x, lab, p, s))
        def run(items):
            # here the label is the planted group, not a hand: rename to reuse classify_eval
            rs = [classify_eval(items, np.random.default_rng(seed + 50 + i), min_train=5, min_test=3) for i in range(5)]
            rs = [r for r in rs if r]
            return round(float(np.mean([r["balanced_acc"] for r in rs])), 3) if rs else None
        out["control_planted_shear"] = run(planted)
        out["control_same_hand_split"] = run(unplanted)
    return out


def _master_job(name):
    cv2.setNumThreads(1)
    items = pickle.load(open(CROPS / f"{name}.pkl", "rb"))
    ref = v2_ref(name)
    ref_sk = K.thin(ref) if ref is not None else None
    ref_far = K.dil(ref, 6) if ref is not None else None
    rows = []
    for pk, meta, fl in items:
        c = K.unpack(pk)
        m = E.clean_patch(c, xh_canvas=XH)
        if (m > 0.5).sum() < 30:
            continue
        s, parts, dx, dy = score_crop(m, c, fl, ref, ref_sk, ref_far)
        clean = not (fl.get("clipped") or fl.get("interline") or fl.get("boxcut")) and \
            (parts["coverage"] is None or parts["coverage"] >= 0.6)
        # ink ownership (stroke traces): ink written low / high from another line is not this line's glyph
        own = K.ink_owner(meta["page"], meta["box"], meta.get("line") or "") if meta.get("line") else dict(owner=None)
        misowned = own.get("owner") is not None and own["owner"] != own["label"] and own["share"] >= 0.6
        c112 = K.r112_clean(meta["page"], meta.get("line"), meta["box"]) if meta.get("line") else None
        if c112 is False:                          # round 112 mess label (INTRUSION/MERGED/FRAGMENT/...): dropped as well
            misowned = True
        meta = dict(meta, ink_owner=own.get("owner"), ink_owner_share=own.get("share"))
        rows.append(dict(c=c, m=m, s=s, parts=parts, meta=meta, fl=fl, clean=clean and not misowned, misowned=misowned,
                         own_checked=own.get("owner") is not None))
    info = dict(name=name, n_candidates=len(items), n_scored=len(rows), n_clean=sum(r["clean"] for r in rows),
                hands_candidates=dict(collections.Counter(r["meta"]["hand"] for r in rows)),
                hands_clean=dict(collections.Counter(r["meta"]["hand"] for r in rows if r["clean"])),
                ownership=dict(checked=sum(r["own_checked"] for r in rows), misowned=sum(r["misowned"] for r in rows),
                               misowned_otherwise_clean=sum(1 for r in rows if r["misowned"] and not (r["fl"].get("clipped") or
                                                            r["fl"].get("interline") or r["fl"].get("boxcut"))),
                               misowned_examples=[dict(page=r["meta"]["page"], line=r["meta"].get("line"), box=r["meta"]["box"],
                                                       owner=r["meta"]["ink_owner"]) for r in rows if r["misowned"]][:20]),
                flags=dict(clipped=sum(bool(r["fl"].get("clipped")) for r in rows),
                           interline=sum(bool(r["fl"].get("interline")) for r in rows),
                           boxcut=sum(bool(r["fl"].get("boxcut")) for r in rows),
                           joined=sum(bool(r["fl"].get("joined")) for r in rows),
                           foreign_removed=sum(r["fl"].get("foreign", 0) > 0 for r in rows)))
    clean = sorted([r for r in rows if r["clean"]], key=lambda r: -r["s"])
    need = MIN_HAND
    if len(clean) < need:
        info["status"] = f"too few clean crops ({len(clean)} < {need}): not mastered, v2 shape kept"
        K.dump(MAST / f"{name}.json", info)
        np.savez_compressed(MAST / f"{name}.npz", top=np.array([(r["c"] * 255).astype(np.uint8) for r in clean[:12]]) if clean else np.zeros((0, CH, CW), np.uint8))
        return name, info
    k = len(clean) if len(clean) <= KEEP_MIN else min(KEEP_MAX, max(KEEP_MIN, len(clean) // 4))
    byh = collections.defaultdict(list)
    for r in clean:
        byh[r["meta"]["hand"]].append(r)
    q = quotas(byh, k)
    kept = []
    for h, n in q.items():
        kept += byh[h][:n]
    ids = {id(r) for r in kept}
    for r in clean:
        if len(kept) >= k:
            break
        if id(r) not in ids:
            kept.append(r)
            ids.add(id(r))
    kept.sort(key=lambda r: -r["s"])
    masks = [r["m"] for r in kept]
    refm = masks[0]
    for _ in range(2):
        stack, eccs = register(refm, masks)
        refm = (stack.mean(0) >= 0.5).astype(np.float32)
    P = stack.mean(0)
    M0 = P >= 0.5
    M, comp = completeness(M0, P, stack)
    ious = [K.iou(a > 0.5, M) for a in stack]
    info.update(status="mastered", n_used=len(kept), hands_used=dict(collections.Counter(r["meta"]["hand"] for r in kept)),
                iou_mean=round(float(np.mean(ious)), 3), iou_min=round(float(np.min(ious)), 3), ecc_mean=round(float(np.mean(eccs)), 3),
                score_top=round(kept[0]["s"], 3), score_cut=round(kept[-1]["s"], 3), completeness=comp,
                iou_with_v2=round(K.iou(M, ref), 3) if ref is not None else None,
                top_sources=[r["meta"] for r in kept[:12]])
    save = dict(P=P.astype(np.float16), M=M, M0=M0, top=np.array([(r["c"] * 255).astype(np.uint8) for r in kept[:12]]),
                top_reg=np.array([(a > 0.5) for a in stack[:12]]))
    # every clean crop (capped per hand) registered to the unified master, for hand masters and the scribe test
    pool = []
    for h, rs in byh.items():
        pool += rs[:REG_PER_HAND]
    if not (name in VARIANT_NAMES or name.startswith("para_")):
        regs, _ = register(M.astype(np.float32), [r["m"] for r in pool])
        hands_ = [r["meta"]["hand"] for r in pool]
        hand_info = {}
        for h in K.HANDS:
            idx = [i for i, hh in enumerate(hands_) if hh == h]
            if len(idx) < MIN_HAND:
                hand_info[h] = dict(status="fallback", n_clean=len(idx))
                continue
            idx = sorted(idx, key=lambda i: -pool[i]["s"])[:40]
            st_h = regs[idx]
            Ph = st_h.mean(0)
            Mh0 = Ph >= 0.5
            Mh, comp_h = completeness(Mh0, Ph, st_h)
            hand_info[h] = dict(status="own master", n_clean=sum(1 for hh in hands_ if hh == h), n_used=len(idx),
                                iou_with_unified=round(K.iou(Mh, M), 3), completeness=comp_h,
                                pages=sorted({pool[i]["meta"]["page"] for i in idx}),
                                top_sources=[pool[i]["meta"] for i in idx[:6]])
            save[f"P_h{h}"] = Ph.astype(np.float16)
            save[f"M_h{h}"] = Mh
            save[f"top_h{h}"] = np.array([(pool[i]["c"] * 255).astype(np.uint8) for i in idx[:6]])
        info["hands"] = hand_info
        info["hand_test"] = hand_tests([a > 0.5 for a in regs], hands_, [r["meta"]["page"] for r in pool],
                                       [r["s"] for r in pool], [r["meta"]["section"] for r in pool], K.SEED)
    np.savez_compressed(MAST / f"{name}.npz", **save)
    K.dump(MAST / f"{name}.json", info)
    return name, info


def stage_masters(only=None):
    MAST.mkdir(parents=True, exist_ok=True)
    names = sorted(p.stem for p in CROPS.glob("*.pkl"))
    if only:
        names = [n for n in names if n in only]
    sizes = {n: (CROPS / f"{n}.pkl").stat().st_size for n in names}
    names.sort(key=lambda n: -sizes[n])
    with mp.Pool(WORKERS) as pool:
        for name, info in pool.imap_unordered(_master_job, names, chunksize=1):
            comp = info.get("completeness") or {}
            print(name, info.get("status"), info.get("n_used"), info.get("iou_mean"), comp.get("coverage_before"),
                  comp.get("coverage_after"), len(comp.get("missing_strokes_fixed", [])), len(comp.get("extra_strokes_flagged", [])),
                  flush=True)


def aligned_iou(a, b):
    """IoU of two masks after the best translation (the masters sit where their reference crop sat)."""
    dx, dy, _ = K.best_shift(cv2.GaussianBlur(a.astype(np.float32), (0, 0), 2), cv2.GaussianBlur(b.astype(np.float32), (0, 0), 2), sh=40)
    return K.iou(a, K.shift_img(b, dx, dy) > 0.5)


def stage_summary():
    out, ht = {}, {}
    for p in sorted(MAST.glob("*.json")):
        d = json.loads(p.read_text())
        if d.get("status") == "mastered" and "iou_with_v2_aligned" not in d:
            ref = v2_ref(d["name"])
            if ref is not None:
                d["iou_with_v2_unaligned"] = d.pop("iou_with_v2", None)
                d["iou_with_v2"] = round(aligned_iou(ref, np.load(MAST / f"{d['name']}.npz")["M"]), 3)
                d["iou_with_v2_aligned"] = True
                K.dump(p, d)
        out[d["name"]] = {k: v for k, v in d.items() if k != "hand_test"}
        if d.get("hand_test"):
            ht[d["name"]] = d["hand_test"]
    # overall scribe test: pooled per-glyph balanced accuracies (mean over glyphs that have >= 2 hands)
    agg = {}
    for scope in ("all", "herbal"):
        rows = [(n, v[scope]) for n, v in ht.items() if v.get(scope)]
        if rows:
            accs = [r["balanced_acc"] for _, r in rows]
            nul = [r["null"]["mean"] for _, r in rows if r["null"]["mean"] is not None]
            agg[scope] = dict(n_glyphs=len(rows), mean_balanced_acc=round(float(np.mean(accs)), 3),
                              mean_chance=round(float(np.mean([r["chance"] for _, r in rows])), 3),
                              mean_null=round(float(np.mean(nul)), 3) if nul else None,
                              glyphs_z_over_3=sorted(n for n, r in rows if (r["null"]["z"] or 0) >= 3),
                              ranking=sorted(((n, r["balanced_acc"], r["null"]["z"]) for n, r in rows), key=lambda t: -(t[2] or 0)))
    ctrl = {n: dict(planted=v.get("control_planted_shear"), same_hand=v.get("control_same_hand_split")) for n, v in ht.items()}
    K.dump(K.OUT / "masters.json", dict(note="per glyph: crops, flags, hand coverage, unified master quality, completeness check, "
                                             "per-hand masters (scripts95/951_masters.py)", glyphs=out))
    K.dump(K.OUT / "hand_test.json", dict(
        method="nearest per-hand master (mean of the best 40 train crops of each hand, all crops registered to the unified "
               "master) on held-out pages: each hand's pages split in half, 5 seeded splits; balanced accuracy vs chance 1/k; "
               "null = hand labels permuted among pages (30 seeds); positive control = hand-1 pages split in two and one half "
               "sheared by 0.18 (planted scribe difference); negative control = same split, no shear (expect ~0.5). "
               "Scope 'herbal' holds section fixed (hand and section are confounded).",
        overall=agg, controls=ctrl, per_glyph=ht))
    print(json.dumps(agg, indent=1)[:3000])


if __name__ == "__main__":
    args = sys.argv[1:] or ["crops", "masters", "summary"]
    only = [a[5:] for a in args if a.startswith("only=")]
    for s in args:
        if s.startswith("only="):
            continue
        if s == "masters":
            stage_masters(only or None)
        else:
            globals()["stage_" + s]()
