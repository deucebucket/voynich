"""Round 113 step 6: by-eye validation samples (prereg A2, S1, U3). Seed 113; dev pages f2r, f75r, f68r excluded.

python3 scripts113/1136_samples.py a2|s1|u3
Writes contact sheets to var/r113/eye/<which>/sheet_NN.jpg (what the blind passes see: no pipeline label) and the
key (pipeline labels, coordinates) to results113/eye_<which>_key.json. The passes never see the key.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib113 as L  # noqa: E402
import numpy as np  # noqa: E402
import cv2  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

SEED = 113
DEV = {"f2r", "f75r", "f68r"}
EYE = L.VAR / "eye"
try:
    FONT = ImageFont.truetype(next((p for p in ("/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") if __import__("os").path.exists(p)), "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf"), 18)
except Exception:
    FONT = ImageFont.load_default()


def small_img(path, shape):
    rgb = L.load_rgb(path)
    return cv2.resize(rgb, None, fx=L.SCALE, fy=L.SCALE, interpolation=cv2.INTER_AREA)[:shape[0], :shape[1]]


def sheet(tiles, cols, cell, path):
    rows = int(np.ceil(len(tiles) / cols))
    W, H = cell
    im = Image.new("RGB", (cols * W, rows * (H + 24)), (255, 255, 255))
    d = ImageDraw.Draw(im)
    for i, (num, t) in enumerate(tiles):
        r, c = divmod(i, cols)
        im.paste(Image.fromarray(t).resize((W, H)), (c * W, r * (H + 24) + 24))
        d.text((c * W + 4, r * (H + 24) + 2), f"#{num}", fill=(0, 0, 0), font=FONT)
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, quality=88)


def strat_pages(cands, n, rng):
    """n pages stratified by section, proportional, at least 1 per section present (2 when it has >= 2)."""
    by = {}
    for p in cands:
        by.setdefault(L.section_of(p), []).append(p)
    tot = sum(len(v) for v in by.values())
    alloc = {s: max(min(2, len(v)), int(round(n * len(v) / tot))) for s, v in by.items()}
    while sum(alloc.values()) > n:
        s = max(alloc, key=lambda k: alloc[k])
        alloc[s] -= 1
    while sum(alloc.values()) < n:
        s = max(by, key=lambda k: len(by[k]) - alloc[k])
        alloc[s] += 1
    out = []
    for s, v in sorted(by.items()):
        v = sorted(v)
        out += [v[i] for i in rng.choice(len(v), min(alloc[s], len(v)), replace=False)]
    return out


def a2():
    rng = np.random.default_rng(SEED)
    paths = dict(L.pages())
    cands = sorted(p for p in paths if p not in DEV and (L.DATA / "accounting" / f"{p}.json").exists())
    cands = [p for p in cands if json.loads((L.DATA / "accounting" / f"{p}.json").read_text())["marked_px"] > 2000]
    pages = strat_pages(cands, 40, rng)
    key, tiles = [], []
    num = 0
    for p in pages:
        z = np.load(L.VAR / "maps2" / f"{p}.npz")
        cls = z["cls"]
        acc = (cls > 0) & (cls != L.C_UNACC)
        ys, xs = np.nonzero(acc)
        sm = small_img(paths[p], cls.shape)
        H, W = cls.shape
        for i in rng.choice(len(xs), min(10, len(xs)), replace=False):
            y, x = int(ys[i]), int(xs[i])
            num += 1
            y0, x0 = min(max(0, y - 48), H - 96), min(max(0, x - 48), W - 96)
            t = sm[y0:y0 + 96, x0:x0 + 96].copy()
            t = cv2.resize(t, (192, 192), interpolation=cv2.INTER_NEAREST)
            cy, cx = (y - y0) * 2 + 1, (x - x0) * 2 + 1
            cv2.circle(t, (cx, cy), 9, (255, 0, 0), 2)          # ring around the pixel, the pixel itself left visible
            cv2.line(t, (cx - 20, cy), (cx - 12, cy), (255, 0, 0), 2)
            cv2.line(t, (cx + 12, cy), (cx + 20, cy), (255, 0, 0), 2)
            tiles.append((num, t))
            key.append(dict(num=num, page=p, section=L.section_of(p), x_half=x, y_half=y, pipeline=L.CLASS[int(cls[y, x])],
                            conf=round(int(z["conf"][y, x]) / 255, 3)))
    order = rng.permutation(len(tiles))                        # sheets mix pages
    tiles = [tiles[i] for i in order]
    for s in range(0, len(tiles), 20):
        sheet(tiles[s:s + 20], 5, (192, 192), EYE / "a2" / f"sheet_{s // 20 + 1:02d}.jpg")
    L.atomic_json(dict(pages=pages, items=key), L.RES / "eye_a2_key.json")
    print(len(key), "pixels on", len(pages), "pages ->", (len(tiles) + 19) // 20, "sheets")


def s1():
    rng = np.random.default_rng(SEED)
    objs = [o for o in json.loads((L.DATA / "objects.json").read_text())["objects"] if o["page"] not in DEV and o["level"] in ("object", "small_object")]
    matched = [o for o in objs if o["data56"] and o["level"] == "object"]
    new = [o for o in objs if not o["data56"] and not o["ask"] and o["level"] == "object"]
    low = [o for o in objs if o["ask"]]
    pick = []
    for pool, k, tag in ((matched, 50, "data56_matched"), (new, 70, "new"), (low, 30, "low_conf")):
        sel = [pool[i] for i in rng.choice(len(pool), min(k, len(pool)), replace=False)] if pool else []
        pick += [(o, tag) for o in sel]
    paths = dict(L.pages())
    cache = {}
    tiles, key = [], []
    for num, (o, tag) in enumerate(pick, 1):
        p = o["page"]
        if p not in cache:
            cache.clear()
            z = np.load(L.VAR / "maps1" / f"{p}.npz")
            cache[p] = small_img(paths[p], z["cls"].shape)
        sm = cache[p]
        H, W = sm.shape[:2]
        x0, y0, x1, y1 = o["box_half"]
        mx, my = int(0.15 * (x1 - x0)) + 10, int(0.15 * (y1 - y0)) + 10
        X0, Y0, X1, Y1 = max(0, x0 - mx), max(0, y0 - my), min(W, x1 + mx), min(H, y1 + my)
        t = sm[Y0:Y1, X0:X1].copy()
        s = 300.0 / max(t.shape[:2])
        t = cv2.resize(t, (max(1, int(t.shape[1] * s)), max(1, int(t.shape[0] * s))), interpolation=cv2.INTER_AREA)
        pts = ((np.asarray(o["polygon"], np.float32) * L.SCALE - [X0, Y0]) * s).round().astype(np.int32)
        if len(pts) >= 2:
            cv2.polylines(t, [pts.reshape(-1, 1, 2)], True, (0, 200, 255), 2)
        pad = np.full((300, 300, 3), 255, np.uint8)
        pad[:t.shape[0], :t.shape[1]] = t
        tiles.append((num, pad))
        key.append(dict(num=num, id=o["id"], page=p, stratum=tag, pipeline_type=o["type"], conf=o["type_conf"], level=o["level"], data56=o["data56"]))
    order = rng.permutation(len(tiles))
    tiles = [tiles[i] for i in order]
    for s_ in range(0, len(tiles), 6):
        sheet(tiles[s_:s_ + 6], 3, (300, 300), EYE / "s1" / f"sheet_{s_ // 6 + 1:02d}.jpg")
    L.atomic_json(dict(items=key), L.RES / "eye_s1_key.json")
    print(len(key), "objects ->", (len(tiles) + 5) // 6, "sheets")


def u3():
    rng = np.random.default_rng(SEED)
    pm = json.loads((L.BASE / "data24/paint_map.json").read_text())["pages"]
    paths = dict(L.pages())
    cands = sorted(p for p, v in pm.items() if v["paint_share_total"] >= 0.05 and p not in DEV and p in paths
                   and (L.VAR / "layers" / p / "inkonly.jpg").exists())
    pages = strat_pages(cands, 20, rng)
    tiles, key = [], []
    num = 0
    for p in pages:
        rgb = L.load_rgb(paths[p])
        ink = np.asarray(Image.open(L.VAR / "layers" / p / "inkonly.jpg").convert("RGB"))
        r = L.classify(rgb)
        H, W = rgb.shape[:2]
        pc = cv2.resize(np.isin(r["cls"], L.P24.PAINT).astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST)
        got, tries = 0, 0
        while got < 3 and tries < 300:
            tries += 1
            y, x = int(rng.integers(0, H - 512)), int(rng.integers(0, W - 512))
            if pc[y:y + 512, x:x + 512].mean() < 0.15:
                continue
            got += 1
            num += 1
            pair = np.concatenate([rgb[y:y + 512, x:x + 512], np.full((512, 16, 3), 255, np.uint8), ink[y:y + 512, x:x + 512]], 1)
            tiles.append((num, pair))
            key.append(dict(num=num, page=p, section=L.section_of(p), x=x, y=y))
    order = rng.permutation(len(tiles))
    tiles = [tiles[i] for i in order]
    for s in range(0, len(tiles), 3):
        sheet(tiles[s:s + 3], 1, (1040, 512), EYE / "u3" / f"sheet_{s // 3 + 1:02d}.jpg")
    L.atomic_json(dict(pages=pages, items=key), L.RES / "eye_u3_key.json")
    print(len(key), "crops on", len(pages), "pages")


if __name__ == "__main__":
    dict(a2=a2, s1=s1, u3=u3)[sys.argv[1]]()
