#!/usr/bin/env python3
"""Round 113: Groups sets and addendum Explore tasks (local workshop server only).

python3 scripts113/1143_push_workshop.py push [--only groups,explore] [--dry-run] [--url U] [--token-file F]

groups   PUT /api/manuscripts/voynich/glyph-groups/<set>:<group>, crops as PNG data URLs (<= 20 KB), up to 120 members:
         r113-writing-in-drawings  (addendum A: flagged glyph-like marks, one group per object type, highest confidence first)
         r113-two-arm-motif        (addendum C: one group per source, lowest motif score first)
         r113-crowns               (addendum D: crowned figures; crown-like plant tops and the f4r caps)
explore  PUT /api/manuscripts/voynich/explore/tasks/r113-is-this-writing-<n>  'Is this writing?' (check kind, 30 items per record)
         from the flagged spots of addendum A not in the by-eye validation sample. Answers come back as notes (dev data).
The drawn-objects overlay and the 'What is this?' queues are posted by tools/workshop_sync (group `objects`).
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import get_path, require  # noqa: E402  (portability: no hard-coded paths)
import base64
import io
import json
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib113 as L  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

MAXM = 120
PER_TASK = 30


def png_url(im, h=80):
    s = h / max(im.height, 1)
    im = im.resize((max(1, int(im.width * s)), h), Image.LANCZOS).convert("RGB")
    while True:
        buf = io.BytesIO()
        im.save(buf, "PNG", optimize=True)
        if buf.tell() <= 14500 or im.width <= 8:
            break
        im = im.resize((max(1, int(im.width * 0.75)), max(1, int(im.height * 0.75))))
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


_page = {}


def page_img(p):
    if p not in _page:
        _page.clear()
        _page[p] = Image.open(dict(L.pages())[p]).convert("RGB")
    return _page[p]


def crop(p, box, pad=0.15):
    im = page_img(p)
    x0, y0, x1, y1 = box
    mx, my = int(pad * (x1 - x0)) + 6, int(pad * (y1 - y0)) + 6
    return im.crop((max(0, x0 - mx), max(0, y0 - my), min(im.width, x1 + mx), min(im.height, y1 + my)))


def member(mid, p, box, label=None, dist=None):
    W, H = page_img(p).size
    return dict(id=mid, page=p, eva=label, dist=None if dist is None else float(dist),
                bbox=[box[0] / W, box[1] / H, box[2] / W, box[3] / H], bbox_frame="page_fraction",
                page_bbox=[float(v) for v in box], crop_png_url=png_url(crop(p, box)))


def group(set_id, set_name, kind, gid, label, members, verdict=None):
    return (f"{set_id}:{gid}", dict(set=dict(id=set_id, name=set_name, kind=kind, verdict=verdict), label=label, n=len(members),
                                    representative=members[0]["id"] if members else None, members=members[:MAXM]))


def writing_groups():
    f = L.DATA / "writing_in_drawings.json"
    if not f.exists():
        return []
    by = {}
    for r in json.loads(f.read_text())["objects"]:
        for fl in r["flags"]:
            by.setdefault(r["type"], []).append((fl, r["page"]))
    out = []
    for t, fl in sorted(by.items()):
        fl.sort(key=lambda x: -x[0]["conf"])
        mem = [member(x["id"], p, x["box_full"], f"nearest glyph: {x['glyph']}", 1 - x["conf"]) for x, p in fl[:MAXM]]
        out.append(group("r113-writing-in-drawings", "Round 113 addendum A: glyph-like marks inside drawings (exploratory)", "writing",
                         t, f"inside {t} ({len(fl)} flagged)", mem, "exploratory; see results113/writing_in_drawings.json"))
    return out


def motif_groups():
    f = L.VAR / "motif113" / "census.jsonl"
    cal = L.VAR / "motif113" / "calibration.json"
    if not f.exists() or not cal.exists():
        return []
    T = json.loads(cal.read_text())["T"]
    rows = [json.loads(l) for l in f.read_text().splitlines()]
    cat = {o["id"]: o for o in json.loads((L.DATA / "objects.json").read_text())["objects"]}
    out = []
    for src, sel in (("V-roots", lambda r: r["source"] == "V" and r["zone"] == "root"), ("V-tops", lambda r: r["source"] == "V" and r["zone"] == "top"),
                     ("V-other", lambda r: r["source"] == "V" and r["zone"] == "whole"), ("named", lambda r: r["source"] == "named")):
        rr = sorted([r for r in rows if sel(r) and r["s"] <= T], key=lambda r: r["s"])
        mem = []
        for r in rr[:MAXM]:
            if r["source"] == "V":
                o = cat[r["object"]]
                x0, y0, x1, y1 = o["bbox"]
                h = y1 - y0
                box = [x0, y1 - int(0.25 * h), x1, y1] if r["zone"] == "root" else [x0, y0, x1, y0 + int(0.25 * h)] if r["zone"] == "top" else o["bbox"]
                mem.append(member(r["key"], r["page"], box, f"{r['transform']}", r["s"]))
            elif "box" in r:
                mem.append(member(r["key"], r["page"], r["box"], r["transform"], r["s"]))
        if mem:
            out.append(group("r113-two-arm-motif", "Round 113 addendum C: two-armed curl on a base (exploratory)", "motif", src,
                             f"{src}: motif hits ({len(rr)})", mem, f"threshold T {T}; see results113/two_arm_motif.json"))
    return out


def crown_groups():
    f = L.RES / "headwear_census.json"
    g = L.RES / "crowns_shapes.json"
    out = []
    if f.exists():
        figs = [c for c in json.loads(f.read_text())["figures"] if c["label"] in ("crown_pointed", "crown_knobbed")]
        mem = [member(c["id"].replace("#", "_"), c["page"], c["box"], f"{c['label']} ({c['month_word']})") for c in figs]
        out.append(group("r113-crowns", "Round 113 addendum D: crowns and crown-like plant tops", "crowns", "crowned-figures",
                         f"zodiac figures with a crown ({len(figs)})", mem, "two blind passes; see results113/headwear_census.json"))
    if g.exists():
        d = json.loads(g.read_text())
        mem = [member(f"f4r_cap_{i}", "f4r", b, "f4r bud cap") for i, b in enumerate(d["f4r_caps_boxes"])]
        mem += [member(t["id"] + "_top", t["page"], t["box"], f"crown-like top, {t['pct_in_random_tips']} pct", t["d_crown"]) for t in d["closest_crown_like_tops"]]
        out.append(group("r113-crowns", "Round 113 addendum D: crowns and crown-like plant tops", "crowns", "crown-like-plant-tops",
                         "f4r caps and the 20 plant tops closest to the crowns", mem, "shape only; see results113/crowns_shapes.json"))
    return out


def explore_writing():
    f = L.DATA / "writing_in_drawings.json"
    if not f.exists():
        return []
    ex = set()
    k = L.RES / "eye_aw_key.json"
    if k.exists():
        ex = {i["id"] for i in json.loads(k.read_text())["items"]}
    items = []
    for r in json.loads(f.read_text())["objects"]:
        for fl in r["flags"]:
            if fl["id"] in ex:
                continue
            W, H = page_img(r["page"]).size
            x0, y0, x1, y1 = fl["box_full"]
            pad = 3 * (y1 - y0)
            X0, Y0, X1, Y1 = max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad)
            items.append(dict(id=fl["id"], region=dict(page=r["page"], x=round(X0 / W, 5), y=round(Y0 / H, 5), w=round((X1 - X0) / W, 5), h=round((Y1 - Y0) / H, 5)),
                              readings=[{"label": "Machine", "text": f"glyph-like mark inside a {r['type']} (nearest font shape {fl['glyph']})"}],
                              note="The mark is in the middle of the crop, inside a drawn object."))
    recs = []
    chunks = [items[i:i + PER_TASK] for i in range(0, min(len(items), 300), PER_TASK)]
    for n, ch in enumerate(chunks, 1):
        recs.append((f"r113-is-this-writing-{n}", {
            "title": f"Is this writing? ({n}/{len(chunks)})", "kind": "check",
            "why": "Round 113 looked for letter-like marks inside drawn objects (leaves, roots, figures). The machine finds many "
                   "that are only bits of the drawing; your taps say which ones look like written letters.",
            "prompt": "Is the mark in the middle a written letter, or part of the drawing?", "region": dict(ch[0]["region"]),
            "order": 960 + n, "tags": ["round-113", "writing-in-drawings"],
            "check": {"question": "Is the mark in the middle a written letter?", "options": ["Yes, a letter", "No, part of the drawing", "Stain or damage"], "items": ch},
            "known": [{"text": "Exploratory (round 113 addendum A). Newbold (1921) saw 'microscopic shorthand' in the strokes; Manly (1931) "
                               "showed it was cracking of the ink. These marks are letter-sized, not microscopic, and are checked against nulls.",
                       "source": "https://archive.org/details/sim_speculum_1931-07_6_3"}]}))
    return recs


def put(url, token, path, body, dry):
    data = json.dumps(body).encode()
    if dry:
        print("PUT", path, len(data), "bytes")
        return True
    req = urllib.request.Request(url + path, data=data, method="PUT", headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return 200 <= r.status < 300
    except Exception as e:
        print("FAIL", path, e)
        return False


def main():
    args = sys.argv[1:]
    dry = "--dry-run" in args
    only = args[args.index("--only") + 1].split(",") if "--only" in args else ["groups", "explore"]
    url = args[args.index("--url") + 1] if "--url" in args else require("workshop_url")
    tf = Path(args[args.index("--token-file") + 1]) if "--token-file" in args else get_path("workshop_token_file") or L.MAIN / "var/workshop-sync.token"
    token = tf.read_text().strip() if not dry else ""
    ok = fail = 0
    if "groups" in only:
        for key, body in writing_groups() + motif_groups() + crown_groups():
            r = put(url, token, f"/api/manuscripts/voynich/glyph-groups/{key}", body, dry)
            ok += r
            fail += not r
    if "explore" in only:
        for key, body in explore_writing():
            r = put(url, token, f"/api/manuscripts/voynich/explore/tasks/{key}", body, dry)
            ok += r
            fail += not r
    print("ok", ok, "failed", fail)
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
