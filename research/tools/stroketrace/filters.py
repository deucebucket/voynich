# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Render every view of the multi-contrast ensemble as a full-page image, for a viewer.

python3 -m tools.stroketrace.filters version
python3 -m tools.stroketrace.filters render --image PAGE.jpg --out DIR [--extra-manifest M.json] [--only ID,ID,...]
python3 -m tools.stroketrace.filters list
python3 -m tools.stroketrace.filters preset      # the ids worth pre-rendering for every page, most useful first

Writes DIR/<layer>.jpg (continuous maps, JPEG q90) or .png (binary maps), each the page's pixel
size, then DIR/layers.json last (completion marker):
{"version", "width", "height", "layers": [{"id", "label", "group", "info", "file"}]}.
Display convention: derived maps show ink dark on light; raw channels keep their natural tone.
The display layers are computed over the whole page (no tile seams); the vote fraction, fused ink
probability and ink mask are exactly what the tracer uses (computed in 1536 px tiles, so Otsu-based
votes can differ slightly from tile to tile).
--extra-manifest: optional registered extra imaging (see extra.py); its layers are appended when the
manifest has an entry for this page.
--only: render just these layer ids (the pre-rendered preset; the rest stay on demand). Only the work
the named layers need is done (the fused ink map is the slow part).
Ink only: when STROKETRACE_INKONLY_DIR (or --ink-only-dir) holds <image stem>.png/.jpg of the page's
size (round 113's paint-removed page), it is added as the layer `inkonly`.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

from voyconfig import main_root  # tools run from the repo root

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np
import cv2
from PIL import Image

Image.MAX_IMAGE_PIXELS = 200_000_000
cv2.setNumThreads(1)

from . import enhance, trace  # noqa: E402

VERSION = "filters-v4"   # v4: red-free high-contrast view (Owner's reference filter, 2026-11-26); v3: round 113 r113_* layers
SP = 6.0


def _u8(v):
    return np.clip(v, 0, 255).astype(np.uint8)


def _stretch(v, mask, lo=0.5, hi=99.5, invert=False):
    s = enhance._subsample(v, mask)
    a, b = np.percentile(s, [lo, hi])
    out = (v - a) * (255.0 / max(b - a, 1e-6))
    out = np.clip(out, 0, 255)
    return _u8(255 - out if invert else out)


LAYERS = [
    # id, label, group, info
    ("rgb_r", "Red channel", "colour", "The red channel of the photograph, unchanged."),
    ("rgb_g", "Green channel", "colour", "The green channel of the photograph, unchanged."),
    ("rgb_b", "Blue channel", "colour", "The blue channel of the photograph, unchanged. Brown ink and yellowed vellum differ most here."),
    ("lab_L", "Lab L (lightness)", "colour", "CIE L*: perceived lightness, colour removed."),
    ("lab_a", "Lab a (green-red)", "colour", "CIE a*: green (dark) to red (light), stretched. Separates green and red paint from brown ink."),
    ("lab_b", "Lab b (blue-yellow)", "colour", "CIE b*: blue (dark) to yellow (light), stretched."),
    ("hsv_V", "HSV value", "colour", "HSV V: the brightest channel at each pixel."),
    ("hsv_S", "HSV saturation", "colour", "HSV S: colour purity, stretched; paint is bright, grey ink and vellum dark."),
    ("pca1", "PCA 1", "decorrelation", "First principal component of the three colour channels inside the page (overall darkness), ink dark."),
    ("pca2", "PCA 2", "decorrelation", "Second principal component: the main colour contrast left after overall darkness, stretched."),
    ("pca3", "PCA 3", "decorrelation", "Third principal component: the weakest colour axis; often shows stains, faint ink or noise."),
    ("dstretch", "Decorrelation stretch", "decorrelation", "DStretch-style colour image: the colour channels whitened so every colour axis has the same spread, then shown as RGB. Faint colour differences (faded ink against vellum, paint against ink) become visible."),
    ("inverted", "Inverted", "contrast", "Negative of the grey image."),
    ("flattened", "Flattened vellum", "contrast", "Grey image divided by an estimate of the vellum (grey closing wider than a stroke, then a median): uneven lighting, stains and the vellum tone are removed, like a document scanner."),
    ("redfree", "Red-free high contrast", "contrast", "Owner's reference view (2026-11-26): green and blue channels averaged (brown iron-gall ink against yellowed vellum differs most there), uneven light and stains divided out, CLAHE clip 2.5, light sharpening. Thin strokes, loops and hairlines are crisp. Creases and folds are sharpened too; this is a viewing filter, not the tracer's input."),
    ("clahe1", "CLAHE clip 1", "contrast", "Contrast-limited adaptive histogram equalization of the flattened image, gentle."),
    ("clahe2.5", "CLAHE clip 2.5", "contrast", "Contrast-limited adaptive histogram equalization of the flattened image, medium."),
    ("clahe5", "CLAHE clip 5", "contrast", "Contrast-limited adaptive histogram equalization of the flattened image, strong (brings up faint ink and vellum texture)."),
    ("gamma0.5", "Gamma 0.5", "gamma", "Flattened image with gamma 0.5: dark ink spread out, faint ink pushed toward white."),
    ("gamma2", "Gamma 2", "gamma", "Flattened image with gamma 2: faint ink darkened."),
    ("gamma4", "Gamma 4 (text and lines)", "gamma", "Flattened image with gamma 4: faint ink strongly darkened. Good for reading text and ruled or drawn lines."),
    ("gamma6", "Gamma 6", "gamma", "Flattened image with gamma 6: even fainter ink darkened; the vellum texture starts to show."),
    ("unsharp1.5", "Unsharp mask (fine)", "contrast", "Flattened image sharpened at a 1.5 px radius."),
    ("unsharp4", "Unsharp mask (coarse)", "contrast", "Flattened image sharpened at a 4 px radius."),
    ("tophat13", "Local contrast 13 px", "contrast", "Black top-hat (closing minus image) with a 13 px disc: only marks narrower than about two strokes remain; broad paint washes and stains vanish. Ink dark."),
    ("tophat19", "Local contrast 19 px", "contrast", "Black top-hat with a 19 px disc. Ink dark."),
    ("otsu", "Otsu threshold", "binarised", "One global threshold on the flattened image (Otsu)."),
    ("sauvola", "Sauvola threshold", "binarised", "Local threshold (Sauvola, 49 px window, k 0.2) on the flattened image."),
    ("sauvola_strict", "Sauvola threshold (strict)", "binarised", "Sauvola, 97 px window, k 0.35: fewer, darker pixels."),
    ("niblack", "Niblack threshold", "binarised", "Local threshold (Niblack, 97 px window, k -0.2)."),
    ("vote", "Vote fraction", "ink", "Share of the 26 binary votes (Otsu on 18 views, 6 Sauvola, 2 Niblack) that call a pixel ink. Black = every method agrees. This is the 'strongest font data': pixels stable across many views."),
    ("inkprob", "Fused ink probability", "ink", "The tracer's learned fusion of all 24 views and 26 votes (logistic regression, weights fitted on synthetic tiles). Black = ink probability 1."),
    ("inkmask", "Ink mask (traced)", "ink", "The mask the tracer skeletonizes: hysteresis on the fused probability (seed 0.70, grow 0.40), small specks removed."),
    ("erasure", "Erasure finder", "erasure", "Faint strokes in the vellum tone: the inverted page with the vellum flattened and its tones stretched hard, plainly visible ink drawn dim. Bright = darker than the vellum around it, so scraped, washed or faded writing stands out. A finder, not proof: stains, creases and vellum grain also show."),
    ("inkonly", "Ink only (unpainted)", "ink", "Round 113: paint removed, vellum colour and texture restored under it, ink kept from the v2 ink map (including ink under paint where the v2 U-Net finds it). Hatching marks dense paint that may hide ink: nothing there is recovered."),
]
# Worth pre-rendering for every page, most useful first (the viewer orders its list the same way).
PRESET = ["redfree", "inverted", "gamma4", "erasure", "gamma2", "gamma6", "clahe2.5", "inkprob", "inkonly"]
BINARY = {"otsu", "sauvola", "sauvola_strict", "niblack", "inkmask"}


def render(image, out, extra_manifest=None, model_path=None, only=None, ink_only_dir=None):
    out = Path(out)
    want = (lambda lid: True) if not only else (lambda lid: lid in only)
    out.mkdir(parents=True, exist_ok=True)
    rgb = np.asarray(Image.open(image).convert("RGB"))
    H, W = rgb.shape[:2]
    rgbf = rgb.astype(np.float32)
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    mask = enhance.page_region(gray)
    written = []

    def put(lid, arr):
        if not want(lid):
            return
        if lid in BINARY:
            Image.fromarray(arr).save(out / f"{lid}.png", optimize=True)
            written.append((lid, f"{lid}.png"))
        else:
            Image.fromarray(arr).save(out / f"{lid}.jpg", quality=90)
            written.append((lid, f"{lid}.jpg"))

    for c, n in enumerate("rgb"):
        put(f"rgb_{n}", rgb[..., c].copy())
    if not any(want(x) for x in ("lab_L", "lab_a", "lab_b", "hsv_V", "hsv_S", "pca1", "pca2", "pca3", "dstretch")):
        return _rest(rgb, gray, mask, H, W, out, put, want, written, extra_manifest, image, model_path, ink_only_dir)
    lab = cv2.cvtColor(rgbf / 255.0, cv2.COLOR_RGB2Lab)
    put("lab_L", _u8(lab[..., 0] * 2.55))
    put("lab_a", _stretch(lab[..., 1], mask))
    put("lab_b", _stretch(lab[..., 2], mask))
    del lab
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    put("hsv_V", hsv[..., 2].copy())
    put("hsv_S", _stretch(hsv[..., 1].astype(np.float32), mask))
    del hsv
    X = rgbf.reshape(-1, 3)
    S = X[mask.ravel()][:: max(1, int(mask.sum()) // 300000)]
    mu = S.mean(0).astype(np.float32)
    ev, V = np.linalg.eigh(np.cov((S - mu).T))
    order = np.argsort(ev)[::-1]
    for i, j in enumerate(order):
        pc = ((X - mu) @ V[:, j].astype(np.float32)).reshape(H, W)
        if i == 0 and np.corrcoef(pc[mask][::97], gray[mask][::97])[0, 1] < 0:
            pc = -pc                       # PC1 bright where the page is bright -> ink dark
        put(f"pca{i + 1}", _stretch(pc, mask))
    ds, _ = enhance.decorrelation_stretch(rgbf, mask)
    comp = np.stack([_stretch(ds[..., c], mask, 1, 99) for c in range(3)], -1)
    put("dstretch", comp)
    del ds, comp, X
    return _rest(rgb, gray, mask, H, W, out, put, want, written, extra_manifest, image, model_path, ink_only_dir)


def _rest(rgb, gray, mask, H, W, out, put, want, written, extra_manifest, image, model_path, ink_only_dir):
    if want("redfree"):
        from .inksharp import redfree_view
        put("redfree", redfree_view(rgb, SP))
    put("inverted", _u8(255 - gray))
    fg = np.clip(gray / enhance.background(gray, SP), 0, 1.25)
    put("flattened", _u8(fg * 0.8 * 255))
    g8 = _u8(fg * 0.8 * 255)
    for clip, lid in ((1.0, "clahe1"), (2.5, "clahe2.5"), (5.0, "clahe5")):
        put(lid, cv2.createCLAHE(clipLimit=clip, tileGridSize=(16, 16)).apply(g8))
    f1 = np.clip(fg, 0, 1)
    for gm, lid in ((0.5, "gamma0.5"), (2.0, "gamma2"), (4.0, "gamma4"), (6.0, "gamma6")):
        put(lid, _u8(np.power(f1, gm) * 255))
    for s, lid in ((1.5, "unsharp1.5"), (4.0, "unsharp4")):
        bl = cv2.GaussianBlur(fg, (0, 0), s)
        put(lid, _u8(np.clip(fg + 1.5 * (fg - bl), 0, 1) * 255))
    for k, lid in ((13, "tophat13"), (19, "tophat19")):
        se = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
        th = cv2.morphologyEx(fg.astype(np.float32), cv2.MORPH_CLOSE, se) - fg
        put(lid, _stretch(th, mask, 1, 99.8, invert=True))
    if want("erasure"):
        from .erasure import erasure as _erasure
        put("erasure", _erasure(rgb))
    if any(want(x) for x in ("otsu", "sauvola", "sauvola_strict", "niblack")):
        t = enhance._otsu01(np.clip(fg, 0, 1), mask)       # True where brighter than the threshold
        put("otsu", np.where(t, 255, 0).astype(np.uint8))
        g01 = f1.astype(np.float32)
        put("sauvola", np.where(enhance.sauvola(g01, 8 * SP, 0.2), 0, 255).astype(np.uint8))
        put("sauvola_strict", np.where(enhance.sauvola(g01, 16 * SP, 0.35), 0, 255).astype(np.uint8))
        put("niblack", np.where(enhance.niblack(g01, 16 * SP, -0.2) & mask, 0, 255).astype(np.uint8))
        del g01
    del fg, g8, f1
    if not any(want(x) for x in ("vote", "inkprob", "inkmask")):
        return _finish(out, H, W, written, extra_manifest, image, rgb, ink_only_dir, put, want)
    model = json.loads(Path(model_path or Path(__file__).with_name("fusion_model.json")).read_text())
    prob, vf, _ = enhance.page_probability(rgb, SP, model=model, return_vote=True)
    put("vote", _u8(255 - vf * 255))
    put("inkprob", _u8(255 - prob * 255))
    m = trace.ink_mask(prob, trace.DEFAULTS)
    put("inkmask", np.where(m, 0, 255).astype(np.uint8))
    del prob, vf, m
    return _finish(out, H, W, written, extra_manifest, image, rgb, ink_only_dir, put, want)


def _ink_only(image, ink_only_dir, H, W):
    """Round 113's paint-removed page for this image, if there is one of the right size."""
    d = ink_only_dir or os.environ.get("STROKETRACE_INKONLY_DIR")
    if not d:
        return None
    for ext in (".png", ".jpg"):
        p = Path(d) / (Path(image).stem + ext)
        if p.is_file():
            a = np.asarray(Image.open(p).convert("L"))
            if a.shape == (H, W):
                return a
    return None


R113_DEFAULT = str(main_root() / "var" / "r113" / "layers")


def _r113(image, out, H, W, want):
    """Round 113's other precomputed layers (paint only, per-colour paint, hidden by paint, page accounting) from
    <STROKETRACE_R113_DIR or var/r113/layers>/<page>/manifest.json, copied in; ids r113_*, group "round 113"."""
    import shutil
    from .extra import page_from_image
    page = page_from_image(image)
    d = Path(os.environ.get("STROKETRACE_R113_DIR", R113_DEFAULT)) / page
    mf = d / "manifest.json"
    if not re.fullmatch(r"[A-Za-z0-9._-]+", page) or not mf.is_file():
        return []
    res = []
    for l in json.loads(mf.read_text()).get("layers", []):
        lid, f = str(l.get("id", "")), str(l.get("file", ""))
        if lid == "r113_inkonly":          # served as `inkonly` through STROKETRACE_INKONLY_DIR
            continue
        if not re.fullmatch(r"r113_[a-z0-9_]+", lid) or not re.fullmatch(r"[a-z0-9_]+\.(jpg|png)", f) or not want(lid):
            continue
        src = d / f
        if not src.is_file() or src.is_symlink():
            continue
        with Image.open(src) as im:
            if im.size != (W, H):
                continue
        ext = f.rsplit(".", 1)[1]
        shutil.copyfile(src, out / f"{lid}.{ext}")
        res.append(dict(id=lid, label=str(l["label"])[:120], group="round 113", info=str(l.get("info", ""))[:2000], file=f"{lid}.{ext}"))
    return res


def _finish(out, H, W, written, extra_manifest, image, rgb, ink_only_dir, put, want=lambda lid: True):
    io = _ink_only(image, ink_only_dir, H, W)
    if io is not None:
        put("inkonly", io)
    meta = {lid: (label, group, info) for lid, label, group, info in LAYERS}
    layers = [dict(id=lid, label=meta[lid][0], group=meta[lid][1], info=meta[lid][2], file=f) for lid, f in written]
    layers += _r113(image, out, H, W, want)
    if extra_manifest:
        from . import extra
        layers += extra.render_extra(extra_manifest, image, rgb, out)
    doc = dict(version=VERSION, width=W, height=H, layers=layers)
    tmp = out / "layers.json.tmp"
    tmp.write_text(json.dumps(doc, indent=1))
    tmp.replace(out / "layers.json")
    return doc


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python3 -m tools.stroketrace.filters")
    ap.add_argument("cmd", choices=["render", "version", "list", "preset"])
    ap.add_argument("--only", default=None, help="comma list of layer ids to render (default: all)")
    ap.add_argument("--ink-only-dir", default=None)
    ap.add_argument("--image")
    ap.add_argument("--out")
    ap.add_argument("--extra-manifest", default=os.environ.get("STROKETRACE_EXTRA_MANIFEST"))
    a = ap.parse_args(argv)
    if a.cmd == "version":
        print(VERSION)
        return 0
    if a.cmd == "preset":
        print(",".join(PRESET))
        return 0
    if a.cmd == "list":
        print(json.dumps([dict(id=l[0], label=l[1], group=l[2], info=l[3]) for l in LAYERS], indent=1))
        return 0
    if not a.image or not a.out:
        print("render needs --image and --out", file=sys.stderr)
        return 2
    if not re.fullmatch(r"[^\0]+", a.image) or not Path(a.image).is_file():
        print("image not found", file=sys.stderr)
        return 2
    extra = a.extra_manifest if a.extra_manifest and Path(a.extra_manifest).is_file() else None
    only = None
    if a.only:
        only = {x for x in a.only.split(",") if x}
        known = {l[0] for l in LAYERS}
        if not only or not only <= known:
            print(f"unknown layer ids: {sorted(only - known)}", file=sys.stderr)
            return 2
    render(a.image, a.out, None if only else extra, only=only, ink_only_dir=a.ink_only_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
