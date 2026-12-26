#!/usr/bin/env python3
"""Round 103 gate M-syn: synthetic bars of known overhang painted (round-17 synth.paint) into real
mapped line crops; the same tracer recovers the end.  Free space = trace zone above empty
(everything above 0.75 line heights over the centre erased, as in round 17); busy = writing above.
Writes results103/method_control.json."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common103 as c
import numpy as np
from gallows17 import synth

N_PER = 100


def covered_words(blobs, x_start, xr, p):
    return sum(1 for a, b in blobs if a > x_start and b <= xr + c.EDGE_TOL * p)


def main():
    rng = np.random.default_rng(c.SEED)
    L = [l for l in c.jload("measure.json")["lines"] if l["tier"] == "count"]
    m17 = json.loads((c.BASE / "results17" / "measure.json").read_text())
    pages, recs = m17["pages"], {r["line_id"]: r for r in m17["records"]}
    PT = c.G.page_table()
    order = rng.permutation(len(L))
    out = dict(free=[], busy=[])
    cache = {}
    for idx in order:
        l = L[idx]
        if all(len(out[k]) >= N_PER for k in out):
            break
        if l["page"] not in cache:
            cache.clear()
            cache[l["page"]] = c.G.darkness_for(l["page"], PT[l["page"]], pages[l["page"]]["theta"])[0]
        dark = cache[l["page"]]
        r = recs[l["line_id"]]
        g0 = r["geo"]
        geo = dict(cy=g0["cy"] + g0["r0"], p=g0["p"], x0=g0["x0"] + g0["c0"], x1=g0["x1"] + g0["c0"], top=g0["top"])
        crop, g = c.M.crop_line(dark, geo)
        p, cy = g["p"], g["cy"]
        ink0, _ = c.M.ink_of(crop, g)
        b0, b1 = int(max(0, cy - 1.2 * p)), int(max(0, cy - 0.8 * p))
        busy = ink0[b0:b1, int(g["x0"]):int(g["x1"])].any(0).mean() if b1 > b0 else 0.0
        regimes = [k for k in ("free", "busy") if len(out[k]) < N_PER and not (k == "busy" and (busy < c.C.ABOVE_BUSY or g["top"]))]
        if not regimes:
            continue
        blobs = c.W.word_blobs(ink0, cy, p, g["x0"], g["x1"], gap=r["seg"]["gap"])
        if len(blobs) < 3:
            continue
        for regime in regimes:
            base = crop.copy()
            if regime == "free":                                   # as round 17: the line above erased
                base[:int(max(0, cy - 0.75 * p))] = 0
            bink, _ = c.M.ink_of(base, g)
            z = bink[int(max(0, cy - 1.3 * p)):int(cy - 0.3 * p)].any(0)
            ok_x = [x for x in range(int(blobs[0][0]), int(blobs[-2][1]))
                    if not z[max(0, int(x - 0.3 * p)):int(x + 0.4 * p)].any()]
            if not ok_x:
                continue
            x_start = float(rng.choice(ok_x))                  # a stem where no other ascender rises
            ov = float(rng.uniform(0.3, 4.0))
            x_end = min(g["x1"] - 0.1 * p, x_start + 0.25 * p + ov * p)
            kind = str(rng.choice(["line", "loop", "hook"]))
            h = float(rng.uniform(0.75, 1.05)) if regime == "free" else float(rng.uniform(0.55, 0.7))
            painted, info = synth.paint(base, g, x_start, x_end, h, rng, kind=kind)
            ink, _ = c.M.ink_of(painted, g)
            st = c.trace(ink, cy, p, x_start - 0.15 * p, x_start + 0.3 * p, top=g["top"])
            true_end = info["x_end"]
            rec = dict(line_id=l["line_id"], kind=kind, overhang=ov, found=st is not None, clipped=bool(st["clipped"]) if st else None)
            if st is not None:
                err = (st["xr"] - true_end) / p
                rec.update(err=float(err), ok=bool(abs(err) <= 0.15),
                           cw_true=covered_words(blobs, x_start, true_end, p), cw_meas=covered_words(blobs, x_start, st["xr"], p))
            out[regime].append(rec)
    summ = {}
    for k, v in out.items():
        f = [x for x in v if x["found"]]
        summ[k] = dict(n=len(v), found=len(f) / max(1, len(v)), end_ok=float(np.mean([x["ok"] for x in f])) if f else None,
                       cw_exact=float(np.mean([x["cw_true"] == x["cw_meas"] for x in f])) if f else None,
                       median_abs_err=float(np.median([abs(x["err"]) for x in f])) if f else None,
                       by_kind={kk: float(np.mean([x["ok"] for x in f if x["kind"] == kk])) for kk in ("line", "loop", "hook")})
    fr = summ["free"]
    summ["gate_M_syn"] = bool(fr["found"] >= 0.9 and fr["end_ok"] >= 0.8 and fr["cw_exact"] >= 0.8)
    c.jdump(dict(summary=summ, trials=out), "method_control.json")
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
