#!/usr/bin/env python3
"""Round 112 controls P1, P2 and N2 (prereg section 5) on the frozen classifier.  N1 is in 1126_evaluate.py.

P1 planted intrusions: 300 seeded CLEAN instances off the dev pages (seed 112201).  The own strokes of a random
   unit of line n-1 (or n+1) of the same page are copied and translated into the instance's window, in the
   interline zone (between the window edge and the line's core band), so that >= 0.4 p of their length lies
   inside the window.  Attribution as for real strokes: points in line n's core band make the copy line n's
   (then it is not foreign and the plant is missed); otherwise it is floating and keeps its tracer component,
   i.e. the donor line.  Target: INTRUSION recall >= 0.80.
P2 planted fragments: 300 seeded CLEAN instances (seed 112202); own strokes are deleted, longest first, until the
   own length is below 0.4 x median.  Target: FRAGMENT or AMBIGUOUS recall >= 0.80.
N2 top lines: first mapped line of a page with no mapped line above; INTRUSION-from-above rate there must be
   <= 0.5 x the book-wide INTRUSION-from-above rate.
-> results112/controls.json
"""
import collections
import copy
import importlib.util
import json
import random
import sys

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib112 as L  # noqa: E402

spec = importlib.util.spec_from_file_location("cl", L.BASE / "scripts112" / "1122_classify.py")
CL = importlib.util.module_from_spec(spec)
spec.loader.exec_module(CL)
M = importlib.import_module("1121_metrics")


def params():
    P = json.loads(json.dumps(CL.PARAMS))
    f = L.RES / "params_tuned.json"
    if f.exists():
        for k, v in json.loads(f.read_text()).items():
            P[k].update(v) if isinstance(v, dict) else P.__setitem__(k, v)
    return P


def strokes_frame(page, theta, ty):
    sf, _ = L.stroke_file(page)
    S = json.loads(sf.read_text())["strokes"]
    out = {}
    for s in S:
        Q, w = M.resample(L.to_frame(np.asarray(s["pts"], float), theta, ty))
        out[s["id"]] = (Q, w)
    return out


def main():
    P = params()
    pages, insts, _, _ = CL.run(P)
    pinfo = {d["page"]: d for d in pages}
    lines = {ln["line"]: ln for d in pages for ln in d["lines"]}
    by_line = collections.defaultdict(list)
    for r in insts:
        by_line[r["line"]].append(r)
    med_len = CL.medians(insts, "own_len", P)
    med_w = CL.medians(insts, "width", P)
    clean = [r for r in insts if not r["labels"] and r["page"] not in L.DEV_PAGES]
    res = {}

    # ---------------- P1
    rng = random.Random(112201)
    targets = rng.sample(clean, min(300, len(clean)))
    cache = {}
    det, n_done, missed_core = 0, 0, 0
    for r in sorted(targets, key=lambda r: r["page"]):
        pg = pinfo[r["page"]]
        if r["page"] not in cache:
            cache.clear()
            cache[r["page"]] = strokes_frame(r["page"], pg["theta"], pg["ty"])
        SF = cache[r["page"]]
        ln = lines[r["line"]]
        cy, p = ln["cy"], ln["p"]
        num = r["line"].split(".", 1)[1]
        donors = []
        for dl, sgn in ((str(int(num) - 1) if num.isdigit() else None, -1), (str(int(num) + 1) if num.isdigit() else None, +1)):
            key = f"{r['page']}.{dl}"
            if dl and key in by_line:
                donors += [(d, sgn) for d in by_line[key] if d["strokes"]]
        if not donors:
            continue
        d, sgn = rng.choice(donors)
        Qs = [SF[s][0] for s in d["strokes"] if s in SF]
        Ws = [SF[s][1] for s in d["strokes"] if s in SF]
        if not Qs:
            continue
        Q = np.concatenate(Qs); W = np.concatenate(Ws)
        x0, y0, x1, y1 = r["cell"]
        # interline zone of the window, on the donor's side
        if sgn < 0:
            zy0, zy1 = y0, cy + M.CORE[0] * p
        else:
            zy0, zy1 = cy + M.CORE[1] * p, y1
        zc = ((x0 + x1) / 2, (zy0 + zy1) / 2)
        Qc = Q - Q.mean(0) + np.array(zc)
        inwin = (Qc[:, 0] >= x0) & (Qc[:, 0] <= x1) & (Qc[:, 1] >= y0) & (Qc[:, 1] <= y1)
        planted = float(W[inwin].sum()) / p
        if planted < 0.4:
            continue
        n_done += 1
        incore = ((Qc[:, 1] - cy) / p >= M.CORE[0]) & ((Qc[:, 1] - cy) / p <= M.CORE[1])
        r2 = copy.deepcopy(r)
        if incore.any():
            missed_core += 1      # attributed to line n by core share: not foreign
            r2["own_len"] += planted
        else:
            r2["foreign"] += planted
            r2["foreign_by"][d["line"].split(".", 1)[1]] = r2["foreign_by"].get(d["line"].split(".", 1)[1], 0) + planted
        r2["total"] += planted
        lab = CL.classify(r2, med_len, med_w, ln, pg, P)
        det += "INTRUSION" in lab
    res["P1_planted_intrusions"] = dict(n=n_done, detected=det, recall=round(det / max(n_done, 1), 4),
                                        attributed_to_own_line_by_core=missed_core, target=0.80,
                                        passed=det / max(n_done, 1) >= 0.80)

    # ---------------- P2
    rng = random.Random(112202)
    targets = rng.sample(clean, min(300, len(clean)))
    det = 0
    for r in targets:
        ml = med_len[(r["eva"], r["hand"])]
        sl = sorted(r["stroke_len"].items(), key=lambda kv: -kv[1])
        own = r["own_len"]
        r2 = copy.deepcopy(r)
        for sid, v in sl:
            if own < 0.4 * ml:
                break
            own -= v
        r2["own_len"] = max(own, 0.0)
        if r2["own_len"] >= 0.4 * ml:
            r2["own_len"] = 0.39 * ml          # strokes not separable: cut the length directly
        r2["above"] = r2["above"] * (r2["own_len"] / max(r["own_len"], 1e-6))
        lab = CL.classify(r2, med_len, med_w, lines[r["line"]], pinfo[r["page"]], P)
        det += ("FRAGMENT" in lab) or ("AMBIGUOUS" in lab)
    res["P2_planted_fragments"] = dict(n=len(targets), detected=det, recall=round(det / max(len(targets), 1), 4), target=0.80,
                                       passed=det / max(len(targets), 1) >= 0.80)

    # ---------------- N2
    def from_above(r):
        if "INTRUSION" not in r["labels"] or not r["foreign_by"]:
            return False
        num = r["line"].split(".", 1)[1]
        return any(k.isdigit() and num.isdigit() and int(k) < int(num) for k in r["foreign_by"])
    book = sum(from_above(r) for r in insts) / len(insts)
    tops = []
    for d in pages:
        ls = sorted(d["lines"], key=lambda l: l["cy"])
        if ls:
            tops.append(ls[0]["line"])
    top_r = [r for ln in tops for r in by_line[ln]]
    rate = sum(from_above(r) for r in top_r) / max(len(top_r), 1)
    res["N2_top_lines"] = dict(n_lines=len(tops), n_instances=len(top_r), intrusion_from_above_rate=round(rate, 4),
                               book_rate=round(book, 4), ratio=round(rate / book, 3) if book else None, target_ratio_max=0.5,
                               passed=rate <= 0.5 * book,
                               note="top line = first mapped line of the page; anything above it is not text of a mapped line")
    L.dump(L.RES / "controls.json", res)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
