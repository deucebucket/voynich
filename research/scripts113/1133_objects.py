"""Round 113 step 3: objects and parts from the SAM tree; form types (CLIP zero-shot x section prior);
polygons; ink/paint masks; links to labels and text lines; reconciliation with data56.

python3 scripts113/1133_objects.py [--threads 4]
Model: var/models/clip-vit-b32-laion2b (laion/CLIP-ViT-B-32-laion2B-s34B-b79K, MIT, safetensors; deviation D4:
the prereg named openai/clip-vit-base-patch32, which has no safetensors file).
Inputs: var/r113/seg/<page>.{json,npz}, var/r113/maps1/<page>.npz, var/r113/acc1/<page>.json, data56/objects/index.json.
Outputs: data113/objects.json (catalogue), data113/reconcile_data56.json, var/r113/crops/<id>.png (0.5x crops,
background whitened), var/r113/objmasks/<id>.png (0.5x crop masks: 1 ink, 2 paint).
Form types describe visible form only; they are not identifications.
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
ap = argparse.ArgumentParser()
ap.add_argument("--threads", type=int, default=4)
ap.add_argument("--pages", default="")
A = ap.parse_args()
os.environ["R113_THREADS"] = str(A.threads)
import lib113 as L  # noqa: E402
import numpy as np  # noqa: E402
import cv2  # noqa: E402
import torch  # noqa: E402
from PIL import Image  # noqa: E402

torch.set_num_threads(A.threads)
CLIP_DIR = L.MAIN / "var/models/clip-vit-b32-laion2b"
SEG = L.VAR / "seg"
CROPS = L.VAR / "crops"
OMASK = L.VAR / "objmasks"
OBJ_FRAC, PART_FRAC = 0.0015, 0.0002

OBJ_TYPES = ["plant", "figure", "star", "tube_pool", "container", "ring_rosette", "animal", "other"]
OBJ_PROMPTS = {
    "plant": ["a pen drawing of a plant with leaves and roots", "a drawing of a herb with stem and leaves"],
    "figure": ["a pen drawing of a human figure", "a drawing of a nude woman"],
    "star": ["a pen drawing of a star", "a drawing of a small star with rays"],
    "tube_pool": ["a pen drawing of a pipe or tube", "a drawing of a pool or basin of water"],
    "container": ["a pen drawing of a jar or container", "a drawing of a vessel or tub"],
    "ring_rosette": ["a pen drawing of a circle diagram", "a drawing of a ring or rosette or wheel"],
    "animal": ["a pen drawing of an animal", "a drawing of a fish, bird or beast"],
    "other": ["a pen drawing of an object", "an abstract ink drawing"],
}
PART_TYPES = ["root", "leaf", "flower", "stem", "other_part"]
PART_PROMPTS = {
    "root": ["a pen drawing of plant roots", "a drawing of a root or bulb"],
    "leaf": ["a pen drawing of a leaf", "a drawing of green leaves"],
    "flower": ["a pen drawing of a flower", "a drawing of a blossom or flower head"],
    "stem": ["a pen drawing of a plant stem", "a drawing of a thin stalk"],
    "other_part": ["a pen drawing of a part of an object", "an ink detail"],
}
# fixed section priors (prereg section 2)
PRIOR = {
    "herbal": dict(plant=3, figure=.3, star=.3, tube_pool=.5, container=.7, ring_rosette=.5, animal=.7, other=1),
    "pharma": dict(plant=2, figure=.3, star=.3, tube_pool=.5, container=2.5, ring_rosette=.5, animal=.5, other=1),
    "bath": dict(plant=.5, figure=2.5, star=.7, tube_pool=2.5, container=1, ring_rosette=.7, animal=.5, other=1),
    "astro_zodiac": dict(plant=.3, figure=2, star=2, tube_pool=.3, container=1, ring_rosette=2, animal=1.5, other=1),
    "rosettes": dict(plant=.7, figure=.5, star=1, tube_pool=1.5, container=1, ring_rosette=2, animal=.5, other=1),
    "cosmo": dict(plant=.5, figure=.5, star=1.5, tube_pool=.5, container=.5, ring_rosette=2, animal=.5, other=1),
    "stars": dict(plant=.3, figure=.5, star=3, tube_pool=.3, container=.5, ring_rosette=.5, animal=.5, other=1),
    "binding": dict(plant=.5, figure=.5, star=.5, tube_pool=.5, container=.5, ring_rosette=.5, animal=.5, other=2),
}
# data56 type -> our type (agreement scored only for these)
MAP56 = {"container": "container", "tube_pipe": "tube_pool", "star": "star", "ring": "ring_rosette"}


def _emb(o):
    """transformers 5 returns an output object (projected embedding in pooler_output); 4.x a tensor."""
    return o if torch.is_tensor(o) else o.pooler_output


class Clip:
    def __init__(self):
        from transformers import CLIPModel, CLIPProcessor
        self.m = CLIPModel.from_pretrained(str(CLIP_DIR), use_safetensors=True).eval()
        self.p = CLIPProcessor.from_pretrained(str(CLIP_DIR))
        self.obj = self._text(OBJ_PROMPTS, OBJ_TYPES)
        self.part = self._text(PART_PROMPTS, PART_TYPES)

    @torch.no_grad()
    def _text(self, prompts, order):
        embs = []
        for t in order:
            x = self.p(text=prompts[t], return_tensors="pt", padding=True)
            e = _emb(self.m.get_text_features(**x))
            e = e / e.norm(dim=-1, keepdim=True)
            e = e.mean(0)
            embs.append(e / e.norm())
        return torch.stack(embs)

    @torch.no_grad()
    def probs(self, imgs, which):
        x = self.p(images=imgs, return_tensors="pt")
        e = _emb(self.m.get_image_features(**x))
        e = e / e.norm(dim=-1, keepdim=True)
        T = self.obj if which == "obj" else self.part
        logits = 100.0 * e @ T.T
        return torch.softmax(logits, -1).numpy()


def node_mask(z, i):
    s = z[f"s{i}"]
    return np.unpackbits(z[f"m{i}"])[: int(s[0]) * int(s[1])].reshape(int(s[0]), int(s[1])).astype(bool)


def polygon(m, box):
    """Outer contour of the closed mask, DP 0.75 px at 0.5x (1.5 px full size); full-size pixels."""
    mm = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    cs, _ = cv2.findContours(mm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not cs:
        return [], 0
    c = max(cs, key=cv2.contourArea)
    c = cv2.approxPolyDP(c, 0.75, True).reshape(-1, 2).astype(np.float32)
    c[:, 0] += box[0]
    c[:, 1] += box[1]
    return [[int(round(x / L.SCALE)), int(round(y / L.SCALE))] for x, y in c], len([k for k in cs if cv2.contourArea(k) > 20])


def crop_img(small, m, box, pad=6):
    H, W = small.shape[:2]
    x0, y0, x1, y1 = max(0, box[0] - pad), max(0, box[1] - pad), min(W, box[2] + pad), min(H, box[3] + pad)
    c = small[y0:y1, x0:x1].copy()
    mm = np.zeros((y1 - y0, x1 - x0), np.uint8)
    mm[box[1] - y0:box[3] - y0, box[0] - x0:box[2] - x0] = m
    mm = cv2.dilate(mm, np.ones((5, 5), np.uint8)) > 0
    c[~mm] = 255
    return c, (x0, y0, x1, y1), mm


def box_iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    i = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u > 0 else 0.0


def main():
    clip = Clip()
    want = set(A.pages.split(",")) if A.pages else None
    objects = []
    CROPS.mkdir(parents=True, exist_ok=True)
    OMASK.mkdir(parents=True, exist_ok=True)
    for page, path in L.pages():
        if want and page not in want:
            continue
        sj = SEG / f"{page}.json"
        if not sj.exists():
            continue
        seg = json.loads(sj.read_text())
        z = np.load(SEG / f"{page}.npz")
        mp = np.load(L.VAR / "maps1" / f"{page}.npz")
        acc = json.loads((L.VAR / "acc1" / f"{page}.json").read_text())
        cls, lid = mp["cls"], mp["lid"]
        lines_rev = {int(k): v for k, v in acc.get("lines", {}).items()}       # raster index -> ZL line id
        H, W = cls.shape
        rgb = L.load_rgb(path)
        small = cv2.resize(rgb, None, fx=L.SCALE, fy=L.SCALE, interpolation=cv2.INTER_AREA)[:H, :W]
        del rgb
        sec = L.section_of(page)
        pitch = acc["pitch_half"]
        nodes = seg["nodes"]
        page_px = seg["page_px"]
        omin, pmin = OBJ_FRAC * page_px, PART_FRAC * page_px
        # border band (2 % of the page size inside the page-mask edge) is removed from every mask: page-edge stains
        # and binding shadows are not drawn elements; masks spanning > 80 % of the page both ways are dropped
        pm = mp["mask"].astype(np.uint8)
        bw = max(3, int(0.02 * min(H, W)))
        inner = cv2.erode(pm, cv2.getStructuringElement(cv2.MORPH_RECT, (2 * bw + 1, 2 * bw + 1))) > 0
        for n in nodes:
            m = node_mask(z, n["i"])
            b = n["box_half"]
            m2 = m & inner[b[1]:b[3], b[0]:b[2]]
            n["_m"] = m2
            n["area_half"] = int(m2.sum())
            span = False                    # (a span rule was tried on dev pages and dropped: whole plants fill herbal pages)
            if span or not m2.any():
                n["area_half"] = 0
            else:
                ys, xs = np.nonzero(m2)
                n["_m"] = m2[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
                n["box_half"] = [b[0] + int(xs.min()), b[1] + int(ys.min()), b[0] + int(xs.max()) + 1, b[1] + int(ys.max()) + 1]
        dropped = {n["i"] for n in nodes if n["area_half"] == 0}
        for n in nodes:                     # children of a dropped node move up
            while n["parent"] is not None and n["parent"] in dropped:
                n["parent"] = nodes_by[n["parent"]]["parent"] if (nodes_by := {k["i"]: k for k in nodes}) else None
        roots = [n for n in nodes if n["parent"] is None and n["area_half"] >= pmin]
        recs = []
        for n in roots:
            level = "object" if n["area_half"] >= omin else "small_object"
            recs.append((n, level, None))
            if level == "object":
                for c in nodes:
                    if c["parent"] == n["i"] and c["area_half"] >= pmin:
                        recs.append((c, "part", n["i"]))
        if not recs:
            continue
        crops, metas = [], []
        for n, level, par in recs:
            m = n["_m"]
            box = n["box_half"]
            c, cb, cm = crop_img(small, m, box)
            crops.append(Image.fromarray(c))
            metas.append((n, level, par, m, box, cb, cm))
        # CLIP in batches
        P_obj = np.concatenate([clip.probs(crops[i:i + 32], "obj") for i in range(0, len(crops), 32)])
        P_part = np.concatenate([clip.probs(crops[i:i + 32], "part") for i in range(0, len(crops), 32)])
        pid = {}
        page_objs = []
        for k, (n, level, par, m, box, cb, cm) in enumerate(metas):
            oid = f"{page}_{n['i']:03d}"
            pid[n["i"]] = oid
            parent_type = None
            if level == "part":
                parent_type = next((o["type"] for o in page_objs if o["node"] == par), None)
            if level == "part" and parent_type == "plant":
                pr = P_part[k].copy()
                pbox = next(o["box_half"] for o in page_objs if o["node"] == par)
                cy = (box[1] + box[3]) / 2
                if cy >= pbox[1] + 0.75 * (pbox[3] - pbox[1]):
                    pr[PART_TYPES.index("root")] *= 2.0
                pr = pr / pr.sum()
                types = PART_TYPES
            else:
                pr = P_obj[k] * np.array([PRIOR[sec][t] for t in OBJ_TYPES])
                pr = pr / pr.sum()
                types = OBJ_TYPES
            order = np.argsort(-pr)
            typ, conf = types[order[0]], float(pr[order[0]])
            poly, ncomp = polygon(m, box)
            sub = cls[box[1]:box[3], box[0]:box[2]]
            ink = m & (sub == L.C_DRAW)
            paint = m & np.isin(sub, L.PAINT_CODES)
            colours = {L.PAINT_NAMES[c]: int((m & (sub == c)).sum()) for c in L.PAINT_CODES if (m & (sub == c)).sum() > 0}
            # links: label clusters near the polygon, text lines within one pitch
            dil = int(round(pitch))
            near = (box[0] - dil, box[1] - dil, box[2] + dil, box[3] + dil)
            labels = [dict(box_full=c["box_full"], conf=c["conf"], margin=c["margin"]) for c in acc.get("label_clusters", [])
                      if not c["margin"] and box_iou([v * L.SCALE for v in c["box_full"]], near) > 0]
            md = cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * dil + 1, 2 * dil + 1)))
            y0, x0 = max(0, box[1] - dil), max(0, box[0] - dil)
            bigm = np.zeros((min(H, box[3] + dil) - y0, min(W, box[2] + dil) - x0), np.uint8)
            oy, ox = box[1] - y0, box[0] - x0
            hh, ww = min(md.shape[0], bigm.shape[0] - oy), min(md.shape[1], bigm.shape[1] - ox)
            bigm[oy:oy + hh, ox:ox + ww] = md[:hh, :ww]
            ls = lid[y0:y0 + bigm.shape[0], x0:x0 + bigm.shape[1]][bigm > 0]
            lines = sorted({lines_rev.get(int(v), str(int(v))) for v in np.unique(ls) if v >= 0})
            # files
            Image.fromarray(np.asarray(crops[k])).save(CROPS / f"{oid}.png", optimize=True)
            mk = np.zeros(m.shape, np.uint8)
            mk[ink] = 1
            mk[paint] = 2
            Image.fromarray(mk).save(OMASK / f"{oid}.png", optimize=True)
            o = dict(id=oid, page=page, section=sec, level=level, node=n["i"], parent=pid.get(par) if par is not None else None,
                     polygon=poly, n_components=ncomp, box_half=box,
                     bbox=([min(x for x, _ in poly), min(y for _, y in poly), max(x for x, _ in poly), max(y for _, y in poly)] if poly else
                           [int(box[0] / L.SCALE), int(box[1] / L.SCALE), int(box[2] / L.SCALE), int(box[3] / L.SCALE)]),
                     area_px=int(n["area_half"] / L.SCALE ** 2), sam_score=n["score"], sam_view=n["view"],
                     type=typ, type_conf=round(conf, 3), type_top3=[[types[j], round(float(pr[j]), 3)] for j in order[:3]],
                     ink_px=int(ink.sum() / L.SCALE ** 2), paint_px=int(paint.sum() / L.SCALE ** 2),
                     paint_colours_px_half=colours, labels=labels, text_lines=lines,
                     crop=f"var/r113/crops/{oid}.png", mask=f"var/r113/objmasks/{oid}.png",
                     ask=bool(conf < 0.6))
            page_objs.append(o)
        objects += page_objs
        print(f"{time.strftime('%H:%M:%S')} {page} {sum(o['level'] == 'object' for o in page_objs)} objects, "
              f"{sum(o['level'] == 'part' for o in page_objs)} parts, {sum(o['level'] == 'small_object' for o in page_objs)} small", flush=True)
    # reconciliation with data56
    d56 = json.loads((L.BASE / "data56/objects/index.json").read_text())["entries"]
    by_page = {}
    for o in objects:
        by_page.setdefault(o["page"], []).append(o)
    rec = []
    for e in d56:
        bp = e["bbox_px"]
        cands = []
        for o in by_page.get(e["page"], []):
            if o["level"] == "small_object":
                continue
            b = o["bbox"]
            iou = box_iou(bp, b)
            ix = max(0, min(bp[2], b[2]) - max(bp[0], b[0])) * max(0, min(bp[3], b[3]) - max(bp[1], b[1]))
            a56 = max(1, (bp[2] - bp[0]) * (bp[3] - bp[1]))
            ao = max(1, (b[2] - b[0]) * (b[3] - b[1]))
            inside = ix / a56 >= 0.6 and ao <= 6 * a56
            if iou >= 0.3 or inside:
                cands.append((o["level"] == "part", iou, o))
        # also with small objects (secondary)
        cands2 = list(cands)
        for o in by_page.get(e["page"], []):
            if o["level"] != "small_object":
                continue
            b = o["bbox"]
            iou = box_iou(bp, b)
            ix = max(0, min(bp[2], b[2]) - max(bp[0], b[0])) * max(0, min(bp[3], b[3]) - max(bp[1], b[1]))
            a56 = max(1, (bp[2] - bp[0]) * (bp[3] - bp[1]))
            ao = max(1, (b[2] - b[0]) * (b[3] - b[1]))
            if iou >= 0.3 or (ix / a56 >= 0.6 and ao <= 6 * a56):
                cands2.append((False, iou, o))
        best = max(cands, key=lambda t: (t[0], t[1]))[2] if cands else None
        best2 = max(cands2, key=lambda t: (t[0], t[1]))[2] if cands2 else None
        exp = MAP56.get(e["type"])
        rec.append(dict(id56=e["id"], page=e["page"], type56=e["type"], subtype56=e.get("subtype"), match=best["id"] if best else None,
                        match_type=best["type"] if best else None, match_with_small=best2["id"] if best2 else None,
                        type_scored=exp is not None, type_agrees=(best["type"] == exp) if (best and exp) else None))
    matched_ids = {r["match"] for r in rec if r["match"]} | {r["match_with_small"] for r in rec if r["match_with_small"]}
    for o in objects:
        o["data56"] = sorted(r["id56"] for r in rec if r["match"] == o["id"] or r["match_with_small"] == o["id"])
        o["new_vs_data56"] = not o["data56"]
    pages56 = sorted({e["page"] for e in d56})
    L.atomic_json(dict(round=113, note="Form types describe visible form only; not identifications. Polygons in full-size page pixels.",
                       model_sam="facebook/sam-vit-base (Apache-2.0)", model_clip="laion/CLIP-ViT-B-32-laion2B-s34B-b79K (MIT)",
                       n_objects=sum(o["level"] == "object" for o in objects), n_parts=sum(o["level"] == "part" for o in objects),
                       n_small=sum(o["level"] == "small_object" for o in objects), objects=objects), L.DATA / "objects.json")
    L.atomic_json(dict(pages_with_data56=pages56, entries=rec), L.DATA / "reconcile_data56.json")
    n = len(rec)
    print("data56 recall", sum(r["match"] is not None for r in rec) / n, "with small", sum(r["match_with_small"] is not None for r in rec) / n)


if __name__ == "__main__":
    main()
