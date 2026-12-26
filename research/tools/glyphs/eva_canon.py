#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Canonical Voynich EVA glyph set (v2): dedupe, best-exemplar masters, matched-filter check, rebuild.

Owner (verbatim): [project hypothesis, see Research Questions in the ledger]

Stages (results in results30/canon/ and results30/v2/; v1 files in results30/ are left as they are):

1. dedupe   Every pair of traced v1 glyphs is compared by shape (aspect-preserving normalised raster: IoU
            and symmetric chamfer, times a size ratio).  Suspected doubles (similarity >= SIM_LIST, plus the
            named pairs) get a recommendation, by fixed rules:
              * same round-35 same-shape group (results35/eye_groups.json)        -> merge into one master
              * odd code that looks like an EVA glyph AND RF1b reads it as that   -> merge (alias of the letter)
              * round-28 gallows variants (p/f/t flat-bar, hook, mixed)           -> keep (round 28's question)
              * two EVA letters / ligatures                                       -> keep (the transcription
                separates them); flagged if their v1 shapes are near-identical
              * anything else                                                     -> keep, listed for review
            Writes canon/doubles.json and canon/doubles.png.
2. masters  For each kept glyph: many full-resolution crops (round-22 alignments, round-28 gallows crops,
            round-35 odd-glyph boxes, round-26 ring crops, the v1 picks), excluding the 10 held-out pages.
            Each crop is scored (shape agreement with the v1 glyph, stroke contrast, stray ink / neighbours,
            ink cut by the crop edge); the top 20-50 are registered to a reference by translation + rotation +
            scale (OpenCV ECC, euclidean motion over a small scale grid), twice (reference = best crop, then
            the first master).  Master = pixel-wise majority of the registered ink masks (a registered median).
            Best exemplar = the kept crop closest to the master.  Negative = the inverted, zero-mean master
            (a matched filter).  Writes canon/masters/, canon/exemplars/, canon/negatives/ (PNG), canon/
            templates.npz and canon/masters.json (quality per glyph).
3. check    The negatives as matched filters on 10 held-out pages (never used for any master):
            (a) sliding detection along every line, counts per glyph vs the ZL counts of the same lines;
            (b) classification of every aligned glyph spot (round-22 aligner, 1:1 / 2:1), agreement with the
                corpus-10b (ZL) unit, top confusions, and a null (labels shuffled within page, 30 seeds);
            (c) spots where the template confidently disagrees with ZL, with RF1b's reading of the same spot.
            Writes canon/check.json, canon/flags.json, canon/flags.png.
4. build    Font + SVGs + parts from the masters into results30/v2/ (voynich_eva_v2.ttf / .woff2 /
            _workshop.ttf, glyphs/, parts/, glyph_table.json), and canon/specimen_v1_v2.png.

Usage: python3 tools/glyphs/eva_canon.py [stage ...]   (default: all four).  CPU only, no network.
"""
import collections
import difflib
import itertools
import json
import re
import sys

import numpy as np
import cv2

from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from glyphs import eva_font as E  # noqa: E402
from glyphs import align  # noqa: E402

BASE = E.BASE
CANON = E.OUT / "canon"
V2 = E.OUT / "v2"
R35 = BASE / "results35"
RF1B = BASE / "ledger" / "sources" / "voynich_nu_transliterations" / "RF1b-e.txt"
SEED = 20261121
N_HELDOUT = 10
SIM_LIST = 0.62
KEEP_MIN, KEEP_MAX = 20, 50
CAND_MAX = 300
VARIANT_FAMILIES = [{"p", "p_flatbar", "p_hook", "p_mixed"}, {"f", "f_flatbar", "f_hook"}, {"t", "t_flatbar", "t_hook"}]
NAMED_PAIRS = [("lig_cth", "lig_ckh"), ("at150", "lig_ch"), ("at148", "lig_cph"), ("p", "p_hook"), ("p", "p_flatbar"),
               ("p", "p_mixed"), ("f", "f_hook"), ("f", "f_flatbar"), ("t", "t_hook"), ("t", "t_flatbar"), ("k", "t_hook")]
# which EVA glyph an EVA string from RF1b names
RF_TO_GLYPH = {"ch": "lig_ch", "sh": "lig_sh", "cth": "lig_cth", "ckh": "lig_ckh", "cph": "lig_cph", "cfh": "lig_cfh"}
VARIANT_BASE = {"p_flatbar": "p", "p_hook": "p", "p_mixed": "p", "f_flatbar": "f", "f_hook": "f", "t_flatbar": "t",
                "t_hook": "t"}


def dump(p, o):
    E.dump(p, o)


def heldout_pages():
    tr = json.loads((E.R22 / "transcription_auto.json").read_text())
    pages = sorted(str(p["page"]) for p in tr["pages"])
    rng = np.random.default_rng(SEED)
    return sorted(rng.choice(pages, N_HELDOUT, replace=False).tolist())


def name_of_unit(u):
    return RF_TO_GLYPH.get(u, u)


# ------------------------------------------------------------------ 1. dedupe
def raster_glyphs(font_path, names_cps, size=200):
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(str(font_path), size)
    out = {}
    for name, cp in names_cps:
        im = Image.new("L", (3 * size, 3 * size), 0)
        ImageDraw.Draw(im).text((size, 2 * size), chr(cp), font=f, fill=255, anchor="ls")
        a = np.asarray(im) > 127
        if a.any():
            out[name] = a
    return out


def norm_shape(a, n=64):
    ys, xs = np.nonzero(a)
    c = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.float32)
    h, w = c.shape
    s = (n - 4) / max(h, w)
    c2 = cv2.resize(c, (max(1, int(round(w * s))), max(1, int(round(h * s)))), interpolation=cv2.INTER_AREA) > 0.4
    can = np.zeros((n, n), bool)
    oy, ox = (n - c2.shape[0]) // 2, (n - c2.shape[1]) // 2
    can[oy:oy + c2.shape[0], ox:ox + c2.shape[1]] = c2
    return can, (h, w)


def shape_sim(a, b):
    (na, (ha, wa)), (nb, (hb, wb)) = norm_shape(a), norm_shape(b)
    best = 0.0
    for dy in (-2, -1, 0, 1, 2):
        for dx in (-2, -1, 0, 1, 2):
            sb = np.roll(np.roll(nb, dy, 0), dx, 1)
            iou = (na & sb).sum() / max((na | sb).sum(), 1)
            best = max(best, iou)
    da = cv2.distanceTransform((~na).astype(np.uint8), cv2.DIST_L2, 3)
    db = cv2.distanceTransform((~nb).astype(np.uint8), cv2.DIST_L2, 3)
    ch = 0.5 * (db[na].mean() + da[nb].mean())
    size = min(ha, hb) / max(ha, hb) * min(wa, wb) / max(wa, wb)
    return float((0.5 * best + 0.5 * max(0.0, 1 - ch / 6.0)) * size ** 0.5), float(best), float(ch), float(size)


def eye_groups():
    d = json.loads((R35 / "eye_groups.json").read_text())
    out = {}
    for g in d["groups"]:
        codes = g.get("codes") or g.get("members") or []
        gid = g.get("group") or g.get("id")
        for c in codes:
            if isinstance(c, str) and c.startswith("@"):
                out[c] = gid
    return out


def rf_readings():
    d = json.loads((R35 / "transcribers.json").read_text())["per_code"]
    return {c: v["rf_readings_at_zl_spots"] for c, v in d.items()}


def stage_dedupe():
    tab = json.loads((E.OUT / "glyph_table.json").read_text())["glyphs"]
    traced = [g for g in tab if g["status"] not in ("untraced",)]
    names = [(g["name"], int(g["codepoints"][0][2:], 16)) for g in traced]
    ras = raster_glyphs(E.OUT / "voynich_eva.ttf", names)
    groups = dict(E.GROUP_OF)        # the round-35 close same-shape groups (G1a, G1b, G4-G8); G2/G3 are families
    rf = rf_readings()
    by = {g["name"]: g for g in traced}
    code = {g["name"]: g.get("code") for g in traced}
    pairs = {}
    keys = sorted(ras)
    for a, b in itertools.combinations(keys, 2):
        s = shape_sim(ras[a], ras[b])
        if s[0] >= SIM_LIST or (a, b) in NAMED_PAIRS or (b, a) in NAMED_PAIRS:
            pairs[(a, b)] = s
    # group members are always listed together
    for gname in set(groups.values()):
        mem = [n for n in keys if code.get(n) and groups.get(code[n]) == gname]
        for a, b in itertools.combinations(sorted(mem), 2):
            pairs.setdefault((a, b), shape_sim(ras[a], ras[b]))
    rows = []
    for (a, b), (sim, iou, cham, size) in sorted(pairs.items(), key=lambda t: -t[1][0]):
        ca, cb = code.get(a), code.get(b)
        rec, why, target = "keep", "", None
        fam = [f for f in VARIANT_FAMILIES if a in f and b in f]
        if ca and cb and groups.get(ca) and groups.get(ca) == groups.get(cb):
            leader = "at" + E.ALIAS_GROUPS[groups[ca]][0][1:]
            rec, target = "merge", (leader if leader in by else a)
            why = f"round-35 same-shape group {groups[ca]} (checked by eye)"
        elif bool(ca) != bool(cb):
            oc, other = (ca, b) if ca else (cb, a)
            reads = rf.get(oc, {})
            hit = [r for r in reads if name_of_unit(r.strip("{}.")) == other or r == other]
            if hit and sim >= 0.55:
                rec, target = "merge", other
                why = f"{oc} looks like {other} (shape {sim:.2f}) and RF1b reads it as {', '.join(hit)}"
            else:
                why = f"odd code vs EVA glyph; RF1b reads {oc} as {', '.join(reads) or 'nothing'}: not merged"
        elif fam:
            why = "round-28 gallows variants: whether they are separate signs is round 28's open question"
        elif not ca and not cb:
            why = "different EVA letters/ligatures (the transcription separates them)"
            if sim >= 0.8:
                why += "; v1 shapes are near-identical -> re-traced in v2"
        else:
            why = "two odd codes not grouped by the round-35 eye check"
        rows.append(dict(a=a, b=b, code_a=ca, code_b=cb, sim=round(sim, 3), iou=round(iou, 3), chamfer=round(cham, 2),
                         size_ratio=round(size, 3), recommend=rec, merge_into=target, reason=why))
    # merge map for v2: odd code -> glyph whose master it uses
    merges = {}
    for r in rows:
        if r["recommend"] != "merge":
            continue
        src = r["b"] if r["merge_into"] == r["a"] else r["a"]
        if by[src].get("code") and src not in merges:
            merges[src] = (r["merge_into"], r["reason"])
    CANON.mkdir(parents=True, exist_ok=True)
    dump(CANON / "doubles.json", dict(note="Suspected doubles among traced v1 glyphs; rules in tools/glyphs/eva_canon.py",
                                     sim_threshold=SIM_LIST, pairs=rows, merges={k: list(v) for k, v in merges.items()}))
    doubles_sheet(rows, ras)
    print("dedupe:", len(rows), "pairs;", collections.Counter(r["recommend"] for r in rows), "merges:", merges)


def doubles_sheet(rows, ras):
    from PIL import Image, ImageDraw, ImageFont
    lab = ImageFont.load_default(17)
    small = ImageFont.load_default(14)
    W, rh = 1080, 150
    im = Image.new("RGB", (W, 90 + rh * len(rows)), "white")
    d = ImageDraw.Draw(im)
    d.text((16, 14), "Suspected doubles in the v1 glyphs: shape similarity and recommendation", font=ImageFont.load_default(24), fill="black")
    d.text((16, 50), "green MERGE = one master in v2 (the other code draws it); grey KEEP = stays separate. Reason under each row.",
           font=small, fill=(70, 70, 70))
    for i, r in enumerate(rows):
        y = 90 + i * rh
        d.line([0, y, W, y], fill=(220, 220, 220))
        for j, n in enumerate((r["a"], r["b"])):
            a = ras[n]
            ys, xs = np.nonzero(a)
            c = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
            s = min(100 / c.shape[0], 150 / c.shape[1])
            g = Image.fromarray((255 - c * 255).astype(np.uint8)).resize((max(1, int(c.shape[1] * s)), max(1, int(c.shape[0] * s))))
            im.paste(g, (16 + j * 180, y + 8))
            d.text((16 + j * 180, y + 114), (r["code_a"] if j == 0 else r["code_b"]) or n, font=lab, fill="black")
        col = (30, 130, 50) if r["recommend"] == "merge" else (110, 110, 110)
        d.text((380, y + 12), f"{r['recommend'].upper()}" + (f" into {r['merge_into']}" if r["merge_into"] else ""), font=ImageFont.load_default(22), fill=col)
        d.text((380, y + 44), f"similarity {r['sim']:.2f} (IoU {r['iou']:.2f}, chamfer {r['chamfer']:.1f} px, size {r['size_ratio']:.2f})", font=small, fill=(60, 60, 60))
        words, line, yy = r["reason"].split(), "", y + 70
        for w in words:
            if len(line) + len(w) > 78:
                d.text((380, yy), line, font=small, fill=(40, 40, 40))
                line, yy = "", yy + 18
            line += w + " "
        d.text((380, yy), line, font=small, fill=(40, 40, 40))
    im.save(CANON / "doubles.png", optimize=True)


# ------------------------------------------------------------------ 2. masters
def aligned_records_with_index():
    """Round-22 alignment again (as eva_font.stage_align) but keeping the reference unit index per line."""
    tr = json.loads((E.R22 / "transcription_auto.json").read_text())
    refj = json.loads((E.R22 / "reference.json").read_text())
    auto = align.auto_lines(tr)
    ref = {tuple(k.split("|", 1)): v for k, v in refj["lines"].items()}
    boxes, geo = {}, {}
    for pg in tr["pages"]:
        for ln in pg["lines"]:
            k = (str(pg["page"]), str(ln["line"]))
            boxes[k] = [g["box"] for w in ln["words"] for g in w["glyphs"]]
            geo[k] = (float(ln["cy"]), float(ln["xh"]))
    keys = sorted(k for k in auto if k in ref and auto[k] and ref[k])
    m = align.M2M().train([(auto[k], ref[k]) for k in keys])
    recs = []
    for k in keys:
        a, b = align.flatten(auto[k]), align.flatten(ref[k])
        ai, gi = {}, 0
        for i, s in enumerate(a):
            if s != align.SP:
                ai[i] = gi
                gi += 1
        units = [u for u in b if u != align.SP]
        bj, uj = {}, 0
        for j, s in enumerate(b):
            if s != align.SP:
                bj[j] = uj
                uj += 1
        i = j = 0
        for ca, ub in m.align(a, b):
            if len(ub) == 1 and ub[0] != align.SP and ca and all(c != align.SP for c in ca):
                bb = np.array([boxes[k][ai[i + q]] for q in range(len(ca))])
                recs.append(dict(page=k[0], line=k[1], unit=ub[0], op=f"{len(ca)}:1", uidx=bj[j], n_units=len(units),
                                 box=[int(bb[:, 0].min()), int(bb[:, 1].min()), int(bb[:, 2].max()), int(bb[:, 3].max())],
                                 cy=geo[k][0], xh=geo[k][1], line_units=units))
            i += len(ca)
            j += len(ub)
    return recs, boxes, geo, ref


def crop_rec(r):
    if r.get("kind") in ("image", "ring"):
        return E.crop_from_record(r)
    if r["unit"] in E.GALLOWS:
        return E.crop_gallows(r)
    c = E.crop_aligned(r)
    if r["unit"] == "q" and (r["box"][2] - r["box"][0]) > 1.6 * r["xh"]:
        return None
    return c


def ncc_best(a, b, sh=12):
    """max normalised correlation of b against a over shifts up to sh px (both canvases)."""
    pa = np.pad(a, sh)
    r = cv2.matchTemplate(pa.astype(np.float32), b.astype(np.float32), cv2.TM_CCOEFF_NORMED)
    return float(r.max())


def quality(c, ref_mask):
    """score of one canvas crop: shape agreement with the v1 glyph, stroke contrast, stray ink, cut ink."""
    ink = c > 0.3
    if ink.sum() < 20:
        return -1.0, {}
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink.astype(np.uint8), 8)
    areas = st[1:, cv2.CC_STAT_AREA]
    main = areas.max()
    stray = 1 - main / areas.sum() if len(areas) > 1 else 0.0
    # pieces of the glyph can be separate strokes: only count components far from the main one as stray
    shape = ncc_best(c, ref_mask.astype(np.float32)) if ref_mask is not None else 0.5
    contrast = float(np.clip(c[ink].mean(), 0, 1))
    edge = ink[:3].sum() + ink[-3:].sum() + ink[:, :3].sum() + ink[:, -3:].sum()
    cut = float(min(1.0, edge / max(ink.sum(), 1) * 20))
    s = 0.55 * shape + 0.2 * contrast + 0.15 * (1 - min(stray * 2, 1)) + 0.10 * (1 - cut)
    return float(s), dict(shape=round(shape, 3), contrast=round(contrast, 3), stray=round(float(stray), 3), cut=round(cut, 3))


def ecc_align(ref, img, scales=(0.92, 0.96, 1.0, 1.04, 1.08)):
    """register img to ref: translation (matchTemplate), then euclidean ECC over a small scale grid.
    Returns (warped img, ecc correlation)."""
    rb = cv2.GaussianBlur(ref.astype(np.float32), (0, 0), 2.0)
    best = (img, -1.0)
    for s in scales:
        M0 = cv2.getRotationMatrix2D((E.CW / 2, E.BASE_ROW), 0, s)
        im = cv2.warpAffine(img.astype(np.float32), M0, (E.CW, E.CH))
        r = cv2.matchTemplate(np.pad(rb, 20), cv2.GaussianBlur(im, (0, 0), 2.0), cv2.TM_CCORR_NORMED)
        _, _, _, loc = cv2.minMaxLoc(r)
        M = np.array([[1, 0, loc[0] - 20], [0, 1, loc[1] - 20]], np.float32)
        im = cv2.warpAffine(im, M, (E.CW, E.CH))
        W = np.eye(2, 3, dtype=np.float32)
        try:
            cc, W = cv2.findTransformECC(rb, cv2.GaussianBlur(im, (0, 0), 2.0), W, cv2.MOTION_EUCLIDEAN,
                                         (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 60, 1e-4), None, 5)
        except cv2.error:
            cc = float(cv2.matchTemplate(rb, cv2.GaussianBlur(im, (0, 0), 2.0), cv2.TM_CCOEFF_NORMED).max())
        if abs(np.degrees(np.arctan2(W[1, 0], W[0, 0]))) > 12:      # refuse wild rotations
            W = np.eye(2, 3, dtype=np.float32)
        out = cv2.warpAffine(im, W, (E.CW, E.CH), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP)
        if cc > best[1]:
            best = (out, float(cc))
    return best


def build_master(crops, ref_mask):
    """crops: list of (canvas, meta).  Returns master float canvas, exemplar canvas, info."""
    scored = []
    for c, meta in crops:
        if c is None or c.max() <= 0:
            continue
        s, parts = quality(c, ref_mask)
        if s > 0:
            scored.append((s, c, meta, parts))
    if not scored:
        return None, None, None
    scored.sort(key=lambda t: -t[0])
    n = len(scored)
    k = n if n <= KEEP_MIN else min(KEEP_MAX, max(KEEP_MIN, n // 4))
    kept = scored[:k]
    masks = [E.clean_patch(c) for _, c, _, _ in kept]
    ref = masks[0]
    for it in range(2):
        al = [ecc_align(ref, m) for m in masks]
        stack = np.array([a for a, _ in al])
        ref = (stack.mean(0) >= 0.5).astype(np.float32) if len(stack) >= 3 else stack[0]
    mean = stack.mean(0)
    mm = mean >= 0.5 if len(stack) >= 3 else stack[0] > 0.5
    ious = [float((a > 0.5)[mm].sum() / max(((a > 0.5) | mm).sum(), 1)) for a in stack]
    bi = int(np.argmax(ious))
    master = mean if len(stack) >= 3 else stack[bi]
    info = dict(n_candidates=n, n_used=len(kept), master_iou_mean=round(float(np.mean(ious)), 3),
                master_iou_min=round(float(np.min(ious)), 3), ecc_mean=round(float(np.mean([c for _, c in al])), 3),
                exemplar=kept[bi][2], exemplar_quality=kept[bi][3], score_top=round(kept[0][0], 3),
                score_cut=round(kept[-1][0], 3))
    return master.astype(np.float32), stack[bi].astype(np.float32), info


def gather_candidates(recs, held):
    """name -> list of (canvas, meta).  Sources per glyph kind."""
    rng = np.random.default_rng(SEED)
    by = collections.defaultdict(list)
    for r in recs:
        if r["page"] not in held:
            by[r["unit"]].append(r)
    want = {}
    for u, rs in by.items():
        if u.startswith("@") or u in ("b", "j", "c", "h", "'"):
            continue
        if len(rs) > CAND_MAX:
            rs = [rs[i] for i in sorted(rng.choice(len(rs), CAND_MAX, replace=False))]
        want[name_of_unit(u)] = rs
    cands = collections.defaultdict(list)
    flat = sorted(((n, r) for n, rs in want.items() for r in rs), key=lambda t: t[1]["page"])
    for n, r in flat:
        c = crop_rec(r)
        if c is not None:
            cands[n].append((c, dict(src="r22-aligned", page=r["page"], line=r["line"], box=r["box"])))
    # the base 'p' is the two-loop p: p crops plus the round-28 eye-labelled two-loop ones (handled by the shape score)
    # gallows variants: round-28 crops labelled by eye, then by the round-28 feature
    meta = json.loads((E.R28 / "gallows_meta.json").read_text())["records"]
    eye = {}
    for f in ("eye_labels_tuning.txt", "eye_labels_heldout.txt"):
        for line in (E.R28 / f).read_text().splitlines():
            q = line.split()
            if len(q) >= 3 and q[0].isdigit():
                eye[int(q[0])] = (q[1], q[2])
    feat = {r["id"]: r for r in json.loads((E.R28 / "features.json").read_text())["records"]}
    lines22 = {}
    for pg in json.loads((E.R22 / "transcription_auto.json").read_text())["pages"]:
        for ln in pg["lines"]:
            lines22[ln["line"]] = (float(ln["cy"]), float(ln["xh"]))
    for name in ("p_flatbar", "p_hook", "f_flatbar", "f_hook", "t_flatbar", "t_hook"):
        letter, kind = name.split("_")
        want_l = {"flatbar": "bar", "hook": "hook"}[kind]
        ids = [i for i, (le, _) in eye.items() if meta[i]["unit"] == letter and le == want_l]
        ids += [i for i, f in feat.items() if meta[i]["unit"] == letter and f.get("left") == want_l and i not in eye]
        for i in sorted(ids, key=lambda i: meta[i]["page"]):
            m = meta[i]
            if m["page"] in held:
                continue
            cy, xh = lines22[m["line"]]
            c = E.crop_gallows(dict(page=m["page"], box=m["box"], cy=cy, xh=xh))
            if c is not None:
                cands[name].append((c, dict(src="r28-eye" if i in eye else "r28-feature", r28_id=i, page=m["page"])))
    # odd glyphs: round-35 boxes (high / medium confidence) + the v1 picks; group members pooled
    m35 = json.loads((R35 / "crops_meta.json").read_text())["records"]
    for r in m35:
        if r["source"] != "odd" or r.get("conf") not in ("high", "medium") or r.get("kind") != "text" or not r.get("img"):
            continue
        if r["page"] in held:
            continue
        rec = dict(kind="image", img=r["img"], box=r["box"], pad=12)
        c = E.crop_from_record(rec)
        if c is not None:
            cands[r["code"]].append((c, dict(src="r35-box", id=r["id"], img=r["img"], box=r["box"], conf=r["conf"])))
    picks = json.loads(E.PICKS.read_text())["picks"]
    for k, pk in picks.items():
        if k.startswith("@") or k in VARIANT_BASE:
            c = E.crop_from_record(pk["record"])
            if c is not None:
                cands[k].append((E.clean_patch(c, thr=pk["record"].get("clean_thr")), dict(src="v1-pick", record=pk["record"])))
    # ring letters (v, x) and ring codes: all ring crops
    pos = json.loads((E.R26 / "f57v_symbols" / "positions.json").read_text())["positions"]
    for p_ in pos:
        if p_["code"] in ("v", "x", "@169", "@170", "@171", "@172"):
            c = E.crop_from_record(dict(kind="ring", key=p_["id"]))
            if c is not None:
                cands[p_["code"]].append((c, dict(src="r26-ring", key=p_["id"])))
    return cands


def stage_masters():
    held = set(heldout_pages())
    recs, _, _, _ = aligned_records_with_index()
    dump(CANON / "heldout_pages.json", dict(pages=sorted(held), seed=SEED, note="never used for any master"))
    zp = np.load(E.WORK / "protos.npz")
    v1 = {k: zp[k] for k in zp.files}
    v1masks = {k: E.clean_patch(v) for k, v in v1.items()}
    dd = json.loads((CANON / "doubles.json").read_text())
    merges = {k: v for k, v in dd["merges"].items()}
    cands = gather_candidates(recs, held)
    # pool merged group members into their target (codes only)
    tab = {g["name"]: g for g in json.loads((E.OUT / "glyph_table.json").read_text())["glyphs"]}
    key_of = {n: (g.get("code") or {"lig_" + u: u for u in E.LIGS}.get(n, n)) for n, g in tab.items()}
    for src, (tgt, _) in merges.items():
        cs, ct = key_of.get(src, src), key_of.get(tgt, tgt)
        if cs in cands and ct.startswith("@"):
            cands[ct] += cands.pop(cs)
    masters, exemplars, info = {}, {}, {}
    for d in ("masters", "exemplars", "negatives"):
        (CANON / d).mkdir(parents=True, exist_ok=True)
    for name in sorted(cands, key=lambda n: -len(cands[n])):
        key = {v: k for k, v in RF_TO_GLYPH.items()}.get(name, name)      # lig_ch -> ch (proto key)
        refm = v1masks.get("p_twoloop" if key == "p" else key)
        m, ex, inf = build_master(cands[name], refm)
        if m is None:
            continue
        masters[key], exemplars[key], info[key] = m, ex, inf
        fn = key.replace("@", "at").replace("'", "plume")
        cv2.imwrite(str(CANON / "masters" / f"{fn}.png"), (255 - np.clip(m, 0, 1) * 255).astype(np.uint8))
        cv2.imwrite(str(CANON / "exemplars" / f"{fn}.png"), (255 - np.clip(ex, 0, 1) * 255).astype(np.uint8))
        neg = (np.clip(m, 0, 1) * 255).astype(np.uint8)            # inverted: ink white on black
        cv2.imwrite(str(CANON / "negatives" / f"{fn}.png"), neg)
        print(key, inf["n_candidates"], inf["n_used"], inf["master_iou_mean"])
    np.savez_compressed(CANON / "work_masters.npz", **masters)
    tmpl = {k: matched_filter(m) for k, m in masters.items()}
    np.savez_compressed(CANON / "templates.npz", **{k + "|t": t for k, (t, _) in tmpl.items()},
                        **{k + "|box": np.array(b) for k, (_, b) in tmpl.items()})
    dump(CANON / "masters.json", dict(note="per glyph: candidates, kept, registration quality (mean IoU of kept crops with "
                                           "the master), the best exemplar's source; held-out pages excluded",
                                      heldout_pages=sorted(held), glyphs=info))


def matched_filter(m):
    """zero-mean, unit-norm template from a master (the 'negative' used as a matched filter), and its box
    in canvas coordinates."""
    ink = m >= 0.5
    ys, xs = np.nonzero(ink)
    # a blank margin of 0.3 x-height round the glyph: a small template (i, e) found inside a bigger glyph is
    # penalised by the neighbouring ink falling into its margin
    mg = int(0.3 * E.XH)
    y0, y1, x0, x1 = max(0, ys.min() - mg), min(E.CH, ys.max() + mg + 1), max(0, xs.min() - mg), min(E.CW, xs.max() + mg + 1)
    t = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.0)[y0:y1, x0:x1]
    t = t - t.mean()
    t /= max(np.linalg.norm(t), 1e-6)
    return t.astype(np.float32), (int(y0), int(y1), int(x0), int(x1))


# ------------------------------------------------------------------ 2b. choose master or exemplar per glyph
MASTER_MIN_N, MASTER_MIN_IOU = 20, 0.55
# single round-35 boxes whose crop holds neighbouring glyphs or only a fragment (checked by eye on the
# masters/exemplars sheet): not used, the glyph keeps its v1 shape or placeholder
EYE_REJECT = {"@199", "@151", "@130", "@177", "@207", "@178", "@139", "@183", "@184", "@159", "@167", "@193", "@195",
              "@149", "@146", "@168", "@175"}
# the round-35 boxes leave out the tall stems of the split gallows and the ring crops were drawn differently in
# each repeat: these keep their v1 single picks
KEEP_V1 = {"@132", "@196", "@169", "@170", "@171",
           # gallows variants: the v1 picks were chosen by eye for the defining stroke (hook / flat bar); the
           # quality-ranked exemplar of mixed eye/feature-labelled crops can lose it
           "p_flatbar", "p_hook", "f_flatbar", "f_hook", "t_flatbar", "t_hook"}


def stage_choose():
    mj = json.loads((CANON / "masters.json").read_text())["glyphs"]
    zm = np.load(CANON / "work_masters.npz")
    zp = np.load(E.WORK / "protos.npz")
    tab1 = {g.get("code") or g["name"]: g for g in json.loads((E.OUT / "glyph_table.json").read_text())["glyphs"]}
    choice, shapes = {}, {}
    for k, i in mj.items():
        fn = k.replace("@", "at").replace("'", "plume")
        if k in KEEP_V1:
            if k in zp.files:
                choice[k] = dict(use="v1", reason="v1 single pick kept (round-35 boxes cut the tall stems / ring repeats differ)")
                shapes[k] = E.clean_patch(zp[k])
            continue
        if k in EYE_REJECT:
            choice[k] = dict(use="none", reason="round-35 box holds neighbouring glyphs or a fragment (checked by eye)")
            continue
        if i["n_used"] >= MASTER_MIN_N and i["master_iou_mean"] >= MASTER_MIN_IOU:
            choice[k] = dict(use="master", reason=f"{i['n_used']} registered crops, mean IoU {i['master_iou_mean']}")
            shapes[k] = zm[k]
        else:
            ex = 1 - cv2.imread(str(CANON / "exemplars" / f"{fn}.png"), 0).astype(np.float32) / 255
            choice[k] = dict(use="exemplar", reason=(f"only {i['n_used']} crops" if i["n_used"] < MASTER_MIN_N else
                                                     f"master too soft (mean IoU {i['master_iou_mean']} < {MASTER_MIN_IOU})")
                             + "; the best single crop is used")
            shapes[k] = ex
    np.savez_compressed(CANON / "v2_shapes.npz", **shapes)
    tmpl = {k: matched_filter(m) for k, m in shapes.items() if not k.startswith("@") or k in tab1}
    np.savez_compressed(CANON / "templates.npz", **{k + "|t": t for k, (t, _) in tmpl.items()},
                        **{k + "|box": np.array(b) for k, (_, b) in tmpl.items()})
    for k, (t, b) in tmpl.items():                               # negatives: the matched filters as images
        fn = k.replace("@", "at").replace("'", "plume")
        v = t - t.min()
        cv2.imwrite(str(CANON / "negatives" / f"{fn}.png"), (v / max(v.max(), 1e-6) * 255).astype(np.uint8))
    dump(CANON / "v2_choice.json", dict(rule=f"master if >= {MASTER_MIN_N} crops and mean IoU >= {MASTER_MIN_IOU}, else the best exemplar",
                                        choice=choice))
    print("choose:", collections.Counter(c["use"] for c in choice.values()))


# ------------------------------------------------------------------ 3. check
def rf_lines():
    out = {}
    for line in RF1B.read_text(encoding="latin-1").splitlines():
        m = re.match(r"<(f\w+)\.(\d+),[^>]*>\s*(.*)", line)
        if m:
            out[f"{m.group(1)}:{m.group(2)}"] = m.group(3)
    return out


UNIT_RE = re.compile(r"@\d+;|cth|ckh|cph|cfh|ch|sh|[a-z']")


def units_of(text):
    t = re.sub(r"<[^>]*>", "", text)
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    t = t.replace("{", "").replace("}", "")
    out = []
    for u in UNIT_RE.findall(t):
        if u == "'":
            continue
        out += {"qo": ["q", "o"]}.get(u, [u])
    return out


def classify(c, tmpl, names, shapes, dy=14, dx=32):
    """best template for one canvas crop.  Two-way score: the template (with its blank margin) searched in a
    window of the crop around its own position, AND the crop's ink box (with margin) searched in the template's
    shape canvas; the smaller of the two, so a template that only covers part of the crop (or the reverse)
    does not win."""
    cb = cv2.GaussianBlur(c.astype(np.float32), (0, 0), 1.0)
    ink = c > 0.3
    if ink.any():
        ys, xs = np.nonzero(ink)
        mg = int(0.3 * E.XH)
        cy0, cy1, cx0, cx1 = max(0, ys.min() - mg), min(E.CH, ys.max() + mg + 1), max(0, xs.min() - mg), min(E.CW, xs.max() + mg + 1)
        cpatch = cb[cy0:cy1, cx0:cx1]
    else:
        cpatch = None
    scores = {}
    for n in names:
        t, (y0, y1, x0, x1) = tmpl[n]
        th, tw = t.shape
        wy0, wy1 = max(0, y0 - dy), min(E.CH, y1 + dy)
        tcx = (x0 + x1) // 2
        sx = E.CW // 2 - tcx
        xa, xb = max(0, x0 - dx + sx), min(E.CW, x1 + dx + sx)
        win = cb[wy0:wy1, xa:xb]
        if win.shape[0] < th or win.shape[1] < tw:
            win = np.pad(win, ((0, max(0, th - win.shape[0])), (0, max(0, tw - win.shape[1]))))
        s1 = float(cv2.matchTemplate(win, t, cv2.TM_CCOEFF_NORMED).max())
        s2 = s1
        if cpatch is not None and n in shapes:
            sh = np.pad(cv2.GaussianBlur(shapes[n].astype(np.float32), (0, 0), 1.0), ((dy, dy), (dx, dx)))
            if sh.shape[0] >= cpatch.shape[0] and sh.shape[1] >= cpatch.shape[1] and cpatch.std() > 0:
                s2 = float(cv2.matchTemplate(sh, cpatch, cv2.TM_CCOEFF_NORMED).max())
        scores[n] = min(s1, s2)
    return scores


def stage_check():
    held = json.loads((CANON / "heldout_pages.json").read_text())["pages"]
    zt = np.load(CANON / "templates.npz")
    tmpl = {k[:-2]: (zt[k], tuple(int(v) for v in zt[k[:-2] + "|box"])) for k in zt.files if k.endswith("|t")}
    names = sorted(tmpl)
    zs = np.load(CANON / "v2_shapes.npz")
    shapes = {k: zs[k] for k in zs.files}
    as_unit = {n: VARIANT_BASE.get(n, n) for n in names}
    recs, boxes, geo, ref = aligned_records_with_index()
    spots = [r for r in recs if r["page"] in held]
    rf = rf_lines()
    rows = []
    for r in sorted(spots, key=lambda r: r["page"]):
        c = crop_rec(r)
        if c is None:
            continue
        sc = classify(c, tmpl, names, shapes)
        best = max(sc, key=sc.get)
        rows.append(dict(page=r["page"], line=r["line"], uidx=r["uidx"], zl=r["unit"], pred=as_unit[best], pred_glyph=best,
                         score=round(sc[best], 3), score_zl=round(max([v for n, v in sc.items() if as_unit[n] == r["unit"]] or [-1]), 3),
                         box=r["box"], line_units=r["line_units"]))
    # agreement (only spots whose ZL unit has a template)
    have = {as_unit[n] for n in names}
    ev = [x for x in rows if x["zl"] in have]
    agree = float(np.mean([x["pred"] == x["zl"] for x in ev])) if ev else 0.0
    rng = np.random.default_rng(SEED)
    null = []
    bypage = collections.defaultdict(list)
    for i, x in enumerate(ev):
        bypage[x["page"]].append(i)
    for _ in range(30):
        lab = [x["zl"] for x in ev]
        for idx in bypage.values():
            perm = rng.permutation(idx)
            vals = [ev[i]["zl"] for i in perm]
            for i, v in zip(idx, vals):
                lab[i] = v
        null.append(float(np.mean([x["pred"] == l for x, l in zip(ev, lab)])))
    mu, sd = float(np.mean(null)), float(np.std(null, ddof=1))
    conf = collections.Counter((x["zl"], x["pred"]) for x in ev if x["zl"] != x["pred"])
    per_unit = {}
    for u in sorted(have):
        xs = [x for x in ev if x["zl"] == u]
        if xs:
            per_unit[u] = dict(n=len(xs), agree=round(float(np.mean([x["pred"] == u for x in xs])), 3))
    # (a) sliding detection along the held-out lines
    det, zl_counts = detect_lines(held, tmpl, names, geo, ref)
    # (c) flags: confident disagreement, with RF1b's reading of the same unit
    flags = []
    for x in ev:
        if x["pred"] != x["zl"] and x["score"] >= 0.6 and x["score"] - x["score_zl"] >= 0.15:
            rfu = units_of(rf.get(x["line"], ""))
            zlu = x["line_units"]
            sm = difflib.SequenceMatcher(a=zlu, b=rfu, autojunk=False)
            rf_at = None
            for tag, i1, i2, j1, j2 in sm.get_opcodes():
                if i1 <= x["uidx"] < i2:
                    rf_at = "".join(rfu[j1:j2]) if tag != "equal" else rfu[j1 + x["uidx"] - i1]
                    break
            flags.append(dict(x, rf1b=rf_at, margin=round(x["score"] - x["score_zl"], 3),
                              rf_agrees_with_template=(rf_at == x["pred"]), rf_agrees_with_zl=(rf_at == x["zl"])))
    flags.sort(key=lambda f: -f["margin"])
    for f in flags:
        f.pop("line_units", None)
    for x in rows:
        x.pop("line_units", None)
    res = dict(heldout_pages=held, n_spots=len(rows), n_evaluated=len(ev),
               agreement=round(agree, 4), null=dict(kind="ZL labels shuffled among the spots of the same page", seeds=30,
                                                     mean=round(mu, 4), sd=round(sd, 4), z=round((agree - mu) / sd, 1) if sd else None,
                                                     ratio=round(agree / mu, 2) if mu else None),
               per_unit=per_unit, top_confusions=[dict(zl=a, template=b, n=n) for (a, b), n in conf.most_common(15)],
               detection=det, zl_counts_heldout_lines=zl_counts,
               n_flags=len(flags), flags_rf_agrees_with_template=sum(f["rf_agrees_with_template"] for f in flags),
               flags_rf_agrees_with_zl=sum(f["rf_agrees_with_zl"] for f in flags))
    dump(CANON / "check.json", res)
    dump(CANON / "flags.json", dict(note="held-out spots where the best template is confidently not the ZL unit (score >= 0.6, "
                                         "margin >= 0.15 over the best template of the ZL unit); rf1b = RF1b's unit at the same "
                                         "place (unit-aligned line). Most disagreements are expected to be aligner or "
                                         "segmentation errors, not transcription errors: check by eye.", flags=flags))
    flags_sheet(flags[:40])
    print("check: agreement", agree, "null", mu, sd, "flags", len(flags))


def detect_lines(held, tmpl, names, geo, ref, thr=0.55):
    """matched-filter detection along every held-out line; counts per template vs ZL counts."""
    counts = collections.Counter()
    zl = collections.Counter()
    as_unit = {n: VARIANT_BASE.get(n, n) for n in names}
    for (page, lid), (cy, xh) in sorted(geo.items()):
        if page not in held or (page, lid) not in ref:
            continue
        for w in ref[(page, lid)]:
            zl.update(w)
        d = E.dark(page)
        s = E.XH / xh
        base_y = cy + xh / 2.0
        Y0 = int(base_y - E.BASE_ROW / s)
        Y1 = int(base_y + (E.CH - E.BASE_ROW) / s)
        xs = [b for b in []]
        strip = d[max(0, Y0):max(0, Y1)].astype(np.float32)
        if strip.size == 0:
            continue
        strip = E.norm_ink(strip)
        strip = cv2.resize(strip, (int(strip.shape[1] * s), E.CH), interpolation=cv2.INTER_AREA)
        sb = cv2.GaussianBlur(strip, (0, 0), 1.0)
        dets = []
        for n in names:
            t, (y0, y1, x0, x1) = tmpl[n]
            win = sb[max(0, y0 - 10):min(E.CH, y1 + 10)]
            if win.shape[0] < t.shape[0] or win.shape[1] < t.shape[1]:
                continue
            r = cv2.matchTemplate(win, t, cv2.TM_CCOEFF_NORMED).max(0)
            peaks = np.nonzero((r >= thr) & (r == cv2.dilate(r[None], np.ones((1, max(3, t.shape[1] // 2)), np.uint8))[0]))[0]
            for p in peaks:
                dets.append((float(r[p]), int(p), int(p + t.shape[1]), n))
        dets.sort(key=lambda t: -t[0])
        taken = []
        for sc, a, b, n in dets:
            if all(min(b, bb) - max(a, aa) < 0.4 * min(b - a, bb - aa) for _, aa, bb, _ in taken):
                taken.append((sc, a, b, n))
        counts.update(as_unit[n] for _, _, _, n in taken)
    keys = sorted(set(counts) | {u for u in zl if u in set(as_unit.values())})
    table = {u: dict(detected=counts.get(u, 0), zl=zl.get(u, 0)) for u in keys}
    a = np.array([table[u]["detected"] for u in keys], float)
    b = np.array([table[u]["zl"] for u in keys], float)
    r = float(np.corrcoef(a, b)[0, 1]) if len(keys) > 2 and a.std() > 0 and b.std() > 0 else None
    return dict(threshold=thr, per_glyph=table, total_detected=int(a.sum()), total_zl=int(b.sum()),
                count_correlation=round(r, 3) if r is not None else None), dict(zl)


def flags_sheet(flags):
    from PIL import Image, ImageDraw, ImageFont
    small = ImageFont.load_default(15)
    W, rh = 1080, 120
    im = Image.new("RGB", (W, 70 + rh * max(1, len(flags))), "white")
    d = ImageDraw.Draw(im)
    d.text((14, 12), "Held-out spots where the template disagrees with ZL (top 40 by margin)", font=ImageFont.load_default(22), fill="black")
    d.text((14, 42), "crop | ZL unit | best template | RF1b at the same place. Mostly aligner/segmentation errors: check by eye.",
           font=small, fill=(70, 70, 70))
    for i, f in enumerate(flags):
        y = 70 + i * rh
        r = dict(page=f["page"], box=f["box"], cy=None, xh=None)
        x0, y0, x1, y1 = f["box"]
        dd = E.dark(f["page"])
        pad = 30
        c = dd[max(0, y0 - pad):y1 + pad, max(0, x0 - 2 * pad):x1 + 2 * pad]
        c = 255 - np.clip(c.astype(np.float32) * 1.6, 0, 255).astype(np.uint8)
        g = Image.fromarray(c)
        s = min(100 / g.height, 300 / g.width)
        g = g.resize((max(1, int(g.width * s)), max(1, int(g.height * s))))
        im.paste(g, (14, y + 8))
        dr = ImageDraw.Draw(im)
        dr.rectangle([14 + 2 * pad * s, y + 8 + pad * s, 14 + (2 * pad + x1 - x0) * s, y + 8 + (pad + y1 - y0) * s], outline=(220, 40, 40))
        d.text((340, y + 14), f"{f['line']}  ZL: {f['zl']}   template: {f['pred_glyph']} ({f['score']:.2f}, margin {f['margin']:.2f})", font=small, fill="black")
        d.text((340, y + 40), f"RF1b here: {f['rf1b']}" + ("  (= template)" if f["rf_agrees_with_template"] else "  (= ZL)" if f["rf_agrees_with_zl"] else ""), font=small, fill=(40, 40, 140))
    im.save(CANON / "flags.png", optimize=True)


# ------------------------------------------------------------------ 4. build v2
def stage_build():
    zp = np.load(E.WORK / "protos.npz")
    protos = {k: zp[k] for k in zp.files}
    info = json.loads((E.WORK / "proto_info.json").read_text())
    zm = np.load(CANON / "v2_shapes.npz")
    mj = json.loads((CANON / "masters.json").read_text())["glyphs"]
    ch_ = json.loads((CANON / "v2_choice.json").read_text())["choice"]
    for k in zm.files:
        tgt = "p_twoloop" if k == "p" else k
        protos[tgt] = zm[k]
        i = mj[k]
        ex = i["exemplar"]
        use = ch_[k]["use"]
        info[tgt] = dict(n_crops=i["n_candidates"], n_used=i["n_used"] if use == "master" else 1, corr=i["ecc_mean"],
                         method={"master": "v2 master (registered median of the best crops)", "exemplar": "v2 best exemplar (single crop)",
                                 "v1": "v1 single pick (kept)"}[use],
                         source=(f"v2 master: best {i['n_used']} of {i['n_candidates']} crops by quality, registered "
                                 f"(translation+rotation+scale), pixel majority; mean IoU with master {i['master_iou_mean']}"
                                 if use == "master" else f"v2 {use}: {ch_[k]['reason']}"),
                         exemplar=ex, master_quality=dict(iou_mean=i["master_iou_mean"], iou_min=i["master_iou_min"],
                                                          ecc_mean=i["ecc_mean"]))
    dd = json.loads((CANON / "doubles.json").read_text())
    tab = {g["name"]: g for g in json.loads((E.OUT / "glyph_table.json").read_text())["glyphs"]}
    key_of = {n: (g.get("code") or {"lig_" + u: u for u in E.LIGS}.get(n, n)) for n, g in tab.items()}
    extra = {}
    for src, (tgt, why) in dd["merges"].items():
        code = tab[src].get("code")
        if code:
            extra[code] = (key_of.get(tgt, tgt), why)
    # v2 status: a master with a mean IoU below 0.5 is marked poor
    # every round-35 same-shape group draws one shape in v2 (first member that has a v2 shape); @244 is only close
    for gid, members in E.ALIAS_GROUPS.items():
        lead = next((m for m in members if m in zm.files), None)
        for m in members:
            if lead and m != lead and m != "@244" and m not in extra:
                extra[m] = (lead, f"round-35 same-shape group {gid} (checked by eye)")
    # v2 status: masters are "good" (eva_font.glyph_plan), exemplars and kept v1 picks "fair"
    E.stage_build(protos=protos, info=info, out=V2, stem="voynich_eva_v2", family="Voynich EVA v2", version="2.000",
                  extra_alias=extra)
    specimen_v1_v2()


def specimen_v1_v2():
    from PIL import Image, ImageDraw, ImageFont
    t1 = {g["name"]: g for g in json.loads((E.OUT / "glyph_table.json").read_text())["glyphs"]}
    t2 = {g["name"]: g for g in json.loads((V2 / "glyph_table.json").read_text())["glyphs"]}
    names = [n for n in t2 if t2[n]["status"] != "untraced" or t1.get(n, {}).get("status") != "untraced"]
    f1 = lambda s: ImageFont.truetype(str(E.OUT / "voynich_eva.ttf"), s, layout_engine=ImageFont.Layout.RAQM)  # noqa: E731
    f2 = lambda s: ImageFont.truetype(str(V2 / "voynich_eva_v2.ttf"), s, layout_engine=ImageFont.Layout.RAQM)  # noqa: E731
    lab = ImageFont.load_default(18)
    W, cols, cw, chh = 1080, 3, 360, 250
    rows = -(-len(names) // cols)
    im = Image.new("RGB", (W, 110 + rows * chh), "white")
    d = ImageDraw.Draw(im)
    d.text((16, 14), "Voynich EVA font: v1 (left, grey) vs v2 canonical masters (right, black)", font=ImageFont.load_default(26), fill="black")
    d.text((16, 52), "v2 = registered median of the best crops of each glyph; merged doubles draw their target's master. "
                     "Status of v2 under each pair.", font=ImageFont.load_default(15), fill=(70, 70, 70))
    for i, n in enumerate(names):
        x, y = (i % cols) * cw, 110 + (i // cols) * chh
        d.rectangle([x + 4, y + 4, x + cw - 4, y + chh - 4], outline=(215, 215, 215), width=2)
        ch = chr(int(t2[n]["codepoints"][0][2:], 16))
        for j, (ff, col) in enumerate(((f1, (150, 150, 150)), (f2, (0, 0, 0)))):
            size = 96
            while size > 30:
                F = ff(size)
                l_, tp, r_, b_ = d.textbbox((0, 0), ch, font=F, anchor="ls")
                if -tp <= 150 and b_ <= 40 and r_ - l_ <= cw / 2 - 20:
                    break
                size -= 6
            d.text((x + j * cw / 2 + (cw / 2 - (r_ - l_)) / 2 - l_, y + 165), ch, font=F, fill=col, anchor="ls")
        st = t2[n]["status"] + (f" -> {t2[n]['alias_of']}" if t2[n].get("alias_of") else "")
        d.text((x + 12, y + 200), f"{t2[n].get('code') or n}  {t2[n]['codepoints'][0]}", font=lab, fill="black")
        d.text((x + 12, y + 222), st[:38], font=ImageFont.load_default(15), fill=(60, 60, 60))
    im.save(CANON / "specimen_v1_v2.png", optimize=True)


if __name__ == "__main__":
    for s in sys.argv[1:] or ["dedupe", "masters", "choose", "check", "build"]:
        globals()["stage_" + s]()
