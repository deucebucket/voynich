# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 113 addendum B (exploratory): do drawn roots look like script once turned?  (ADDENDUM113B + amendment B-1)

python3 scripts113/1140_roots_as_script.py refs     # build script references (font v3 words, real-ink segments)
python3 scripts113/1140_roots_as_script.py score    # Voynich roots, other objects, N1, N2, P, named f2r case
python3 scripts113/1140_roots_as_script.py stats    # tests and the named case -> results113/roots_as_script.json
Seed 113. Shapes: drawing ink + paint, closed 5 px, text removed (B-1); skeleton on a 48 px high canvas (<= 192 wide).
"""
import json
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib113 as L  # noqa: E402
import shape113 as SH  # noqa: E402
import numpy as np  # noqa: E402
import cv2  # noqa: E402
from PIL import Image  # noqa: E402

SEED = 113
H = 48
WORK = L.VAR / "roots113"
REFS = WORK / "refs.npz"
SCORES = WORK / "scores.jsonl"
ALL8 = ["rot0", "rot0m", "rot90", "rot90m", "rot180", "rot180m", "rot270", "rot270m"]
OWNER4 = ["rot0", "rot0m", "rot180", "rot180m"]
NAMED = {"f2r_root_whole": (1130, 3220, 1950, 3640), "f2r_root_centre": (1380, 3300, 1780, 3630)}


# ------------------------------------------------------------------ references
def top_words(n=1000):
    c = Counter()
    for line in (L.MAIN / "data/eva_words.jsonl").read_text().splitlines():
        w = json.loads(line)["word"]
        if w and all(ch.isalpha() for ch in w):
            c[w] += 1
    return [w for w, _ in c.most_common(n)]


def stroke_mask(strokes, box, scale=L.SCALE):
    x0, y0, x1, y1 = box
    m = np.zeros((int((y1 - y0) * scale) + 2, int((x1 - x0) * scale) + 2), np.uint8)
    for s in strokes:
        p = ((np.asarray(s["pts"], np.float32) - [x0, y0]) * scale).round().astype(np.int32)
        w = max(1, int(round(float(np.median(s.get("w") or [4.0])) * scale)))
        cv2.polylines(m, [p.reshape(-1, 1, 2)], False, 1, w)
    return m > 0


def real_segments(pages, n_per, rng):
    """6-pitch windows of real text ink (v2 strokes, else v1) of one line each."""
    out = []
    for p in pages:
        doc, src = L.load_strokes(p)
        if not doc:
            continue
        pitch = (L.page_pitch(doc) or 38.0) / L.SCALE        # full-size px
        by_line = {}
        for s in doc["strokes"]:
            if s.get("cls") == "text" and s.get("line") is not None and str(s["line"]).isdigit() and src == "v2":
                by_line.setdefault(str(s["line"]), []).append(s)
        lines = [k for k, v in by_line.items() if len(v) >= 15]
        for k in rng.permutation(lines)[:n_per]:
            ss = by_line[k]
            pts = np.concatenate([np.asarray(s["pts"]) for s in ss])
            x0, x1 = pts[:, 0].min(), pts[:, 0].max()
            if x1 - x0 < 6 * pitch:
                continue
            a = rng.uniform(x0, x1 - 6 * pitch)
            sel = [s for s in ss if a <= np.asarray(s["pts"])[:, 0].mean() <= a + 6 * pitch]
            if len(sel) < 6:
                continue
            P = np.concatenate([np.asarray(s["pts"]) for s in sel])
            box = (P[:, 0].min() - 4, P[:, 1].min() - 4, P[:, 0].max() + 4, P[:, 1].max() + 4)
            out.append((f"{p}:L{k}:{int(a)}", stroke_mask(sel, box), src))
    return out


def build_refs():
    rng = np.random.default_rng(SEED)
    WORK.mkdir(parents=True, exist_ok=True)
    words = top_words(1000)
    canv, names = [], []
    for w in words:
        m = SH.render_text(w, size=72)
        canv.append(SH.place(m, H, maxw=10_000))
        names.append(f"word:{w}")
    pages = [p for p, _ in L.pages() if (L.V2_PAGES / f"{p}.json").exists()]        # v2 text strokes only (addendum B)
    pages = [pages[i] for i in rng.permutation(len(pages))]
    ref_pages, p_pages = pages[:40], pages[40:80]
    segs = real_segments(ref_pages, 20, rng)[:400]
    for name, m, src in segs:
        canv.append(SH.place(m, H, maxw=10_000))
        names.append(f"ink:{name}")
    pos = real_segments(p_pages, 2, rng)[:40]
    np.savez_compressed(REFS, names=np.array(names), **{f"r{i}": np.packbits(c) for i, c in enumerate(canv)},
                        **{f"s{i}": np.array(c.shape) for i, c in enumerate(canv)})
    np.savez_compressed(WORK / "positives_src.npz", names=np.array([n for n, _, _ in pos]),
                        **{f"m{i}": np.packbits(m) for i, (_, m, _) in enumerate(pos)}, **{f"s{i}": np.array(m.shape) for i, (_, m, _) in enumerate(pos)})
    L.atomic_json(dict(n_words=len(words), n_ink=len(segs), ref_pages=ref_pages, positive_pages=p_pages, n_pos=len(pos)), WORK / "refs.json")
    print(len(words), "words,", len(segs), "ink segments,", len(pos), "positive sources")


def load_refs():
    z = np.load(REFS)
    names = list(z["names"])
    refs = []
    for i, n in enumerate(names):
        s = z[f"s{i}"]
        c = np.unpackbits(z[f"r{i}"])[: s[0] * s[1]].reshape(s).astype(bool)
        ys, xs = np.nonzero(c)
        refs.append((n, c, SH.dt(c), ys, xs))
    return refs


# ------------------------------------------------------------------ scoring
def score_canvas(o, refs):
    """Least window chamfer of an object canvas against all references (vectorised over windows)."""
    h, w = o.shape
    oy, ox = np.nonzero(o)
    if len(ox) < 5:
        return 1e3, None, None
    dto = SH.dt(o)
    best = (1e3, None, None)
    for name, R, dtr, ry, rx in refs:
        W = R.shape[1]
        if W < w:
            Rp = np.zeros((h, w), bool)
            Rp[:, :W] = R
            d = SH.chamfer(o, Rp, dto, None)
            if d < best[0]:
                best = (d, name, 0)
            continue
        xs = np.arange(0, W - w + 1, 4)
        d1 = dtr[oy[:, None], ox[:, None] + xs[None, :]].mean(0)                 # object -> window
        rel = rx[:, None] - xs[None, :]                                          # ref points -> object
        ok = (rel >= 0) & (rel < w)
        val = np.where(ok, dto[ry[:, None], np.clip(rel, 0, w - 1)], 0.0)
        cnt = ok.sum(0)
        d2 = np.where(cnt > 0, val.sum(0) / np.maximum(cnt, 1), 1e3)
        d = 0.5 * (d1 + d2)
        j = int(np.argmin(d))
        if d[j] < best[0]:
            best = (float(d[j]), name, int(xs[j]))
    return best


def score_mask(m, refs, which=ALL8):
    """Best over transforms; returns dict with per-transform bests."""
    per = {}
    for t, mm in SH.transforms(m):
        if t not in which:
            continue
        c = SH.place(mm, H)
        per[t] = score_canvas(c, refs)
    tb = min(per, key=lambda k: per[k][0])
    return dict(d=round(per[tb][0], 4), ref=per[tb][1], x=per[tb][2], transform=tb,
                per_transform={k: round(v[0], 4) for k, v in per.items()})


def close5(m):
    return cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0


def object_shape(o, part="all"):
    """Drawing mask (ink + paint, B-1) of an object at 0.5x, cropped to its box; 'root' = lowest 25 % of the box."""
    m = np.asarray(Image.open(L.VAR / "objmasks" / f"{o['id']}.png")) > 0
    if part == "root":
        h = m.shape[0]
        m = m[int(0.75 * h):]
    return close5(m)


def marked_shape(rgb_crop):
    r = L.classify(rgb_crop)
    m = r["marked"]
    return close5(m)


def items_voynich(cat):
    objs = cat["objects"]
    acc_pitch = {}
    roots, others = [], []
    for o in objs:
        p = o["page"]
        if p not in acc_pitch:
            f = L.DATA / "accounting" / f"{p}.json"
            acc_pitch[p] = json.loads(f.read_text())["pitch_half"] if f.exists() else 38.0
        hh = (o["box_half"][3] - o["box_half"][1]) / acc_pitch[p]
        if o["type"] == "root":
            roots.append((o, "all"))
        elif o["type"] == "plant" and o["level"] != "part":
            roots.append((o, "root"))
        elif 1 <= hh <= 12:
            others.append((o, "all"))
    return roots, others


def score_all():
    refs = load_refs()
    rng = np.random.default_rng(SEED)
    done = set()
    if SCORES.exists():
        done = {json.loads(l)["key"] for l in SCORES.read_text().splitlines()}
    cat = json.loads((L.DATA / "objects.json").read_text())
    roots, others = items_voynich(cat)
    fo = SCORES.open("a")

    def emit(key, group, m, extra, which=ALL8):
        if key in done or m is None or m.sum() < 30:
            return
        t0 = time.time()
        r = score_mask(m, refs, which)
        r.update(key=key, group=group, **extra, secs=round(time.time() - t0, 2))
        fo.write(json.dumps(r) + "\n")
        fo.flush()
        print(f"{time.strftime('%H:%M:%S')} {group} {key} d {r['d']} {r['ref']} {r['transform']}", flush=True)

    # named case first (B-1)
    rgb = L.load_rgb(dict(L.pages())["f2r"])
    for nm, (x0, y0, x1, y1) in NAMED.items():
        crop = np.ascontiguousarray(rgb[y0:y1, x0:x1])
        m = marked_shape(crop)
        Image.fromarray((m * 255).astype(np.uint8)).save(WORK / f"{nm}_mask.png")
        emit(nm, "named", m, dict(page="f2r", box=[x0, y0, x1, y1]))
        emit(nm + "_owner4", "named", m, dict(page="f2r", box=[x0, y0, x1, y1]), OWNER4)
    # positive control P: real ink segment + a stem, random transform
    z = np.load(WORK / "positives_src.npz")
    for i, nm in enumerate(z["names"]):
        s = z[f"s{i}"]
        seg = np.unpackbits(z[f"m{i}"])[: s[0] * s[1]].reshape(s).astype(bool)
        hh, ww = seg.shape
        stem = np.zeros((hh * 2, ww), bool)
        stem[hh:] = seg
        cx = int(rng.uniform(0.2, 0.8) * ww)
        wst = max(2, int(np.median(cv2.distanceTransform(seg.astype(np.uint8), cv2.DIST_L2, 3)[seg]) * 2))
        stem[: hh + hh // 2, max(0, cx - wst // 2): cx + wst // 2 + 1] = True
        t = ALL8[int(rng.integers(8))]
        mm = dict(SH.transforms(stem))[t]
        emit(f"P:{nm}", "P", mm, dict(source=str(nm), turned=t))
    # Voynich roots and other objects
    maps_cache = {}
    for o, part in roots:
        emit(f"V:{o['id']}:{part}", "voynich_root", object_shape(o, part), dict(page=o["page"], object=o["id"], part=part, type=o["type"]))
    for o, part in others:
        emit(f"O:{o['id']}", "other_object", object_shape(o, "all"), dict(page=o["page"], object=o["id"], type=o["type"]))
    # N1: 5 random windows per root on non-root drawing ink of other objects
    nonroot = [o for o in cat["objects"] if o["type"] not in ("root",) and o["level"] != "small_object"]
    for o, part in roots:
        m0 = object_shape(o, part)
        hh, ww = m0.shape
        for k in range(5):
            key = f"N1:{o['id']}:{part}:{k}"
            if key in done:
                continue
            for _ in range(50):
                q = nonroot[int(rng.integers(len(nonroot)))]
                if q["id"] == o["id"]:
                    continue
                mq = np.asarray(Image.open(L.VAR / "objmasks" / f"{q['id']}.png")) > 0
                if q["type"] == "plant":
                    mq = mq[: int(0.75 * mq.shape[0])]                 # never a root zone
                if mq.shape[0] < hh or mq.shape[1] < ww:
                    continue
                ys, xs = np.nonzero(mq)
                if len(xs) == 0:
                    continue
                j = int(rng.integers(len(xs)))
                y0 = int(np.clip(ys[j] - hh // 2, 0, mq.shape[0] - hh))
                x0 = int(np.clip(xs[j] - ww // 2, 0, mq.shape[1] - ww))
                win = close5(mq[y0:y0 + hh, x0:x0 + ww])
                if win.sum() >= 0.5 * m0.sum() * 0.3:
                    emit(key, "N1", win, dict(for_root=o["id"], from_object=q["id"], page=q["page"]))
                    break
    # N2: herbal roots (boxes set by eye before scoring, data113/herbal_boxes.json)
    hb = L.DATA / "herbal_boxes.json"
    if hb.exists():
        man = json.loads((L.MAIN / "ledger/sources/herbals113/manifest.json").read_text())
        files = {(m["id"], p["label"]): L.MAIN / "ledger/sources/herbals113" / p["file"] for m in man["manuscripts"] for p in m["pages"]}
        for b in json.loads(hb.read_text())["roots"]:
            img = np.asarray(Image.open(files[(b["ms"], b["page"])]).convert("RGB"))
            x0, y0, x1, y1 = b["box"]
            crop = np.ascontiguousarray(img[y0:y1, x0:x1])
            emit(f"N2:{b['ms']}:{b['page']}:{b['n']}", "N2", marked_shape(crop), dict(ms=b["ms"], page=b["page"], box=b["box"]))
    fo.close()


# ------------------------------------------------------------------ statistics
def mwu_less(a, b):
    """One-sided Mann-Whitney U: P(a < b) effect and normal-approximation p for a tending lower."""
    from scipy.stats import mannwhitneyu
    a, b = np.asarray(a), np.asarray(b)
    if len(a) == 0 or len(b) == 0:
        return None
    u = mannwhitneyu(a, b, alternative="less")
    eff = float((a[:, None] < b[None, :]).mean() + 0.5 * (a[:, None] == b[None, :]).mean())
    return dict(n_a=len(a), n_b=len(b), U=float(u.statistic), p=float(u.pvalue), effect_P_a_lt_b=round(eff, 4),
                median_a=round(float(np.median(a)), 4), median_b=round(float(np.median(b)), 4))


def pct(v, arr):
    arr = np.asarray(arr)
    return round(float((arr < v).mean() * 100 + 0.5 * (arr == v).mean() * 100), 2) if len(arr) else None


def stats():
    rows = [json.loads(l) for l in SCORES.read_text().splitlines()]
    g = {}
    for r in rows:
        g.setdefault(r["group"], []).append(r)
    d = {k: [r["d"] for r in v] for k, v in g.items()}
    out = dict(n={k: len(v) for k, v in d.items()})
    out["voynich_root_vs_N1"] = mwu_less(d.get("voynich_root", []), d.get("N1", []))
    out["voynich_root_vs_N2"] = mwu_less(d.get("voynich_root", []), d.get("N2", []))
    p10 = float(np.percentile(d["N1"], 10)) if d.get("N1") else None
    out["P_median"] = round(float(np.median(d["P"])), 4) if d.get("P") else None
    out["N1_p10"] = round(p10, 4) if p10 is not None else None
    out["P_pass"] = bool(out["P_median"] is not None and p10 is not None and out["P_median"] < p10)
    q = lambda k: out[k] and out[k]["p"] < 0.01 and out[k]["effect_P_a_lt_b"] >= 0.65  # noqa: E731
    out["verdict"] = ("yes: Voynich roots match script better than both nulls" if (q("voynich_root_vs_N1") and q("voynich_root_vs_N2") and out["P_pass"])
                      else "not distinguishable from the nulls" if out["P_pass"] else "not certified: positive control failed")
    others = {}
    for r in g.get("other_object", []):
        others.setdefault(r["type"], []).append(r["d"])
    out["other_types_vs_N1"] = {t: mwu_less(v, d.get("N1", [])) for t, v in others.items() if len(v) >= 10}
    named = {}
    for r in g.get("named", []):
        named[r["key"]] = dict(d=r["d"], best_ref=r["ref"], transform=r["transform"], per_transform=r["per_transform"],
                               pct_among_voynich_roots=pct(r["d"], d.get("voynich_root", [])), pct_within_N1=pct(r["d"], d.get("N1", [])),
                               pct_within_N2=pct(r["d"], d.get("N2", [])))
    out["named_f2r"] = named
    vr = sorted(g.get("voynich_root", []), key=lambda r: r["d"])
    out["closest_voynich_roots"] = [dict(key=r["key"], d=r["d"], ref=r["ref"], transform=r["transform"]) for r in vr[:15]]
    L.atomic_json(out, L.RES / "roots_as_script.json")
    print(json.dumps({k: v for k, v in out.items() if k not in ("closest_voynich_roots",)}, indent=1))


if __name__ == "__main__":
    dict(refs=build_refs, score=score_all, stats=stats)[sys.argv[1]]()
