#!/usr/bin/env python3
"""Round 64: link each figure to a ZL Lz label of its ring (PREREG64 section 1, Label).
ZL label groups (a new group at each @Lz locus) are partitioned, in order, into the panel's rings (outer -> inner) so that
block sizes best match the ring figure counts; labels with no clock position (the centre labels) are dropped.
Within a ring: circular order-preserving alignment of labels to figures by clock angle (1 h = 30 deg), gap cost 25 deg;
links with |angle difference| > 25 deg are flagged and not used.  -> results64/labels.json"""
import json, re, sys, itertools
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent / "scripts10"))
from lib64 import *
from lib10 import tokenize

GAP = 25.0
RING_ORDER = ["outer", "middle", "inner"]

def clean(t):
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    t = t.replace("{", "").replace("}", "").replace("?", "")
    return t

def zl_groups(p):
    groups, cur = [], []
    for line in open(ZL, encoding="utf-8", errors="replace"):
        m = re.match(r"<%s\.(\d+),([@&+=~])(\w+)>\s*(?:<!([\d:]+)>)?\s*(.*)" % re.escape(p), line)
        if not m: continue
        n, sep, typ, clk, txt = m.groups()
        if typ == "Lz":
            if sep == "@" and cur: groups.append(cur); cur = []
            if clk:
                h, mi = map(int, clk.split(":"))
                cur.append(dict(locus=f"{p}.{n}", clock=clk, angle=((h % 12) + mi / 60) * 30.0, raw=txt.strip(), text=clean(txt.strip())))
        else:
            if cur: groups.append(cur); cur = []
    if cur: groups.append(cur)
    return [g for g in groups if g]

def partition(groups, sizes):
    k = len(sizes); best = None
    for cuts in itertools.combinations(range(1, len(groups)), k - 1):
        b = [0, *cuts, len(groups)]
        blocks = [sum(len(g) for g in groups[b[i]:b[i + 1]]) for i in range(k)]
        cost = sum(abs(x - y) for x, y in zip(blocks, sizes))
        if best is None or cost < best[0]: best = (cost, b)
    b = best[1]
    return [[l for g in groups[b[i]:b[i + 1]] for l in g] for i in range(k)], best[0]

def ad(a, b):
    return abs((a - b + 180) % 360 - 180)

def align(F, L):
    """F, L sorted by angle; try every cyclic start of L, linear DP (match cost = angle diff, gap = GAP)."""
    best = None
    for s in range(len(L)):
        LL = L[s:] + L[:s]
        for t in range(len(F)):
            FF = F[t:] + F[:t]
            n, m = len(FF), len(LL)
            D = [[0.0] * (m + 1) for _ in range(n + 1)]; B = [[None] * (m + 1) for _ in range(n + 1)]
            for i in range(1, n + 1): D[i][0] = i * GAP; B[i][0] = "f"
            for j in range(1, m + 1): D[0][j] = j * GAP; B[0][j] = "l"
            for i in range(1, n + 1):
                for j in range(1, m + 1):
                    c = [(D[i - 1][j - 1] + ad(FF[i - 1]["angle"], LL[j - 1]["angle"]), "m"), (D[i - 1][j] + GAP, "f"), (D[i][j - 1] + GAP, "l")]
                    D[i][j], B[i][j] = min(c)
            if best is None or D[n][m] < best[0]:
                i, j, pairs = n, m, []
                while i or j:
                    b = B[i][j]
                    if b == "m": pairs.append((FF[i - 1], LL[j - 1])); i -= 1; j -= 1
                    elif b == "f": i -= 1
                    else: j -= 1
                best = (D[n][m], pairs)
        if len(F) == len(L):
            pass
    return best

def main():
    figs = json.load(open(OUT / "figures_geom.json"))
    out, summ = {}, {}
    for p in PANEL:
        G = zl_groups(p)
        rings = [r for r in RING_ORDER if any(f["panel"] == p and f["ring"] == r for f in figs)]
        sizes = [sum(1 for f in figs if f["panel"] == p and f["ring"] == r) for r in rings]
        blocks, cost = partition(G, sizes)
        summ[p] = dict(groups=[len(g) for g in G], rings=dict(zip(rings, sizes)), label_blocks=[len(b) for b in blocks], size_cost=cost, rings_detail={})
        for r, Lb in zip(rings, blocks):
            F = sorted([f for f in figs if f["panel"] == p and f["ring"] == r], key=lambda f: f["angle"])
            Lb = sorted(Lb, key=lambda l: l["angle"])
            first = Lb and min(Lb, key=lambda l: int(l["locus"].split(".")[1]))
            cost_r, pairs = align(F, Lb)
            nok = 0
            for f, l in pairs:
                d = ad(f["angle"], l["angle"])
                toks = tokenize(l["text"].split(".")[0].split(",")[0], version="10b")
                out[f["fid"]] = dict(locus=l["locus"], clock=l["clock"], label=l["text"], raw=l["raw"], first_word_glyphs=toks,
                                     dangle=round(d, 1), ok=d <= 25.0, zl_first=(l is first))
                nok += d <= 25.0
            summ[p]["rings_detail"][r] = dict(figures=len(F), labels=len(Lb), linked=len(pairs), within25=nok, mean_dangle=round(sum(ad(f["angle"], l["angle"]) for f, l in pairs) / max(1, len(pairs)), 1))
        print(p, summ[p])
    json.dump(dict(links=out, summary=summ), open(OUT / "labels.json", "w"), indent=1)

if __name__ == "__main__":
    main()
