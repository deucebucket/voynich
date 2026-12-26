#!/usr/bin/env python3
"""Round 78 test B geometry (prereg B.1-B.5): track every by-eye band anchor round its circle, take the ink
profile, cut the ring into n clusters at its n largest gaps, align cluster widths with the ZL word lengths
under every cyclic shift, lock the ring, and read the gap-rule start word.

    python3 scripts78/782_ring_starts.py [--merge-uncertain] [--empty 0.02] [--out ring_starts.json]
Writes results78/<out> and check figures results78/bands/<diagram>.png."""
import argparse, collections, json, re
import numpy as np
from PIL import Image, ImageDraw
import lib78 as G

ap = argparse.ArgumentParser()
ap.add_argument("--merge-uncertain", action="store_true")
ap.add_argument("--empty", type=float, default=0.02)
ap.add_argument("--out", default="ring_starts.json")
ap.add_argument("--figs", action="store_true")
args = ap.parse_args()

HALF = 45
N_NULL = 200
rng = np.random.default_rng(78050)


def ring_lines():
    toks = G.L.load_corpus("voynich_all", version="10b")
    if args.merge_uncertain:
        toks = G.L.merge_uncertain_spaces(toks, version="10b")
    rings = collections.OrderedDict()
    for t in toks:
        if G.layout_of(t) == "RING":
            r = rings.setdefault(t["ln"], dict(ln=t["ln"], pg=t["pg"], loc=t["loc"], w=[], u=[]))
            r["w"].append(t["w"]); r["u"].append(t["u"])
    return rings


def eva_len(w):
    return len(re.sub(r"@\d+;", "@", w))


def gaps_of(empty):
    """cyclic runs of empty columns -> list of (start_col, length)"""
    n = len(empty)
    if empty.all() or not empty.any():
        return []
    s0 = int(np.argmin(empty))  # a non-empty column: start scanning there
    runs, i = [], 0
    while i < n:
        c = (s0 + i) % n
        if empty[c]:
            j = i
            while j < n and empty[(s0 + j) % n]:
                j += 1
            runs.append(((s0 + i) % n, j - i))
            i = j
        else:
            i += 1
    return runs


def align(ink_empty, rmid, words, reverse=False):
    """n largest gaps -> n clusters; best cyclic shift of word lengths vs cluster widths."""
    n = len(words)
    runs = gaps_of(ink_empty)
    ncol = len(ink_empty)
    out = dict(n_words=n, n_gaps=len(runs))
    if len(runs) < n or n < 3:
        out.update(locked=False, why="fewer gaps than words")
        return out
    arc = lambda cols: cols * G.DTH * np.pi / 180 * rmid
    top = sorted(runs, key=lambda r: -r[1])[:n]
    largest = top[0]
    starts = sorted(top, key=lambda r: r[0])
    # clusters between consecutive selected gaps (clockwise)
    cl = []
    for a, b in zip(starts, starts[1:] + starts[:1]):
        c0 = (a[0] + a[1]) % ncol
        c1 = b[0]
        width = (c1 - c0) % ncol
        cl.append(dict(c0=c0, c1=c1, w=arc(width), after_gap=a))
    i0 = [i for i, c in enumerate(cl) if c["after_gap"] == largest][0]
    cl = cl[i0:] + cl[:i0]            # c_0 = cluster clockwise after the largest gap
    if reverse:                        # anticlockwise text: c_0 is the cluster anticlockwise of the largest gap
        cl = [cl[-1]] + cl[:-1][::-1]
    wd = np.array([c["w"] for c in cl]); ln = np.array([eva_len(w) for w in words], float)

    def best(lv):
        rs = []
        for k in range(n):
            v = np.roll(lv, -k)
            rs.append(np.corrcoef(wd, v)[0, 1] if v.std() > 0 and wd.std() > 0 else 0.0)
        return np.array(rs)
    rs = best(ln)
    order = np.argsort(-rs)
    k = int(order[0]); rbest = float(rs[k]); r2 = float(rs[order[1]])
    null = [best(rng.permutation(ln)).max() for _ in range(N_NULL)]
    q95 = float(np.quantile(null, 0.95))
    locked = rbest >= 0.5 and rbest > q95 and rbest - r2 >= 0.05
    out.update(k=k, r=rbest, r_second=r2, null95=q95, locked=bool(locked),
               largest_gap_px=float(arc(largest[1])), largest_gap_deg=[largest[0] * G.DTH, (largest[0] + largest[1]) * G.DTH],
               second_gap_px=float(arc(sorted(runs, key=lambda r: -r[1])[1][1])),
               gap_start_word=words[k], zl_start_word=words[0],
               cluster_c0_deg=[cl[0]["c0"] * G.DTH, cl[0]["c1"] * G.DTH], clusters=[[c["c0"], c["c1"]] for c in cl])
    return out


def main():
    rings = ring_lines()
    rb = json.load(open(G.DAT / "ring_bands.json"))
    diag = json.load(open(G.RES / "diagrams.json"))
    figdir = G.RES / "bands"; figdir.mkdir(exist_ok=True)
    out = dict(params=dict(empty=args.empty, merge_uncertain=args.merge_uncertain, half=HALF, n_null=N_NULL),
               bands={}, pairs=[], rings={})
    imcache = {}
    for key, spec in rb.items():
        if key.startswith("_"):
            continue
        d = diag[key]; pg = d["page"]
        cx, cy = spec.get("centre", d["centre"])
        if d["image"] not in imcache:
            imcache.clear(); imcache[d["image"]] = G.load_gray(d["image"])
        im = imcache[d["image"]]
        cand = [r for r in rings.values() if r["pg"] == pg and len(r["w"]) >= 5 and r["ln"] not in G.EXCLUDED_RINGS]
        strips = []
        for bi, (th0, r0) in enumerate(spec["bands"]):
            rc, diagn = G.track_ring(im, cx, cy, th0, r0, half=HALF)
            P, off = G.flat_band(im, cx, cy, rc, half=HALF)
            rows, binfo = G.band_rows(P, off)
            ink, empty = G.ink_profile(P, rows, empty=args.empty)
            rmid = float(np.mean(rc))
            bid = f"{key}#{bi}"
            out["bands"][bid] = dict(diagram=key, page=pg, anchor=[th0, r0], centre=[cx, cy], r_mean=rmid,
                                     r_min=float(rc.min()), r_max=float(rc.max()), **diagn, **binfo,
                                     empty_share=float(empty.mean()))
            want = spec["lines"][bi]
            for r in cand:
                if r["ln"] != want:
                    continue
                a = align(empty, rmid, r["w"], reverse=r["loc"][1:] == "Ca")
                a.update(band=bid, ln=r["ln"])
                out["pairs"].append(a)
            strips.append((bid, P, rows, empty))
        if args.figs:
            fig(figdir / f"{key}.png", strips)
    # fixed assignment (ring_bands.json 'lines'); a line with several candidate bands (fRos) takes its best r
    for ln in {p["ln"] for p in out["pairs"]}:
        ps = [p for p in out["pairs"] if p["ln"] == ln and "r" in p]
        if ps:
            b = max(ps, key=lambda p: p["r"])
            if b["locked"]:
                out["rings"][ln] = b
    elig = [r for r in rings.values() if len(r["w"]) >= 5 and r["ln"] not in G.EXCLUDED_RINGS]
    for r in elig:
        if r["ln"] not in out["rings"]:
            best = max([p for p in out["pairs"] if p["ln"] == r["ln"]], key=lambda p: p.get("r", -1), default=None)
            out["rings"][r["ln"]] = dict(ln=r["ln"], locked=False, best_unlocked=best)
    out["summary"] = dict(eligible=len(elig), locked=sum(1 for v in out["rings"].values() if v.get("locked")))
    json.dump(out, open(G.RES / args.out, "w"), indent=1, default=float)
    print(json.dumps(out["summary"]))
    for ln, v in out["rings"].items():
        if v.get("locked"):
            print(ln, v["band"], "n", v["n_words"], "r %.2f q95 %.2f" % (v["r"], v["null95"]),
                  "gap %.0f/%.0f px" % (v["largest_gap_px"], v["second_gap_px"]))
        else:
            b = v.get("best_unlocked") or {}
            print(ln, "UNLOCKED", b.get("band"), b.get("why", ""), "r %.2f" % b.get("r", np.nan) if "r" in b else "")


def fig(path, strips):
    rows_img = []
    for bid, P, rows, empty in strips:
        A = np.nan_to_num(P, nan=0).clip(0, 255).astype(np.uint8)
        img = Image.fromarray(A).convert("RGB")
        dw = ImageDraw.Draw(img)
        lo = int(np.argmax(rows)); hi = len(rows) - int(np.argmax(rows[::-1])) - 1
        dw.line([(0, lo), (img.width, lo)], fill=(0, 160, 0)); dw.line([(0, hi), (img.width, hi)], fill=(0, 160, 0))
        for c in np.where(empty)[0]:
            dw.point((int(c), 1), fill=(255, 0, 0)); dw.point((int(c), 2), fill=(255, 0, 0))
        rows_img.append((bid, img))
    W = max(i.width for _, i in rows_img); H = sum(i.height + 14 for _, i in rows_img)
    can = Image.new("RGB", (W, H), "white"); y = 0; dw = ImageDraw.Draw(can)
    for bid, img in rows_img:
        dw.text((2, y), bid, fill="blue"); can.paste(img, (0, y + 12)); y += img.height + 14
    can.save(path)


if __name__ == "__main__":
    main()
