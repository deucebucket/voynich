#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 95 / font v3, step 5: the vote pack (Owner rates every master up or down) and the vote tally.

Owner (verbatim): [project hypothesis, see Research Questions in the ledger]

Contract with the workshop UI (the screen is built on the workshop side):
  publish   one record per candidate, collection 'font_candidate', key 'v3:<family>:<glyph name>' (key characters are
            limited to letters, digits and . _ : -, so the glyph name stands in for the EVA string), body
            {svg, family, hand, eva, glyph, version, status, sources:[{folio, line, unit_index, bbox, bbox_frame,
            crop_png_url}], v2:{svg, glyph}, alternates:[other candidate keys of the same EVA letter], vlm_review}.
            Candidates: every traced glyph of the unified family, and every glyph a hand family draws with its OWN
            master.  The pack is always written to results95/font_v3/vote_pack.json; it is PUT to the agent API
            (127.0.0.1:8461, token var/workshop-sync.token) at PATH_TMPL when that route exists.
  collect   votes = workshop annotations / events of kind 'font_vote' (target = candidate key, value +1 / -1, note,
            author).  Per candidate: net score, last vote per author; outcome: +1 -> locked, -1 -> rebuild (next-best
            alternate or re-cut, re-published with version + 1), none -> unrated.  Writes
            results95/font_v3/votes.json; the font is not frozen while core glyphs (base letters, benches) are unrated.
Usage: python3 scripts95/955_vote_pack.py [pack] [publish] [collect]
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import require  # noqa: E402  (portability: no hard-coded paths)
import base64
import collections
import io
import json
import math
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common95 as K  # noqa: E402
from common95 import E, XH  # noqa: E402

API = require("workshop_url")
TOKEN = Path(os.environ.get("WS_TOKEN_FILE") or (K.BASE / "var" / "workshop-sync.token"))   # var/ is not in git: pass the main tree's file from a worktree
PATH_TMPL = "/api/manuscripts/voynich/font-candidates/{key}"     # agreed with the workshop UI side
MAST = K.WORK / "masters"
MAST_DIRS = [MAST] + ([Path(os.environ["FV3_MAST"])] if os.environ.get("FV3_MAST") else [])   # fallback while masters rebuild
OUT = K.OUT
VERSION = "1"     # the workshop stores the candidate version as a string; a rebuild publishes str(int + 1)
FAMS = [("VoynichWorkshop", None)] + [(f"VoynichWorkshop-Hand{h}", h) for h in K.HANDS]
CORE_KINDS = ("base", "ligature")
SKEL_MIN_IOU = 0.70   # the centre-line test is only trusted above this ink IoU (see skel_test)
CARRY_SKEL_F = 0.95   # or when their centre lines agree (F-score within ~1 pen width): weight changes do not reset a vote
CARRY_IOU = 0.95      # a vote carries over to a rebuilt version when old and new shapes agree this well (same frame)
ALLOWED = {"svg", "family", "hand", "eva", "glyph", "version", "status", "kind", "provenance", "alternates", "vlm_review", "v2", "sources"}
SRC_ALLOWED = {"folio", "line", "word", "hand", "unit_index", "bbox", "bbox_frame", "page_bbox", "crop", "crop_png_url"}


def png_url(c):
    c = c.astype(np.float32) / 255
    ys, xs = np.nonzero(c > 0.1)
    if not len(ys):
        return None
    p = 4
    c = c[max(0, ys.min() - p):ys.max() + p, max(0, xs.min() - p):xs.max() + p]
    ok, buf = cv2.imencode(".png", (255 - c * 255).astype(np.uint8))
    return "data:image/png;base64," + base64.b64encode(buf.tobytes()).decode()


_geo = {}


def page_bbox(page, box):
    """round-17 deskewed box -> fractions of the page scan (inverse of x' = x cos t + y sin t, y' = -x sin t + y cos t + ty;
    as tools/workshop_sync/boxes.py), or None when the scan size does not reproduce the cached map's shape."""
    if page not in _geo:
        _geo[page] = None
        imgs = sorted(E.SRC.glob(f"*-{page}.jpg"))
        dp = K.BASE / "results17" / "cache" / "dark" / f"{page}.npz"
        if imgs and dp.exists():
            from PIL import Image
            w, h = Image.open(imgs[0]).size
            z = np.load(dp)
            th, ty, shape = float(z["theta"]), float(z["ty"]), z["d"].shape
            sn = math.sin(th)
            if (h + int(abs(w * sn)) + 6, w + int(abs(h * sn)) + 4) == tuple(shape):
                _geo[page] = (th, ty, w, h)
    g = _geo[page]
    if g is None or not box:
        return None
    th, ty, w, h = g
    c, sn = math.cos(th), math.sin(th)
    pts = [(c * x - sn * (y - ty), sn * x + c * (y - ty)) for x in (box[0], box[2]) for y in (box[1], box[3])]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return [round(max(0.0, min(xs)) / w, 5), round(max(0.0, min(ys)) / h, 5), round(min(w, max(xs)) / w, 5), round(min(h, max(ys)) / h, 5)]


def eva_of(g):
    return g.get("eva_input") or g["glyph"]


STATUS = {}


def _load_status():
    """status shown in the workshop: locked / resolved by pick / rebuild, from the last collect."""
    p = OUT / "votes.json"
    if p.exists():
        for k, v in json.loads(p.read_text())["outcomes"].items():
            if v["outcome"] != "unrated":
                STATUS[k] = v["outcome"] if v["outcome"] != "rebuild" else "rebuilt after -1 (re-rate)"


def _versions():
    """candidate version: "1", or one more than the version a hand repair was applied to (scripts95/956_repairs.py)."""
    p = OUT / "repairs.json"
    v = {}
    if p.exists():
        for x in json.loads(p.read_text())["repairs"]:
            if x.get("applied"):
                v[x["target"]] = str(max(int(x["version"]) + 1, int(v.get(x["target"], "1"))))
    for k, hist in rebuilds().items():
        for h in hist:
            v[k] = str(max(int(h["from_version"]) + 1, int(v.get(k, "1"))))
    # masters rebuilt by the ink-ownership audit (958): one more version for every candidate of those glyphs
    vb = OUT / "version_bumps.json"                 # cumulative: one bump per audit that rebuilt the glyph
    if vb.exists():
        bumps = collections.Counter(g for a in json.loads(vb.read_text())["audits"] for g in set(a["glyphs"]))
        pk = OUT / "vote_pack.json"
        for c in (json.loads(pk.read_text())["candidates"] if pk.exists() else []):
            if bumps.get(c["glyph"]):
                v[c["key"]] = str(int(v.get(c["key"], "1")) + bumps[c["glyph"]])
    return v


def rebuilds():
    p = OUT / "rebuilds.json"
    return json.loads(p.read_text()).get("rebuilds", {}) if p.exists() else {}


REPAIRS = {}
_cp = K.WORK / "changed_since_vote.json"
CHANGED = json.loads(_cp.read_text()) if _cp.exists() else {}
_ep = K.WORK / "extra_sources.json"                # 958 fill: real occurrences for cards with < 3 sources
EXTRA = json.loads(_ep.read_text()) if _ep.exists() else {}
_tp = OUT / "traced_rare.json"
TRACED = json.loads(_tp.read_text())["glyphs"] if _tp.exists() else {}


def stage_pack():
    _load_status()
    vers = _versions()
    pp = OUT / "vote_pack.json"
    published = {c["key"] for c in json.loads(pp.read_text())["candidates"]} if pp.exists() else set()
    published |= set(rebuilds())
    p = OUT / "repairs.json"
    if p.exists():
        for x in json.loads(p.read_text())["repairs"]:
            if x.get("applied"):
                REPAIRS[x["target"]] = x
    mp = json.loads((OUT / "mapping.json").read_text())["glyphs"]
    br = json.loads((OUT / "build_report.json").read_text())
    rev, vlm_failed = {}, False
    p = OUT / "local_model_review.json"
    if p.exists():
        lm = json.loads(p.read_text())
        vlm_failed = not all((lm.get("control_gate") or {}).values()) if lm.get("control_gate") else True
        rev = lm.get("per_item", {})
    cands = []
    for slug, hand in FAMS:
        srcs = br["families"][slug]["sources"]
        for g in mp:
            src = srcs.get(g["glyph"]) or ""
            if src.startswith("placeholder"):
                continue
            if hand and f"hand-{hand}" not in src and f"v3:{slug}:{g['glyph']}" not in published:
                continue                          # a published candidate stays (e.g. rebuilt to v2 after a -1)
            svgp = OUT / "glyphs" / slug / f"{g['glyph']}.svg"
            v2p = E.OUT / "v2" / "glyphs" / f"{g['glyph']}.svg"
            sources = []
            mdir = next((m for m in MAST_DIRS if (m / f"{g['glyph']}.npz").exists()), MAST)
            mj = mdir / f"{g['glyph']}.json"
            if mj.exists() and ("v3" in src):
                d = json.loads(mj.read_text())
                z = np.load(mdir / f"{g['glyph']}.npz")
                hs = (d.get("hands", {}).get(hand) or {}) if hand else {}
                if hand and hs.get("top_sources") and f"top_h{hand}" in z.files:
                    pairs = list(zip(hs["top_sources"], z[f"top_h{hand}"]))
                else:   # unified, or a hand whose own crop list was not saved: its crops among the unified best
                    pairs = [(m_, c_) for m_, c_ in zip(d.get("top_sources") or [], z["top"]) if not hand or m_.get("hand") == hand]
                for meta, c in pairs[:6]:
                    u = png_url(c)
                    if not u:
                        continue
                    sources.append(dict(folio=meta.get("page"), line=meta.get("line"), hand=meta.get("hand"),
                                        bbox=meta.get("box"), bbox_frame="round-17 deskewed darkness map of the folio (results17/cache/dark)",
                                        page_bbox=page_bbox(meta.get("page"), meta.get("box")), crop_png_url=u))
            ckey = f"v3:{slug}:{g['glyph']}"
            rep = REPAIRS.get(ckey)
            rb = rebuilds().get(ckey)
            if src.startswith("traced") and g["glyph"] in TRACED:
                t = TRACED[g["glyph"]]
                for o in t.get("occurrences", [])[:6]:
                    if o.get("context_png"):
                        sources.append(dict(folio=o.get("folio"), line=f"{o.get('line')} (context; red box = the occurrence)",
                                            crop_png_url=o["context_png"]))
            ex = EXTRA.get(f"v3:{slug}:{g['glyph']}")
            if ex and len(sources) < 3:
                sources += ex["sources"][:6 - len(sources)]
            chg = CHANGED.get(ckey)
            if chg and chg.get("diff_png"):
                sources = [dict(folio=None, line=f"changed since your vote: v{chg['old_version']} (left) -> v{chg['new_version']} "
                                                 f"(middle), diff right (green added, red removed); your vote was {chg['your_vote']:+d}",
                                crop_png_url=chg["diff_png"])] + sources[:7]
            if rep and rep.get("before_after_diff_png"):
                sources = [dict(folio=None, line="Owner's repair: before | after | diff (green added, red erased)",
                                crop_png_url=rep["before_after_diff_png"])] + sources[:7]
            item_id = f"{g['glyph']}|{'hand' + hand if hand else 'unified'}"
            r = rev.get(item_id, {}).get("real")
            cands.append(dict(key=f"v3:{slug}:{g['glyph']}", family=slug, hand=hand, eva=eva_of(g), glyph=g["glyph"], kind=g["kind"],
                              version=vers.get(f"v3:{slug}:{g['glyph']}", VERSION),
                              status=(f"changed since your vote (v{CHANGED[ckey]['old_version']} -> v{CHANGED[ckey]['new_version']}, "
                                      f"you voted {CHANGED[ckey]['your_vote']:+d}) - re-rate") if ckey in CHANGED else STATUS.get(f"v3:{slug}:{g['glyph']}",
                                                ("traced from %d occurrence(s) - check by eye%s" % (TRACED[g["glyph"]]["n_occurrences"],
                                                 "; UNCLEAR crop" if TRACED[g["glyph"]].get("unclear") else ""))
                                                if src.startswith("traced") and g["glyph"] in TRACED else "candidate"),
                              provenance=dict(shape=src, build="scripts95/952_build_fonts.py", licence="OFL-1.1",
                                              images="Beinecke MS 408, Yale open access",
                                              **({"repair": "repaired by hand (Owner)", "repair_flags": rep["flags"],
                                                  "repair_image": rep.get("before_after_diff")} if rep else {}),
                                              **({"rebuilt": f"after Owner's -1 on version {rb[-1]['from_version']}: {rb[-1]['use']}"}
                                                 if rb else {}),
                                              **({"references": EXTRA[ckey]["note"][:1900]}
                                                 if EXTRA.get(ckey, {}).get("note") else {})),
                              svg=svgp.read_text() if svgp.exists() else None,
                              v2=dict(glyph=g["glyph"], svg=v2p.read_text() if v2p.exists() else None),
                              sources=sources,
                              vlm_review=(dict(status="instrument failed controls; not used") if vlm_failed else
                                          dict(model="bonsai-9b-ternary (CPU)", ratings=r["ratings"], same_votes=r["same_votes"],
                                               runs_saying_missing=r["runs_saying_missing"], missing=r["missing_text"][:3])
                                          if r else None)))
    by_eva = {}
    for c in cands:
        by_eva.setdefault(c["glyph"].split("_")[0] if c["kind"] == "variant" else c["glyph"], []).append(c["key"])
    for c in cands:
        base = c["glyph"].split("_")[0] if c["kind"] == "variant" else c["glyph"]
        c["alternates"] = [k for k in by_eva.get(base, []) if k != c["key"]]
    hist = json.loads(SVG_HIST.read_text()) if SVG_HIST.exists() else {}
    seed = K.WORK / "vote_pack_before_audit.json"         # the versions Owner voted on before the rebuilds
    if seed.exists() and not hist.get("_seeded"):
        for c in json.loads(seed.read_text())["candidates"]:
            hist.setdefault(c["key"], {}).setdefault(c["version"], c.get("svg"))
        hist["_seeded"] = True
    for c in cands:
        hist.setdefault(c["key"], {}).setdefault(c["version"], c.get("svg"))
    SVG_HIST.write_text(json.dumps(hist))
    K.dump(OUT / "vote_pack.json", dict(
        note="font v3 candidates for Owner's up/down vote; svg in the v3 frame (glyphs/<family>/index.json), v2 for comparison, "
             "3-6 real crops each (PNG data URLs, round-17 deskewed coordinates). Published by scripts95/955_vote_pack.py.",
        version=VERSION, n=len(cands), candidates=cands))
    print("pack:", len(cands), "candidates")


def _fit_png(url, limit=150_000):
    """the workshop caps a source image at 160 KB: re-encode larger ones in grey, halving the size until it fits."""
    if not url or len(url) <= limit:
        return url
    im = cv2.imdecode(np.frombuffer(base64.b64decode(url.split(",", 1)[1]), np.uint8), cv2.IMREAD_GRAYSCALE)
    while True:
        ok, buf = cv2.imencode(".png", im, [cv2.IMWRITE_PNG_COMPRESSION, 9])
        out = "data:image/png;base64," + base64.b64encode(buf.tobytes()).decode()
        if len(out) <= limit or min(im.shape) < 40:
            return out
        im = cv2.resize(im, (im.shape[1] // 2 + 1, im.shape[0] // 2 + 1), interpolation=cv2.INTER_AREA)


SVG_HIST = K.WORK / "svg_history.json"


def svg_mask(svg, scale=0.25):
    """rasterise a candidate SVG (the common glyph frame) with even-odd fill, at 1/4 scale."""
    import re as _re
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import importlib.util as _iu
    spec = _iu.spec_from_file_location("rp956", Path(__file__).resolve().parent / "956_repairs.py")
    global _RP
    if "_RP" not in globals():
        _RP = _iu.module_from_spec(spec)
        spec.loader.exec_module(_RP)
    vb = _re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    W, H = (float(vb.group(1)), float(vb.group(2))) if vb else (1600.0, 3550.0)
    d = " ".join(_re.findall(r' d="([^"]*)"', svg))
    m = np.zeros((int(H * scale) + 1, int(W * scale) + 1), np.uint8)
    for poly, _ in _RP.path_points(d, 8):
        if len(poly) >= 3:
            t = np.zeros_like(m)
            cv2.fillPoly(t, [np.round(np.array(poly) * scale).astype(np.int32)], 1)
            m ^= t
    return m > 0


def svg_iou(a, b):
    ma, mb = svg_mask(a), svg_mask(b)
    h, w = min(ma.shape[0], mb.shape[0]), min(ma.shape[1], mb.shape[1])
    ma, mb = ma[:h, :w], mb[:h, :w]
    # the shape, not its placement: the new glyph is moved by its best translation onto the old one first (a rebuilt
    # master can sit a few units higher or lower; Owner rated the form)
    dx, dy, _ = K.best_shift(cv2.GaussianBlur(ma.astype(np.float32), (0, 0), 1), cv2.GaussianBlur(mb.astype(np.float32), (0, 0), 1), sh=12)
    mb = K.shift_img(mb.astype(np.float32), dx, dy) > 0.5
    return float((ma & mb).sum() / max((ma | mb).sum(), 1)), ma, mb


def skeleton_f(ma, mb, tol=None):
    """weight-insensitive shape test: F-score of the two centre lines matched within tol px (about one pen width of the
    rasters, at least 2 px), after the best translation (already applied by svg_iou)."""
    sa, sb = K.thin(ma), K.thin(mb)
    if not sa.any() or not sb.any():
        return 0.0
    if tol is None:
        tol = max(2.0, 0.5 * (K.pen_width(ma) + K.pen_width(mb)) / 2 * 2)
    da = cv2.distanceTransform((~sa).astype(np.uint8), cv2.DIST_L2, 3)
    db = cv2.distanceTransform((~sb).astype(np.uint8), cv2.DIST_L2, 3)
    prec = float((da[sb] <= tol).mean())         # new centre line lies on the old one
    rec = float((db[sa] <= tol).mean())          # old centre line is still there
    return 2 * prec * rec / max(prec + rec, 1e-9)


def skel_test(a_svg, b_svg, scale=0.5, frac=0.5):
    """centre-line F-score at half scale, tolerance half a pen width, after the best translation.  Calibrated on the
    published glyphs: the same glyph before / after the stroke-consensus rebuild scores 0.91-1.0; different glyphs
    score up to 0.98 (a vs o, r vs s: centre lines that nearly coincide), so the test is only applied when the ink IoU
    is at least SKEL_MIN_IOU (0.70; a vs o 0.62, r vs s 0.62, d vs l 0.53)."""
    ma, mb = svg_mask(a_svg, scale), svg_mask(b_svg, scale)
    h, w = min(ma.shape[0], mb.shape[0]), min(ma.shape[1], mb.shape[1])
    ma, mb = ma[:h, :w], mb[:h, :w]
    dx, dy, _ = K.best_shift(cv2.GaussianBlur(ma.astype(np.float32), (0, 0), 1), cv2.GaussianBlur(mb.astype(np.float32), (0, 0), 1), sh=24)
    mb = K.shift_img(mb.astype(np.float32), dx, dy) > 0.5
    pen = (K.pen_width(ma) + K.pen_width(mb)) / 2
    return skeleton_f(ma, mb, tol=max(1.5, frac * pen))


def _diff_png(ma, mb):
    both = ma | mb
    ys, xs = np.nonzero(both)
    if not len(ys):
        return None
    y0, y1, x0, x1 = max(0, ys.min() - 6), ys.max() + 7, max(0, xs.min() - 6), xs.max() + 7
    a, b = ma[y0:y1, x0:x1], mb[y0:y1, x0:x1]
    g = lambda m: np.dstack([255 - m * 255] * 3).astype(np.uint8)  # noqa: E731
    diff = g(a & b)
    diff[b & ~a] = (40, 170, 40)
    diff[a & ~b] = (40, 40, 220)
    sep = np.full((a.shape[0], 3, 3), 180, np.uint8)
    im = cv2.resize(np.hstack([g(a), sep, g(b), sep, diff]), None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST)
    ok, buf = cv2.imencode(".png", im)
    return "data:image/png;base64," + base64.b64encode(buf.tobytes()).decode()


def _req(method, path, body=None):
    tok = TOKEN.read_text().strip()
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method,
                                 headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read() or b"null")


def stage_publish():
    pack = json.loads((OUT / "vote_pack.json").read_text())
    ok, fail = 0, []
    for c in pack["candidates"]:
        path = PATH_TMPL.format(key=urllib.parse.quote(c["key"], safe=""))
        body = {k: v for k, v in c.items() if k in ALLOWED}
        body["sources"] = [{k: (_fit_png(v) if k == "crop_png_url" else v) for k, v in src.items() if k in SRC_ALLOWED and v is not None}
                           for src in c["sources"]][:8]
        body = {k: v for k, v in body.items() if v is not None}
        try:
            _req("PUT", path, body)
            ok += 1
        except urllib.error.HTTPError as ex:
            fail.append((c["key"], ex.code, ex.read()[:200].decode("utf-8", "replace")))
            if ex.code == 404 and ok == 0 and len(fail) >= 3:
                break
        except Exception as ex:
            fail.append((c["key"], str(ex)[:60]))
            break
    res = dict(published=ok, failed=len(fail), first_failures=fail[:5], route=PATH_TMPL)
    K.dump(OUT / "vote_publish_log.json", res)
    print("publish:", res)
    if fail:
        raise SystemExit(3)                       # the poll retries the whole batch


def stage_collect():
    """latest vote per glyph and voter from GET /api/manuscripts/voynich/font-votes ({key, author, ts_ms, data: {value,
    version, note, pick}}; value 0 = cleared) -> outcome per candidate."""
    pack = json.loads((OUT / "vote_pack.json").read_text())
    keys = {c["key"]: c for c in pack["candidates"]}
    try:
        recs = _req("GET", "/api/manuscripts/voynich/font-votes") or []
    except Exception as ex:                       # never overwrite the tally with an empty one: the caller retries
        print("collect: votes not readable:", ex)
        raise SystemExit(2)
    per = {}
    changed = {}
    carried_test = {}
    hist = json.loads(SVG_HIST.read_text()) if SVG_HIST.exists() else {}
    picks_any = {}                                    # best picks carry over a rebuild: they say which hand's form he prefers
    for r in recs:
        d = r.get("data") or {}
        if d.get("pick") and int(d.get("value", 0)) > 0 and r.get("key") in keys:
            picks_any[r["key"]] = max(picks_any.get(r["key"], 0), r.get("ts_ms") or 0)
        cur_v = keys.get(r.get("key"), {}).get("version")
        carried = None
        if d.get("version") != cur_v and r.get("key") in keys and int(d.get("value", 0)) != 0:
            old_svg = (hist.get(r["key"]) or {}).get(str(d.get("version")))
            new_svg = keys[r["key"]].get("svg")
            if old_svg and new_svg:
                io, ma, mb = svg_iou(old_svg, new_svg)
                sf = skel_test(old_svg, new_svg) if io >= SKEL_MIN_IOU else 0.0
                if io >= CARRY_IOU or sf >= CARRY_SKEL_F:
                    carried = str(d.get("version"))
                    carried_test[r["key"]] = dict(test="ink IoU" if io >= CARRY_IOU else "skeleton (centre line) F-score",
                                                  iou=round(io, 3), skeleton_f=round(sf, 3))
                else:
                    changed[r["key"]] = dict(old_version=str(d.get("version")), new_version=cur_v, your_vote=int(d["value"]),
                                             iou=round(io, 3), skeleton_f=round(sf, 3), diff_png=_diff_png(ma, mb))
            else:
                changed[r["key"]] = dict(old_version=str(d.get("version")), new_version=cur_v, your_vote=int(d["value"]), iou=None)
        if d.get("version") != cur_v and carried is None:
            continue                                  # a vote on an older version of a rebuilt glyph: re-rate
        if int(d.get("value", 0)) == 0:
            continue
        per.setdefault(r["key"], []).append(dict(value=int(d["value"]), note=d.get("note"), pick=bool(d.get("pick")),
                                                 author=r.get("author"), ts_ms=r.get("ts_ms"),
                                                 **({"carried_over_from": carried, "carry_test": carried_test.get(r["key"])}
                                                    if carried else {})))
        if carried:
            changed.pop(r["key"], None)
    out = {}
    rb_all = rebuilds()
    new_rebuilds = []
    for k, c in keys.items():
        vs = per.get(k, [])
        net = sum(v["value"] for v in vs)
        o = "locked" if net > 0 else "rebuild" if net < 0 else "unrated"
        nxt = None
        if o == "rebuild":
            alts = [a for a in c.get("alternates", []) if a in per and sum(v["value"] for v in per[a]) > 0]
            nxt = alts[0] if alts else ("v2 shape" if c.get("v2", {}).get("svg") else "re-cut from the next-best crops")
        out[k] = dict(glyph=c["glyph"], family=c["family"], kind=c["kind"], version=c["version"], votes=vs, net=net,
                      outcome=o, next_step=nxt)
        if o == "rebuild":
            hist = rb_all.setdefault(k, [])
            if not any(h["from_version"] == c["version"] for h in hist):
                used = {h["use"] for h in hist}
                alts = [a for a in c.get("alternates", []) if a in per and sum(v["value"] for v in per[a]) > 0
                        and keys[a]["glyph"] == c["glyph"] and f"alt:{a}" not in used]
                opts = ([f"alt:{alts[0]}"] if alts else []) + \
                       (["v2"] if c.get("v2", {}).get("svg") and "v2 shape" not in str(c.get("provenance", {}).get("shape")) else []) + \
                       (["recut"] if "v3" in str(c.get("provenance", {}).get("shape")) else [])
                opts = [x for x in opts if x not in used] or ["v2"]
                hist.append(dict(from_version=c["version"], use=opts[0], note=[v.get("note") for v in vs if v.get("note")]))
                out[k]["next_step"] = opts[0]
                new_rebuilds.append(k)
    # a 'best' pick (pick: true on an up-vote) among the candidates of one glyph resolves the whole group: the unified
    # font draws the picked shape, the other candidates of that glyph need no further vote (each hand family keeps its
    # own master, which is that scribe's form)
    groups = {}
    for k, c in keys.items():
        groups.setdefault(c["glyph"], []).append(k)
    overrides = {}
    for g, ks in groups.items():
        picks = sorted([(picks_any[k], k) for k in ks if k in picks_any])
        if not picks:
            continue
        best = picks[-1][1]
        fam = keys[best]["family"]
        if fam != "VoynichWorkshop":
            overrides[g] = dict(family=fam, hand=keys[best]["hand"], picked=best)
        cur = any(v["pick"] for v in per.get(best, []))   # the pick was made on the current version
        for k in ks:
            if out[k]["outcome"] == "unrated" and cur:
                out[k]["outcome"] = "resolved by pick"
                out[k]["resolved_by"] = best
        if cur:
            out[best]["outcome"] = "locked (best pick)"
    core_unrated = sorted(k for k, v in out.items() if v["outcome"] == "unrated" and v["kind"] in CORE_KINDS
                          and keys[k]["family"] == "VoynichWorkshop")
    K.dump(K.WORK / "changed_since_vote.json", changed)
    K.dump(OUT / "rebuilds.json", dict(note="Owner's -1 votes: each entry rebuilds the glyph from an up-voted alternate, else the v2 "
                                             "shape, else a re-cut from the next-best crop, and republishes it as version + 1 "
                                             "(scripts95/955_vote_pack.py collect; applied by 952_build_fonts.py)", rebuilds=rb_all))
    K.dump(OUT / "votes.json", dict(n_votes=sum(len(v["votes"]) for v in out.values()), outcomes=out, core_unrated=core_unrated,
                                    unified_overrides=overrides,
                                    votes_carried_over=sum(1 for vs in per.values() for v in vs if v.get("carried_over_from")),
                                    carried_by_test=dict(collections.Counter(v["carry_test"]["test"] for vs in per.values() for v in vs
                                                                             if v.get("carry_test"))),
                                    changed_since_vote={k: {kk: vv for kk, vv in v.items() if kk != "diff_png"} for k, v in changed.items()},
                                    freeze_allowed=not core_unrated,
                                    rule="+1 locks a master; -1 sends it back (an up-voted alternate, else the v2 shape, else a re-cut "
                                         "from the next-best crops; re-published with version+1); v3 is not frozen while core "
                                         "glyphs (unified base letters and benches) are unrated unless Owner says so"))
    print("collect:", sum(len(v["votes"]) for v in out.values()), "votes;", sum(v["outcome"] == "locked" for v in out.values()), "locked;",
          sum(v["outcome"] == "rebuild" for v in out.values()), "to rebuild;", len(core_unrated), "core unrated;",
          "unified overrides", {g: o["family"] for g, o in overrides.items()})


if __name__ == "__main__":
    for s in sys.argv[1:] or ["pack", "publish", "collect"]:
        globals()["stage_" + s]()
