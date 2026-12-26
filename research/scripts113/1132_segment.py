"""Round 113 step 2: drawn-object segmentation with Segment Anything (ViT-B), prompted from the ink/paint map.

python3 scripts113/1132_segment.py [--pages ...] [--threads 4]
Model: var/models/sam-vit-base (facebook/sam-vit-base, Apache-2.0, safetensors, via transformers; CPU).
Prompts: one positive point per 32x32 cell (0.5x frame = 64 px full size) holding >= 20 % drawing mask
(pass-1 drawing ink + paint, closed 5 px). Two scales (deviation D3): tiles of 1024 px in the 0.5x frame
(25 % overlap) and one whole-page view at 1024 px long side, so whole plants that exceed a tile also get masks.
Masks kept at predicted IoU >= 0.80 and stability >= 0.85, cut to the drawing mask dilated 4 px, text removed,
deduplicated at IoU >= 0.7, and arranged in a containment tree (>= 85 % inside -> part).
Output: var/r113/seg/<page>.json + var/r113/seg/<page>.npz (one packed mask per kept node, 0.5x crop).
"""
import argparse
import json
import os
import sys
import time
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
ap = argparse.ArgumentParser()
ap.add_argument("--pages", default="")
ap.add_argument("--threads", type=int, default=4)
A = ap.parse_args()
os.environ["R113_THREADS"] = str(A.threads)
import lib113 as L  # noqa: E402
import numpy as np  # noqa: E402
import cv2  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

torch.set_num_threads(A.threads)
MODEL_DIR = L.MAIN / "var/models/sam-vit-base"
OUT = L.VAR / "seg"
TILE, STEP, CELL = 1024, 768, 64          # D3: 64 px cells at 0.5x (prereg: 32), see fps cap below
MAX_TILE_PTS, MAX_PAGE_PTS = 64, 96
IOU_T, STAB_T, DEDUP_T, PART_T = 0.80, 0.85, 0.70, 0.85
OBJ_FRAC, PART_FRAC = 0.0015, 0.0002


def load_model():
    from transformers import SamModel, SamProcessor
    m = SamModel.from_pretrained(str(MODEL_DIR), use_safetensors=True).eval()
    p = SamProcessor.from_pretrained(str(MODEL_DIR))
    return m, p


def fps(pts, k, seed=113):
    """Farthest-point subsample to at most k prompts (spread over the drawing)."""
    if len(pts) <= k:
        return pts
    P = np.asarray(pts, np.float32)
    rng = np.random.default_rng(seed)
    idx = [int(rng.integers(len(P)))]
    d = np.hypot(*(P - P[idx[0]]).T)
    for _ in range(k - 1):
        j = int(np.argmax(d))
        idx.append(j)
        d = np.minimum(d, np.hypot(*(P - P[j]).T))
    return [pts[i] for i in idx]


def prompts(draw, x0, y0, w, h, scale=1.0):
    """Cell centres (in the view's pixel frame) whose cell is >= 20 % drawing mask."""
    pts = []
    sub = draw[y0:y0 + h, x0:x0 + w]
    c = max(4, int(round(CELL * scale)))
    for yy in range(0, sub.shape[0] - c // 2, c):
        for xx in range(0, sub.shape[1] - c // 2, c):
            cell = sub[yy:yy + c, xx:xx + c]
            if cell.mean() >= 0.2:
                ys, xs = np.nonzero(cell)
                k = len(xs) // 2
                pts.append(((xx + xs[k]) / scale, (yy + ys[k]) / scale))     # a drawing pixel inside the cell
    return pts


@torch.no_grad()
def run_view(model, proc, img, pts):
    """img: HxWx3 uint8 with max side <= 1024. pts: (x, y) in img pixels.
    -> list of (box (x0,y0,x1,y1) in img px, crop mask bool, iou, stab), near-duplicates (IoU >= 0.9 at 256 px) dropped."""
    H, W = img.shape[:2]
    pad = np.full((TILE, TILE, 3), 235, np.uint8)
    pad[:H, :W] = img
    inp = proc(images=pad, return_tensors="pt")
    emb = model.get_image_embeddings(inp["pixel_values"])
    cand = []
    for i in range(0, len(pts), 32):
        chunk = pts[i:i + 32]
        ip = torch.tensor([[[[float(x), float(y)]] for x, y in chunk]], dtype=torch.float32)
        il = torch.ones((1, len(chunk), 1), dtype=torch.long)
        o = model(image_embeddings=emb, input_points=ip, input_labels=il, multimask_output=True)
        lg = o.pred_masks[0]
        iou = o.iou_scores[0]
        hi = (lg > 1.0).flatten(2).sum(-1).float()
        lo = (lg > -1.0).flatten(2).sum(-1).float()
        stab = hi / lo.clamp(min=1)
        keep = (iou >= IOU_T) & (stab >= STAB_T) & (hi > 0)
        for a, b in keep.nonzero().tolist():
            cand.append((float(iou[a, b] * stab[a, b]), float(iou[a, b]), float(stab[a, b]), lg[a, b].clone()))
    cand.sort(key=lambda t: -t[0])
    kept = []
    for sc, iu, sb, l in cand:
        m = (l > 0)
        dup = False
        for _, _, _, km, _ in kept:
            i = (m & km).sum().item()
            if i and i / ((m | km).sum().item()) >= 0.9:
                dup = True
                break
        if not dup:
            kept.append((sc, iu, sb, m, l))
    out = []
    f = TILE / 256.0
    lim_x, lim_y = W / f, H / f
    for sc, iu, sb, m, l in kept:
        ys, xs = torch.nonzero(m, as_tuple=True)
        y0, y1 = max(0, int(ys.min()) - 1), min(256, int(ys.max()) + 2)
        x0, x1 = max(0, int(xs.min()) - 1), min(256, int(xs.max()) + 2)
        if x0 >= lim_x or y0 >= lim_y:
            continue
        sub = l[y0:y1, x0:x1][None, None]
        up = F.interpolate(sub, scale_factor=f, mode="bilinear", align_corners=False)[0, 0] > 0
        X0, Y0 = int(x0 * f), int(y0 * f)
        X1, Y1 = min(W, X0 + up.shape[1]), min(H, Y0 + up.shape[0])
        if X1 <= X0 or Y1 <= Y0:
            continue
        out.append(((X0, Y0, X1, Y1), up[:Y1 - Y0, :X1 - X0].numpy(), iu, sb))
    return out


def to_node(box, m, score, draw4, text, minpx):
    """box/m in page (0.5x) coordinates."""
    x0, y0, x1, y1 = box
    mm = m & draw4[y0:y1, x0:x1] & ~text[y0:y1, x0:x1]
    a = int(mm.sum())
    if a < minpx:
        return None
    ys, xs = np.nonzero(mm)
    bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    return dict(box=[int(x0 + bx0), int(y0 + by0), int(x0 + bx1), int(y0 + by1)], area=a, score=score,
                m=mm[by0:by1, bx0:bx1].copy())


def inter(a, b):
    x0, y0 = max(a["box"][0], b["box"][0]), max(a["box"][1], b["box"][1])
    x1, y1 = min(a["box"][2], b["box"][2]), min(a["box"][3], b["box"][3])
    if x1 <= x0 or y1 <= y0:
        return 0
    ma = a["m"][y0 - a["box"][1]:y1 - a["box"][1], x0 - a["box"][0]:x1 - a["box"][0]]
    mb = b["m"][y0 - b["box"][1]:y1 - b["box"][1], x0 - b["box"][0]:x1 - b["box"][0]]
    return int((ma & mb).sum())


def segment_page(model, proc, page, path):
    t0 = time.time()
    z = np.load(L.VAR / "maps1" / f"{page}.npz")
    cls = z["cls"]
    H, W = cls.shape
    rgb = L.load_rgb(path)
    small = cv2.resize(rgb, None, fx=L.SCALE, fy=L.SCALE, interpolation=cv2.INTER_AREA)[:H, :W]
    del rgb
    draw = np.isin(cls, (L.C_DRAW,) + L.PAINT_CODES).astype(np.uint8)
    draw = cv2.morphologyEx(draw, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    draw4 = cv2.dilate(draw, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) > 0
    text = np.isin(cls, (L.C_TEXT, L.C_LABEL, L.C_MARGIN))
    page_px = int(z["mask"].sum())
    minpx = max(30, int(PART_FRAC * page_px))
    nodes = []
    n_pts = 0
    if draw.mean() > 0.0005:
        # whole-page view
        s = TILE / max(H, W)
        view = cv2.resize(small, (int(W * s), int(H * s)), interpolation=cv2.INTER_AREA)
        dv = cv2.resize(draw, (view.shape[1], view.shape[0]), interpolation=cv2.INTER_NEAREST)
        pts = prompts(dv, 0, 0, view.shape[1], view.shape[0], 1.0)
        pts = fps(pts, MAX_PAGE_PTS)
        n_pts += len(pts)
        for (X0, Y0, X1, Y1), m, iou, st in run_view(model, proc, view, pts):
            bx = (int(X0 / s), int(Y0 / s), min(W, int(np.ceil(X1 / s))), min(H, int(np.ceil(Y1 / s))))
            if bx[2] <= bx[0] or bx[3] <= bx[1]:
                continue
            mf = cv2.resize(m.astype(np.uint8), (bx[2] - bx[0], bx[3] - bx[1]), interpolation=cv2.INTER_NEAREST) > 0
            nd = to_node(bx, mf, iou * st, draw4, text, minpx)
            if nd:
                nd["view"] = "page"
                nodes.append(nd)
        # tiles (D3): only where small drawn elements are common, or on wide composite images
        if not (L.section_of(page) in ("bath", "astro_zodiac", "rosettes", "cosmo", "pharma") or W > 1.3 * H):
            ys_, xs_ = [], []
        else:
            ys_, xs_ = None, None
        ys = (list(range(0, max(1, H - TILE + STEP), STEP)) if H > TILE else [0]) if ys_ is None else []
        xs = (list(range(0, max(1, W - TILE + STEP), STEP)) if W > TILE else [0]) if xs_ is None else []
        for ty in ys:
            for tx in xs:
                th, tw = min(TILE, H - ty), min(TILE, W - tx)
                if draw[ty:ty + th, tx:tx + tw].mean() < 0.002:
                    continue
                pts = fps(prompts(draw, tx, ty, tw, th, 1.0), MAX_TILE_PTS)
                if not pts:
                    continue
                n_pts += len(pts)
                for (X0, Y0, X1, Y1), m, iou, st in run_view(model, proc, small[ty:ty + th, tx:tx + tw], pts):
                    if m.sum() > 0.6 * th * tw:     # a mask over most of the tile is background, not an element
                        continue
                    nd = to_node((tx + X0, ty + Y0, tx + X1, ty + Y1), m, iou * st, draw4, text, minpx)
                    if nd:
                        nd["view"] = "tile"
                        nodes.append(nd)
    # dedupe (higher score wins)
    nodes.sort(key=lambda n: -n["score"])
    kept = []
    for n in nodes:
        dup = False
        for k in kept:
            i = inter(n, k)
            if i and i / (n["area"] + k["area"] - i) >= DEDUP_T:
                dup = True
                break
        if not dup:
            kept.append(n)
    # containment tree: parent = smallest node holding >= 85 % of it
    kept.sort(key=lambda n: -n["area"])
    for i, n in enumerate(kept):
        n["parent"] = None
        best = None
        for j in range(i):
            k = kept[j]
            if k["area"] <= n["area"]:
                continue
            if inter(n, k) >= PART_T * n["area"]:
                if best is None or k["area"] < kept[best]["area"]:
                    best = j
        n["parent"] = best
    recs = []
    for i, n in enumerate(kept):
        recs.append(dict(i=i, box_half=n["box"], area_half=n["area"], score=round(n["score"], 4), view=n["view"],
                         parent=n["parent"]))
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / f"{page}.npz", **{f"m{i}": np.packbits(n["m"], axis=None) for i, n in enumerate(kept)},
                        **{f"s{i}": np.array(n["m"].shape) for i, n in enumerate(kept)})
    L.atomic_json(dict(page=page, shape_half=[H, W], page_px=page_px, n_prompts=n_pts, n_raw=len(nodes), nodes=recs,
                       obj_min_half=int(OBJ_FRAC * page_px), part_min_half=minpx, seconds=round(time.time() - t0, 1)),
                  OUT / f"{page}.json")
    return len(nodes), len(kept), time.time() - t0


def main():
    model, proc = load_model()
    want = set(A.pages.split(",")) if A.pages else None
    for page, path in L.pages():
        if want and page not in want:
            continue
        if (OUT / f"{page}.json").exists() or not (L.VAR / "maps1" / f"{page}.npz").exists():
            continue
        try:
            nr, nk, s = segment_page(model, proc, page, path)
            print(f"{time.strftime('%H:%M:%S')} {page} ok raw {nr} kept {nk} {s:.0f}s", flush=True)
        except Exception:
            print(f"{time.strftime('%H:%M:%S')} {page} ERROR {traceback.format_exc()[-600:]}", flush=True)


if __name__ == "__main__":
    main()
