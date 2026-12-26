# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Held-out snippet selection for stroketrace v2 (preregistered procedure, see docs/stroketrace/V2_PLAN.md).

python3 -m tools.stroketrace.v2.heldout candidates --images DIR --meta data/eva_lines.jsonl --out CAND.json
python3 -m tools.stroketrace.v2.heldout sheet CAND.json --images DIR --cell H:COND --out SHEET.jpg [--n 24]

Candidates are text windows (W x H page px) drawn in a seeded order from every eligible page, centred on
a text line of the page's line geometry (only the `geometry` block of the round-96 page file is read:
round-17/22 line bands or automatic line detection; no traced stroke is read). The ink proxy is a plain
flattened-darkness Otsu mask, so the selection cannot favour places one tracer version handles well. Each candidate gets automatic condition proxies:
- paint: share of non-ink pixels in the window (+24 px margin) whose Lab chroma exceeds the page's
  vellum chroma by 12 units;
- drawings: share of the window's ink that belongs to components larger than 2.5 line heights in both
  directions (long, wide ink: drawing outlines, stems, vase rims);
- faded: median darkness of the window's ink pixels relative to the page's median ink darkness.
The proxies only order the candidates; the condition of each accepted snippet is confirmed by eye on the
original crop before tracing (rule in V2_PLAN.md).
"""
import argparse
import json
import re
from pathlib import Path

import numpy as np
import cv2
from PIL import Image

WIN_W, WIN_H = 240, 90
SEED = 20261122
# pages excluded from the held-out set
DEV_PAGES = {"f1r", "f4r", "f17r", "f26r", "f54r", "f57v", "f66r", "f78r", "f88r", "f103r"}   # v1 real GT + Owner cases
SYNTH_BG_PAGES = {"f2r", "f9v", "f13r", "f21r", "f25r", "f46r", "f49v", "f75r", "f107r"}       # synthetic backgrounds
SKIP_WORDS = ("cover", "flyleaf", "head", "tail", "fore-edge", "spine")


def page_meta(meta_path):
    pg = {}
    for line in open(meta_path):
        d = json.loads(line)
        pg.setdefault(d["page_id"], (d.get("hand"), d.get("section")))
    return pg


def page_maps(rgb):
    g = rgb.astype(np.float32).mean(2)
    small = cv2.resize(g, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
    bg = cv2.medianBlur(np.clip(small, 0, 255).astype(np.uint8), 31).astype(np.float32)
    bg = cv2.resize(bg, (g.shape[1], g.shape[0]), interpolation=cv2.INTER_LINEAR)
    dark = np.clip(1.0 - g / np.maximum(bg, 1.0), 0, 1)
    t, _ = cv2.threshold((dark * 255).astype(np.uint8), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    ink = dark * 255 > max(t, 40)
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    chroma = np.hypot(lab[..., 1] - 128, lab[..., 2] - 128)
    vell = float(np.median(chroma[~ink]))
    return dark, ink, chroma, vell


def line_centres(geo_dir, pid):
    f = Path(geo_dir) / f"{pid}.json"
    if not f.exists():
        return []
    g = json.loads(f.read_text())["geometry"]
    th, ty = float(g.get("theta", 0.0)), float(g.get("ty", 0.0))
    c, s_ = np.cos(th), np.sin(th)
    out = []
    for l in g["lines"]:
        # deskewed frame: x' = x c + y s, y' = -x s + y c + ty  ->  page y at page x for y' = cy
        out.append((float(l["cy"]), float(l["x0"]), float(l["x1"]), th, ty))
    return out


def candidates(images, meta, geo_dir, n_per_page=12):
    pg = page_meta(meta)
    rng = np.random.default_rng(SEED)
    out = []
    files = sorted(p for p in Path(images).iterdir() if p.suffix.lower() in (".jpg", ".png"))
    for f in files:
        m = re.match(r"\d+-(.+)\.\w+$", f.name)
        if not m or any(w in f.name for w in SKIP_WORDS):
            continue
        pid = m.group(1)
        if pid in DEV_PAGES or pid in SYNTH_BG_PAGES or pid not in pg or pg[pid][0] is None:
            continue
        rgb = np.asarray(Image.open(f).convert("RGB"))
        H, W = rgb.shape[:2]
        dark, ink, chroma, vell = page_maps(rgb)
        n, lab, st, _ = cv2.connectedComponentsWithStats(ink.astype(np.uint8), connectivity=8)
        big = np.zeros(n, bool)
        big[1:] = (st[1:, cv2.CC_STAT_WIDTH] > 2.5 * WIN_H) & (st[1:, cv2.CC_STAT_HEIGHT] > 2.5 * WIN_H)
        bigmask = big[lab]
        ink_med = float(np.median(dark[ink])) if ink.any() else 1.0
        lines = line_centres(geo_dir, pid)
        if not lines:
            continue
        tries = 0
        got = 0
        while got < n_per_page and tries < 400:
            tries += 1
            cy, lx0, lx1, th, ty = lines[int(rng.integers(0, len(lines)))]
            if lx1 - lx0 < WIN_W + 10:
                continue
            xp = float(rng.uniform(lx0 + WIN_W / 2, lx1 - WIN_W / 2))
            # exact inverse of x' = x c + y s, y' = -x s + y c + ty at (xp, cy)
            yq = cy - ty
            xc = xp * np.cos(th) - yq * np.sin(th)
            yc = xp * np.sin(th) + yq * np.cos(th)
            x0 = int(round(xc - WIN_W / 2)); y0 = int(round(yc - WIN_H / 2))
            if x0 < 5 or y0 < 5 or x0 + WIN_W > W - 5 or y0 + WIN_H > H - 5:
                continue
            win = ink[y0:y0 + WIN_H, x0:x0 + WIN_W]
            share = float(win.mean())
            if not (0.05 <= share <= 0.30):
                continue
            # text-like: ink spread over the window width (a word line, not a single blob)
            cols = win.any(0)
            if cols.mean() < 0.45:
                continue
            mg = 24
            ys, xs = slice(max(0, y0 - mg), y0 + WIN_H + mg), slice(max(0, x0 - mg), x0 + WIN_W + mg)
            nonink = ~ink[ys, xs]
            paint = float((chroma[ys, xs][nonink] > vell + 12).mean()) if nonink.any() else 0.0
            drawing = float(bigmask[y0:y0 + WIN_H, x0:x0 + WIN_W][win].mean()) if win.any() else 0.0
            faded = float(np.median(dark[y0:y0 + WIN_H, x0:x0 + WIN_W][win]) / max(ink_med, 1e-6)) if win.any() else 1.0
            if any(abs(o["box"][0] - x0) < WIN_W and abs(o["box"][1] - y0) < WIN_H for o in out[-got:] if got):
                continue
            out.append(dict(page=pid, image=f.name, hand=pg[pid][0], section=pg[pid][1], box=[x0, y0, x0 + WIN_W, y0 + WIN_H],
                            ink_share=round(share, 3), paint=round(paint, 3), drawing=round(drawing, 3), faded=round(faded, 3),
                            order=float(rng.random())))
            got += 1
        print(pid, got, flush=True)
    return out


def proxy_condition(c):
    if c["paint"] >= 0.15:
        return "paint"
    if c["drawing"] >= 0.25:
        return "drawings"
    if c["faded"] <= 0.80:
        return "faded"
    if c["paint"] < 0.03 and c["drawing"] < 0.05 and c["faded"] >= 0.9:
        return "clean"
    return "mixed"


def sheet(cands, images, cell, out, n=24, skip=0):
    hand, cond = cell.split(":")
    sel = [c for c in cands if str(c["hand"]) == hand and (proxy_condition(c) == cond or
           (cond == "nonclean" and proxy_condition(c) != "clean"))]
    sel.sort(key=lambda c: c["order"])
    sel = sel[skip:skip + n]
    tiles = []
    cache = {}
    for i, c in enumerate(sel):
        if c["image"] not in cache:
            cache = {c["image"]: np.asarray(Image.open(Path(images) / c["image"]).convert("RGB"))}
        x0, y0, x1, y1 = c["box"]
        im = cache[c["image"]][max(0, y0 - 30):y1 + 30, max(0, x0 - 30):x1 + 30].copy()
        im = cv2.cvtColor(im, cv2.COLOR_RGB2BGR)
        cv2.rectangle(im, (30, 30), (30 + x1 - x0, 30 + y1 - y0), (0, 200, 0), 1)
        im = cv2.resize(im, None, fx=1.2, fy=1.2)
        cv2.putText(im, f"{skip + i}:{c['page']} {c['section'][:5]} p{c['paint']} d{c['drawing']} f{c['faded']}", (4, 14),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 0, 0), 1)
        tiles.append(im)
    if not tiles:
        print("no candidates"); return sel
    h = max(t.shape[0] for t in tiles); w = max(t.shape[1] for t in tiles)
    tiles = [cv2.copyMakeBorder(t, 0, h - t.shape[0], 0, w - t.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255)) for t in tiles]
    rows = [np.hstack(tiles[i:i + 3] + [np.full_like(tiles[0], 255)] * (3 - len(tiles[i:i + 3]))) for i in range(0, len(tiles), 3)]
    cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])
    return sel


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd")
    ap.add_argument("cand", nargs="?")
    ap.add_argument("--images"); ap.add_argument("--meta"); ap.add_argument("--out"); ap.add_argument("--geo")
    ap.add_argument("--cell"); ap.add_argument("--n", type=int, default=24); ap.add_argument("--skip", type=int, default=0)
    a = ap.parse_args()
    if a.cmd == "candidates":
        Path(a.out).write_text(json.dumps(candidates(a.images, a.meta, a.geo)))
    elif a.cmd == "sheet":
        sheet(json.loads(Path(a.cand).read_text()), a.images, a.cell, a.out, a.n, a.skip)
