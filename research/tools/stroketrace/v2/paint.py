# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Paint vs iron-gall ink: a per-image colour model, applied before skeletonising (v2.2).

No multispectral bands were available (ledger/sources/msi/manifest.json: 4 of 479 files retrieved, all
true-colour; the band TIFFs hit Drive's quota error and the 04:17 retry had not landed any band by
2026-11-22 05:40). So the separation is learned per image from the Yale RGB only:

1. Lab (OpenCV 8-bit scale -> L 0..100, a*, b* centred). Vellum colour = median over the brightest half.
2. Paint zones: pixels whose chroma relative to the vellum exceeds `chroma_t`, opened with a disk wider
   than a pen stroke (wide washes survive, ink lines do not), then dilated by `rim_px` (pigment rims).
3. Ink colour model: thin dark marks (black top-hat of L in the top decile) outside the paint zones ->
   mean / covariance of (a*, b*). Paint colour model: up to 3 k-means clusters of the zone pixels' (a*, b*),
   each with its covariance.
4. Colour posterior per pixel: softmax of -0.5 Mahalanobis^2 (ink vs nearest paint cluster).
5. The posterior is set to 0 outside the paint zones (+ gate_px); the zone threshold adapts to the vellum's
   chroma spread (chroma_k x MAD, clipped to chroma_min..chroma_t) so faint washes still form zones.
6. (2026-11-22 fix, Owner's request [project hypothesis, see Research Questions in the ledger]) Dark ink is never paint unless the colour says so:
   ink-coloured pixels (Mahalanobis^2 <= 9 to the ink model) cannot seed a paint zone, and pixels more than 20 L
   units darker than the vellum keep a paint posterior only if their colour is far from ink (Mahalanobis^2 > 16).
7. Ink written over paint stays ink: inside a zone, a pixel darker than the local paint (median L over a
   window, zone pixels only) by more than `dark_dL` gets its paint posterior multiplied down.
Result: paint posterior 0..1 per pixel (0 where the page has no paint zone of `min_zone` px).
The ink probability is multiplied by (1 - posterior); nothing else in the pipeline changes.
"""
import numpy as np
import cv2

PRM = dict(stroke_px=6.0, chroma_t=9.0, chroma_min=5.0, chroma_k=3.0, open_px=11, rim_px=4, gate_px=6, min_zone=400,
           dark_dL=10.0, local_win=31, temp=1.0, ink_like_d2=9.0, dark_vs_vellum=20.0, dark_paint_d2=16.0)


def lab_of(rgb):
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    lab[..., 0] *= 100.0 / 255.0
    lab[..., 1:] -= 128.0
    return lab


def _gauss(x, mu, cov):
    ic = np.linalg.inv(cov + np.eye(2) * 1e-3)
    d = x - mu
    return np.einsum("...i,ij,...j->...", d, ic, d)


def paint_posterior(rgb, prm=None, return_aux=False):
    prm = dict(PRM, **(prm or {}))
    lab = lab_of(rgb)
    L, ab = lab[..., 0], lab[..., 1:]
    bright = L >= np.percentile(L, 50)
    v_ab = np.median(ab[bright], 0)
    rel = ab - v_ab
    chroma = np.hypot(rel[..., 0], rel[..., 1])
    # adaptive zone threshold: k x the vellum's own chroma spread (MAD), between chroma_min and chroma_t
    spread = float(np.median(np.abs(chroma[bright] - np.median(chroma[bright])))) * 1.4826
    ct = float(np.clip(prm["chroma_k"] * spread + np.median(chroma[bright]), prm["chroma_min"], prm["chroma_t"]))
    H, W = L.shape
    # ink colour model FIRST (thin dark marks anywhere: the darkest decile of a black top-hat), so heavy ink can be
    # kept out of the paint zones (v2.3 fix 2026-11-22: thick dark glyphs had formed their own "paint" zones)
    kk = int(3 * prm["stroke_px"]) | 1
    th = cv2.morphologyEx(L, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kk, kk)))
    cand0 = th > 0
    if cand0.sum() < 200:
        out = np.zeros((H, W), np.float32)
        return (out, dict(zone=np.zeros((H, W), bool))) if return_aux else out
    ink0 = cand0 & (th >= np.percentile(th[cand0], 90))
    mu0, cov0 = rel[ink0].mean(0), np.cov(rel[ink0].T) + np.eye(2) * 4.0
    d_ink0 = _gauss(rel, mu0, cov0)
    col = ((chroma > ct) & (d_ink0 > prm["ink_like_d2"])).astype(np.uint8)    # ink-coloured pixels never seed a zone
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (prm["open_px"], prm["open_px"]))
    wide = cv2.morphologyEx(col, cv2.MORPH_OPEN, k)
    if wide.sum() < prm["min_zone"]:
        out = np.zeros((H, W), np.float32)
        return (out, dict(zone=np.zeros((H, W), bool))) if return_aux else out
    zone = cv2.dilate(wide, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * prm["rim_px"] + 1,) * 2)) > 0
    # ink model: thin dark marks outside the zones
    kk = int(3 * prm["stroke_px"]) | 1
    th = cv2.morphologyEx(L, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kk, kk)))
    cand = (~zone) & (th > 0)
    if cand.sum() < 200:
        out = np.zeros((H, W), np.float32)
        return (out, dict(zone=zone)) if return_aux else out
    ink = cand & (th >= np.percentile(th[cand], 90))
    xi = rel[ink]
    mu_i, cov_i = xi.mean(0), np.cov(xi.T) + np.eye(2) * 4.0
    # paint model: k-means on zone (a*, b*)
    xp = rel[wide > 0].astype(np.float32)
    if len(xp) > 20000:
        xp = xp[np.random.default_rng(0).choice(len(xp), 20000, replace=False)]
    kq = int(min(3, max(1, len(xp) // 500)))
    _, lbl, cen = cv2.kmeans(xp, kq, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5), 3, cv2.KMEANS_PP_CENTERS)
    d_ink = _gauss(rel, mu_i, cov_i)
    d_paint = np.full((H, W), np.inf, np.float32)
    for c in range(kq):
        xs = xp[lbl.ravel() == c]
        if len(xs) < 30:
            continue
        cov = np.cov(xs.T) + np.eye(2) * 4.0
        if np.hypot(*(xs.mean(0) - mu_i)) < 4.0:          # a "paint" cluster that is ink-coloured: skip
            continue
        d_paint = np.minimum(d_paint, _gauss(rel, xs.mean(0), cov))
    z = np.clip(-0.5 * (d_paint - d_ink) / prm["temp"], -30, 30)
    post = (1.0 / (1.0 + np.exp(-z))).astype(np.float32)          # P(paint | colour), ink vs best paint
    post[~np.isfinite(d_paint)] = 0.0
    # ink over paint: darker than the local paint
    Lz = np.where(zone, L, np.nan).astype(np.float32)
    med = cv2.medianBlur(np.nan_to_num(Lz, nan=0).clip(0, 100).astype(np.uint8), prm["local_win"] | 1).astype(np.float32)
    cnt = cv2.blur(zone.astype(np.float32), (prm["local_win"], prm["local_win"]))
    med = np.where(cnt > 0.3, med, L)
    darker = np.clip((med - L - prm["dark_dL"]) / prm["dark_dL"], 0, 1)
    post = post * (1.0 - darker)
    # only inside paint zones (+ a small gate): ink far from any paint is never called paint
    gate = cv2.dilate(zone.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * prm["gate_px"] + 1,) * 2)) > 0
    post = post * gate
    # dark ink is never paint unless the colour says so: pixels clearly darker than the vellum keep a paint posterior
    # only when their colour is far from the ink model (Mahalanobis^2 > dark_paint_d2)
    vellum_L = float(np.median(L[bright]))
    dark = L < vellum_L - prm["dark_vs_vellum"]
    post[dark & (d_ink <= prm["dark_paint_d2"])] = 0.0
    post = cv2.GaussianBlur(post, (0, 0), 0.8)
    if return_aux:
        return post, dict(zone=zone, ink_mu=mu_i, v_ab=v_ab)
    return post
