"""Extra imaging (other photographs or spectral bands of the same page) registered to the page frame.

Manifest: {"files": [{"folio", "status", "local_path" (relative to the manifest's folder), "type",
"band_or_processing_as_named_by_source", "credit", "licence_terms", "source_url", ...}]}; only
entries with status "downloaded" are used. A folio id matches a page id after normalization
(f008r == f8r, f070v1 == f70v1).

Registration: SIFT key points on both images at ~1600 px long side, Lowe ratio 0.75, RANSAC
homography (3 px at that scale); accepted with >= 40 inliers and a median inlier residual
< 2.5 px. The extra image is then warped into the page's pixel frame (bilinear). The layer info
states the source, credit, licence note and the registration numbers. 16-bit bands are scaled to
8 bit between their 0.5 and 99.5 percentiles.
"""
import json
import re
from pathlib import Path

import numpy as np
import cv2
from PIL import Image

REG_SIDE = 1600


def norm_folio(s):
    m = re.fullmatch(r"f0*(\d+)([rv]\d*)", str(s).strip().lower())
    return f"f{int(m.group(1))}{m.group(2)}" if m else str(s).strip().lower()


def page_from_image(path):
    return re.sub(r"^\d+-", "", Path(path).stem)


def _to8(a):
    a = np.asarray(a)
    if a.dtype == np.uint8:
        return a
    a = a.astype(np.float32)
    lo, hi = np.percentile(a[:: max(1, a.size // 400000)], [0.5, 99.5]) if a.ndim == 2 else \
        np.percentile(a.reshape(-1, a.shape[-1])[:: max(1, a.size // 400000)], [0.5, 99.5])
    return np.clip((a - lo) * (255.0 / max(hi - lo, 1e-6)), 0, 255).astype(np.uint8)


def _small_gray(img):
    g = img if img.ndim == 2 else cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    s = REG_SIDE / max(g.shape)
    return cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), s


def register(extra, page_rgb):
    """Homography mapping extra-image pixels to page pixels, plus stats; None if it fails."""
    a, sa = _small_gray(extra)
    b, sb = _small_gray(page_rgb)
    cl = cv2.createCLAHE(2.0, (8, 8))
    a, b = cl.apply(a), cl.apply(b)
    sift = cv2.SIFT_create(nfeatures=8000)
    ka, da = sift.detectAndCompute(a, None)
    kb, db = sift.detectAndCompute(b, None)
    if da is None or db is None or len(ka) < 50 or len(kb) < 50:
        return None, dict(ok=False, why="too few key points")
    m = cv2.BFMatcher(cv2.NORM_L2).knnMatch(da, db, k=2)
    good = [x[0] for x in m if len(x) == 2 and x[0].distance < 0.75 * x[1].distance]
    if len(good) < 40:
        return None, dict(ok=False, why=f"{len(good)} ratio-test matches")
    pa = np.float32([ka[g.queryIdx].pt for g in good])
    pb = np.float32([kb[g.trainIdx].pt for g in good])
    H, inl = cv2.findHomography(pa, pb, cv2.RANSAC, 3.0)
    if H is None:
        return None, dict(ok=False, why="no homography")
    inl = inl.ravel().astype(bool)
    proj = cv2.perspectiveTransform(pa[inl].reshape(-1, 1, 2), H).reshape(-1, 2)
    res = np.hypot(*(proj - pb[inl]).T)
    stats = dict(ok=bool(inl.sum() >= 40 and np.median(res) < 2.5), matches=len(good), inliers=int(inl.sum()),
                 median_residual_page_px=round(float(np.median(res)) / sb, 2))
    if not stats["ok"]:
        stats["why"] = "too few inliers or large residual"
        return None, stats
    S_a = np.diag([sa, sa, 1.0])
    S_b_inv = np.diag([1 / sb, 1 / sb, 1.0])
    return S_b_inv @ H @ S_a, stats


def render_extra(manifest, page_image, page_rgb, out):
    man_path = Path(manifest)
    man = json.loads(man_path.read_text())
    pid = norm_folio(page_from_image(page_image))
    H, W = page_rgb.shape[:2]
    layers = []
    for i, e in enumerate(man.get("files", [])):
        if e.get("status") != "downloaded" or norm_folio(e.get("folio", "")) != pid or not e.get("local_path"):
            continue
        src = (man_path.parent / e["local_path"]).resolve()
        if man_path.parent.resolve() not in src.parents or not src.is_file():
            continue
        if not str(src).lower().endswith((".jpg", ".jpeg", ".png", ".tif", ".tiff")):
            continue
        img = _to8(np.asarray(Image.open(src)))
        if img.ndim == 3 and img.shape[2] > 3:
            img = img[..., :3]
        Hm, st = register(img, page_rgb)
        if Hm is None:
            continue
        warped = cv2.warpPerspective(img, Hm, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        band = e.get("band_or_processing_as_named_by_source") or e.get("type") or "image"
        lid = "msi_" + re.sub(r"[^A-Za-z0-9_.-]", "_", f"{band}")[:40] + f"_{i}"
        Image.fromarray(warped).save(Path(out) / f"{lid}.jpg", quality=90)
        info = (f"{e.get('type', '')}: {band}. Source: {e.get('source_path', '')} ({e.get('source_url', '')}). "
                f"Credit: {e.get('credit', '')}. Terms: {e.get('licence_terms', '')} "
                f"Registered to this page by SIFT + RANSAC homography: {st['inliers']} inliers of {st['matches']} matches, "
                f"median residual {st['median_residual_page_px']} page px.")
        layers.append(dict(id=lid, label=f"MSI 2014: {band}"[:80], group="multispectral", info=info[:2000], file=f"{lid}.jpg"))
    return layers
