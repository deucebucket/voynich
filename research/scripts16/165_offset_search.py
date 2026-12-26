#!/usr/bin/env python3
"""Stage 5 (coordinator lead: Stolfi's paint offsets, f66v imprint reportedly rotated ~32 deg).

Blind partner search.  For every page image (foldout images included) the FAINT broad darkness
(own strong paint blanked) is correlated with the mirrored PAINT of every other page image over
rotation -45..45 deg (3 deg steps), scale 0.95/1.0/1.05 and any shift.  Score = peak of the
normalised cross-correlation.  The null for a host is the distribution of its best scores over all
the other (wrong) pages -- a shuffled-page null; robust z = (score - median) / (1.4826 MAD).
A planted control (a known page's paint, mirrored, rotated 32 deg, at 10% and 20% contrast) is run
through the same search.
Output: results16/offset_search.json
"""
import sys, json, pathlib, multiprocessing as mp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, cv2
from ghost16 import config as C, pages, prep, pipeline as PL

DS = 8                                   # 1/8 of working resolution = 1/16 of the Yale JPEG
ANGLES = list(range(-45, 46, 3))
SCALES = [0.95, 1.0, 1.05]
CAN = (256, 320)                         # canvas for pages up to 2048 x 2560 working px; wider foldouts are tiled
OWN_PAINT = 0.10                         # host broad darkness above this = the host's own paint, blanked
_H = {}


def small(label):
    P = prep.prep_page(label, PL.page_table()[label])
    k = lambda x: cv2.resize(x.astype(np.float32), None, fx=1 / DS, fy=1 / DS, interpolation=cv2.INTER_AREA)
    return k(P["d_coarse"]), k(P["mask"]) > 0.9


def tiles(c, m):
    """Split a wide foldout image into overlapping page-width tiles; ordinary pages give one tile."""
    W = c.shape[1]
    if W <= CAN[1] - 40:
        return [(0, c[:CAN[0]], m[:CAN[0]])]
    step = 150
    return [(x0, c[:CAN[0], x0:x0 + 220], m[:CAN[0], x0:x0 + 220]) for x0 in range(0, max(1, W - 110), step)]


def canvas(x):
    out = np.zeros(CAN, np.float32)
    h, w = min(CAN[0], x.shape[0]), min(CAN[1], x.shape[1])
    out[:h, :w] = x[:h, :w]
    return out


def unit(x, m):
    x = np.where(m, x - x[m].mean(), 0) if m.any() else x * 0
    n = np.sqrt((x * x).sum())
    return x / n if n > 0 else x


def host_sig(c, m, plant=None):
    c = c.copy()
    if plant is not None:
        c = c + plant
    faint = m & (c < OWN_PAINT)
    faint &= ~cv2.dilate((m & (c >= OWN_PAINT)).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    x = np.clip(c, -0.05, OWN_PAINT)
    x = x - cv2.GaussianBlur(np.where(faint, x, 0), (0, 0), 12) / np.maximum(
        cv2.GaussianBlur(faint.astype(np.float32), (0, 0), 12), 1e-3)
    return canvas(unit(x, faint))


def partner_sig(c, m):
    """Mirrored paint of a partner (broad darkness above a small floor)."""
    x = np.clip(c, 0.03, 0.4) - 0.03
    return canvas(np.where(m, x, 0)[:, ::-1])


def variants(p):
    cy, cx = CAN[0] / 2, CAN[1] / 2
    ys, xs = np.nonzero(p > 0)
    if len(ys):
        cy, cx = ys.mean(), xs.mean()
    for sc in SCALES:
        for ang in ANGLES:
            M = cv2.getRotationMatrix2D((cx, cy), ang, sc)
            v = cv2.warpAffine(p, M, (CAN[1], CAN[0]), flags=cv2.INTER_LINEAR)
            n = np.sqrt((v * v).sum())
            if n > 0:
                yield ang, sc, v / n


def init(hosts_fft):
    global _H
    _H = hosts_fft


def scan_partner(args):
    """Best score of one partner tile against every host tile, over all rotations and scales."""
    pid, p = args
    HF = _H["F"]                                   # (n_hosts, H, W//2+1) complex64
    best = np.full(HF.shape[0], -1.0, np.float32)
    barg = np.zeros((HF.shape[0], 4), np.float32)
    for ang, sc, v in variants(p):
        c = np.fft.irfft2(HF * np.conj(np.fft.rfft2(v))[None], CAN)
        flat = c.reshape(len(c), -1)
        i = flat.argmax(1)
        s = flat[np.arange(len(c)), i]
        up = s > best
        best[up] = s[up]
        dy, dx = np.unravel_index(i[up], CAN)
        barg[up] = np.c_[np.full(up.sum(), ang), np.full(up.sum(), sc), dy, dx]
    return pid, best, barg


def relation(host, partner, order):
    if host == partner:
        return "self"
    a, b = order[host], order[partner]
    hf = host.lstrip("f").split("-")[0].rstrip("rv")
    pf = partner.lstrip("f").split("-")[0].rstrip("rv")
    if abs(a - b) == 1:
        return "same leaf (show-through)" if hf == pf else "current neighbour (adjacent image)"
    return "adjacent image +-2" if abs(a - b) == 2 else "non-adjacent"


def run(host_tiles, partner_tiles):
    F = np.stack([np.fft.rfft2(h) for _, _, h in host_tiles]).astype(np.complex64)
    S = np.zeros((len(host_tiles), len(partner_tiles)), np.float32)
    A = np.zeros((len(host_tiles), len(partner_tiles), 4), np.float32)
    with mp.Pool(C.N_WORKERS, initializer=init, initargs=({"F": F},)) as pool:
        for k, (pid, best, barg) in enumerate(pool.imap_unordered(
                scan_partner, [(i, p) for i, (_, _, p) in enumerate(partner_tiles)])):
            S[:, pid], A[:, pid] = best, barg
            if k % 20 == 0:
                print("partner tiles done", k, "/", len(partner_tiles), flush=True)
    return S, A


if __name__ == "__main__":
    table = PL.page_table()
    order = {l: i for i, l in enumerate(table)}
    host_tiles, partner_tiles, raw = [], [], {}
    for l in table:
        c, m = small(l)
        raw[l] = (c, m)
        for x0, tc, tm in tiles(c, m):
            host_tiles.append((l, x0, host_sig(tc, tm)))
            partner_tiles.append((l, x0, partner_sig(tc, tm)))
    print("tiles", len(host_tiles), flush=True)
    # planted control: 8 simple hosts get another page's mirrored paint, rotated 32 deg
    rng = np.random.default_rng(C.SEED)
    sp = [l for l in pages.simple_pages()]
    painted = [l for l in sp if (raw[l][0] > 0.08).mean() > 0.03]
    planted = []
    for al in (0.10, 0.20):
        for _ in range(8):
            h = sp[rng.integers(len(sp))]
            d = painted[rng.integers(len(painted))]
            if abs(order[h] - order[d]) < 4:
                continue
            c, m = raw[h]
            dc, dm = raw[d]
            p = np.zeros(c.shape, np.float32)
            src = (np.clip(dc, 0, 1) * dm)[:, ::-1]
            hh, ww = min(c.shape[0], src.shape[0]), min(c.shape[1], src.shape[1])
            p[:hh, :ww] = src[:hh, :ww]
            M = cv2.getRotationMatrix2D((c.shape[1] / 2, c.shape[0] / 2), 32, 1.0)
            p = cv2.warpAffine(p, M, (c.shape[1], c.shape[0])) * al
            host_tiles.append((f"PLANT:{h}<-{d}@{al}", 0, host_sig(c[:CAN[0]], m[:CAN[0]], p[:CAN[0]])))
            planted.append({"host": h, "donor": d, "alpha": al, "tile": len(host_tiles) - 1})
    S, A = run(host_tiles, partner_tiles)
    plab = np.array([l for l, _, _ in partner_tiles])
    rows, ctrl = [], []
    for i, (hl, hx, _) in enumerate(host_tiles):
        base = hl.split(":")[1].split("<-")[0] if hl.startswith("PLANT:") else hl
        ok = plab != base
        s = S[i]
        med = float(np.median(s[ok]))
        mad = float(np.median(np.abs(s[ok] - med)) * 1.4826 + 1e-9)
        z = (s - med) / mad
        top = [int(j) for j in np.argsort(-np.where(ok, z, -99))[:5]]
        entry = {"host": hl, "host_x0": hx, "null_median": med, "null_mad_sd": mad, "n_partners": int(ok.sum()),
                 "top": [{"partner": str(plab[j]), "partner_x0": partner_tiles[j][1], "score": float(s[j]),
                          "z": float(z[j]), "angle": float(A[i, j, 0]), "scale": float(A[i, j, 1]),
                          "relation": relation(base, str(plab[j]), order)} for j in top]}
        if hl.startswith("PLANT:"):
            pl = next(p for p in planted if p["tile"] == i)
            jd = [j for j in range(len(plab)) if plab[j] == pl["donor"]]
            zd = max(float(z[j]) for j in jd)
            jb = max(jd, key=lambda j: z[j])
            ctrl.append({**pl, "donor_z": zd, "donor_rank": int(1 + (np.where(ok, z, -99) > zd).sum()),
                         "angle_found": float(A[i, jb, 0]), "top_partner": entry["top"][0]["partner"]})
        else:
            rows.append(entry)
    flagged = [r for r in rows if r["top"][0]["z"] >= 6 and r["top"][0]["relation"] in ("non-adjacent", "adjacent image +-2")]
    known = [r for r in rows if r["top"][0]["z"] >= 6 and r["top"][0]["relation"] not in ("non-adjacent", "adjacent image +-2")]
    summ = {"n_host_tiles": len(rows), "n_top_is_same_leaf_z6": sum("same leaf" in r["top"][0]["relation"] for r in known),
            "n_top_is_neighbour_z6": sum("neighbour" in r["top"][0]["relation"] for r in known),
            "n_top_is_nonadjacent_z6": len(flagged),
            "control_recovered_rank1": {str(al): [int(sum(c["donor_rank"] == 1 and c["donor_z"] >= 6 for c in ctrl if c["alpha"] == al)),
                                                  int(sum(c["alpha"] == al for c in ctrl))] for al in (0.10, 0.20)}}
    (C.RESULTS / "offset_search.json").write_text(json.dumps(
        {"params": {"DS": DS, "angles": ANGLES, "scales": SCALES, "own_paint": OWN_PAINT}, "summary": summ,
         "planted_control": ctrl, "flagged_nonadjacent": flagged, "f66v": [r for r in rows if r["host"] == "f66v"],
         "hosts": rows}, indent=1))
    print(summ)
    for c in ctrl:
        print("control", c)
    for r in flagged:
        print("FLAG", r["host"], r["host_x0"], r["top"][0])
    for r in rows:
        if r["host"] == "f66v":
            print("f66v", r["top"])
