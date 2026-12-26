#!/usr/bin/env python3
"""Round 112: workshop records (local workshop server only).

python3 scripts112/1129_push_workshop.py build                 -> results112/workshop/{explore_tasks,groups}.json (no crops)
python3 scripts112/1129_push_workshop.py push [--only instances,groups,explore] [--dry-run] [--url U] [--token-file F]

instances  PUT /api/manuscripts/voynich/glyph-instances/<page>  body = data112/pages/<page>.json (schema agreed with
           the workshop UI agent: id, glyph, cls, hand, hygiene, box (page fractions), labels, strokes, poly, line, word, conf)
groups     PUT /api/manuscripts/voynich/glyph-groups/r112-hygiene:<CLASS>  one group per primary class, up to 120 members
           stratified by hand, crops as PNG data URLs (<= 20 KB)
explore    PUT /api/manuscripts/voynich/explore/tasks/r112-one-glyph-<n>  'Is this one glyph?' (generic check kind,
           30 items per record) fed from AMBIGUOUS and MERGED instances and the least confident CLEAN ones; validation
           sample and regression items are never included.  Answers come back as notes (1127_learn_taps.py).
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import get_path, require  # noqa: E402  (portability: no hard-coded paths)
import base64
import collections
import io
import json
import random
import sys
import urllib.request

from PIL import Image

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib112 as L  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
OUT = L.RES / "workshop"
PER_TASK = 30
N_TASKS = 10
OPTIONS = ["Yes, one glyph", "No", "It's two", "Part of the line above", "Part of the line below"]
MAXM = 120


def excluded():
    ex = set()
    f = L.RES / "validation" / "sample.json"
    if f.exists():
        ex |= {i["id"] for i in json.loads(f.read_text())["items"]}
    f = L.RES / "regression.json"
    if f.exists():
        ex |= {i for it in json.loads(f.read_text())["items"] for i in it.get("instance_ids", [])}
    return ex


def page_wh():
    out = {}
    for f in (L.VAR / "metrics").glob("*.json"):
        d = json.loads(f.read_text())
        if "width" in d:
            out[d["page"]] = (d["width"], d["height"])
    return out


def explore_items(recs, wh):
    ex = excluded()
    rng = random.Random(112301)
    amb = [r for r in recs if r["primary"] == "AMBIGUOUS" and r["id"] not in ex and r["metrics"]["own_len"] > 0]
    mer = [r for r in recs if r["primary"] == "MERGED" and r["id"] not in ex]
    cln = sorted([r for r in recs if r["clean"] and r["id"] not in ex], key=lambda r: r["clean_conf"])[:2000]
    for x in (amb, mer, cln):
        rng.shuffle(x)
    n = PER_TASK * N_TASKS
    pick = amb[:n * 2 // 5] + mer[:n * 2 // 5] + cln[:n // 5]
    rng.shuffle(pick)
    items = []
    for r in pick:
        W, H = wh[r["page"]]
        x0, y0, x1, y1 = r["box_page"]
        h = y1 - y0
        px, py = 0.25 * h, 0.35 * h
        X0, Y0, X1, Y1 = max(0, x0 - px), max(0, y0 - py), min(W, x1 + px), min(H, y1 + py)
        region = dict(page=r["page"], x=round(X0 / W, 5), y=round(Y0 / H, 5), w=round((X1 - X0) / W, 5), h=round((Y1 - Y0) / H, 5))
        ln = r["line"].split(":")[1]
        items.append(dict(id=r["id"], line=r["line"], j=r["k"], region=region,
                          readings=[{"label": "Transcribed as", "text": r["eva"]}],
                          context=[{"label": "Word", "text": r["word"][:400]}, {"label": "Line", "text": f"{r['page']} line {ln}"}],
                          note="The glyph is the one in the middle of the crop. The crop reaches a little into the lines "
                               "above and below on purpose."))
    return items, dict(ambiguous=len(amb[:n * 2 // 5]), merged=len(mer[:n * 2 // 5]), low_conf_clean=len(cln[:n // 5]))


def explore_tasks(items):
    recs = []
    chunks = [items[i:i + PER_TASK] for i in range(0, len(items), PER_TASK)]
    for n, ch in enumerate(chunks, 1):
        key = f"r112-one-glyph-{n}"
        body = {
            "title": f"Is this one glyph? ({n}/{len(chunks)})",
            "kind": "check",
            "why": "A machine pass over the whole book marks glyph crops that may not be one clean glyph (touching a "
                   "neighbour, ink from another line, or two glyphs in one). Your taps tell it where it is wrong.",
            "prompt": "Is the glyph in the middle of the crop one glyph of this line?",
            "region": dict(ch[0]["region"]),
            "order": 950 + n,
            "tags": ["round-112", "glyph-hygiene"],
            "check": {"question": "Is the glyph in the middle one glyph of this line?", "options": OPTIONS, "items": ch},
            "known": [{"text": "Round 112 labels every glyph slot of the transcription by measured rules (clean, merged, "
                               "intrusion from another line, fragment, drawing, split, damaged, ambiguous). These items are "
                               "the uncertain ones. Answers are kept out of the round's held-out validation.", "source": None}],
        }
        recs.append((key, body))
    return recs


def png_url(im, h=80):
    s = h / max(im.height, 1)
    im = im.resize((max(1, int(im.width * s)), h), Image.LANCZOS).convert("L")
    for q in (h, 64, 48):
        buf = io.BytesIO()
        im.save(buf, "PNG", optimize=True)
        if buf.tell() <= 14500:      # base64 adds a third: the data URL stays under the 20,480-byte limit
            break
        im = im.resize((max(1, int(im.width * q / im.height)), q))
    while buf.tell() > 14500 and im.width > 8:          # very wide windows (drawings): shrink until it fits
        im = im.resize((max(1, im.width // 2), max(1, im.height // 2)))
        buf = io.BytesIO()
        im.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def groups(recs, wh, with_crop):
    ex = excluded()
    rng = random.Random(112302)
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in recs:
        if r["id"] not in ex:
            by[r["primary"]][r["hand"]].append(r)
    counts = collections.Counter(r["primary"] for r in recs)
    out = []
    names = {"CLEAN": "clean: one glyph, own ink", "INTRUSION": "intrusion: ink from another line",
             "MERGED": "merged: touches a neighbour", "FRAGMENT": "fragment: part of a glyph", "DRAWING": "drawing or paint",
             "SPLIT": "split: one unit, ink shows two (or the reverse)", "DAMAGED": "damaged / faded", "AMBIGUOUS": "ambiguous"}
    si = dict(id="r112-hygiene", name="Round 112 glyph hygiene: one group per mess type", kind="hygiene",
              verdict="classifier v1 (see results112/validation/evaluation.json)")
    img = {}
    for cls in L.ALL_CLASSES:
        hands = by.get(cls, {})
        for h in hands.values():
            rng.shuffle(h)
        mem, ks = [], sorted(hands)
        while len(mem) < MAXM and any(hands[k] for k in ks):
            for k in ks:
                if hands[k] and len(mem) < MAXM:
                    mem.append(hands[k].pop())
        members = []
        for r in sorted(mem, key=lambda r: r["page"]):
            W, H = wh[r["page"]]
            x0, y0, x1, y1 = r["box_page"]
            d = dict(id=r["id"].replace(":", "_"), page=r["page"], line=r["line"].split(":")[1], eva=r["eva"], hand=r["hand"],
                     dist=round(1 - r["conf"], 4), bbox=[round(v, 1) for v in r["box_frame"]],
                     bbox_frame="line_zl_map.v1 frame (round-17 deskewed)",
                     page_bbox=[round(x0 / W, 5), round(y0 / H, 5), round(x1 / W, 5), round(y1 / H, 5)])
            if with_crop:
                if r["page"] not in img:
                    img.clear()
                    img[r["page"]] = Image.open(L.image_path(r["page"])).convert("RGB")
                pad = 0.15 * (y1 - y0)
                d["crop_png_url"] = png_url(img[r["page"]].crop((int(x0 - pad), int(y0 - pad), int(x1 + pad), int(y1 + pad))))
            members.append(d)
        if not members:
            continue
        comp = collections.Counter(m["eva"] for m in members)
        hc = collections.Counter(m["hand"] for m in members)
        out.append(dict(key=f"r112-hygiene:{cls}", body=dict(
            set=si, label=f"{names[cls]} ({counts[cls]:,} in the book; {len(members)} shown)", n=counts[cls], verdict=None,
            eva_composition=dict(comp.most_common(40)), hands=dict(hc), representative=members[0]["id"], members=members)))
    return out


def put(url, token, path, body, dry):
    data = json.dumps(body).encode()
    if dry:
        return f"DRY {path} {len(data)}"
    req = urllib.request.Request(url + path, data=data, method="PUT")
    req.add_header("Authorization", "Bearer " + token)
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return f"ERR {e.code} {e.read()[:300]!r}"
    except Exception as e:  # noqa: BLE001 - report and continue
        return f"ERR {e}"


def main():
    a = sys.argv[1:]
    recs = list(L.read_jsonl_gz(L.DATA / "glyph_instances.jsonl.gz"))
    wh = page_wh()
    items, mix = explore_items(recs, wh)
    tasks = explore_tasks(items)
    if not a or a[0] == "build":
        L.dump(OUT / "explore_tasks.json", dict(mix=mix, tasks=[dict(key=k, body=b) for k, b in tasks]), indent=None)
        gs = groups(recs, wh, False)
        L.dump(OUT / "groups.json", dict(groups=gs), indent=None)
        print("explore", len(tasks), "tasks", len(items), "items", mix, "; groups", len(gs))
        return
    url = a[a.index("--url") + 1] if "--url" in a else require("workshop_url")
    tf = a[a.index("--token-file") + 1] if "--token-file" in a else str(get_path("workshop_token_file") or L.DATA_ROOT / "var" / "workshop-sync.token")
    only = a[a.index("--only") + 1].split(",") if "--only" in a else ["instances", "groups", "explore"]
    dry = "--dry-run" in a
    token = open(tf).read().strip()
    st = collections.Counter()
    if "instances" in only:
        for f in sorted((L.DATA / "pages").glob("*.json")):
            r = put(url, token, f"/api/manuscripts/voynich/glyph-instances/{f.stem}", json.loads(f.read_text()), dry)
            st[f"instances {r if isinstance(r, int) else str(r)[:3]}"] += 1
            if isinstance(r, str) and r.startswith("ERR"):
                print(f.stem, r)
    if "groups" in only:
        for g in groups(recs, wh, True):
            r = put(url, token, f"/api/manuscripts/voynich/glyph-groups/{g['key']}", g["body"], dry)
            st[f"groups {r if isinstance(r, int) else str(r)[:3]}"] += 1
            if isinstance(r, str) and r.startswith("ERR"):
                print(g["key"], r)
    if "explore" in only:
        for k, b in tasks:
            r = put(url, token, f"/api/manuscripts/voynich/explore/tasks/{k}", b, dry)
            st[f"explore {r if isinstance(r, int) else str(r)[:3]}"] += 1
            if isinstance(r, str) and r.startswith("ERR"):
                print(k, r)
    print(dict(st))


if __name__ == "__main__":
    main()
