#!/usr/bin/env python3
"""Round 106 T4 deviation D-T4 (2026-11-22, after round 46 / PR #430 reported that the line-box to ZL
line mapping is off by one on f31r, f35r, f49r, f57r).

1. +-1-line signature test on every page T4 uses: within page, correlation of box width (x1 - x0, in
   page pixels) with the transcribed line length (units + spaces) for the mapping as used (offset 0)
   and shifted by -1 / +1 line.  A page is flagged if a shifted offset fits better than offset 0 by
   more than 0.2 in correlation (and offset 0 is below 0.5).
2. T4 Voynich image test rerun with the four named pages and every flagged page excluded.
-> results106/t4_mapping_check.json
"""
import common106 as U
import collections, json
import numpy as np
import common73 as M
import importlib.util

log = U.Log("run1066_log.txt")
sp = importlib.util.spec_from_file_location("t4", U.HERE / "1064_t4_wrap.py")
T4 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(T4)
NAMED = {"f31r", "f35r", "f49r", "f57r"}


def main():
    voy, rows = M.voynich()
    _, allrecs = M.image_recs()
    byln = {r["ln"]: r for r in rows}
    rowpos = {r["ln"]: i for i, r in enumerate(rows)}
    pages = collections.OrderedDict()
    for x in allrecs:
        pages.setdefault(x["pg"], []).append(x)
    sig = {}
    for pg, xs in pages.items():
        widths = np.array([x["x1"] - x["x0"] for x in xs])
        res = {}
        for off in (-1, 0, 1):
            tl = []
            for x in xs:
                i = rowpos[x["ln"]] + off
                if 0 <= i < len(rows) and rows[i]["pg"] == pg:
                    tl.append(rows[i]["tot_raw"])
                else:
                    tl.append(np.nan)
            tl = np.array(tl, float)
            ok = np.isfinite(tl)
            res[off] = float(np.corrcoef(widths[ok], tl[ok])[0, 1]) if ok.sum() >= 4 and np.std(tl[ok]) > 0 else None
        best = max((v, k) for k, v in res.items() if v is not None) if any(v is not None for v in res.values()) else (None, None)
        flag = (res[0] is not None and best[1] != 0 and best[0] - res[0] > 0.2 and res[0] < 0.5)
        sig[pg] = {"r": res, "best_offset": best[1], "flag": bool(flag), "n_lines": len(xs)}
    flagged = sorted(p for p, v in sig.items() if v["flag"])
    log("pages", len(sig), "flagged by signature", flagged, "named in T4 set", sorted(NAMED & set(sig)))
    out = {"signature": sig, "flagged": flagged, "named_present": sorted(NAMED & set(sig)),
           "r0_median": float(np.nanmedian([v["r"][0] for v in sig.values() if v["r"][0] is not None]))}
    excl = NAMED | set(flagged)
    keep = [x for x in allrecs if x["pg"] not in excl]
    out["image_all_boxed_excluding"] = T4.test(*T4.voynich_image(voy, rows, keep), seed=10661)
    keep3 = [x for x in keep if x["indent"] <= 3.0]
    out["image_indent_le3_excluding"] = T4.test(*T4.voynich_image(voy, rows, keep3), seed=10662)
    keepn = [x for x in allrecs if x["pg"] not in NAMED]
    out["image_all_boxed_excluding_named_only"] = T4.test(*T4.voynich_image(voy, rows, keepn), seed=10663)
    for k in ("image_all_boxed_excluding", "image_indent_le3_excluding", "image_all_boxed_excluding_named_only"):
        v = out[k]
        log(k, {x: v[x] for x in ("n_pairs", "n_pages", "rho_w", "z", "p_one", "ci95")})
    U.jdump(out, "t4_mapping_check.json")


if __name__ == "__main__":
    main()
