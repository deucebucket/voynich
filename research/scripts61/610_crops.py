#!/usr/bin/env python3
"""Round 61 step 1 (PREREG61 section 1): re-cut gallows crops whole (round-30 crop_gallows + clean_patch),
null-script letters, real d / o crops for the synthetic composites, the f66r column marks; apply the
preregistered staff/bar removal rule.  Writes results61/remainders.npz (gitignored, rebuildable) and
results61/crops_meta.json.  CPU only.  Usage: python3 scripts61/610_crops.py"""
import json, sys, unicodedata, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np, cv2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib61 as L

T0 = time.time()
def log(*a): print("[%5.0fs]" % (time.time() - T0), *a, flush=True)

R28 = L.BASE / "results28"
SEED_KT, SEED_D, SEED_COMP = 6101, 6103, 6106
N_KT, N_COMP = 600, 200
XH = L.EF.XH


def eye_labels():
    eye = {}
    for f in ("eye_labels_tuning.txt", "eye_labels_heldout.txt"):
        for line in (R28 / f).read_text().splitlines():
            q = line.split()
            if len(q) >= 3 and q[0].isdigit(): eye[int(q[0])] = q[1]
    return eye


def v101_codes():
    d = json.load(open(R28 / "v101_vs_image.json"))
    return {m["id"]: m["code"] for m in d["matched"]}


def gallows_job(r):
    c = L.EF.crop_gallows(r)
    if c is None or c.max() <= 0: return r["id"], None
    m = L.to_bool(L.EF.clean_patch(c))
    return r["id"], (m if m.sum() >= 20 else None)


def aligned_job(r):
    c = L.EF.crop_aligned(r)
    if c is None or c.max() <= 0: return None
    m = L.to_bool(L.EF.clean_patch(c))
    return m if m.sum() >= 20 else None


# ------------------------------------------------------------------ synthetic composites (prereg positive control)
def draw_line(img, p0, p1, width):
    cv2.line(img, tuple(int(round(v * 4)) for v in p0), tuple(int(round(v * 4)) for v in p1), 1, max(1, int(round(width))), cv2.LINE_AA, shift=2)   # thickness is not scaled by shift (bug fixed before any statistic)


def composite(core, rng, kind):
    """core: bool mask of a real d (or o) crop.  Returns bool mask: stem + core + bar/hook."""
    core = L.tight(core, 0)
    w = L.half_width(core)
    sc = rng.uniform(0.9, 1.3)
    core = cv2.resize(core.astype(np.uint8), None, fx=sc, fy=sc, interpolation=cv2.INTER_NEAREST) > 0
    ch, cw = core.shape
    Hs = rng.uniform(2.2, 2.8) * XH
    W, Hc = int(Hs + 4 * XH), int(Hs + 2 * XH)
    img = np.zeros((Hc, W), np.uint8)
    sx, sb = W / 2.0, Hc - XH * 0.5                 # stem bottom
    ang = np.deg2rad(rng.uniform(-4, 4))
    st_top = (sx + np.tan(ang) * Hs, sb - Hs)
    draw_line(img, (sx, sb), st_top, 2 * w)
    # core centre right of the stem by U(0.10, 0.60) core widths, in the upper part
    cyc = st_top[1] + rng.uniform(0.25, 0.55) * ch + 0.15 * XH
    cxs = sx + np.tan(ang) * (sb - cyc)
    cxc = cxs + rng.uniform(0.10, 0.60) * cw
    y0, x0 = int(round(cyc - ch / 2)), int(round(cxc - cw / 2))
    y0 = max(0, y0); x0 = max(0, x0)
    img[y0:y0 + ch, x0:x0 + cw] |= core[:max(0, min(ch, Hc - y0)), :max(0, min(cw, W - x0))].astype(np.uint8)
    # left element at the lower edge of the core
    yb = min(sb - XH, y0 + ch * rng.uniform(0.55, 0.9))
    xsb = sx + np.tan(ang) * (sb - yb)
    if kind == "bar":
        L_ = rng.uniform(0.6, 1.1) * XH; a = np.deg2rad(rng.uniform(-15, 15))
        draw_line(img, (xsb + w, yb), (xsb - L_ * np.cos(a), yb + L_ * np.sin(a)), 2 * w)
    else:
        R = rng.uniform(0.3, 0.5) * XH; span = rng.uniform(90, 180)
        cxh, cyh = xsb - R, yb                       # arc from the stem going left and down
        pts = [(cxh + R * np.cos(np.deg2rad(t)), cyh + R * np.sin(np.deg2rad(t))) for t in np.linspace(0, span, 24)]
        pts = [(xsb + w, yb)] + [(x, y) for x, y in pts if True]
        for p0, p1 in zip(pts[:-1], pts[1:]): draw_line(img, p0, p1, 2 * w)
    return img > 0


# ------------------------------------------------------------------ null letters
def null_letters():
    m = L._load("n270_61", L.BASE / "scripts27/270_numeral_systems.py")
    m.FONTS = m.font_files()
    out = []
    for sc, (a, b) in L.S27.SCRIPT_RANGES.items():
        n = 0
        for cp in range(a, b + 1):
            ch = chr(cp)
            nm = unicodedata.name(ch, "")
            if unicodedata.category(ch).startswith(("M", "C", "Z")) or "DIGIT" in nm or "NUMBER" in nm or "NUMERAL" in nm: continue
            path, _ = m.find_font(ch, "CJK" if sc in ("katakana", "hiragana") else None)
            if not path: continue
            im = m.render_text(ch, path)
            if im is None: continue
            mk = L.S27.to_mask(np.array(im))
            if L.S27.Shape(mk).ok:
                out.append(dict(script=sc, ch=ch, cp=hex(cp), mask=mk)); n += 1
            if n >= 36: break
    return out


def f66r_marks():
    ents = {e["id"]: e for e in json.load(open(L.BASE / "data56/objects/index.json"))["entries"]}
    out = []
    for oid in ("f66r_m08", "f66r_m15", "f66r_m16"):
        g = cv2.imread(str(L.BASE / "data56/objects" / ents[oid]["crop"]), 0)
        th, _ = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        ink = (g < th).astype(np.uint8)
        ink = cv2.morphologyEx(ink, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(ink, 8)
        best = 1 + int(np.argmax(st[1:, cv2.CC_STAT_HEIGHT]))
        keep = lab == best
        bx, by, bw, bh = st[best, :4]
        for i in range(1, n):          # pen-lifted pieces overlapping the tallest component's box (not the o above)
            if i == best or st[i, cv2.CC_STAT_AREA] < 0.01 * bh * bh: continue
            x, y, w, h = st[i, :4]
            if x >= bx - 2 and x + w <= bx + bw + 2 and y >= by - 2 and y + h <= by + bh + 2: keep |= lab == i
        out.append(dict(id=oid, mask=keep, desc=ents[oid]["description"]))
    return out


def main():
    meta = json.load(open(R28 / "gallows_meta.json"))["records"]
    geo = L.lines22(); eye = eye_labels(); v1 = v101_codes()
    rng = np.random.default_rng(SEED_KT)
    sel = [r for r in meta if r["unit"] in ("f", "p")]
    for u in ("k", "t"):
        ids = [r["id"] for r in meta if r["unit"] == u]
        pick = set(rng.choice(ids, size=min(N_KT, len(ids)), replace=False).tolist())
        sel += [r for r in meta if r["id"] in pick]
    jobs = []
    for r in sel:
        cy, xh = geo[r["line"]]
        jobs.append(dict(r, cy=cy, xh=xh))
    with Pool(12) as p: res = dict(p.map(gallows_job, jobs, chunksize=8))
    log("gallows crops", len(res), "with ink", sum(v is not None for v in res.values()))

    items, masks, rems, rems_sb = [], [], [], []
    def add(group, mk, **kw):
        st, rem, stems = L.decompose(mk)
        st2, rem2, _ = L.decompose(mk, keep_bar=True)
        items.append(dict(group=group, status=st, status_staff_only=st2, n_stems=len(stems), **kw))
        masks.append(mk); rems.append(rem); rems_sb.append(rem2)

    for r in sel:
        mk = res.get(r["id"])
        if mk is not None: mk = L.tight(mk)
        e = eye.get(r["id"]); c = v1.get(r["id"])
        style = None
        if e == "bar" or (r["unit"] == "f" and c == "u"): style = "flat"
        if e == "hook" or (r["unit"] == "f" and c == "w"): style = "hook" if style is None else "both"
        add("gallows", mk, id=r["id"], unit=r["unit"], hand=r["hand"], page=r["page"], line=r["line"], op=r["op"],
            eye=e, v101=c, style=style)
    log("gallows decomposed")

    NL = null_letters(); log("null letters", len(NL))
    for q in NL: add("null", L.tight(q["mask"]), script=q["script"], ch=q["ch"], cp=q["cp"])

    al = json.load(open(L.BASE / "results30/work/aligned.json"))["records"]
    rng = np.random.default_rng(SEED_D)
    cores = {}
    for u in ("d", "o"):
        rs = [r for r in al if r["unit"] == u and r["op"] == "1:1"]
        idx = rng.choice(len(rs), size=min(3 * N_COMP, len(rs)), replace=False)
        with Pool(12) as p: cm = p.map(aligned_job, [rs[i] for i in idx], chunksize=8)
        good = []
        for mk in cm:
            if mk is None: continue
            n, lab, st, _ = cv2.connectedComponentsWithStats(mk.astype(np.uint8), 8)
            if n != 2: continue                    # one clean component only (no neighbour pieces)
            t = L.tight(mk, 0)
            if not (0.5 * XH <= t.shape[0] <= 1.6 * XH and 0.4 * XH <= t.shape[1] <= 1.6 * XH): continue
            good.append(t)
            if len(good) >= N_COMP: break
        cores[u] = good
        log("cores", u, len(good))
    rng = np.random.default_rng(SEED_COMP)
    for u in ("d", "o"):
        for i, core in enumerate(cores[u]):
            kind = "bar" if i % 2 == 0 else "hook"
            mk = L.tight(composite(core, rng, kind))
            add("synthetic_" + u, mk, core=u, kind=kind)
        for i, core in enumerate(cores[u][:60]):      # the core alone, for reference (not a test)
            items.append(dict(group="core_" + u, status="core", status_staff_only="core", n_stems=0))
            masks.append(L.tight(core)); rems.append(L.tight(core)); rems_sb.append(L.tight(core))
    for q in f66r_marks(): add("f66r_column", L.tight(q["mask"]), id=q["id"], desc=q["desc"])
    # exploratory add-on (coordinator request after the prereg merged): the f57v ring-3 sequence, all 4 repeats
    for q in json.load(open(L.BASE / "results26/f57v_symbols/positions.json"))["positions"]:
        c = L.EF.crop_from_record(dict(kind="ring", key=q["id"]))
        mk = L.to_bool(L.EF.clean_patch(c)) if c is not None and c.max() > 0 else None
        add("f57v_ring", L.tight(mk) if mk is not None and mk.sum() >= 20 else None, id=q["id"], code=q["code"],
            repeat=q["repeat"], seq_index=q["seq_index"])
    log("all decomposed", len(items))

    # store variable-size masks as one packed blob
    def pack(lst):
        shapes = np.array([(a.shape if a is not None else (0, 0)) for a in lst], np.int32)
        flat = np.concatenate([a.ravel() for a in lst if a is not None]).astype(np.uint8) if any(a is not None for a in lst) else np.zeros(0, np.uint8)
        return shapes, np.packbits(flat)
    s1, b1 = pack(masks); s2, b2 = pack(rems); s3, b3 = pack(rems_sb)
    np.savez_compressed(L.OUT / "remainders.npz", ms=s1, mb=b1, rs=s2, rb=b2, ss=s3, sb=b3)
    from collections import Counter
    summ = Counter((it["group"], it.get("unit", it.get("core", "")), it["status"]) for it in items)
    json.dump(dict(note="one record per shape, in the order of results61/remainders.npz; status ok/no_stem/empty/no_ink",
                   counts={"|".join(k): v for k, v in sorted(summ.items())}, items=items),
              open(L.OUT / "crops_meta.json", "w"), indent=0)
    for k, v in sorted(summ.items()): print(k, v)
    log("done")


if __name__ == "__main__":
    main()
