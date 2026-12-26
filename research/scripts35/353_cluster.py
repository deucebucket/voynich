#!/usr/bin/env python3
"""Round 35 step 3: shape groups.

1. Automatic: every crop (odd-glyph occurrences + the ordinary reference sample) as a size-normalised
   binary image; two distances, skeleton chamfer (mean distance from one skeleton to the other's
   nearest stroke, both ways) and HOG (cosine); each rank-normalised and averaged; average-linkage
   agglomerative clustering cut at CUT.  Written to results35/auto_clusters.json with sheets
   results35/work/auto/*.png for the eye check.
2. Eye check: results35/eye_groups.json (written by hand after looking at the sheets and the page
   context sheets) lists the final groups as member ids, with notes; members the eye moved are
   flagged.  If it exists, the final groups come from it; otherwise from the automatic clusters.
3. Output: results35/same_shape_groups.json and one contact sheet per group with >= 2 members,
   results35/groups/<group>.png (phone width).
"""
import collections
import json
import os
import re

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.ndimage import distance_transform_edt
from scipy.spatial.distance import squareform

import common35 as C

CUT = float(os.environ.get("CUT", "0.30"))


def font(sz):
    for p in ("/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/google-noto/NotoSans-Regular.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def skeleton(m):
    """Zhang-Suen thinning of a binary image."""
    img = m.astype(np.uint8).copy()
    img = np.pad(img, 1)
    while True:
        changed = False
        for step in (0, 1):
            P = [np.roll(np.roll(img, dy, 0), dx, 1) for dy, dx in
                 ((1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1))]
            # neighbours p2..p9 clockwise from north: roll by +1 in y brings the pixel above down
            p2, p3, p4, p5, p6, p7, p8, p9 = P[0], P[7], P[6], P[5], P[4], P[3], P[2], P[1]
            seq = [p2, p3, p4, p5, p6, p7, p8, p9, p2]
            B = sum(seq[:8])
            A = sum(((seq[i] == 0) & (seq[i + 1] == 1)).astype(np.uint8) for i in range(8))
            if step == 0:
                c = (p2 * p4 * p6 == 0) & (p4 * p6 * p8 == 0)
            else:
                c = (p2 * p4 * p8 == 0) & (p2 * p6 * p8 == 0)
            rm = (img == 1) & (B >= 2) & (B <= 6) & (A == 1) & c
            if rm.any():
                img[rm] = 0
                changed = True
        if not changed:
            break
    return img[1:-1, 1:-1].astype(bool)


def features(norm):
    hog = cv2.HOGDescriptor((96, 96), (32, 32), (16, 16), (16, 16), 9)
    H, S, D = [], [], []
    for a in norm:
        m = a > 0.5
        m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) > 0
        sk = skeleton(m)
        S.append(sk)
        D.append(distance_transform_edt(~sk))
        g = cv2.GaussianBlur((m * 255).astype(np.uint8), (0, 0), 1.5)
        h = hog.compute(g).ravel()
        H.append(h / (np.linalg.norm(h) + 1e-9))
    return np.array(H), S, D


def distances(norm):
    H, S, D = features(norm)
    n = len(norm)
    ch = np.zeros((n, n))
    for i in range(n):
        si = S[i]
        for j in range(i + 1, n):
            sj = S[j]
            a = D[j][si].mean() if si.any() else 50
            b = D[i][sj].mean() if sj.any() else 50
            ch[i, j] = ch[j, i] = (a + b) / 2
    hg = 1 - H @ H.T
    np.fill_diagonal(hg, 0)
    hg = np.clip(hg, 0, None)

    def rank(M):
        iu = np.triu_indices(n, 1)
        v = M[iu]
        r = np.argsort(np.argsort(v)) / max(1, len(v) - 1)
        R = np.zeros_like(M)
        R[iu] = r
        return R + R.T
    return (rank(ch) + rank(hg)) / 2, ch, hg


def tile(view, lines, w=200, h=236):
    t = Image.new("RGB", (w, h), "white")
    t.paste(Image.fromarray(view).convert("RGB"), ((w - 160) // 2, 4))
    d = ImageDraw.Draw(t)
    f = font(15)
    for k, (txt, col) in enumerate(lines[:4]):
        d.text((4, 166 + 17 * k), txt[:24], fill=col, font=f)
    return t


def labels_for(m):
    if m["source"] == "odd":
        first = "P1" if m["para_first"] else ""
        return [(f"{m['code']}  {first}", (170, 0, 0) if m["para_first"] else (0, 0, 0)),
                (m["locus"] + (" b" if m["in_bench"] else ""), (60, 60, 60)),
                (f"RF {m.get('rf_word') or '-'}", (0, 90, 0)),
                (f"[{m['conf']}]", (120, 120, 120))]
    return [(f"ref {m['label']}" + ("  P1" if m["para_first"] else ""), (0, 0, 160)),
            (m["locus"], (60, 60, 60)), (m.get("zl_word") or "", (60, 60, 60))]


def sheet(members, meta, views, title, sub, path, cols=4):
    tiles = [tile(views[i], labels_for(meta[i])) for i in members]
    rows = (len(tiles) + cols - 1) // cols
    W = cols * 200
    head = 90
    im = Image.new("RGB", (W, head + rows * 236), "white")
    d = ImageDraw.Draw(im)
    d.text((8, 6), title, fill="black", font=font(22))
    for k in range(2):
        d.text((8, 36 + 20 * k), sub[k * 86:(k + 1) * 86], fill=(70, 70, 70), font=font(15))
    for k, t in enumerate(tiles):
        im.paste(t, ((k % cols) * 200, head + (k // cols) * 236))
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


def main():
    z = np.load(C.R35 / "crops.npz")
    ids = [str(x) for x in z["ids"]]
    norm, views = z["norm"], z["views"]
    meta = json.loads((C.R35 / "crops_meta.json").read_text())["records"]
    idx = {k: i for i, k in enumerate(ids)}
    R, ch, hg = distances(norm)
    Z = linkage(squareform(R, checks=False), "average")
    lab = fcluster(Z, CUT, "distance")
    auto = collections.defaultdict(list)
    for i, l in enumerate(lab):
        auto[int(l)].append(i)
    order = sorted(auto, key=lambda l: (-sum(meta[i]["source"] == "odd" for i in auto[l]), l))
    # nearest neighbours of every odd crop (for the eye check)
    nn = {}
    for i, m in enumerate(meta):
        if m["source"] == "odd":
            o = np.argsort(R[i])[1:6]
            nn[ids[i]] = [(ids[j], round(float(R[i, j]), 3), round(float(ch[i, j]), 2)) for j in o]
    C.dump(C.R35 / "auto_clusters.json", dict(
        note=f"average linkage on rank-averaged skeleton-chamfer + HOG distance, cut {CUT} (scripts35/353_cluster.py)",
        clusters=[dict(auto_id=f"a{k:02d}", members=[ids[i] for i in auto[l]]) for k, l in enumerate(order)],
        nearest=nn))
    adir = C.R35 / "work" / "auto"
    for f in adir.glob("*.png"):
        f.unlink()
    for k, l in enumerate(order):
        mem = auto[l]
        if not any(meta[i]["source"] == "odd" for i in mem):
            continue
        codes = collections.Counter(meta[i]["label"] for i in mem)
        sheet(mem, meta, views, f"auto a{k:02d}  n={len(mem)}", " ".join(f"{c}x{n}" for c, n in codes.most_common()),
              adir / f"a{k:02d}.png")

    eye_f = C.R35 / "eye_groups.json"
    if not eye_f.exists():
        print("auto clusters:", len(order), "- write results35/eye_groups.json after the eye check")
        return
    eye = json.loads(eye_f.read_text())
    occ = json.loads((C.R35 / "occurrences.json").read_text())["occurrences"]
    zl_n = collections.Counter(o["code"] for o in occ if o["kind"] == "text")
    zl_first = collections.Counter(o["code"] for o in occ if o["kind"] == "text" and o["para_first"])
    auto_of = {ids[i]: f"a{k:02d}" for k, l in enumerate(order) for i in auto[l]}
    gdir = C.R35 / "groups"
    for f in gdir.glob("*.png"):
        f.unlink()
    groups, seen = [], set()
    for g in eye["groups"]:
        mem = [m for m in g["members"] if m in idx]
        seen.update(mem)
        recs = []
        for m in mem:
            r = meta[idx[m]]
            recs.append(dict(id=m, source=r["source"], zl_code=r.get("code"), eva_reading=r["label"] if r["source"] == "ref" else None,
                             zl_unit=r.get("unit"), zl_word=r.get("zl_word"), rf_word=r.get("rf_word"),
                             gc_word=r.get("gc_word"), page=r["page"], line=r["locus"], line_type=r.get("line_type"),
                             unit_index=r.get("unit_index"), word_index=r.get("word_index"),
                             line_initial=r.get("line_initial"), para_first_line=r["para_first"],
                             in_bench=r.get("in_bench"), conf=r.get("conf"), auto_cluster=auto_of.get(m)))
        odd = [r for r in recs if r["source"] == "odd"]
        codes = sorted({r["zl_code"] for r in odd}, key=lambda c: int(c[1:]))
        refs = collections.Counter(r["eva_reading"] for r in recs if r["source"] == "ref")
        groups.append(dict(
            group=g["name"], description=g.get("description", ""), looks_like=g.get("looks_like"),
            codes=codes, ref_letters=dict(refs),
            n_members=len(recs), n_odd_cropped=len(odd),
            n_odd_cropped_para_first=sum(r["para_first_line"] for r in odd),
            zl_occurrences_of_codes=sum(zl_n[c] for c in codes),
            zl_occurrences_of_codes_para_first=sum(zl_first[c] for c in codes),
            codes_also_elsewhere={c: [o["id"] for o in occ if o["code"] == c and o["id"] not in mem]
                                  for c in codes if any(o["code"] == c and o["id"] not in mem for o in occ)},
            eye_moved=g.get("eye_moved", []), members=recs))
        if len(mem) >= 2:
            sub = "codes " + " ".join(codes) + ("  | ref " + " ".join(f"{k}x{v}" for k, v in refs.items()) if refs else "")
            sheet([idx[m] for m in mem], meta, views, f"{g['name']}: {g.get('looks_like') or ''}", sub,
                  gdir / f"{re.sub(r'[^A-Za-z0-9_-]', '_', g['name'])}.png")
    unplaced = [k for k in ids if k not in seen and meta[idx[k]]["source"] == "odd"]
    C.dump(C.R35 / "same_shape_groups.json", dict(
        note=("Descriptive 'same shape, different name' groups of ZL odd-glyph occurrences (and an ordinary "
              "reference sample), auto-clustered (skeleton chamfer + HOG, average linkage) and checked by eye; "
              "eye decisions in results35/eye_groups.json. No meanings assigned. scripts35/353_cluster.py"),
        cut=CUT, groups=groups, unplaced_odd=unplaced))
    print(len(groups), "groups;", len(unplaced), "odd crops unplaced")


if __name__ == "__main__":
    main()
