#!/usr/bin/env python3
"""Round 102: glyph-group records for the workshop dashboard (collection glyph_group).

python3 scripts102/1028_dashboard.py build            -> results102/glyph_groups/index.json + <set>.json (no crops)
python3 scripts102/1028_dashboard.py push [--url U] [--token-file F] [--dry-run]
    PUT /api/manuscripts/voynich/glyph-groups/<set_id>:<group_id> (body shape agreed with the workshop UI agent).
Crops are embedded as data:image/png;base64 (<= 20 KB, 80 px tall).  Structural groups, not readings.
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
from PIL import Image

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib102 as K  # noqa: E402
import importlib

A = importlib.import_module("1022_partA_clusters")
GG = K.RES / "glyph_groups"
MAXM = 120
Image.MAX_IMAGE_PIXELS = None


def png_url(arr, h=80):
    a = np.asarray(arr, float)
    if a.max() > 1.5:
        a = a / 255.0
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    s = h / max(im.size[1], 1)
    im = im.resize((max(1, int(im.size[0] * s)), h))
    for q in (h, 64, 48):
        buf = io.BytesIO()
        im.convert("L").save(buf, "PNG", optimize=True)
        if buf.tell() <= 20000:
            break
        im = im.resize((max(1, int(im.size[0] * q / im.size[1])), q))
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def mid(s):
    return "".join(ch if ch.isalnum() or ch in "._:-" else "-" for ch in str(s))[:100]


def crop_lookup():
    out = {}
    for name in A.CLASSES:
        for pk, m, fl in pickle.load(open(A.CROPS / f"{name}.pkl", "rb")):
            out[(m["page"], m["line"], tuple(m["box"]))] = pk
    return out


def member(i, m, crops, dist, with_crop):
    pk = crops.get((m["page"], m["line"], tuple(m["box"])))
    d = dict(id=mid(f"{m['line']}_{m['box'][0]}_{m['box'][1]}"), page=m["page"], line=m["line"].split(":")[-1],
             eva=m["eva"], hand=str(m["hand"]), dist=round(float(dist), 4), bbox=[int(v) for v in m["box"]],
             bbox_frame="round-22 deskewed")
    if with_crop and pk is not None:
        d["crop_png_url"] = png_url(1 - A.unpack(pk)[60:300, 40:300])
    return d


def groups_from(idx_lists, meta, X, crops, set_info, labels, verdicts, with_crop):
    out = []
    for gid, idx in idx_lists.items():
        idx = np.asarray(idx)
        if len(idx) == 0:
            continue
        cen = X[idx].mean(0)
        d = np.sqrt(((X[idx] - cen) ** 2).sum(1))
        o = np.argsort(d)
        mem = [member(int(idx[j]), meta[int(idx[j])], crops, d[j], with_crop) for j in o[:MAXM]]
        comp = collections.Counter(meta[int(i)]["eva"] for i in idx)
        hands = collections.Counter(str(meta[int(i)]["hand"]) for i in idx)
        out.append(dict(key=f"{set_info['id']}:{mid(gid)}", body=dict(
            set=set_info, label=labels.get(gid, str(gid)), n=int(len(idx)), verdict=verdicts.get(gid),
            eva_composition=dict(comp.most_common()), hands=dict(hands), representative=mem[0]["id"], members=mem)))
    return out


def build(with_crop=False):
    meta = json.loads((K.RES / "work" / "partA_meta.json").read_text())
    X = A.feature_matrix()
    asg = np.load(K.RES / "work" / "partA_assign.npz")
    summ = json.loads((K.RES / "partA_summary.json").read_text())
    crops = crop_lookup() if with_crop else {}
    sets = []
    ok = "gate A passed" if summ["gate_A_pass"] else "gate A failed: groups shown for eye only"
    # k-means clusters
    si = dict(id="r102-kmeans", name=f"Round 102 shape clusters (k-means, k={summ['comparison']['k']})", kind="cluster",
              verdict=ok)
    lab = asg["km"]
    lists = {f"C{int(c):02d}": np.where(lab == c)[0] for c in sorted(set(lab))}
    labels = {g: f"{g}: " + ", ".join(f"{k} {v}" for k, v in list(summ["comp_km"][str(int(g[1:]))]["eva"].items())[:3])
              for g in lists}
    sets.append((si, groups_from(lists, meta, X, crops, si, labels, {}, with_crop)))
    # EVA-letter halves (split test)
    si = dict(id="r102-eva-split", name="Round 102 within-letter 2-splits", kind="eva_letter", verdict=ok)
    lists, labels, verd = {}, {}, {}
    for letter, sp in summ["splits"].items():
        p = K.RES / "work" / f"partA_split_{letter}.npy"
        if not p.exists():
            continue
        idx, half = np.load(p)
        for h in (0, 1):
            g = f"{letter}-half{h + 1}"
            lists[g] = idx[half == h]
            labels[g] = f"{letter} half {h + 1} (silhouette {sp['sil']:.2f}, null 95% {sp['null_sil_95']:.2f})"
            verd[g] = "split candidate" if sp["split"] else None
    sets.append((si, groups_from(lists, meta, X, crops, si, labels, verd, with_crop)))
    # outliers per EVA letter
    si = dict(id="r102-outliers", name="Round 102 shape outliers (far from every group)", kind="cluster", verdict=ok)
    lists = collections.defaultdict(list)
    for o in summ["outliers"]:
        lists[f"{o['eva']}-outliers"].append(o["i"])
    sets.append((si, groups_from(dict(lists), meta, X, crops, si, {}, {g: "outlier" for g in lists}, with_crop)))
    GG.mkdir(parents=True, exist_ok=True)
    index = []
    for si, gs in sets:
        index.append(dict(si, n_groups=len(gs), source="scripts102/REPORT102_GLYPH_GROUPS.md"))
        if not with_crop:
            K.dump(GG / f"{si['id']}.json", dict(set=si, groups=[dict(g["body"], key=g["key"]) for g in gs]))
    bg = behaviour_groups(with_crop, meta, crops)
    if bg:
        index.append(dict(bg[0]["body"]["set"], n_groups=len(bg), source="scripts102/REPORT102_GLYPH_GROUPS.md"))
        if not with_crop:
            K.dump(GG / "r102-behaviour.json", dict(set=bg[0]["body"]["set"], groups=[dict(g["body"], key=g["key"]) for g in bg]))
        sets.append((bg[0]["body"]["set"], bg))
    sg = split_gallows_groups(with_crop)
    if sg:
        index.append(dict(sg[0]["body"]["set"], n_groups=len(sg), source="scripts102/REPORT102_GLYPH_GROUPS.md"))
        if not with_crop:
            K.dump(GG / "r102-split-gallows.json", dict(set=sg[0]["body"]["set"], groups=[dict(g["body"], key=g["key"]) for g in sg]))
        sets.append((sg[0]["body"]["set"], sg))
    if not with_crop:
        K.dump(GG / "index.json", dict(sets=index, note="Round 102 glyph groups; structural groups, not readings."))
    return sets


def behaviour_groups(with_crop, meta=None, crops=None):
    p = K.RES / "behaviour.json"
    if not p.exists():
        return []
    b = json.loads(p.read_text())
    si = dict(id="r102-behaviour", name="Round 102 A2: units grouped by behaviour in the text (average linkage)",
              kind="inventory", verdict="gate A2 " + ("passed" if b["gate_A2_pass"] else "failed: exploratory only"))
    by_eva = collections.defaultdict(list)
    if meta is not None:
        for i, m in enumerate(meta):
            by_eva[m["eva"]].append(m)
    out = []
    for gi, g in enumerate(b["groups"]["average_linkage"]):
        mem = []
        for u in g:
            nn, d = b["nearest"].get(u, [None, 0.0])
            ms = by_eva.get(u, [])
            for j, m in enumerate(ms[:3]):
                dd = dict(id=mid(f"{u}_{j}"), page=m["page"], line=m["line"].split(":")[-1], eva=u, hand=str(m["hand"]),
                          dist=round(float(d), 4), bbox=[int(v) for v in m["box"]], bbox_frame="round-22 deskewed")
                if with_crop and crops is not None:
                    pk = crops.get((m["page"], m["line"], tuple(m["box"])))
                    if pk is not None:
                        dd["crop_png_url"] = png_url(1 - A.unpack(pk)[60:300, 40:300])
                mem.append(dd)
            if not ms:
                mem.append(dict(id=mid(f"{u}_text"), page="f1r", line="", eva=u, hand="", dist=round(float(d), 4),
                                bbox=[0, 0, 0, 0], bbox_frame="none (no crop: text unit)"))
        out.append(dict(key=f"{si['id']}:G{gi + 1}", body=dict(
            set=si, label="behaviour group %d: %s" % (gi + 1, " ".join(g)), n=len(g), verdict=None,
            eva_composition={u: 1 for u in g}, hands={}, representative=mem[0]["id"], members=mem[:MAXM])))
    return out


def split_gallows_groups(with_crop):
    p = K.RES / "split_gallows.json"
    if not p.exists():
        return []
    sg = json.loads(p.read_text())
    si = dict(id="r102-split-gallows", name="Split stretched bench gallows: legs + interior (round 102 addendum)",
              kind="split_gallows", verdict="exploratory")
    out = []
    for r in sg["loci"]:
        if "boxes" not in r:
            continue
        mem = []
        for part in ("span", "interior"):
            f = K.RES / "split_gallows" / f"{r['locus']}_{part}.png"
            if not f.exists():
                continue
            d = dict(id=mid(f"{r['locus']}_{part}"), page=r["locus"].split(".")[0], line=r["locus"].split(".")[-1],
                     eva=r.get("zl_between") or "", hand="", dist=0.0, bbox=r["boxes"]["left"][:2] + r["boxes"]["right"][2:],
                     bbox_frame="Yale source image pixels")
            if with_crop:
                d["crop_png_url"] = png_url(np.array(Image.open(f).convert("L")), 96)
            mem.append(d)
        if mem:
            out.append(dict(key=f"{si['id']}:{mid(r['locus'])}", body=dict(
                set=si, label=f"{r['locus']}: ZL between halves '{r.get('zl_between')}'", n=len(mem), verdict=None,
                eva_composition={}, hands={}, representative=mem[0]["id"], members=mem)))
    return out


def push(url, token, dry, only=None):
    sets = build(with_crop=True)
    if only:
        sets = [(si, gs) for si, gs in sets if si["id"] in only]
    n_ok = n_err = 0
    for si, gs in sets:
        for g in gs:
            body = json.dumps(g["body"]).encode()
            if len(body) > 2_000_000:
                g["body"]["members"] = g["body"]["members"][:60]
                body = json.dumps(g["body"]).encode()
            if dry:
                print("DRY", g["key"], len(body))
                continue
            req = urllib.request.Request(f"{url}/api/manuscripts/voynich/glyph-groups/{g['key']}", data=body, method="PUT")
            req.add_header("Authorization", "Bearer " + token)
            req.add_header("Content-Type", "application/json")
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    n_ok += r.status in (200, 201, 204)
            except Exception as e:  # report and continue
                n_err += 1
                print("ERR", g["key"], str(e)[:200])
    print("pushed", n_ok, "errors", n_err)


def push_only(url, token, set_ids):
    sets = build(with_crop=True)
    sets = [(si, gs) for si, gs in sets if si["id"] in set_ids]
    return sets


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "build":
        build()
    elif a[0] == "push":
        url = a[a.index("--url") + 1] if "--url" in a else require("workshop_url")
        tf = a[a.index("--token-file") + 1] if "--token-file" in a else str(get_path("workshop_token_file") or K.MAIN / "var/workshop-sync.token")
        only = a[a.index("--only") + 1].split(",") if "--only" in a else None
        push(url, open(tf).read().strip(), "--dry-run" in a, only)
