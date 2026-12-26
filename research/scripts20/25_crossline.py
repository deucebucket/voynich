#!/usr/bin/env python3
"""Round 20 supplementary: adjacent identical words ACROSS line breaks (same page), natural and pseudo views,
vs the within-page word shuffle (100 seeds).  Round 19's doubling event is same-line only; a litany repeats its
response at the line boundary, which that event cannot see.  Also counts exact consecutive identical lines (natural).
Voynich is run too (its line-break repeats are the matched reference).  Output: results20/crossline.json
"""
import sys, json, pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts19"))
import numpy as np
import common19 as C

NS = 100


def stat(T, wid):
    same_pg = T.pg[:-1] == T.pg[1:]
    eq = same_pg & (wid[:-1] == wid[1:])
    cross = eq & (T.ln[:-1] != T.ln[1:])
    within = eq & (T.ln[:-1] == T.ln[1:])
    return int(within.sum()), int(cross.sum())


def run(T):
    w0, c0 = stat(T, T.wid)
    ws, cs = [], []
    for s in range(NS):
        w, c = stat(T, C.shuffled_wid(T, 20250 + s))
        ws.append(w); cs.append(c)
    # consecutive identical lines (natural view meaningful)
    lines, key = [], None
    for i in range(T.n):
        if T.ln[i] != key:
            lines.append([]); key = T.ln[i]
        lines[-1].append(T.wid[i])
    lp = [T.pg[0]]
    same_line = sum(1 for a, b in zip(lines, lines[1:]) if a == b)
    return {"same_line_pairs": C.summ(w0, ws), "cross_line_pairs": C.summ(c0, cs), "identical_consecutive_lines": same_line, "n_lines": len(lines)}


def main():
    G = json.load(open(BASE / "data20" / "genres20.json"))
    out = {}
    for g in G:
        for view, key in (("natural", "tokens_natural"), ("pseudo", "tokens_pseudo")):
            out[f"{g}:{view}"] = run(C.Text(G[g][key], g))
            r = out[f"{g}:{view}"]["cross_line_pairs"]
            print(g, view, r["real"], round(r["null_mean"], 1), r["z"], out[f"{g}:{view}"]["identical_consecutive_lines"], flush=True)
    T = C.load_text("voynich_running")
    out["voynich"] = run(T)
    r = out["voynich"]["cross_line_pairs"]
    print("voynich", r["real"], r["null_mean"], r["z"])
    for n in ("latin_bede", "italian_dante"):
        for seg in ("natural", "pseudo"):
            out[f"{n}:{seg}"] = run(C.load_text(n, seg))
    C.RES = BASE / "results20"
    json.dump(out, open(BASE / "results20" / "crossline.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))


if __name__ == "__main__":
    main()
