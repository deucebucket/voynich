"""Round 113 step 4: per-page unpainted layers at full size (prereg section 3), plus the page-accounting layer.

python3 scripts113/1134_layers.py unpaint [--pages ...] [--workers 2]   # ink-only, paint-only, per colour, hidden
python3 scripts113/1134_layers.py accounting [--pages ...]              # class-colour layer from var/r113/maps2
Outputs var/r113/layers/<page>/: inkonly.jpg, paintonly.jpg, paint_<colour>.png, hidden.png, accounting.png,
manifest.json (layer list for tools/stroketrace/filters.py) and data113/unpaint/<page>.json (stats).
"""
import argparse
import json
import sys
import time
import traceback
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib113 as L  # noqa: E402
import numpy as np  # noqa: E402
import cv2  # noqa: E402
from PIL import Image  # noqa: E402

OUT = L.VAR / "layers"
INFO = {
    "inkonly": ("Ink only (unpainted)", "Round 113: paint removed and the vellum colour restored under it (local vellum field plus vellum texture from a clean patch); ink kept from the v2 ink map, including ink under paint where the v2 U-Net finds it. Blue-grey hatching marks dense paint that may hide ink: nothing there is recovered, and no ink is drawn there that is not seen."),
    "paintonly": ("Paint only", "Round 113: the paint pixels on white, ink inside the paint filled with the local paint colour."),
    "hidden": ("Hidden by paint", "Round 113: dense paint (lightness drop from vellum >= 35 or chroma >= 30) where ink under it cannot be separated. Black = may hide ink. Never shown as recovered ink."),
    "accounting": ("Page accounting", "Round 113: every ink and paint pixel by class. Black text (owned by a line), purple label text, brown drawing ink, cyan margin additions, grey stains/damage, paint in its colour (green, blue, red-brown, yellow-ochre, other magenta-pink), bright magenta = unaccounted (below 0.6 confidence). The original is shown faintly under it."),
}
CNAMES = {L.C_GREEN: "green", L.C_BLUE: "blue", L.C_RED: "red_brown", L.C_YELLOW: "yellow_ochre", L.C_OTHERP: "other"}


def write_manifest(d):
    files = {p.stem: p.name for p in d.iterdir() if p.suffix in (".jpg", ".png")}
    layers = []
    for lid in ("inkonly", "paintonly", "hidden", "accounting"):
        if lid in files:
            layers.append(dict(id=f"r113_{lid}", label=INFO[lid][0], group="round 113", info=INFO[lid][1], file=files[lid]))
    for c, nm in CNAMES.items():
        k = f"paint_{nm}"
        if k in files:
            layers.append(dict(id=f"r113_{k}", label=f"Paint: {nm.replace('_', '-')}", group="round 113",
                               info=f"Round 113: only the {nm.replace('_', '-')} paint pixels (data24 hue groups), on white.", file=files[k]))
    L.atomic_json(dict(layers=layers), d / "manifest.json")


def do_unpaint(job):
    page, path = job
    d = OUT / page
    stat = L.DATA / "unpaint" / f"{page}.json"
    if stat.exists():
        return page, "skip"
    import unpaint113 as U
    t0 = time.time()
    rgb = L.load_rgb(path)
    r = U.unpaint(rgb)
    d.mkdir(parents=True, exist_ok=True)
    Image.fromarray(r["inkonly"]).save(d / "inkonly.jpg", quality=90)
    Image.fromarray(r["paintonly"]).save(d / "paintonly.jpg", quality=90)
    Image.fromarray(np.where(r["hidden"], 0, 255).astype(np.uint8)).save(d / "hidden.png", optimize=True)
    col = r["colour"]
    mask_px = max(1, int((r["colour"] >= 0).sum()))
    present = {}
    for c, nm in CNAMES.items():
        m = col == c
        frac = float(m.sum()) / mask_px
        present[nm] = round(frac, 5)
        if frac >= 0.002:
            out = np.where(m[..., None], rgb, 255).astype(np.uint8)
            Image.fromarray(out).save(d / f"paint_{nm}.png", optimize=True)
    write_manifest(d)
    st = dict(page=page, section=L.section_of(page), **r["stats"], colour_share_of_image=present,
              hidden_px=int(r["hidden"].sum()), seconds=round(time.time() - t0, 1))
    L.atomic_json(st, stat)
    return page, f"ok {st['seconds']}s paint {st['paint_region_frac']:.3f} hidden {st['hidden_frac_of_paint']:.3f}"


def do_accounting(page, path):
    d = OUT / page
    z = np.load(L.VAR / "maps2" / f"{page}.npz")
    cls = z["cls"]
    rgb = L.load_rgb(path)
    H, W = rgb.shape[:2]
    lut = np.zeros((256, 3), np.uint8)
    for k, c in L.COLOUR.items():
        lut[k] = c
    big = cv2.resize(cls, (W, H), interpolation=cv2.INTER_NEAREST)
    colr = lut[big].astype(np.float32)
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)[..., None]
    base = 255 - (255 - g) * 0.25
    out = np.where((big > 0)[..., None], colr * 0.85 + base * 0.15, base)
    d.mkdir(parents=True, exist_ok=True)
    Image.fromarray(out.astype(np.uint8)).save(d / "accounting.png", optimize=True)
    write_manifest(d)


def _safe(job):
    try:
        return do_unpaint(job)
    except Exception:
        return job[0], "ERROR " + traceback.format_exc().replace("\n", " | ")[-800:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["unpaint", "accounting", "link"])
    ap.add_argument("--pages", default="")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--shard", default="0/1", help="k/n: this process takes every n-th page starting at k (no pool)")
    a = ap.parse_args()
    want = set(a.pages.split(",")) if a.pages else None
    jobs = [(p, path) for p, path in L.pages() if not want or p in want]
    if a.what == "unpaint":
        print(f"{time.strftime('%H:%M:%S')} unpaint {len(jobs)} pages", flush=True)
        k, n = (int(v) for v in a.shard.split("/"))
        for job in jobs[k::n]:
            page, st = _safe(job)
            print(f"{time.strftime('%H:%M:%S')} {page} {st}", flush=True)
    elif a.what == "link":
        # the renderer's ink-only hook reads <STROKETRACE_INKONLY_DIR>/<image stem>.jpg: hard links, no copies
        import os
        dst = L.VAR / "inkonly"
        dst.mkdir(parents=True, exist_ok=True)
        n = 0
        for p, path in jobs:
            src = OUT / p / "inkonly.jpg"
            t = dst / (Path(path).stem + ".jpg")
            if src.exists():
                if t.exists():
                    t.unlink()
                os.link(src, t)
                n += 1
        print(n, "ink-only pages linked into", dst)
    else:
        for p, path in jobs:
            if (L.VAR / "maps2" / f"{p}.npz").exists():
                do_accounting(p, path)
                print(f"{time.strftime('%H:%M:%S')} {p} accounting layer", flush=True)


if __name__ == "__main__":
    main()
