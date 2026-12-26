#!/usr/bin/env python3
"""Round 64: star fill colour per figure from the round-24 pigment classifier (PREREG64 section 1, Star colour).
Shares are of the non-vellum, in-page pixels of the star box at the classifier's half resolution.
-> results64/starcolour.json"""
import json, sys
import numpy as np
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent / "scripts24"))
from lib64 import *
import paintlib24 as pl

def fill(sh, cut):
    y, g, o = sh["yellow_ochre"], sh["green"], sh["blue"] + sh["red_brown"] + sh["other_pigment"]
    if y >= cut and y >= g: return "yellow"
    if g >= cut and g > y: return "green"
    if o >= cut: return "other"
    return "none"

def main():
    figs = json.load(open(OUT / "figures_geom.json"))
    cache = {}; out = {}
    for f in figs:
        if not f["star_box"]: out[f["fid"]] = None; continue
        img = PANEL[f["panel"]]["image"]
        if img not in cache:
            cache[img] = pl.classify(pl.load_rgb(SRC / img))["cls"]
        cls = cache[img]
        x0, y0, x1, y1 = [int(round(v * pl.SCALE)) for v in f["star_box"]]
        c = cls[max(0, y0):y1 + 1, max(0, x0):x1 + 1]
        nv = c[(c != pl.VELLUM) & (c != pl.OUTSIDE)]
        n = max(int(nv.size), 1)
        sh = {pl.CLASS_NAMES[k]: round(float((nv == k).sum()) / n, 4) for k in (pl.INK, pl.GREEN, pl.BLUE, pl.RED, pl.YELLOW, pl.OTHER)}
        out[f["fid"]] = dict(n_nonvellum=int(nv.size), n_box=int(c.size), outside=int((c == pl.OUTSIDE).sum()), shares=sh,
                             fill=fill(sh, 0.15), fill05=fill(sh, 0.05), fill30=fill(sh, 0.30))
    json.dump(out, open(OUT / "starcolour.json", "w"), indent=1)
    from collections import Counter
    for k in ("fill", "fill05", "fill30"):
        print(k, Counter(v[k] for v in out.values() if v))

if __name__ == "__main__":
    main()
