#!/usr/bin/env python3
"""Round 105: space-blind alignment of units to ink pieces with two EM rounds (prereg 'Common instrument'
steps 4-7), then junction records with labels attached afterwards.

Inputs  results105/work/pages/*.json (1051)
Outputs results105/work/junctions.json (all junction records), results105/work/lines.json (line records
        for T3), results105/em.json (EM widths and move priors), results105/pages_used.json
EM groups: one per Voynich hand family (font v3 start) and one per control set (uniform start).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import collections
import json
import math
import sys
import time
import pathlib
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts86"))
import lib105 as X  # noqa: E402

PAGES = X.RES / "work" / "pages"
EXCLUDE_SHIFTED = {"f31r", "f35r", "f49r", "f57r"}   # round 46 (PR #430): round-17 mapping off by one line
PAGE_GATE = 0.60
EM_ROUNDS = 2
SHRINK = 5.0


def load_sets():
    tok = X.L.load_corpus("voynich_running", version="10b")
    para = [t for t in tok if t.get("lt") == "paragraph"]
    TL = X.transcription_lines(para)
    import common86 as C86
    gaps, _ = C86.gap_map(tok)
    lines, used = [], []
    for f in sorted(PAGES.glob("*.json")):
        d = json.loads(f.read_text())
        if d["kind"] == "voynich":
            pid = d["pid"]
            if pid in EXCLUDE_SHIFTED:
                used.append({"pid": pid, "used": False, "why": "round-46 shifted mapping"})
                continue
            ok = [l for l in d["lines"] if abs(l["lr"]) < X.LR_MAX]
            if d["source"] != "manifest" and len(ok) < PAGE_GATE * d["n_tlines"]:
                used.append({"pid": pid, "used": False, "why": f"page gate {len(ok)}/{d['n_tlines']}"})
                continue
            tl = {t["ln"]: t for t in TL[pid]}
            for l in ok:
                t = tl[l["ln"]]
                if t["brk"] or len(t["units"]) < 2:
                    continue
                g = gaps.get(l["ln"], set())
                labs = list(t["labs"])
                # drawing gaps: junction between running words k and k+1 (1-based k)
                for j in range(len(labs)):
                    if labs[j] != "N" and (t["widx"][j] + 1) in g:
                        labs[j] = "D"
                hd = t["hd"] if t["hd"] in ("1", "2", "3", "5") else "x"
                lines.append({"set": "voynich", "em": f"voy_h{hd}", "page": pid, "key": l["ln"],
                              "source": d["source"], "hd": t["hd"], "se": t["se"], "cu": t["cu"],
                              "units": t["units"], "labs": labs, "pieces": l["pieces"], "lr": l["lr"]})
            used.append({"pid": pid, "used": True, "source": d["source"], "hd": d["hd"], "se": d["se"], "cu": d["cu"],
                         "n_lines": sum(1 for x in lines if x["page"] == pid), "n_tlines": d["n_tlines"]})
        else:
            tl = {t["ln"]: t for t in d["tlines"]}
            for l in d["lines"]:
                if abs(l["lr"]) >= X.LR_MAX:
                    continue
                t = tl[l["ln"]]
                lines.append({"set": d["set"], "em": d["set"], "page": d["pid"], "key": l["ln"], "source": "tracked",
                              "hd": None, "se": d["se"], "cu": None, "kind": d["kind"], "units": t["units"],
                              "labs": t["labs"], "pieces": l["pieces"], "lr": l["lr"]})
    return lines, used


CTL_FONT = next((p for p in ("/usr/share/fonts/google-noto/NotoSerif-Regular.ttf", "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf") if __import__("os").path.exists(p)), "/usr/share/fonts/google-noto/NotoSerif-Regular.ttf")
ARGS = {"ctl_start": "uniform", "suffix": "", "only_controls": False, "voy_start": "font", "only_voynich": False}


def serif_widths():
    """Deviation D2 (post hoc): advance widths of a printed serif font (Noto Serif) as the controls' start
    widths, the analogue of font v3 for the Voynich; characters missing from the font get the median."""
    from fontTools.ttLib import TTFont
    f = TTFont(CTL_FONT)
    cmap, hm = f.getBestCmap(), f["hmtx"]
    upm = f["head"].unitsPerEm
    w = {}
    for cp, g in cmap.items():
        if cp < 0x2FFFF:
            w[chr(cp)] = hm[g][0] / upm
    return w


def start_widths(em):
    if em.startswith("voy_h"):
        if ARGS["voy_start"] == "uniform":          # round 105b: uniform start, as the CATMuS controls
            return {}
        h = em[5:]
        return dict(X.font_widths(h if h != "x" else None))
    if ARGS["ctl_start"] == "serif":
        return serif_widths()
    return {}


def align_line(args):
    ln, W, pen = args
    ew = [X.unit_width(u, W) if W else 0.5 for u in ln["units"]]
    pw = [b - a for a, b in ln["pieces"]]
    res = X.align(pw, ew, pen)
    if res is None:
        return None
    gaps = [ln["pieces"][k + 1][0] - ln["pieces"][k][1] for k in range(len(pw) - 1)]
    jv = X.junction_values(res, gaps, len(ew))
    return {"s": res["s"], "moves": {f"{a},{b}": v for (a, b), v in res["moves"].items()},
            "one": [(ln["units"][i], w, p) for i, w, p in res["one"]], "jv": jv, "logZ": res["logZ"],
            "med_e": float(np.median(ew)), "ew": ew,
            "post_last": res["post"].get(len(ew) - 1, {}),
            "post_first": res["post"].get(1, {})}


def em_update(W0, results, pen_old):
    num, den = collections.defaultdict(float), collections.defaultdict(float)
    mv = collections.Counter()
    for r in results:
        if r is None:
            continue
        for u, w, p in r["one"]:
            num[u] += p * w
            den[u] += p
        for k, v in r["moves"].items():
            mv[tuple(int(x) for x in k.split(","))] += v
    # scale: widths are relative (s is per line), so renormalise to the start's median
    W = {}
    units = set(num) | set(W0)
    for u in units:
        w0 = W0.get(u, 0.5)
        W[u] = (SHRINK * w0 + num[u]) / (SHRINK + den[u]) if den[u] > 0 else w0
    tot = sum(mv.values())
    pen = {}
    base = mv.get((1, 1), 1.0)
    for m in X.MOVES:
        pen[m] = float(np.clip(-math.log(max(mv.get(m, 0.0), 1e-3) / base), 0.0, 8.0)) if tot > 0 else pen_old[m]
    return W, pen


def main():
    t0 = time.time()
    lines, used = load_sets()
    if ARGS["only_controls"]:
        lines = [l for l in lines if l["set"] != "voynich"]
    elif ARGS["only_voynich"]:
        lines = [l for l in lines if l["set"] == "voynich"]
    elif not ARGS["suffix"]:
        X.jdump(used, X.RES / "pages_used.json")
    groups = collections.defaultdict(list)
    for i, ln in enumerate(lines):
        groups[ln["em"]].append(i)
    print(f"{len(lines)} lines in {len(groups)} EM groups", flush=True)
    emlog, final = {}, {}
    with Pool(2) as pool:
        for gname, idx in sorted(groups.items()):
            W = start_widths(gname)
            pen = dict(X.PEN0)
            hist = []
            for rnd in range(EM_ROUNDS + 1):
                res = pool.map(align_line, [(lines[i], W, pen) for i in idx], chunksize=16)
                lz = float(np.mean([r["logZ"] / len(r["ew"]) for r in res if r]))
                hist.append({"round": rnd, "mean_logZ_per_unit": lz, "n_failed": sum(r is None for r in res)})
                if rnd < EM_ROUNDS:
                    W, pen = em_update(W if W else {}, res, pen)
            for i, r in zip(idx, res):
                final[i] = r
            emlog[gname] = {"n_lines": len(idx), "history": hist, "pen": {f"{a},{b}": v for (a, b), v in pen.items()},
                            "widths": W}
            print(f"{gname}: {len(idx)} lines, {hist} ({time.time() - t0:.0f}s)", flush=True)
    sfx = ARGS["suffix"]
    X.jdump(emlog, X.RES / f"em{sfx}.json")
    junc, lrec = [], []
    for i, ln in enumerate(lines):
        r = final.get(i)
        if r is None:
            continue
        unitw = r["s"] * r["med_e"]
        m = len(ln["pieces"])
        for j, (lab, jv) in enumerate(zip(ln["labs"], r["jv"])):
            junc.append({"set": ln["set"], "page": ln["page"], "key": ln["key"], "j": j + 1, "hd": ln["hd"],
                         "se": ln["se"], "cu": ln["cu"], "source": ln["source"], "lab": lab,
                         "left": ln["units"][j], "right": ln["units"][j + 1],
                         "g": jv["eg"] / unitw, "g_map": jv["g_map"] / unitw, "pb": jv["pb"],
                         "pmap": jv["pmap"], "anch": jv["pmap"] >= 0.9, "map": jv["map"] if jv["map"] != "in" else -1})
        blanks = [(ln["pieces"][k + 1][0] - ln["pieces"][k][1]) / unitw for k in range(m - 1)]
        lrec.append({"set": ln["set"], "page": ln["page"], "key": ln["key"], "hd": ln["hd"], "se": ln["se"],
                     "cu": ln["cu"], "source": ln["source"], "units": ln["units"], "labs": ln["labs"],
                     "pieces": ln["pieces"], "s": r["s"], "med_e": r["med_e"], "ew": r["ew"],
                     "post_last": r["post_last"], "blanks": blanks, "lr": ln["lr"],
                     "jv_last": r["jv"][-1] if r["jv"] else None})
    X.jdump(junc, X.RES / "work" / f"junctions{sfx}.json")
    X.jdump(lrec, X.RES / "work" / f"lines{sfx}.json")
    print(f"done: {len(junc)} junctions, {len(lrec)} lines, {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--ctl-start", default="uniform", choices=["uniform", "serif"])
    ap.add_argument("--suffix", default="")
    ap.add_argument("--only-controls", action="store_true")
    ap.add_argument("--only-voynich", action="store_true")
    ap.add_argument("--voy-start", default="font", choices=["font", "uniform"])
    a = ap.parse_args()
    ARGS.update(ctl_start=a.ctl_start, suffix=a.suffix, only_controls=a.only_controls, voy_start=a.voy_start,
                only_voynich=a.only_voynich)
    main()
