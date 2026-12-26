#!/usr/bin/env python3
"""Round 111 C4: contact sheets, dashboard Groups (collection glyph_group, set r111-bench-marks), Explore check task
"Sort the marks", and (only with >= 2 recurring types) the corrections layer data111/bench_mark_types.json.

python3 scripts111/1117_outputs.py sheets
python3 scripts111/1117_outputs.py groups [--push] [--url U] [--token-file F]
python3 scripts111/1117_outputs.py task [--push]
python3 scripts111/1117_outputs.py layer
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import get_path, require  # noqa: E402  (portability: no hard-coded paths)
import base64
import collections
import io
import json
import pickle
import sys
import urllib.request

import numpy as np
import cv2
from PIL import Image

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib111 as L  # noqa: E402
import lib111_cluster as K  # noqa: E402

AN = __import__("importlib").import_module("1116_analysis")
SET = dict(id="r111-bench-marks", name="Round 111: marks over the bench, by shape group and hand", kind="cluster")
URL = require("workshop_url")
MAXM = 120


def data():
    rows = AN.load_rows()
    T = pickle.load(open(L.WORK / "types.pkl", "rb"))     # own intermediate
    cl = json.loads((L.RES / "clusters.json").read_text())
    return rows, T, cl


def group_of(r, T):
    t = T["types"].get((r["page"], r["line"], r["uidx"]))
    if t is None:
        return None
    if T["typed"]:
        return t["type"] if (t["post"] or 0) >= 0.6 else "uncertain"
    return t["sub"]


def groups(rows, T):
    G = collections.defaultdict(list)
    for r in rows:
        if r["unit"] in ("ch", "sh", "@150") and r["present"]:
            g = group_of(r, T)
            if g is not None:
                G[(g, r["hand"])].append(r)
    extra = {"zl-ch-with-mark": [r for r in rows if r["unit"] == "ch" and r["present"]],
             "zl-sh-no-mark": [r for r in rows if r["unit"] == "sh" and not r["present"]]}
    return G, extra


def order_by_centroid(rs):
    if len(rs) < 3:
        return rs, [0.0] * len(rs)
    X = K.zscore(K.feat_matrix(rs)) if all("feat" in r for r in rs) else None
    if X is None:
        return rs, [0.0] * len(rs)
    d = np.sqrt(((X - X.mean(0)) ** 2).sum(1))
    o = np.argsort(d)
    return [rs[i] for i in o], [float(d[i]) for i in o]


def png_url(g):
    im = Image.fromarray(np.asarray(g, np.uint8))
    for h in (72, 56, 44):
        im2 = im.resize((max(1, int(im.size[0] * h / im.size[1])), h))
        buf = io.BytesIO()
        im2.convert("L").save(buf, "PNG", optimize=True)
        if buf.tell() <= 20000:
            break
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def mid(r):
    return f"{r['page']}_{r['line'].split(':')[-1]}_{r['uidx']}"


def label_of(g, T, cl):
    if T["typed"]:
        return f"type {g}" if g.startswith("T") else g
    return f"one type (verdict: {cl['verdict_raw']}); descriptive sub-group {g}, not certified"


def bodies(rows, T, cl):
    G, extra = groups(rows, T)
    out = []
    verdict = cl["verdict_raw"]
    items = [((g, h), rs) for (g, h), rs in sorted(G.items())] + [((k, "all"), v) for k, v in extra.items()]
    for (g, h), rs in items:
        rs, ds = order_by_centroid(rs)
        mem = [dict(id=mid(r), page=r["page"], line=r["line"].split(":")[-1], eva=r["unit"], hand=r["hand"], dist=round(d, 4),
                    bbox=[float(v) for v in r["box"]], bbox_frame="round-17 deskewed", page_bbox=[round(v, 1) for v in r["page_bbox"]],
                    crop_png_url=png_url(r["crop"])) for r, d in zip(rs[:MAXM], ds[:MAXM])]
        gid = f"{g}-hand{h}" if h != "all" else g
        lab = (label_of(g, T, cl) + f", hand {h}") if h != "all" else {
            "zl-ch-with-mark": "ZL writes ch, the census found a mark above (candidate slips or extractor errors)",
            "zl-sh-no-mark": "ZL writes sh, the census found no mark (faint plume, box error or slip)"}[g]
        body = dict(set=dict(SET, verdict=verdict), label=lab[:200], n=len(rs), verdict=None,
                    eva_composition=dict(collections.Counter(r["unit"] for r in rs)),
                    hands=dict(collections.Counter(r["hand"] for r in rs)), representative=mem[0]["id"] if mem else None, members=mem)
        out.append((f"{SET['id']}:{gid}", body))
    return out


def sheets():
    rows, T, cl = data()
    G, extra = groups(rows, T)
    od = L.RES / "sheets"
    od.mkdir(parents=True, exist_ok=True)
    index = []
    for (g, h), rs in sorted(G.items()) + [((k, "all"), v) for k, v in extra.items()]:
        rs, _ = order_by_centroid(rs)
        tiles = []
        for r in rs:
            c = cv2.cvtColor(r["crop"], cv2.COLOR_GRAY2BGR)
            c = cv2.resize(c, (int(c.shape[1] * 96 / c.shape[0]), 96))[:, :150]
            c = cv2.copyMakeBorder(c, 12, 2, 2, max(2, 152 - c.shape[1]), cv2.BORDER_CONSTANT, value=(255, 255, 255))
            cv2.putText(c, f"{r['page']}.{r['line'].split(':')[-1]} {r['unit']}", (2, 10), 0, 0.33, (0, 0, 0), 1)
            tiles.append(c[:, :154])
        cols = 10
        tiles += [np.full_like(tiles[0], 255)] * ((-len(tiles)) % cols)
        img = np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)])
        name = f"{g}_hand{h}.png" if h != "all" else f"{g}.png"
        cv2.imwrite(str(od / name), img)
        index.append(dict(file=name, group=g, hand=h, n=len(rs)))
    L.dump(od / "index.json", dict(sheets=index, note="every mark, grouped (types or descriptive sub-groups) and by hand; ordered nearest the group centre first"))
    print(len(index), "sheets")


def put(url, token, path, body):
    req = urllib.request.Request(f"{url}{path}", data=json.dumps(body).encode(), method="PUT")
    req.add_header("Authorization", "Bearer " + token)
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.status


def cmd_groups(push, url, token):
    rows, T, cl = data()
    bs = bodies(rows, T, cl)
    L.dump(L.RES / "glyph_groups.json", dict(set=SET, groups=[dict(key=k, label=b["label"], n=b["n"], hands=b["hands"],
                                                                     eva=b["eva_composition"]) for k, b in bs]))
    ok = 0
    for k, b in bs:
        if push:
            try:
                ok += put(url, token, f"/api/manuscripts/voynich/glyph-groups/{k}", b) in (200, 201, 204)
            except Exception as e:  # report and continue
                print("ERR", k, str(e)[:200])
    print(len(bs), "groups", "pushed", ok)


def cmd_task(push, url, token):
    rows, T, cl = data()
    rng = np.random.default_rng(L.SEED + 17)
    G, extra = groups(rows, T)
    names = sorted({g for g, _ in G})
    pool = []
    for (g, h), rs in G.items():
        for i in rng.choice(len(rs), min(len(rs), 12), replace=False):
            pool.append((g, rs[i]))
    for r in [extra["zl-ch-with-mark"][i] for i in rng.choice(len(extra["zl-ch-with-mark"]), min(20, len(extra["zl-ch-with-mark"])), replace=False)]:
        pool.append(("zl-ch-with-mark", r))
    rng.shuffle(pool)
    pool = pool[:150]
    opts = ([f"type {n}" for n in names] if T["typed"] else ["looks like the others", "a different kind of mark"]) + ["no mark", "not a bench", "not sure"]
    opts = opts[:8]
    items = []
    for g, r in pool:
        W, H = r["page_wh"]
        x0, y0, x1, y1 = r["page_bbox"]
        items.append(dict(id=mid(r), region=dict(page=r["page"], x=round(max(0, x0) / W, 5), y=round(max(0, y0) / H, 5),
                                                 w=round((x1 - x0) / W, 5), h=round((y1 - y0) / H, 5)),
                          readings=[dict(label="ZL", text=r["unit"]), dict(label="Census", text=(f"group {g}" if r["present"] else "no mark"))],
                          line=r["line"], j=int(r["uidx"])))
    first = items[0]["region"]
    body = dict(title="Sort the marks over the bench", kind="check", why=(
        "Round 111 asks whether the marks above the bench (EVA sh) are one mark drawn loosely or several different marks; your sorting checks the computer's grouping."),
        region=first, order=70, check=dict(question="Which group does the mark over this bench belong to?", options=opts, items=items),
        concepts=[], reveal=dict(answer=dict(label=f"Round 111 verdict: {cl['verdict_raw']}. See scripts111/REPORT111_BENCH_MARKS.md")))
    n = len(json.dumps(body).encode())
    L.dump(L.RES / "explore_task_sort_marks.json", body)
    print("task items", len(items), "bytes", n)
    if push:
        print("status", put(url, token, "/api/manuscripts/voynich/explore/tasks/r111-sort-the-marks", body))


def layer():
    rows, T, cl = data()
    if not T["typed"]:
        print("no recurring types: no corrections layer (prereg C4)")
        return
    out = []
    for r in rows:
        t = T["types"].get((r["page"], r["line"], r["uidx"]))
        if r["unit"] in ("ch", "sh", "@150") and r["present"] and t and (t["post"] or 0) >= 0.6:
            out.append(dict(page=r["page"], line=r["line"].split(":")[-1], uidx=r["uidx"], word=r["winfo"]["word"] if r.get("winfo") else None,
                            zl=r["unit"], type=t["type"], posterior=round(t["post"], 3), proposed=f"{r['unit']}{t['type'][1:]}" if t["type"].startswith("T") else None,
                            rf1b=r.get("rf"), v101=r.get("v101")))
    L.dump(L.BASE / "data111" / "bench_mark_types.json", dict(note="Round 111 corrections layer (proposal only; the corpus is not edited). "
                                                                   "Shape types of the mark over the bench; no meaning is assigned.", items=out))
    print(len(out), "items")


if __name__ == "__main__":
    a = sys.argv[1:]
    url = a[a.index("--url") + 1] if "--url" in a else URL
    tf = a[a.index("--token-file") + 1] if "--token-file" in a else str(get_path("workshop_token_file") or L.MAIN / "var/workshop-sync.token")
    tok = open(tf).read().strip()
    {"sheets": lambda: sheets(), "groups": lambda: cmd_groups("--push" in a, url, tok),
     "task": lambda: cmd_task("--push" in a, url, tok), "layer": lambda: layer()}[a[0]]()
