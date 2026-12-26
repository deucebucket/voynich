#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 95 / font v3, step 8: audit of the candidate sources (the real crops shown next to each master) and of the
crops the masters were built from, by ink ownership and an ink check.

Owner (verbatim, f43v line 10): [project hypothesis, see Research Questions in the ledger]

  audit   For every source of every candidate in the published vote pack (results95/font_v3/vote_pack.json as it was
          published, saved first to results95/work/vote_pack_before_audit.json):
            ownership  the traced strokes inside the source's box (round-96 stroke traces; 'origin' for strokes crossing
                       two lines, else 'line') vote for the line the ink belongs to (common95.ink_owner);
            ink check  the source crop, registered to the candidate's glyph shape: share of the shape's centre line the
                       crop covers (within 3 px) and IoU after the best shift.
          Cause per bad source:
            'intrusion'   the ink belongs to the line above / below (written low / high), |owner - label| = 1;
            'box error'   the ink belongs to a line further away, or the crop is a fragment (coverage < 0.5);
            'wrong glyph' the ink is the labelled line's but the crop is another glyph (coverage >= 0.5, IoU < 0.3).
          Masters: 951 now excludes misowned crops (ownership share >= 0.6 for another line) from the clean pool and was
          re-run; a master whose shape changed (aligned IoU with the earlier master < 0.995) is listed as rebuilt, and
          its candidates (every family, plus glyphs derived from it) are republished as version + 1 (955 reads
          source_audit.json).  Regression case: f43v line 10 (p, para_t: line-9 ink; y: line 10).
Usage: python3 scripts95/958_source_audit.py audit   (after 951 masters summary; before 952 / 955)
"""
import base64
import collections
import json
import sys
from pathlib import Path

import numpy as np
import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common95 as K  # noqa: E402
from common95 import E, XH, CH, CW  # noqa: E402

OUT = K.OUT
MAST = K.WORK / "masters"
import os
BEFORE = Path(os.environ.get("AUDIT_BEFORE") or (K.WORK / "masters_before_ownership"))
CHANGE_IOU = float(os.environ.get("AUDIT_CHANGE_IOU") or 0.995)   # a master counts as rebuilt below this aligned IoU
DERIVED = {"lig_ch": ["c", "h", "at150"], "d": ["f57v_l_over_d"]}


def crop_from_url(url):
    a = cv2.imdecode(np.frombuffer(base64.b64decode(url.split(",", 1)[1]), np.uint8), 0)
    ink = (255 - a.astype(np.float32)) / 255
    c = np.zeros((CH, CW), np.float32)
    h, w = min(ink.shape[0], CH), min(ink.shape[1], CW)
    y0, x0 = (CH - h) // 2, (CW - w) // 2
    c[y0:y0 + h, x0:x0 + w] = ink[:h, :w]
    return E.clean_patch(c, xh_canvas=XH) > 0.5


def ink_check(crop, shape):
    dx, dy, _ = K.best_shift(cv2.GaussianBlur(shape.astype(np.float32), (0, 0), 2), cv2.GaussianBlur(crop.astype(np.float32), (0, 0), 2), sh=80)
    cm = K.shift_img(crop.astype(np.float32), dx, dy) > 0.5
    sk = K.thin(shape)
    cov = float((sk & K.dil(cm, 3)).sum() / max(sk.sum(), 1))
    return round(cov, 3), round(K.iou(cm, K.dil(shape, 2)), 3)


def aligned_iou(a, b):
    dx, dy, _ = K.best_shift(cv2.GaussianBlur(a.astype(np.float32), (0, 0), 2), cv2.GaussianBlur(b.astype(np.float32), (0, 0), 2), sh=40)
    return K.iou(a, K.shift_img(b, dx, dy) > 0.5)


def stage_audit():
    pp = K.WORK / "vote_pack_before_audit.json"
    if not pp.exists():
        pp.write_text((OUT / "vote_pack.json").read_text())
    pack = json.loads(pp.read_text())["candidates"]
    fs = np.load(K.WORK / "prerepair_shapes.npz")
    rows, per_cand = [], {}
    for c in pack:
        key = f"{c['family']}|{c['glyph']}"
        shape = fs[key].astype(bool) if key in fs.files else None
        bad = 0
        for s in c.get("sources", []):
            if not s.get("folio") or not s.get("bbox"):
                continue
            own = K.ink_owner(s["folio"], s["bbox"], s.get("line") or "")
            cov, io = ink_check(crop_from_url(s["crop_png_url"]), shape) if (shape is not None and s.get("crop_png_url")) else (None, None)
            cause = None
            if own.get("owner") is not None and own["owner"] != own["label"] and own["share"] >= 0.6:
                try:
                    d = abs(int(own["owner"]) - int(own["label"]))
                except ValueError:
                    d = 9
                cause = "intrusion (ink of the line %s, written %s)" % (own["owner"], "low" if int(own["owner"]) < int(own["label"]) else "high") \
                    if d == 1 else "box error (ink of a line %d away)" % d
            elif cov is not None and cov < 0.5:
                cause = "box error (fragment: the crop covers %.0f%% of the glyph)" % (100 * cov)
            elif io is not None and io < 0.3:
                cause = "wrong glyph (IoU %.2f with the glyph)" % io
            rows.append(dict(candidate=c["key"], folio=s["folio"], line=s.get("line"), bbox=s["bbox"], owner=own.get("owner"),
                             owner_share=own.get("share"), coverage=cov, iou=io, cause=cause))
            bad += cause is not None
        per_cand[c["key"]] = bad
    causes = collections.Counter((r["cause"] or "ok").split(" (")[0] for r in rows)
    # masters: before vs after the ownership filter
    rebuilt, mst = [], {}
    for p in sorted(MAST.glob("*.json")):
        d = json.loads(p.read_text())
        if d.get("status") != "mastered":
            continue
        g = d["name"]
        own = d.get("ownership", {})
        old = BEFORE / f"{g}.npz"
        io = None
        if old.exists():
            io = round(aligned_iou(np.load(old)["M"], np.load(MAST / f"{g}.npz")["M"]), 4)
        hands = {}
        for h in K.HANDS:
            a, b = (BEFORE / f"{g}.npz"), (MAST / f"{g}.npz")
            if a.exists():
                za, zb = np.load(a), np.load(b)
                if f"M_h{h}" in za.files and f"M_h{h}" in zb.files:
                    hands[h] = round(aligned_iou(za[f"M_h{h}"], zb[f"M_h{h}"]), 4)
                elif (f"M_h{h}" in za.files) != (f"M_h{h}" in zb.files):
                    hands[h] = "own master gained / lost"
        changed = (io is not None and io < CHANGE_IOU) or any(isinstance(v, str) or v < CHANGE_IOU for v in hands.values())
        mst[g] = dict(misowned_in_clean_pool_before=own.get("misowned_otherwise_clean"), misowned_all=own.get("misowned"),
                      checked=own.get("checked"), iou_unified_before_after=io, iou_hands_before_after=hands, rebuilt=bool(changed))
        if changed:
            rebuilt.append(g)
    reg = [r for r in rows if r["folio"] == "f43v" and r["line"] == "f43v:10"]
    res = dict(
        method=__doc__.split("Usage")[0].strip(),
        n_candidates=len(pack), n_sources=len(rows), causes=dict(causes),
        candidates_with_bad_sources=sum(1 for v in per_cand.values() if v),
        regression_f43v_line10=reg,
        masters=mst, rebuilt_glyphs=rebuilt,
        rebuilt_with_derived=sorted(set(rebuilt) | {x for g in rebuilt for x in DERIVED.get(g, [])}),
        bad_sources=[r for r in rows if r["cause"]])
    K.dump(OUT / "source_audit.json", res)
    vb = OUT / "version_bumps.json"
    hist = json.loads(vb.read_text()) if vb.exists() else dict(audits=[])
    hist["audits"].append(dict(name=os.environ.get("AUDIT_NAME") or "audit", change_iou=CHANGE_IOU, glyphs=res["rebuilt_with_derived"]))
    K.dump(vb, hist)
    print("audit:", len(rows), "sources;", dict(causes), "; candidates with a bad source:", res["candidates_with_bad_sources"],
          "; masters rebuilt:", rebuilt)
    for r in reg:
        print("  f43v:10", r["candidate"], r["owner"], r["owner_share"], r["coverage"], r["iou"], r["cause"])


def _png(c):
    c = np.clip(c.astype(np.float32), 0, 1)
    ys, xs = np.nonzero(c > 0.1)
    if not len(ys):
        return None
    c = c[max(0, ys.min() - 4):ys.max() + 4, max(0, xs.min() - 4):xs.max() + 4]
    ok, buf = cv2.imencode(".png", (255 - c * 255).astype(np.uint8))
    return "data:image/png;base64," + base64.b64encode(buf.tobytes()).decode()


PM = {}
UNIT_OF = {"lig_ch": "ch", "lig_sh": "sh", "lig_cth": "cth", "lig_ckh": "ckh", "lig_cph": "cph", "lig_cfh": "cfh"}
SOURCE_GLYPH = {"c": "lig_ch", "h": "lig_ch", "at150": "lig_ch"}


def stage_fill():
    """Owner (verbatim): [project hypothesis, see Research Questions in the ledger]  Every candidate with fewer than 3 verified
    sources gets 3-6 real occurrences: (1) the glyph's own second-pass crops (results95/work/crops/<glyph>.pkl: aligned
    spots, round-28 gallows variants, paragraph gallows) or, for units without a crop file, the round-22 aligned spots;
    (2) for ZL @-codes, the round-35 location boxes (and an alias's own loci); each must pass the ink-ownership check
    (not >= 60% another line's ink) and the ink check against the candidate's shape (coverage >= 0.5, IoU >= 0.3), best
    first.  A card with no passing occurrence says so ('no clean occurrence found; built from: ...').
    -> results95/work/extra_sources.json (955 pack merges them), counts in results95/font_v3/source_audit.json."""
    import pickle
    pack = json.loads((OUT / "vote_pack.json").read_text())["candidates"]
    fs = np.load(K.WORK / "prerepair_shapes.npz")
    recs = None
    m35 = json.loads((K.BASE / "results35" / "crops_meta.json").read_text())["records"]
    tr = json.loads((OUT / "traced_rare.json").read_text())["glyphs"] if (OUT / "traced_rare.json").exists() else {}
    cache, extra, before, after = {}, {}, {}, {}
    global PM
    PM = K.page_meta()

    def occurrences(glyph):
        if glyph in cache:
            return cache[glyph]
        nonlocal recs
        occ = []
        g = SOURCE_GLYPH.get(glyph, glyph)
        pk = K.WORK / "crops" / f"{g}.pkl"
        if pk.exists():
            for pkd, meta, fl in pickle.load(open(pk, "rb")):
                if fl.get("clipped") or fl.get("interline") or fl.get("boxcut"):
                    continue
                occ.append((K.unpack(pkd), dict(folio=meta["page"], line=meta.get("line"), bbox=meta["box"], hand=meta.get("hand"),
                                                bbox_frame="round-17 deskewed darkness map of the folio"), meta.get("line")))
        elif not g.startswith("at"):
            if recs is None:
                recs = pickle.load(open(K.WORK / "recs.pkl", "rb"))
            u = UNIT_OF.get(g, g)
            for r in recs:
                if r["unit"] == u:
                    c, fl = K.crop_any(r)
                    if c is not None and not (fl.get("clipped") or fl.get("interline") or fl.get("boxcut")):
                        occ.append((c, dict(folio=r["page"], line=r["line"], bbox=r["box"], hand=PM.get(r["page"], ("?",))[0],
                                            bbox_frame="round-17 deskewed darkness map of the folio"), r["line"]))
        else:
            codes = {"@" + g[2:]}
            for r in m35:
                if r.get("source") == "odd" and r.get("code") in codes and r.get("img") and r.get("box"):
                    c = E.crop_from_record(dict(kind="image", img=r["img"], box=r["box"], pad=40, ink_rel=0.4))
                    if c is not None and c.max() > 0:
                        occ.append((c, dict(folio=r.get("page"), line=r.get("locus"), page_box=r["box"], conf=r.get("conf"),
                                            bbox_frame="page image px (round 35)"), None))
        cache[glyph] = occ
        return occ

    for c in pack:
        n_ok = sum(1 for s in c.get("sources", []) if s.get("folio") and not s.get("line", "").endswith("(context; red box = the occurrence)"))
        before[c["key"]] = n_ok
        if n_ok >= 3:
            after[c["key"]] = n_ok
            continue
        key = f"{c['family']}|{c['glyph']}"
        shape = fs[key].astype(bool) if key in fs.files else None
        got, tried = [], 0
        for crop, src, line in occurrences(c["glyph"]):
            if len(got) >= 6 - n_ok:
                break
            if c["hand"] and src.get("hand") and src["hand"] != c["hand"]:
                continue                            # a hand card shows that scribe's occurrences
            tried += 1
            if line and src.get("bbox"):
                own = K.ink_owner(src["folio"], src["bbox"], line)
                if own.get("owner") is not None and own["owner"] != own["label"] and own["share"] >= 0.6:
                    continue
            if shape is not None:
                cov, io = ink_check(E.clean_patch(crop, xh_canvas=XH) > 0.5, shape)
                if cov < 0.5 or io < 0.3:
                    continue
            u = _png(crop)
            if u:
                got.append(dict(src, crop_png_url=u))
        if c["hand"]:                               # a hand card: prefer occurrences of that hand
            pass
        extra[c["key"]] = dict(sources=got, tried=tried,
                               note=None if got else f"no clean occurrence found; built from: {c['provenance'].get('shape') if isinstance(c.get('provenance'), dict) else c.get('provenance')}")
        after[c["key"]] = n_ok + len(got)
    K.dump(K.WORK / "extra_sources.json", extra)
    res = json.loads((OUT / "source_audit.json").read_text()) if (OUT / "source_audit.json").exists() else {}
    res["references"] = dict(
        before=dict(zero=sum(1 for v in before.values() if v == 0), under3=sum(1 for v in before.values() if v < 3)),
        after=dict(zero=sum(1 for v in after.values() if v == 0), under3=sum(1 for v in after.values() if v < 3)),
        no_clean_occurrence=sorted(k for k, v in extra.items() if not v["sources"] and before[k] == 0),
        under3_after=sorted(k for k, v in after.items() if v < 3))
    K.dump(OUT / "source_audit.json", res)
    print("fill:", res["references"]["before"], "->", res["references"]["after"], "; no clean occurrence:", len(res["references"]["no_clean_occurrence"]))


if __name__ == "__main__":
    for s in sys.argv[1:] or ["audit"]:
        globals()["stage_" + s]()
