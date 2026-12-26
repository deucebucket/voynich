"""Book-wide text-row <-> ZL line mapping from the traced ink + an OCR signature (v2.6 addendum).

python3 -m tools.stroketrace.v2.zlmap --images DIR --traces DIR --out data96v2/line_zl/line_zl_map.v1.json
       [--pages ...] [--crnn var/round46/models_crnn/voy/best.pt] [--manifest results22/work/voynich_manifest.json]

Per page that has ZL paragraph lines (ZL3b-n.txt locus code ?P?):
1. Frame: the round-17 deskewed darkness map (results17/cache/dark/<page>.npz: d, theta, ty) when it exists;
   otherwise the same map is rebuilt with round 17's own code (scripts17/gallows17/pagegeom.build_darkness, not
   cached) at the deskew angle of the page's line geometry. Frame: x' = x cos t + y sin t, y' = -x sin t + y cos t + ty.
2. Rows from the traced ink: centreline points of the page's traced strokes (length <= 2.5 pitch; x-height-sized
   strokes weight 1, taller 0.25) -> y' profile (sigma pitch/8) -> peaks >= 0.6 pitch apart, prominence >= 6 %
   of the maximum. Pitch: median of the page's prior line geometry, else the profile autocorrelation (40-120 px).
   No count gating: drawing rows are allowed here and are rejected by the alignment.
3. OCR signature: each row is cut from the darkness map exactly like round 46 cut its line images
   (rows cy-1.3p..cy+0.6p, columns x0-0.8p..x1+0.8p, 255 - 1.5 d; recognizer input rows 0.3p..1.8p) and read
   by the round-46 CRNN (greedy CTC). CER(row, ZL line) = Levenshtein / len(ZL label) in round 46's unit alphabet.
4. Alignment: monotone DP of rows (top to bottom) against the page's ZL paragraph lines in transcription order;
   match cost = CER, skipping a row costs 0.75 (drawing / stray ink), skipping a ZL line costs 0.9.
5. Per mapped line: CER against ZL n-1, n, n+1 (the "+-1 signature"), margin = min(CER n+-1) - CER n,
   status "ok" (CER n < 0.6 and margin >= 0.1), "weak" (matched but not ok), and the round-17 manifest id of
   the same row (nearest manifest line within 0.4 pitch, same frame) with shift = ZL n - manifest id.
This is a geometry/identification aid; it makes no reading or meaning claim. The CRNN is round 46's and its CER
on held-out lines is in REPORT46; a row's text hypothesis is used only to tell neighbouring lines apart.
"""
import argparse
import json
import math
import os
import re
import sys
import time
from pathlib import Path

import numpy as np
from scipy.signal import find_peaks

BASE = Path(__file__).resolve().parents[3]
DATA = Path(os.environ.get("VOYNICH_ROOT", str(BASE)))       # git-ignored inputs (results17 cache, var/, ledger/sources)
SKIP_ROW, SKIP_ZL = 0.75, 0.9


def _imports():
    for p in (BASE / "scripts46", BASE / "scripts17", BASE / "scripts16"):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    import common46 as C46
    import crnn46 as N46
    C46.ZL = DATA / "ledger/sources/voynich_nu_transliterations/ZL3b-n.txt"
    return C46, N46


def zl_paragraph_lines(C46):
    zl = C46.raw_lines(C46.ZL)
    by = {}
    for lid, (locus, text) in zl.items():
        page, n = lid.split(".", 1)
        if len(locus) >= 2 and locus[1] == "P" and n.isdigit():
            by.setdefault(page, []).append((int(n), lid, C46.encode(text)[0]))
    return {p: sorted(v) for p, v in by.items()}


def frame_map(page, image_path, theta_hint):
    f = DATA / "results17" / "cache" / "dark" / f"{page}.npz"
    if f.exists():
        z = np.load(f)
        return z["d"], float(z["theta"]), float(z["ty"]), "results17 cache"
    from gallows17 import pagegeom as PG
    d, ty, th = PG.build_darkness(page, str(image_path), float(theta_hint), cache=False)
    return d, float(th), float(ty), "rebuilt with round-17 build_darkness"


def to_frame(xy, th, ty):
    c, s = math.cos(th), math.sin(th)
    return np.stack([xy[:, 0] * c + xy[:, 1] * s, -xy[:, 0] * s + xy[:, 1] * c + ty], 1)


def rows_from_ink(strokes, th, ty, pitch0=None):
    S = []
    for st in strokes:
        p = np.asarray(st["pts"], float)
        if len(p) < 2:
            continue
        S.append((to_frame(p, th, ty), float(np.sum(np.hypot(*np.diff(p, axis=0).T)))))
    if not S:
        return [], pitch0 or 70.0
    y0 = int(min(q[:, 1].min() for q, _ in S)) - 5; y1 = int(max(q[:, 1].max() for q, _ in S)) + 6
    bins = np.arange(y0, y1 + 1)

    def profile(pitch):
        Q, W = [], []
        for q, L in S:
            if pitch is not None and L > 2.5 * pitch:
                continue                                  # long strokes: drawings, rules
            ext = np.ptp(q[:, 1])
            Q.append(q); W.append(np.full(len(q), 1.0 if ext < 0.45 * (pitch or 70.0) else 0.25))
        Q = np.concatenate(Q) if Q else np.zeros((0, 2)); W = np.concatenate(W) if W else np.zeros(0)
        return Q, W, np.histogram(Q[:, 1], bins=bins, weights=W)[0] if len(Q) else np.zeros(len(bins) - 1)
    if pitch0 is None:
        _, _, h = profile(None)
        hs = np.convolve(h, np.ones(9) / 9, mode="same") - h.mean()
        ac = np.correlate(hs, hs, "full")[len(hs) - 1:]
        lo, hi = 40, min(120, len(ac) - 1)
        pitch0 = float(lo + np.argmax(ac[lo:hi])) if hi > lo else 70.0
    Q, w, h = profile(pitch0)
    if not len(Q):
        return [], pitch0
    sig = max(2.0, pitch0 / 8)
    ker = np.exp(-0.5 * (np.arange(-3 * sig, 3 * sig + 1) / sig) ** 2)
    h = np.convolve(h, ker / ker.sum(), mode="same")
    pk, _ = find_peaks(h, distance=max(1, int(0.6 * pitch0)), prominence=0.06 * h.max())
    rows = []
    for k in pk:
        cy = y0 + k + 0.5
        sel = np.abs(Q[:, 1] - cy) <= 0.35 * pitch0
        if sel.sum() < 15:
            continue
        xs = Q[sel, 0]
        rows.append(dict(cy=float(cy), x0=float(np.percentile(xs, 2)), x1=float(np.percentile(xs, 98)), n_pts=int(sel.sum())))
    for i, r in enumerate(rows):
        nb = [abs(rows[j]["cy"] - r["cy"]) for j in (i - 1, i + 1) if 0 <= j < len(rows)]
        nb = [d for d in nb if d < 1.6 * pitch0]
        r["pitch"] = float(min(nb)) if nb else pitch0
    return rows, pitch0


def read_row(d, r, model, l2c, N46, torch):
    from PIL import Image
    p = r["pitch"]
    r0, r1 = max(0, int(r["cy"] - 1.3 * p)), min(d.shape[0], int(r["cy"] + 0.6 * p))
    c0, c1 = max(0, int(r["x0"] - 0.8 * p)), min(d.shape[1], int(r["x1"] + 0.8 * p))
    if r1 - r0 < 10 or c1 - c0 < 10:
        return ""
    crop = 255 - np.clip(d[r0:r1, c0:c1].astype(np.float32) * 1.5, 0, 255).astype(np.uint8)
    im = Image.fromarray(crop)
    a = N46._to_input(im.crop((0, int(round(0.3 * p)), im.width, min(im.height, int(round(1.8 * p))))))
    with torch.no_grad():
        pr = model(torch.from_numpy(a)[None, None]).softmax(2)[0].numpy()
    return "".join(l2c[x] for x, *_ in N46.greedy(pr))


def align(cost, skip_row=SKIP_ROW, skip_zl=SKIP_ZL):
    m, n = cost.shape
    D = np.full((m + 1, n + 1), np.inf); D[0, 0] = 0
    B = np.zeros((m + 1, n + 1), np.int8)
    for i in range(m + 1):
        for j in range(n + 1):
            if i and j and D[i - 1, j - 1] + cost[i - 1, j - 1] < D[i, j]:
                D[i, j] = D[i - 1, j - 1] + cost[i - 1, j - 1]; B[i, j] = 1
            if i and D[i - 1, j] + skip_row < D[i, j]:
                D[i, j] = D[i - 1, j] + skip_row; B[i, j] = 2
            if j and D[i, j - 1] + skip_zl < D[i, j]:
                D[i, j] = D[i, j - 1] + skip_zl; B[i, j] = 3
    pairs, i, j = [], m, n
    while i or j:
        b = B[i, j]
        if b == 1:
            pairs.append((i - 1, j - 1)); i -= 1; j -= 1
        elif b == 2:
            i -= 1
        else:
            j -= 1
    return pairs[::-1], float(D[m, n])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", required=True); ap.add_argument("--traces", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--pages", nargs="*"); ap.add_argument("--crnn", default=str(DATA / "var/round46/models_crnn/voy/best.pt"))
    ap.add_argument("--manifest", default=str(DATA / "results22/work/voynich_manifest.json"))
    a = ap.parse_args(argv)
    import torch
    torch.set_num_threads(2)
    C46, N46 = _imports()
    model, alphabet = N46.load(a.crnn)
    l2c = {i + 1: c for i, c in enumerate(alphabet)}
    ZL = zl_paragraph_lines(C46)
    man = {}
    if Path(a.manifest).exists():
        for p in json.load(open(a.manifest)).get("pages", []):
            man[p["id"]] = p["lines"]
    imgs = {re.sub(r"^\d+-", "", f.stem): f for f in Path(a.images).iterdir() if f.suffix.lower() == ".jpg"}
    pages = a.pages or sorted(p for p in ZL if p in imgs)
    out = {}
    t0 = time.time()
    for page in pages:
        tf = Path(a.traces) / "pages" / f"{page}.json"
        if not tf.exists() or page not in imgs:
            out[page] = dict(status="skipped", reason="no traced page" if not tf.exists() else "no image"); continue
        doc = json.loads(tf.read_text())
        geo = doc["geometry"]
        d, th, ty, src = frame_map(page, imgs[page], geo.get("theta", 0.0))
        pitch0 = float(np.median([l["pitch"] for l in geo["lines"]])) if geo.get("lines") else None
        rows, pitch = rows_from_ink(doc["strokes"], th, ty, pitch0)
        zl = ZL[page]
        if not rows:
            out[page] = dict(status="no rows", frame=dict(theta=th, ty=ty, dark=src)); continue
        hyps = [read_row(d, r, model, l2c, N46, torch) for r in rows]
        lab = [z[2] for z in zl]
        cer = np.array([[C46.lev(h, z) / max(1, len(z)) for z in lab] for h in hyps])
        pairs, total = align(np.minimum(cer, 1.5))
        mrows = {}
        for i, j in pairs:
            sig = {k: (round(float(cer[i, j + k]), 3) if 0 <= j + k < len(lab) else None) for k in (-1, 0, 1)}
            nb = [v for k, v in sig.items() if k != 0 and v is not None]
            margin = round(min(nb) - sig[0], 3) if nb else None
            r17 = None
            if page in man and src == "results17 cache":
                ml = man[page]
                k = int(np.argmin([abs(l["cy"] - rows[i]["cy"]) for l in ml]))
                if abs(ml[k]["cy"] - rows[i]["cy"]) <= 0.4 * rows[i]["pitch"]:
                    r17 = str(ml[k]["id"]).split(":")[-1]
            n = zl[j][0]
            mrows[zl[j][1]] = dict(zl_line=n, row=i, cy=round(rows[i]["cy"], 1), x0=round(rows[i]["x0"], 1), x1=round(rows[i]["x1"], 1),
                                   pitch=round(rows[i]["pitch"], 1), cer=sig[0], cer_prev=sig[-1], cer_next=sig[1], margin=margin,
                                   status="ok" if (sig[0] < 0.6 and (margin is None or margin >= 0.1)) else "weak",
                                   r17_id=r17, r17_shift=(n - int(r17)) if (r17 and r17.isdigit()) else None,
                                   hyp=hyps[i])
        unmatched_rows = [dict(row=i, cy=round(r["cy"], 1), x0=round(r["x0"], 1), x1=round(r["x1"], 1), hyp=hyps[i])
                          for i, r in enumerate(rows) if i not in {p[0] for p in pairs}]
        shifts = [v["r17_shift"] for v in mrows.values() if v["r17_shift"] is not None and v["status"] == "ok"]
        out[page] = dict(status="mapped", frame=dict(theta=th, ty=ty, dark=src, note="x' = x cos t + y sin t; y' = -x sin t + y cos t + ty"),
                         n_zl=len(zl), n_rows=len(rows), n_mapped=len(mrows), n_ok=sum(v["status"] == "ok" for v in mrows.values()),
                         zl_unmapped=[z[1] for z in zl if z[1] not in mrows], rows_unmapped=unmatched_rows,
                         r17_shift_mode=(max(set(shifts), key=shifts.count) if shifts else None),
                         r17_shifted_lines=sum(1 for s in shifts if s != 0), lines=mrows)
        print(page, out[page]["n_zl"], out[page]["n_rows"], out[page]["n_ok"], "shift", out[page]["r17_shift_mode"],
              out[page]["r17_shifted_lines"], round(time.time() - t0), flush=True)
    res = dict(version="line_zl_map.v1", created=time.strftime("%Y-%m-%d"), method=__doc__.strip().split("\n\n")[0],
               params=dict(skip_row=SKIP_ROW, skip_zl=SKIP_ZL, ok_rule="CER n < 0.6 and margin >= 0.1", crnn="var/round46/models_crnn/voy/best.pt (round 46)",
                           traces=str(a.traces)),
               pages=out)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
