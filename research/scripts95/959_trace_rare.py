#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 95 / font v3, step 9: trace the placeholder glyphs (rare ZL @-codes and rare EVA letters) from their occurrences.

Owner (verbatim): [project hypothesis, see Research Questions in the ledger] (issue #447).

  trace     For every glyph still drawn as a numbered placeholder:
              * ZL @-codes: every round-35 location box (results35/crops_meta.json, source 'odd'; page-image px, with the
                ZL locus) is re-cut from the page image with a wider window (eva_font.image_darkness: ink components
                centred in the box), placed on the font canvas (x-height 26 px on these scans);
              * EVA letters b, j, u, z: the round-22 aligned spots of that unit (common95.crop_own: own ink only).
            Each occurrence gets checks: ink touching the window edge (clipped), number of ink pieces, ink area, and -
            where the page has stroke traces - the ink owner of the box (common95.ink_owner) against the locus line.
            The best occurrence (fewest problems, then largest clean ink) is the glyph; with two or more clean
            occurrences their registered majority is used.  Every traced glyph is UNVERIFIED until Owner rates it: it is
            published to the Rate glyphs screen with a tall-context image of each occurrence (the box outlined) and
            the status 'traced from N occurrence(s) - check by eye'.  w does not occur in ZL and stays a placeholder.
            -> results95/work/traced_rare.npz (masks on the v3 canvas) and results95/font_v3/traced_rare.json.
  coverage  share of the book's glyph tokens (ZL3b units, @-codes included) drawn by (a) any traced glyph, (b) a
            multi-crop v3 master that passed the completeness check, (c) a glyph Owner has locked or resolved by pick.
Usage: python3 scripts95/959_trace_rare.py trace coverage
"""
import base64
import collections
import json
import math
import pickle
import re
import sys
from pathlib import Path

import numpy as np
import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common95 as K  # noqa: E402
from common95 import E, C, XH, CH, CW  # noqa: E402

OUT = K.OUT
R35 = K.BASE / "results35" / "crops_meta.json"
LETTERS = ("b", "j", "u", "z", "w")


def page_frame(page):
    p = K.BASE / "results17" / "cache" / "dark" / f"{page}.npz"
    if not p.exists():
        return None
    z = np.load(p)
    return float(z["theta"]), float(z["ty"])


def to_frame(box, th, ty):
    c, s = math.cos(th), math.sin(th)
    pts = [(x * c + y * s, -x * s + y * c + ty) for x in (box[0], box[2]) for y in (box[1], box[3])]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return [min(xs), min(ys), max(xs), max(ys)]


def context_png(img, box, h_lines=3.0):
    from glyphs import imageprep
    x0, y0, x1, y1 = box
    hh = max(40, int(h_lines * 26 * 1.4))
    g = imageprep.load_gray(E.SRC / img, crop=(x0 - 3 * hh // 2, y0 - hh, x1 + 3 * hh // 2, y1 + hh))
    g = cv2.cvtColor(np.clip(g, 0, 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)
    cv2.rectangle(g, (3 * hh // 2, hh), (3 * hh // 2 + x1 - x0, hh + y1 - y0), (40, 40, 220), 2)
    s = min(1.0, 420 / max(g.shape[:2]))
    g = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    ok, buf = cv2.imencode(".png", g)
    return "data:image/png;base64," + base64.b64encode(buf.tobytes()).decode()


def occ_checks(c):
    ink = c > 0.3
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink.astype(np.uint8), 8)
    areas = st[1:, cv2.CC_STAT_AREA] if n > 1 else np.array([0])
    edge = bool(ink[:2].any() or ink[-2:].any() or ink[:, :2].any() or ink[:, -2:].any())
    return dict(area=int(ink.sum()), pieces=int((areas >= 0.02 * XH * XH).sum()), clipped=edge)


def stage_trace():
    m35 = json.loads(R35.read_text())["records"]
    mp = json.loads((OUT / "mapping.json").read_text())["glyphs"]
    todo = [g["glyph"] for g in mp if g["source_v3"].startswith("placeholder")]
    recs = pickle.load(open(K.WORK / "recs.pkl", "rb"))
    occ = E.zl_codes()
    shapes, report = {}, {}
    for name in todo:
        rows = []
        if name.startswith("at"):
            code = "@" + name[2:]
            for r in m35:
                if r.get("source") != "odd" or r.get("code") != code or not r.get("img") or not r.get("box"):
                    continue
                c = E.crop_from_record(dict(kind="image", img=r["img"], box=r["box"], pad=40, ink_rel=0.4))
                if c is None or c.max() <= 0:
                    continue
                chk = occ_checks(c)
                own = dict(owner=None)
                fr = page_frame(r["page"]) if r.get("page") else None
                if fr and r.get("locus"):
                    own = K.ink_owner(r["page"], to_frame(r["box"], *fr), str(r["locus"]).split(".")[-1])
                misowned = own.get("owner") is not None and own["owner"] != own.get("label") and (own.get("share") or 0) >= 0.6
                rows.append(dict(c=c, src=dict(folio=r.get("page"), line=r.get("locus"), conf=r.get("conf"), kind=r.get("kind"),
                                               img=r["img"], box=r["box"]), chk=chk, misowned=misowned, owner=own.get("owner"),
                                 ctx=context_png(r["img"], r["box"])))
        elif name in LETTERS:
            for r in recs:
                if r["unit"] != name:
                    continue
                c, fl = K.crop_any(r)
                if c is None or c.max() <= 0:
                    continue
                chk = occ_checks(c)
                chk["clipped"] = chk["clipped"] or bool(fl.get("clipped"))
                own = K.ink_owner(r["page"], r["box"], r["line"])
                misowned = own.get("owner") is not None and own["owner"] != own["label"] and own["share"] >= 0.6
                rows.append(dict(c=c, src=dict(folio=r["page"], line=r["line"], box=r["box"], bbox_frame="round-17 deskewed"),
                                 chk=chk, misowned=misowned, owner=own.get("owner"), ctx=None,
                                 joined=bool(fl.get("joined")), interline=bool(fl.get("interline"))))
        n_zl = len(occ.get(int(name[2:]), [])) if name.startswith("at") else None
        if not rows:
            report[name] = dict(status="no occurrence box", zl_occurrences=n_zl,
                                note="w does not occur in ZL" if name == "w" else "round 35 has no location box for this code")
            continue
        def bad(r):
            return int(r["chk"]["clipped"]) + int(r["misowned"]) + int(r.get("interline", False)) + int(r["chk"]["pieces"] > 3)
        rows.sort(key=lambda r: (bad(r), -r["chk"]["area"]))
        clean = [r for r in rows if bad(r) == 0]
        if len(clean) >= 2:
            masks = [E.clean_patch(r["c"], xh_canvas=XH) for r in clean[:9]]
            ref = masks[0]
            st = np.array([C.ecc_align(ref, m, scales=(0.94, 1.0, 1.06))[0] for m in masks])
            shape = st.mean(0) >= 0.5
            how = f"registered majority of {len(masks)} clean occurrences"
        else:
            shape = E.clean_patch(rows[0]["c"], xh_canvas=XH) > 0.5
            how = "single occurrence" + ("" if bad(rows[0]) == 0 else " (has problems: see checks)")
        if shape.sum() < 30:
            report[name] = dict(status="ink too small to trace", zl_occurrences=n_zl, n_occurrences=len(rows))
            continue
        shapes[name] = shape
        report[name] = dict(status="traced (unverified)", how=how, zl_occurrences=n_zl, n_occurrences=len(rows), n_clean=len(clean),
                            unclear=bool(bad(rows[0]) > 0 or (rows[0]["src"].get("conf") in ("low",))),
                            occurrences=[dict(r["src"], checks=r["chk"], misowned=r["misowned"], ink_owner=r["owner"],
                                              context_png=r["ctx"]) for r in rows[:6]])
    np.savez_compressed(K.WORK / "traced_rare.npz", **shapes)
    K.dump(OUT / "traced_rare.json", dict(note=__doc__.split("Usage")[0].strip(), glyphs=report))
    print("trace:", sum(1 for v in report.values() if v["status"].startswith("traced")), "traced;",
          sum(1 for v in report.values() if v.get("unclear")), "unclear;", {k: v["status"] for k, v in report.items() if not v["status"].startswith("traced")})


UNIT_RE = re.compile(r"@\d+;|cth|ckh|cph|cfh|ch|sh|[a-z']")


def stage_coverage():
    t = E.ZL.read_text(encoding="latin-1")
    cnt = collections.Counter()
    for line in t.splitlines():
        m = re.match(r"<(f\w+)\.(\d+),([^>]*)>\s*(.*)", line)
        if not m:
            continue
        s = re.sub(r"<[^>]*>", "", m.group(4))
        s = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", s).replace("{", "").replace("}", "")
        cnt.update(UNIT_RE.findall(s))
    mp = {g["glyph"]: g for g in json.loads((OUT / "mapping.json").read_text())["glyphs"]}
    name_of = lambda u: ("at" + u[1:-1]) if u.startswith("@") else {"ch": "lig_ch", "sh": "lig_sh", "cth": "lig_cth", "ckh": "lig_ckh", "cph": "lig_cph", "cfh": "lig_cfh", "'": "plume"}.get(u, u)  # noqa: E731
    br = json.loads((OUT / "build_report.json").read_text())["families"]["VoynichWorkshop"]["sources"]
    vt = json.loads((OUT / "votes.json").read_text())["outcomes"] if (OUT / "votes.json").exists() else {}
    locked = {v["glyph"] for k, v in vt.items() if k.startswith("v3:VoynichWorkshop:") and str(v["outcome"]).startswith(("locked", "resolved"))}
    ms = json.loads((OUT / "masters.json").read_text())["glyphs"]
    complete = {n for n, d in ms.items() if d.get("status") == "mastered" and d["iou_mean"] >= 0.45 and d["completeness"]["coverage_after"] >= 0.99}
    tot = sum(cnt.values())
    traced = master = owner = 0
    missing = collections.Counter()
    for u, n in cnt.items():
        g = name_of(u)
        src = br.get(g, "placeholder")
        if g in mp and not str(src).startswith("placeholder"):
            traced += n
        else:
            missing[u] += n
        if g in complete or (g in ("c", "h", "at150") and "lig_ch" in complete):
            master += n
        if g in locked:
            owner += n
    res = dict(tokens=tot, traced=round(traced / tot, 5), multi_crop_master_complete=round(master / tot, 5),
               locked_by_owner=round(owner / tot, 5), untraced_tokens=dict(missing.most_common()),
               note="ZL3b units ('qo' as q+o, benches as one unit, @nnn; as one unit, plume counted); 'traced' = drawn by a real "
                    "glyph (any source); 'multi_crop_master_complete' = a v3 multi-crop master that passed the completeness check; "
                    "'locked_by_owner' = unified glyph locked (+1) or resolved by a best pick")
    # per scribe: the hand's own glyph tokens (ZL units on that hand's pages) drawn by its OWN master
    pm = K.page_meta()
    fams = json.loads((OUT / "build_report.json").read_text())["families"]
    per_hand = {}
    hand_cnt = collections.defaultdict(collections.Counter)
    for line in t.splitlines():
        m = re.match(r"<(f\w+)\.(\d+),([^>]*)>\s*(.*)", line)
        if not m:
            continue
        h = pm.get(m.group(1), ("?",))[0]
        s = re.sub(r"<[^>]*>", "", m.group(4))
        s = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", s).replace("{", "").replace("}", "")
        hand_cnt[h].update(UNIT_RE.findall(s))
    for h in K.HANDS:
        src = fams[f"VoynichWorkshop-Hand{h}"]["sources"]
        c = hand_cnt.get(h, collections.Counter())
        tot_h = sum(c.values())
        own = sum(n for u, n in c.items() if f"hand-{h}" in str(src.get(name_of(u), "")))
        borrowed = collections.Counter({u: n for u, n in c.items() if f"hand-{h}" not in str(src.get(name_of(u), ""))})
        per_hand[h] = dict(tokens=tot_h, own_master_share=round(own / tot_h, 4) if tot_h else None,
                           top_borrowed=dict(borrowed.most_common(10)))
    res["per_hand"] = per_hand
    K.dump(OUT / "coverage.json", res)
    print("coverage:", {k: v for k, v in res.items() if k not in ("untraced_tokens", "note")}, "untraced:", dict(missing.most_common(8)))


if __name__ == "__main__":
    for s in sys.argv[1:] or ["trace", "coverage"]:
        globals()["stage_" + s]()
