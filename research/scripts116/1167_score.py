#!/usr/bin/env python3
"""Round 116 step 7: score round 116 and the round 112 / 115 baselines on the gold windows (prereg sections 4, 5, 7).

Methods (frame x intervals on each gold window's line):
  r116        var/round116/seg (frozen weights, full ensemble)
  r116_noctc  ablation without the CTC peaks (b) = (a)+(c)+(d);  r116_a  ablation (a) only
  r112        data112 glyph_instances box_frame x ranges (ZL forced alignment)
  r115        data115 ink115 glyph boxes (page fractions -> page px -> frame x at the box mid-height)
Nulls (30 seeds each): N1 random cuts (same boundary count as r116 per window, uniform in the window's ink span);
N2 even pitch (segments end to end, widths drawn from r116's width distribution, random phase).
Type accuracy: variants folded (prereg); also reported with gold 'c' read as EVA 'e' (deviation D2).
Outputs: results116/gold_eval.json, results116/before_after.json.
"""
import collections
import gzip
import json
import math
import sys

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib116 as L  # noqa: E402
import score116 as SC  # noqa: E402


def gold_windows():
    wins = {w["wid"]: w for w in json.loads((L.RES / "gold" / "windows.json").read_text())["windows"]
            if w["set"] == "test"}
    gold = json.loads((L.RES / "gold" / "gold.json").read_text())["windows"]
    G = {}
    for wid, gl in gold.items():
        W = wins[wid]
        G[wid] = [(W["xl"] + g["L"] * L.GRID * W["p"], W["xl"] + g["R"] * L.GRID * W["p"], g["t"]) for g in gl]
    return wins, G


def r116_segs(dirname, lines_needed):
    out = {}
    by_page = collections.defaultdict(set)
    for lid in lines_needed:
        by_page[lid.split(":")[0]].add(lid)
    for page, lids in by_page.items():
        f = L.VAR / dirname / f"{page}.json.gz"
        if not f.exists():
            continue
        for ln in json.load(gzip.open(f, "rt")):
            if ln["line"] in lids:
                out[ln["line"]] = [(s["x0"], s["x1"], s["type"]) for s in ln["segs"]]
    return out


def r112_segs(lines_needed):
    out = collections.defaultdict(list)
    for r in L.read_jsonl_gz(L.INST112):
        if r["line"] in lines_needed:
            b = r["box_frame"]
            out[r["line"]].append((b[0], b[2], r["eva"]))
    return out


def r115_segs(lines_needed, wins_by_line):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    out = collections.defaultdict(list)
    sizes = {}
    for r in L.read_jsonl_gz(L.INK115):
        if r["line"] not in lines_needed:
            continue
        page = r["page"]
        if page not in sizes:
            with Image.open(L.image_path(page)) as im:
                sizes[page] = im.size
        Wp, Hp = sizes[page]
        W = wins_by_line[r["line"]]
        for g in r["glyphs"]:
            if g.get("t") == " " or "box" not in g:
                continue
            x0, y0, x1, y1 = g["box"]
            ym = (y0 + y1) / 2 * Hp
            P = L.to_frame([[x0 * Wp, ym], [x1 * Wp, ym]], W["theta"], W["ty"])
            out[r["line"]].append((float(min(P[:, 0])), float(max(P[:, 0])), g["t"]))
    return out


def counts_for(segs_by_line, wins, G, ctoe=False):
    cs = []
    for wid in sorted(G):
        W = wins[wid]
        gold = [(a, b, ("e" if (ctoe and t == "c") else t)) for a, b, t in G[wid]]
        segs = segs_by_line.get(W["line"], [])
        cs.append(SC.window_counts(segs, gold, W["p"]))
    return cs


def null_segs(r116, wins, G, seed, kind, widths):
    rng = np.random.default_rng(seed)
    out = {}
    for wid in sorted(G):
        W = wins[wid]
        gl = G[wid]
        s0, s1 = min(g[0] for g in gl), max(g[1] for g in gl)
        real = [s for s in r116.get(W["line"], []) if s0 <= (s[0] + s[1]) / 2 <= s1]
        if kind == "N1":
            nb = max(2, len({round(x, 1) for s in real for x in s[:2]}))
            cuts = np.sort(rng.uniform(s0, s1, nb))
            segs = [(cuts[i], cuts[i + 1], None) for i in range(len(cuts) - 1)]
        else:
            x = s0 - rng.uniform(0, 1) * np.median(widths) * W["p"]
            segs = []
            while x < s1:
                wd = rng.choice(widths) * W["p"]
                segs.append((x, x + wd, None))
                x += wd
        out[W["line"]] = segs
    return out


def main():
    wins, G = gold_windows()
    empty = sorted(w for w, g in G.items() if not g)
    G = {w: g for w, g in G.items() if g}
    need = {wins[w]["line"] for w in G}
    by_line = {wins[w]["line"]: wins[w] for w in G}
    methods = {}
    for name, d in (("r116", "seg"), ("r116_noctc", "seg_noctc"), ("r116_a", "seg_a_only")):
        segs = r116_segs(d, need)
        if segs:
            methods[name] = segs
    methods["r112"] = r112_segs(need)
    methods["r115"] = r115_segs(need, by_line)
    res = dict(n_windows=len(G), windows_without_gold=empty, n_gold=sum(len(v) for v in G.values()), methods={})
    counts = {}
    for m, segs in methods.items():
        cs = counts_for(segs, wins, G)
        counts[m] = cs
        s = SC.summarize(cs)
        s["type_acc_c_as_e"] = SC.summarize(counts_for(segs, wins, G, ctoe=True))["type_acc"]
        res["methods"][m] = s
    ci, diffs = SC.bootstrap(counts)
    for m in counts:
        res["methods"][m]["ci"] = ci[m]
    res["paired_diff_ci"] = diffs
    # nulls
    r116 = methods.get("r116", {})
    widths = np.array([(s[1] - s[0]) / wins_by_p for line, segs in r116.items()
                       for wins_by_p in [by_line[line]["p"]] for s in segs]) if r116 else np.array([0.3])
    nulls = {}
    for kind in ("N1", "N2"):
        F, O = [], []
        for seed in range(30):
            ns = null_segs(r116, wins, G, 1000 + seed, kind, widths)
            s = SC.summarize(counts_for(ns, wins, G))
            F.append(s["F1"]); O.append(s["one"])
        F, O = np.array(F), np.array(O)
        rf, ro = res["methods"]["r116"]["F1"], res["methods"]["r116"]["one"]
        nulls[kind] = dict(F1=dict(mean=F.mean(), sd=F.std(ddof=1), z=(rf - F.mean()) / max(F.std(ddof=1), 1e-9),
                                   ratio=rf / max(F.mean(), 1e-9)),
                           one=dict(mean=O.mean(), sd=O.std(ddof=1), z=(ro - O.mean()) / max(O.std(ddof=1), 1e-9),
                                    ratio=ro / max(O.mean(), 1e-9)), seeds=30)
    res["nulls"] = nulls
    # strata
    strata = {}
    for key in ("hand", "cls", "section"):
        for val in sorted({wins[w][key] for w in G}, key=str):
            ids = [i for i, w in enumerate(sorted(G)) if wins[w][key] == val]
            strata[f"{key}={val}"] = {m: {k: round(v, 3) if isinstance(v, float) else v
                                          for k, v in SC.summarize([counts[m][i] for i in ids]).items()}
                                      for m in counts}
    res["strata"] = strata
    m = res["methods"]
    T = dict(
        T1=dict(rule="r116 one-glyph share >= 0.70", value=m["r116"]["one"], ci=m["r116"]["ci"]["one"],
                pass_=m["r116"]["one"] >= 0.70),
        T2=dict(rule="r116 F1 CI wholly above r112 F1 CI", r116=m["r116"]["ci"]["F1"], r112=m["r112"]["ci"]["F1"],
                pass_=m["r116"]["ci"]["F1"][0] > m["r112"]["ci"]["F1"][1]),
        T3=dict(rule="r116 F1 CI wholly above r115 F1 CI", r116=m["r116"]["ci"]["F1"], r115=m["r115"]["ci"]["F1"],
                pass_=m["r116"]["ci"]["F1"][0] > m["r115"]["ci"]["F1"][1]),
        nulls=dict(rule="z >= 3 vs N1 and N2 for F1 and one-glyph",
                   pass_=all(nulls[k][x]["z"] >= 3 for k in nulls for x in ("F1", "one"))))
    res["targets"] = T
    L.dump(L.RES / "gold_eval.json", res, indent=1)
    rows = []
    for name in ("r112", "r115", "r116_a", "r116_noctc", "r116"):
        if name in m:
            x = m[name]
            rows.append(dict(method=name, one_glyph=round(x["one"], 3), one_ci=[round(v, 3) for v in x["ci"]["one"]],
                             F1=round(x["F1"], 3), F1_ci=[round(v, 3) for v in x["ci"]["F1"]], P=round(x["P"], 3),
                             R=round(x["R"], 3), type_acc=None if x["type_acc"] is None else round(x["type_acc"], 3),
                             type_acc_c_as_e=None if x["type_acc_c_as_e"] is None else round(x["type_acc_c_as_e"], 3),
                             type_n=x["type_n"], nseg=x["nseg"]))
    L.dump(L.RES / "before_after.json", dict(note="gold windows (72, 434 glyphs); prereg section 4 metrics", rows=rows),
           indent=1)
    for r in rows:
        L.log("1167_score", json.dumps(r))
    L.log("1167_score", "targets " + json.dumps({k: v["pass_"] for k, v in T.items()}) + " nulls " +
          json.dumps({k: {x: round(v[x]["z"], 1) for x in ("F1", "one")} for k, v in nulls.items()}))
    _ = math


if __name__ == "__main__":
    main()
