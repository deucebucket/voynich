#!/usr/bin/env python3
"""Round 115 step 4: the ink-based transcription (machine, unconfirmed) and its flags.

Per mapped line (round 112's lines), the glyphs located in the ink:
  reader   round 108 OCR v2 greedy reading (v1map_v2), unit + softmax confidence + x position
  locate   monotone DP alignment of reader units to round-112 ZL instances (ink windows):
           cost 0 same unit / 1 other unit, + x penalty; insert/delete 1 (glyph), 0.5 (space)
           match -> instance window + hygiene; reader-only -> box from the reader frames;
           ZL instance not read -> kept as an 'ink' glyph (typed by template) when it has own ink
  type     template evidence: correlation of the 32x32 own-ink image with per-type prototypes (median image of
           clean-flagged instances, n >= 5; font master otherwise);  conf = reader conf x (1 if in template top 3
           else 0.6);  ink-only glyphs: conf = 0.5 x template softmax probability
  align    each glyph carries the aligned ZL, RF1b (folded) and v101 (via data115/v101_eva_map.json) unit
  flags    a1-edge  orphan ink: unclaimed, non-drawing strokes in the line's core band outside every glyph cell
           a1-excess a unit cell with >= 2 ink clusters >= T_INK each and own ink >= 1.8 x its type median
           a2       reader-only glyph with conf >= 0.5;  strong = a2 overlapping an a1 spot
           r        ZL unit with own ink < T_NOINK that the reader did not read (transcribed, no ink found)
           b        ink type with conf >= 0.5 differing from the aligned ZL, RF1b and v101 units
Controls: T4 shuffle (cells shifted by a random 1-3 pitch on each line) and planted (200 ZL units removed from the
cell layout and their strokes released; detector recall).
Outputs: data115/ink_transcription/{ink115.jsonl.gz, pages/<page>.json, missed_spots.json, disagreements.json,
which_symbol.json}, results115/ink_eval.json (T1 CER, template accuracy, counts, controls).
No reading or meaning claim: the output is a machine reading, labelled unconfirmed.
"""
import collections
import json
import math
import random
import sys

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib115 as L  # noqa: E402
import lib10  # noqa: E402
import cv2  # noqa: E402

cv2.setNumThreads(2)
OUT = L.DATA / "ink_transcription"
T_INK = 0.2          # min ink (pitches of centreline x width / p, round-112 own_len scale; 'i' median 0.26)
T_HEIGHT = 0.2       # min vertical extent of an orphan cluster (pitches)
T_NOINK = 0.08       # reverse flag: own ink below this
T_KEEP = 0.2         # a ZL instance not read by the reader stays in the ink reading when own ink >= this
CORE = (-0.75, 0.45)
RF_FOLD = {"@152": "d", "@222": "y"}
CONFIRMED = L.DATA / "confirmed_labels.json"


def tok_line(s):
    """EVA line string ('fachys.ykal') -> glyph-alphabet units with ' ' word breaks."""
    out = []
    for w in [w for w in s.replace(",", ".").replace("-", ".").split(".") if w]:
        if out:
            out.append(" ")
        out.extend(RF_FOLD.get(u, u) for u in L.atomic(lib10.tokenize(w.replace("!", ""), "10b")))
    return out


def edit_align(a, b):
    """unit-equality alignment; returns list of (i or None, j or None)."""
    n, m = len(a), len(b)
    D = np.zeros((n + 1, m + 1))
    D[:, 0] = np.arange(n + 1)
    D[0, :] = np.arange(m + 1)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i, j] = min(D[i - 1, j] + 1, D[i, j - 1] + 1, D[i - 1, j - 1] + (0 if a[i - 1] == b[j - 1] else 1))
    i, j, out = n, m, []
    while i > 0 or j > 0:
        if i > 0 and j > 0 and D[i, j] == D[i - 1, j - 1] + (0 if a[i - 1] == b[j - 1] else 1):
            out.append((i - 1, j - 1)); i -= 1; j -= 1
        elif i > 0 and D[i, j] == D[i - 1, j] + 1:
            out.append((i - 1, None)); i -= 1
        else:
            out.append((None, j - 1)); j -= 1
    return out[::-1]


def lev(a, b):
    return sum(1 for x, y in edit_align(a, b) if x is None or y is None or a[x] != b[y])


def map_onto(zl_units, other):
    """for each ZL glyph index (spaces removed), the aligned unit of another transcription or '-'."""
    za = [u for u in zl_units if u != " "]
    ob = [u for u in other if u != " "]
    res = ["-"] * len(za)
    for i, j in edit_align(za, ob):
        if i is not None and j is not None:
            res[i] = ob[j]
    return res


def ink_align(Z, R, pitch):
    """Z: [(unit, x0, x1) or (' ',)], R: [(unit, conf, xc)]; returns pairs (zi or None, ri or None)."""
    n, m = len(Z), len(R)
    INF = 1e9
    D = np.full((n + 1, m + 1), INF)
    B = np.zeros((n + 1, m + 1), np.int8)
    D[0, 0] = 0
    dz = [0.5 if z[0] == " " else 1.0 for z in Z]
    dr = [0.5 if r[0] == " " else 1.0 for r in R]
    for i in range(n + 1):
        for j in range(m + 1):
            if i == 0 and j == 0:
                continue
            best, bk = INF, 0
            if i > 0 and D[i - 1, j] + dz[i - 1] < best:
                best, bk = D[i - 1, j] + dz[i - 1], 1
            if j > 0 and D[i, j - 1] + dr[j - 1] < best:
                best, bk = D[i, j - 1] + dr[j - 1], 2
            if i > 0 and j > 0:
                z, r = Z[i - 1], R[j - 1]
                if (z[0] == " ") != (r[0] == " "):
                    c = 99
                elif z[0] == " ":
                    c = 0
                else:
                    w = z[2] - z[1]
                    xc = r[2]
                    d = max(z[1] - 0.5 * w - xc, xc - z[2] - 0.5 * w, 0)
                    c = (0 if z[0] == r[0] else 1) + min(2.0, d / pitch)
                if D[i - 1, j - 1] + c < best:
                    best, bk = D[i - 1, j - 1] + c, 3
            D[i, j], B[i, j] = best, bk
    i, j, out = n, m, []
    while i > 0 or j > 0:
        b = B[i, j]
        if b == 3:
            out.append((i - 1, j - 1)); i -= 1; j -= 1
        elif b == 1:
            out.append((i - 1, None)); i -= 1
        else:
            out.append((None, j - 1)); j -= 1
    return out[::-1]


# ------------------------------------------------------------------ templates
def font_render(cp, size=L.CROP):
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(str(L.FONT / "fonts" / "VoynichWorkshop" / "VoynichWorkshop.ttf"), 96)
    im = Image.new("L", (220, 260), 255)
    ImageDraw.Draw(im).text((40, 40), chr(cp), font=f, fill=0)
    g = np.asarray(im)
    ys, xs = np.nonzero(g < 128)
    if not len(ys):
        return None
    return L.norm_crop(g, [xs.min() - 2, ys.min() - 2, xs.max() + 3, ys.max() + 3])


def font_cp(t):
    if t.startswith("@"):
        return 0xE400 + int(t[1:].rstrip("h"))
    lig = {"ch": 0xE301, "sh": 0xE302, "cth": 0xE303, "ckh": 0xE304, "cph": 0xE305, "cfh": 0xE306}
    if t in lig:
        return lig[t]
    if len(t) == 1 and "a" <= t <= "z":
        return 0xE200 + ord(t)
    return None


def zs(A):
    A = A.reshape(len(A), -1).astype(np.float32)
    A = A - A.mean(1, keepdims=True)
    return A / (np.linalg.norm(A, axis=1, keepdims=True) + 1e-6)


def main():
    rng = random.Random(L.SEED)
    reading = json.loads(L.READING108.read_text())
    r108 = {}
    for page, lines in reading["pages"].items():
        for ln in lines:
            if ln["kind"] == "zl_line":
                r108[f"{page}:{ln['n']}"] = ln
    v101 = json.loads((L.DATA / "v101_eva_map.json").read_text())["lines_eva"]
    confirmed = json.loads(CONFIRMED.read_text())["labels"] if CONFIRMED.exists() else {}
    insts = collections.defaultdict(list)
    for r in L.read_jsonl_gz(L.INST112):
        insts[r["page"]].append(r)
    # crops + prototypes
    crops = {}
    for f in sorted((L.VAR / "crops").glob("*.npz")):
        if f.name.endswith(".tmp.npz"):
            continue
        z = np.load(f)
        crops.update({str(i): im for i, im in zip(z["ids"], z["img"])})
    by_type = collections.defaultdict(list)
    own_by_type = collections.defaultdict(list)
    for page, rs in insts.items():
        for r in rs:
            if r["clean"] and r["id"] in crops:
                by_type[r["eva"]].append(crops[r["id"]])
                own_by_type[r["eva"]].append(r["metrics"]["own_len"])
    # shape evidence: k-nearest neighbours (k = 15) over the 16x16 own-ink images of clean-flagged instances from
    # OTHER pages (leave-page-out), at most 1500 per type (deviation D2: replaces median-image prototypes, whose
    # top-1 was 0.34 on the dev check; the kNN gave 0.77 on 30 held-out pages before any ink output was made)
    def f16(ims):
        A = np.stack(ims).astype(np.float32).reshape(len(ims), 16, 2, 16, 2).mean((2, 4)).reshape(len(ims), -1) / 255
        A = A - A.mean(1, keepdims=True)
        return A / (np.linalg.norm(A, axis=1, keepdims=True) + 1e-6)

    pool = collections.defaultdict(list)
    for page_, rs_ in insts.items():
        for r in rs_:
            if r["clean"] and r["id"] in crops and r["eva"] != "?":
                pool[r["eva"]].append((page_, r["id"]))
    tr = []
    for t, v in sorted(pool.items()):
        rng.shuffle(v)
        tr += [(t,) + x for x in v[:1500]]
    Ftr = f16([crops[x[2]] for x in tr])
    ytr = np.array([x[0] for x in tr])
    ptr = np.array([x[1] for x in tr])
    own_med = {t: float(np.median(v)) for t, v in own_by_type.items() if len(v) >= 5}
    L.log("1152_ink", f"kNN pool {len(tr)} over {len(pool)} types")

    def tmpl_batch(ims, page=None):
        out = []
        for a in range(0, len(ims), 512):
            S_ = f16(ims[a:a + 512]) @ Ftr.T
            if page is not None:
                S_[:, ptr == page] = -9
            top = np.argpartition(-S_, 15, axis=1)[:, :15]
            for row in top:
                mc = collections.Counter(ytr[row]).most_common(3)
                out.append(([k for k, _ in mc], [round(n / 15, 3) for _, n in mc], mc[0][0], mc[0][1] / 15))
        return out

    def tmpl(img_u8, page=None):
        return tmpl_batch([img_u8], page)[0]

    # template accuracy on clean-flagged instances (vs ZL), sample
    samp = [(r["eva"], crops[r["id"]], r["page"]) for rs in insts.values() for r in rs if r["clean"] and r["id"] in crops]
    rng.shuffle(samp)
    t1 = t3 = 0
    for pg in sorted({x[2] for x in samp[:5000]}):
        sub = [x for x in samp[:5000] if x[2] == pg]
        for (e, _, _), (top, _, _, _) in zip(sub, tmpl_batch([x[1] for x in sub], pg)):
            t1 += top[0] == e; t3 += e in top
    tmpl_acc = dict(n=5000, top1=t1 / 5000, top3=t3 / 5000, note="clean-flagged instances, ZL unit as label, leave-page-out kNN")
    L.log("1152_ink", f"template accuracy {tmpl_acc}")

    out_lines, spots, disagree, low = [], [], [], []
    cer_rows = []
    ctrl = dict(shuffle_orphans=0, real_orphans=0, planted=0, planted_found=0, lines=0)
    planted_ids = set(rng.sample(sorted(r["id"] for rs in insts.values() for r in rs), 200))
    stats = collections.Counter()
    only = [x for x in __import__("os").environ.get("PAGES", "").split(",") if x]
    for page in sorted(insts):
        if only and page not in only:
            continue
        mf = L.METRICS112 / f"{page}.json"
        if not mf.exists():
            continue
        M = json.loads(mf.read_text())
        theta, ty, W, H = M["theta"], M["ty"], M["width"], M["height"]
        trace = M["trace"]
        sf = (L.DATA_ROOT / "var" / "stroketrace_v2" / "stage" / "results96" / "stroketrace" / "pages" / f"{page}.json"
              if trace == "v2" else L.DATA_ROOT / "results96" / "stroketrace" / "pages" / f"{page}.json")
        S = json.loads(sf.read_text())["strokes"] if sf.exists() else []
        mins = {m["id"]: m for m in M["instances"]}
        mlines = {m["line"]: m for m in M["lines"]}
        gray = L.load_gray(page)
        claimed = collections.defaultdict(set)   # stroke id -> instance ids
        for r in insts[page]:
            for s in r.get("strokes") or []:
                claimed[s].add(r["id"])
        pmed = float(np.median([m["p"] for m in M["lines"]])) if M["lines"] else 80.0
        st = []
        for s in S:
            Pp = np.asarray(s["pts"], float)
            if len(Pp) < 1:
                continue
            c, si = math.cos(theta), math.sin(theta)
            Q = np.stack([Pp[:, 0] * c + Pp[:, 1] * si, -Pp[:, 0] * si + Pp[:, 1] * c + ty], 1)
            w = np.asarray(s.get("w") or [4.0] * len(Q), float)
            # resample to ~2 px steps (round-112 scale: sum of widths / pitch)
            if len(Q) >= 2:
                d = np.hypot(*np.diff(Q, axis=0).T)
                cum = np.concatenate([[0], np.cumsum(d)])
                nn = max(2, int(np.ceil(cum[-1] / 2.0)) + 1)
                tt = np.linspace(0, cum[-1], nn)
                Q = np.stack([np.interp(tt, cum, Q[:, 0]), np.interp(tt, cum, Q[:, 1])], 1)
                w = np.interp(tt, cum, w)
            drawing = float(s.get("length") or 0) > 3 * pmed
            st.append(dict(id=s["id"], Q=Q, w=w, drawing=drawing))

        def to_page_box(x0, y0, x1, y1):
            c, si = math.cos(theta), math.sin(theta)
            pts = [(x * c - (y - ty) * si, x * si + (y - ty) * c) for x in (x0, x1) for y in (y0, y1)]
            X, Y = [q[0] for q in pts], [q[1] for q in pts]
            return [max(0, min(X)), max(0, min(Y)), min(W, max(X)), min(H, max(Y))]

        page_tm = {}
        have = [r for r in insts[page] if r["id"] in crops]
        for r, res in zip(have, tmpl_batch([crops[r["id"]] for r in have], page)):
            page_tm[r["id"]] = res
        lines_of = collections.defaultdict(list)
        for r in insts[page]:
            lines_of[r["line"]].append(r)
        for lid, rs in sorted(lines_of.items(), key=lambda x: (int(x[0].split(":")[1]) if x[0].split(":")[1].isdigit() else 0)):
            rs.sort(key=lambda r: r["k"])
            ml = mlines.get(lid.replace(":", "."))
            if ml is None:
                continue
            cy, p = ml["cy"], ml["p"]
            rl = r108.get(lid)
            zl_units = []
            Z = []
            prev_w = None
            for r in rs:
                if prev_w is not None and r["word_index"] != prev_w:
                    Z.append((" ",)); zl_units.append(" ")
                b = r["box_page"]
                Z.append((r["eva"], b[0], b[2], r)); zl_units.append(r["eva"])
                prev_w = r["word_index"]
            R = []
            if rl:
                for u in rl["units"]:
                    R.append((u["u"], float(u["conf"]), (u["box"][0] + u["box"][2]) / 2, u))
            # transcription crosswalks
            rf = map_onto(zl_units, tok_line(rl["rf1b"])) if rl and rl.get("rf1b") else ["-"] * len(rs)
            vk = lid.replace(":", ".")
            v1 = map_onto(zl_units, [u for wd in v101.get(vk, []) for u in wd + [" "]]) if vk in v101 else ["-"] * len(rs)
            gidx = {}
            q = 0
            for zi, z in enumerate(Z):
                if z[0] != " ":
                    gidx[zi] = q; q += 1
            pairs = ink_align(Z, R, p) if R else [(i, None) for i in range(len(Z))]
            glyphs = []
            for zi, ri in pairs:
                z = Z[zi] if zi is not None else None
                rr = R[ri] if ri is not None else None
                if (z and z[0] == " ") or (rr and rr[0] == " "):
                    if rr and glyphs and glyphs[-1]["t"] != " ":
                        glyphs.append(dict(t=" "))
                    continue
                if z is not None:
                    inst = z[3]
                    mi = mins.get(inst["id"].replace(":", "."), {}) or {}
                    own = inst["metrics"].get("own_len", 0.0)
                    im = crops.get(inst["id"])
                    top, tsc, best, bpr = page_tm[inst["id"]] if inst["id"] in page_tm else ([], [], None, 0.0)
                    zl_u, rf_u, v_u = inst["eva"], rf[gidx[zi]], v1[gidx[zi]]
                    box = inst["box_page"]
                    if rr is not None:
                        t, conf, src = rr[0], rr[1] * (1.0 if rr[0] in top else 0.6), "match"
                    elif own >= T_KEEP and best:
                        t, conf, src = best, 0.5 * bpr, "ink"
                    else:
                        if own < T_NOINK:
                            spots.append(dict(cls="r", page=page, line=lid, id=inst["id"], zl=zl_u,
                                              box=[round(v / s, 5) for v, s in zip(box, (W, H, W, H))], own=own,
                                              trace=trace))
                        stats["zl_dropped"] += 1
                        continue
                    if inst["id"] in confirmed:
                        ck = confirmed[inst["id"]]["t"]
                        if ck in ("not", "not-a-glyph"):
                            stats["confirmed_not_glyph"] += 1
                            continue
                        t = "@" + ck[2:] if ck.startswith("at") else "'" if ck == "plume" else ck
                        conf, src = 1.0, "confirmed"
                    g = dict(t=t, conf=round(conf, 3), box=box, src=src, hyg=inst["primary"], zl=zl_u, rf=rf_u,
                             v101=v_u, tmpl=top, id=inst["id"], f=[])
                    # a1-excess
                    cl = inst["metrics"].get("clusters") or []
                    if (len([c for c in cl if c >= T_INK]) >= 2 and own_med.get(zl_u)
                            and own >= 1.8 * own_med[zl_u]):
                        g["f"].append("excess")
                        spots.append(dict(cls="a1-excess", page=page, line=lid, id=inst["id"], zl=zl_u,
                                          box=[round(v / s, 5) for v, s in zip(box, (W, H, W, H))], own=own,
                                          clusters=cl, trace=trace))
                else:
                    t, conf, xc = rr[0], rr[1], rr[2]
                    u = rr[3]
                    box = [xc - 0.3 * p, u["box"][1], xc + 0.3 * p, u["box"][3]]
                    im = L.norm_crop(gray, box)
                    top = tmpl(np.round(im * 255).astype(np.uint8), page)[0] if im is not None else []
                    conf = conf * (1.0 if t in top else 0.6)
                    g = dict(t=t, conf=round(conf, 3), box=box, src="reader", hyg=None, zl="-", rf="-", v101="-",
                             tmpl=top, id=None, f=[])
                    if conf >= 0.5:
                        g["f"].append("missed")
                        spots.append(dict(cls="a2", page=page, line=lid, t=t, conf=round(conf, 3),
                                          box=[round(v / s, 5) for v, s in zip(box, (W, H, W, H))], trace=trace,
                                          seen_in_training=bool(rl and rl.get("seen_in_training"))))
                if g["conf"] >= 0.5 and g["t"] != g["zl"] and g["t"] != g["rf"] and g["t"] != g["v101"] and g["src"] != "confirmed":
                    g["f"].append("disagrees-all")
                    disagree.append(dict(page=page, line=lid, t=g["t"], conf=g["conf"], zl=g["zl"], rf=g["rf"],
                                         v101=g["v101"], src=g["src"], id=g["id"],
                                         box=[round(v / s, 5) for v, s in zip(g["box"], (W, H, W, H))],
                                         seen_in_training=bool(rl and rl.get("seen_in_training"))))
                if g["conf"] < 0.5:
                    g["f"].append("low")
                stats["src_" + g["src"]] += 1
                glyphs.append(g)
            while glyphs and glyphs[-1]["t"] == " ":
                glyphs.pop()
            # ---- a1-edge orphan ink + controls
            cells = [mins[r["id"].replace(":", ".")]["cell"] for r in rs if r["id"].replace(":", ".") in mins]
            if cells:
                xmin = min(c[0] for c in cells) - 3 * p
                xmax = max(c[2] for c in cells) + 3 * p

                def orphans(cell_list, released=frozenset()):
                    pts, ws = [], []
                    for s_ in st:
                        if s_["drawing"] or (s_["id"] in claimed and not (claimed[s_["id"]] <= released)):
                            continue
                        Q = s_["Q"]
                        mk = (Q[:, 1] >= cy + CORE[0] * p) & (Q[:, 1] <= cy + CORE[1] * p) & (Q[:, 0] >= xmin) & (Q[:, 0] <= xmax)
                        if not mk.any():
                            continue
                        pts.append(Q[mk]); ws.append(s_["w"][mk])
                    if not pts:
                        return []
                    Qa, Wa = np.concatenate(pts), np.concatenate(ws)
                    inside = np.zeros(len(Qa), bool)
                    for c in cell_list:
                        inside |= (Qa[:, 0] >= c[0]) & (Qa[:, 0] < c[2])
                    Qa, Wa = Qa[~inside], Wa[~inside]
                    if not len(Qa):
                        return []
                    o = np.argsort(Qa[:, 0]); Qa, Wa = Qa[o], Wa[o]
                    cuts = np.flatnonzero(np.diff(Qa[:, 0]) >= 0.25 * p)
                    bounds = [0] + list(cuts + 1) + [len(Qa)]
                    res = []
                    for a_, b_ in zip(bounds[:-1], bounds[1:]):
                        q_, w_ = Qa[a_:b_], Wa[a_:b_]
                        ink = float(w_.sum()) / p
                        hgt = float(q_[:, 1].max() - q_[:, 1].min()) / p
                        if ink >= T_INK and hgt >= T_HEIGHT:
                            res.append((float(q_[:, 0].min()), float(q_[:, 1].min()), float(q_[:, 0].max()),
                                        float(q_[:, 1].max()), ink, hgt))
                    return res

                real = orphans(cells)
                ctrl["lines"] += 1
                ctrl["real_orphans"] += len(real)
                off = rng.choice([-1, 1]) * rng.uniform(1, 3) * p
                ctrl["shuffle_orphans"] += len(orphans([[c[0] + off, c[1], c[2] + off, c[3]] for c in cells]))
                pl = [r for r in rs if r["id"] in planted_ids]
                if pl:
                    rel = frozenset(r["id"] for r in pl)
                    keep = [mins[r["id"].replace(":", ".")]["cell"] for r in rs
                            if r["id"] not in rel and r["id"].replace(":", ".") in mins]
                    found = orphans(keep, rel)
                    for r in pl:
                        if (r["metrics"].get("own_len") or 0) < T_INK:
                            continue   # nothing to find: counted separately
                        c = mins.get(r["id"].replace(":", "."), {}).get("cell")
                        if not c:
                            continue
                        ctrl["planted"] += 1
                        ctrl["planted_found"] += any(f_[0] < c[2] and f_[2] > c[0] for f_ in found)
                for (x0, y0, x1, y1, ink, hgt) in real:
                    pb = to_page_box(x0 - 0.1 * p, y0 - 0.1 * p, x1 + 0.1 * p, y1 + 0.1 * p)
                    a2 = [g for g in glyphs if g.get("src") == "reader" and "missed" in g["f"]
                          and g["box"][0] < pb[2] and g["box"][2] > pb[0]]
                    where = "line-start" if x1 < min(c[0] for c in cells) else "line-end" if x0 > max(c[2] for c in cells) else "inside"
                    spots.append(dict(cls="a1-edge", strong=bool(a2), where=where, page=page, line=lid,
                                      box=[round(v / s, 5) for v, s in zip(pb, (W, H, W, H))], ink=round(ink, 3),
                                      height=round(hgt, 3), trace=trace,
                                      seen_in_training=bool(rl and rl.get("seen_in_training"))))
                    for g in a2:
                        if "strong" not in g["f"]:
                            g["f"].append("strong")
            # ---- line record
            seq = [g["t"] for g in glyphs]
            if rl and not rl.get("page_has_training_lines"):
                cer_rows.append(dict(page=page, line=lid, ink=seq, zl=zl_units, reader=[u[0] for u in R]))
            for g in glyphs:
                if g["t"] != " " and g["conf"] < 0.5 and g["src"] != "confirmed":
                    low.append((g["conf"], page, lid, g, W, H))
            out_lines.append(dict(line=lid, page=page, status=ml.get("status"), trace=trace,
                                  seen_in_training=bool(rl and rl.get("seen_in_training")),
                                  page_has_training_lines=bool(rl and rl.get("page_has_training_lines")),
                                  box=rl.get("box") if rl else None, W=W, H=H, glyphs=glyphs))
        L.log("1152_ink", f"{page} lines {len(lines_of)} spots {len(spots)}")

    # ---------------- T1: CER on held-out lines (pages with no training line)
    def cer(rows, key, space):
        e = n = 0
        per_page = collections.defaultdict(lambda: [0, 0])
        for r in rows:
            a = [u for u in r["zl"] if space or u != " "]
            b = [u for u in r[key] if space or u != " "]
            d = lev(a, b)
            e += d; n += len(a)
            per_page[r["page"]][0] += d; per_page[r["page"]][1] += len(a)
        pg = list(per_page.values())
        rr = random.Random(7)
        boots = []
        for _ in range(2000):
            smp = [pg[rr.randrange(len(pg))] for _ in pg]
            boots.append(sum(x[0] for x in smp) / max(1, sum(x[1] for x in smp)))
        return dict(cer=e / max(n, 1), ci95=[float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))],
                    edits=e, ref=n, lines=len(rows), pages=len(pg))

    t1 = dict(ink_glyph=cer(cer_rows, "ink", False), ink_space=cer(cer_rows, "ink", True),
              reader_glyph=cer(cer_rows, "reader", False), reader_space=cer(cer_rows, "reader", True))
    L.log("1152_ink", f"T1 {json.dumps(t1)}")

    # ---------------- write
    def fr(b, W, H):
        return [round(min(1, max(0, v / s)), 5) for v, s in zip(b, (W, H, W, H))]

    recs = []
    pages_out = collections.defaultdict(list)
    for ln in out_lines:
        W, H = ln.pop("W"), ln.pop("H")
        gl = []
        for g in ln["glyphs"]:
            if g["t"] == " ":
                gl.append(dict(t=" "))
                continue
            g = dict(g)
            g["box"] = fr(g["box"], W, H)
            gl.append(g)
        ln["glyphs"] = gl
        recs.append(ln)
        text_glyphs = []
        for g in gl:
            if g["t"] == " ":
                text_glyphs.append({"t": " "})
                continue
            b = g["box"]
            tg = {"t": L.font_text(g["t"]) if g["t"].startswith("@") else g["t"], "conf": g["conf"],
                  "box": {"x": b[0], "y": b[1], "w": round(max(1e-5, b[2] - b[0]), 5), "h": round(max(1e-5, b[3] - b[1]), 5)}}
            if g["f"]:
                tg["f"] = g["f"]
            text_glyphs.append(tg)
        flags = (["seen-in-training"] if ln["seen_in_training"] else []) + ([ln["status"]] if ln["status"] == "weak" else [])
        confs = [g["conf"] for g in gl if g["t"] != " "]
        bx = ln["box"]
        pages_out[ln["page"]].append(dict(n=ln["line"].split(":")[1], text="".join(g["t"] for g in text_glyphs),
                                          box=bx, glyphs=text_glyphs,
                                          conf=round(float(np.mean(confs)), 3) if confs else None, flags=flags))
    L.write_jsonl_gz(OUT / "ink115.jsonl.gz", recs)
    for page, body in pages_out.items():
        L.dump(OUT / "pages" / f"{page}.json", dict(
            label="Ink reading (machine, unconfirmed)", font=True,
            note=("Machine reading from the ink (round 115): round 108 OCR v2 units located in round 112 ink windows, "
                  "typed with template evidence; glyphs the reader missed but the ink holds are kept (src ink). "
                  "Not a transcription. Lines flagged seen-in-training were training lines of the reader."),
            lines=body))
    L.dump(OUT / "missed_spots.json", dict(note="candidates, not certified; precision measured by eye in the report",
                                          counts=dict(collections.Counter(s["cls"] for s in spots)),
                                          strong=sum(1 for s in spots if s.get("strong")), spots=spots))
    L.dump(OUT / "disagreements.json", dict(note="ink type (conf >= 0.5) differs from ZL, RF1b and v101; candidates",
                                           n=len(disagree), items=disagree))
    low.sort(key=lambda x: (x[0], x[1], x[2]))
    items = []
    for conf, page, lid, g, W, H in low:
        if len(items) >= 300:
            break
        b = fr(g["box"], W, H)
        if b[2] <= b[0] or b[3] <= b[1]:
            continue
        items.append(dict(id=(g["id"] or f"{lid}.r{len(items)}").replace(":", "."), page=page, line=lid,
                          region=dict(page=page, x=b[0], y=b[1], w=round(b[2] - b[0], 5), h=round(b[3] - b[1], 5)),
                          guess=L.key_of(g["t"]), alts=[L.key_of(t) for t in g.get("tmpl", [])],
                          readings=[{"label": "Ink reading", "text": g["t"]}, {"label": "ZL", "text": g["zl"]},
                                    {"label": "RF1b", "text": g["rf"]}, {"label": "v101", "text": g["v101"]}],
                          conf=g["conf"]))
    L.dump(OUT / "which_symbol.json", dict(note="lowest-confidence glyphs of the ink reading", items=items))
    ev = dict(T1=t1, template_accuracy=tmpl_acc, stats=dict(stats), spots=dict(collections.Counter(s["cls"] for s in spots)),
              strong=sum(1 for s in spots if s.get("strong")), disagreements=len(disagree),
              disagreements_independent=sum(1 for d in disagree if not d["seen_in_training"]),
              controls=dict(ctrl, orphan_rate_real=ctrl["real_orphans"] / max(1, ctrl["lines"]),
                            orphan_rate_shuffled=ctrl["shuffle_orphans"] / max(1, ctrl["lines"]),
                            planted_recall=ctrl["planted_found"] / max(1, ctrl["planted"])),
              thresholds=dict(T_INK=T_INK, T_HEIGHT=T_HEIGHT, T_NOINK=T_NOINK, T_KEEP=T_KEEP, CORE=CORE),
              lines=len(recs), confirmed_labels=len(confirmed))
    L.dump(L.RES / "ink_eval.json", ev, indent=1)
    L.log("1152_ink", "DONE " + json.dumps(ev)[:600])


if __name__ == "__main__":
    main()
