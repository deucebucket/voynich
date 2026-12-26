"""Round 101 shared helpers: cut marks from a 600 dpi bitonal plate page and trace them to SVG.

Tracing follows data31/merchant_marks/tools/extract_plates.py: OpenCV contours (RETR_CCOMP) simplified with
approxPolyDP, written as one evenodd path, black on transparent, viewBox in source pixels."""
import re, subprocess
import cv2
import numpy as np


def load_ink(path, thr=128):
    g = cv2.imread(str(path), 0)
    if g.mean() < 128:
        g = 255 - g
    return g, (g < thr).astype(np.uint8)


def trace_svg(mask, eps=1.6, pad=8, max_bytes=64000):
    """mask: uint8 0/1. Returns (svg_text, png_rgba) cropped to the ink bbox plus pad."""
    ys, xs = np.nonzero(mask)
    m = mask[max(ys.min() - pad, 0):ys.max() + pad + 1, max(xs.min() - pad, 0):xs.max() + pad + 1] * 255
    m = np.pad(m, ((pad, pad), (pad, pad))) if (ys.min() < pad or xs.min() < pad) else m
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    H, W = m.shape
    while True:
        cs, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
        d = []
        for c in cs:
            if len(c) < 8:
                continue
            ap = cv2.approxPolyDP(c, eps, True)[:, 0, :]
            if len(ap) < 3:
                continue
            d.append("M" + "L".join(f"{p[0]},{p[1]}" for p in ap) + "Z")
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
               f'<path fill="#000" fill-rule="evenodd" d="{"".join(d)}"/></svg>\n')
        if len(svg.encode()) < max_bytes or eps > 6:
            break
        eps *= 1.5
    png = np.zeros(m.shape + (4,), np.uint8)
    png[:, :, 3] = m
    return svg, png, eps


def render_svg_mask(svg_text):
    """Rasterise our own single-path SVG back to a mask (for overlay QA)."""
    vb = re.search(r'viewBox="0 0 (\d+) (\d+)"', svg_text)
    W, H = int(vb.group(1)), int(vb.group(2))
    d = re.search(r' d="([^"]*)"', svg_text).group(1)
    img = np.zeros((H, W), np.uint8)
    polys = []
    for sub in d.split("Z"):
        if not sub:
            continue
        pts = [tuple(map(int, q.split(","))) for q in sub[1:].split("L")]
        polys.append(np.array(pts, np.int32))
    # evenodd: XOR fill each polygon
    for p in polys:
        t = np.zeros_like(img)
        cv2.fillPoly(t, [p], 1)
        img ^= t
    return img


def ocr_digits(img_gray):
    ok, buf = cv2.imencode(".png", img_gray)
    r = subprocess.run(["tesseract", "stdin", "stdout", "--psm", "7", "-c", "tessedit_char_whitelist=0123456789."],
                       input=buf.tobytes(), capture_output=True)
    return re.sub(r"[^0-9]", "", r.stdout.decode("ascii", "replace"))
