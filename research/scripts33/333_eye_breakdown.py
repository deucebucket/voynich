#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 33 step 3 (feature not validated, so the preregistered T1-T3 are not run): descriptive breakdown of
the EYE labels only.  Letters and context are joined to the labels here, after labelling and validation.

- nub rate (Y / (Y+N)) by EVA unit, hand, word position, line position, paragraph-initial line, section;
- the bench crossing (exploratory, added 2026-11-21 on Owner's f10v note): share of crops with a bench bar
  through the legs, its relative height on the leg and which sides it extends past, by unit and hand.
Writes results33/eye_breakdown.json."""
import collections

import numpy as np

import common33 as C


def wpos(r):
    if r["wlen"] == 1:
        return "alone"
    return "initial" if r["pos"] == 0 else ("final" if r["pos"] == r["wlen"] - 1 else "medial")


def rate(rows):
    y = sum(1 for r in rows if r["nub"] == "Y")
    n = sum(1 for r in rows if r["nub"] in "YN")
    return dict(nub=y, readable=n, rate=y / n if n else None)


def main():
    recs = C.records()
    eye = C.read_eye()
    rows = []
    for i, (nub, side, hts, rest) in eye.items():
        r = recs[i]
        rows.append(dict(id=i, nub=nub, side=side, h=hts, bench=rest[0] if rest else "-",
                         bench_h=float(rest[1]) if rest and rest[1] != "-" else None,
                         bench_ext=rest[2] if len(rest) > 2 else "-", note=rest[3] if len(rest) > 3 else "-",
                         unit=r["unit"], hand=r["hand"], se=r["se"], page=r["page"], line=r["line"], word=r["word"],
                         wpos=wpos(r), line_pos="line-initial" if r["line_initial_word"] else ("line-final" if r["line_final_word"] else "line-medial"),
                         par_first=bool(r["par_first_line"])))
    out = dict(n_sample=len(rows), n_unreadable=sum(r["nub"] == "U" for r in rows), overall=rate(rows))
    for key in ("unit", "hand", "wpos", "line_pos", "par_first", "se"):
        g = collections.defaultdict(list)
        for r in rows:
            g[str(r[key])].append(r)
        out[f"by_{key}"] = {k: rate(v) for k, v in sorted(g.items())}
    out["nubbed"] = [{k: r[k] for k in ("id", "unit", "hand", "page", "line", "word", "wpos", "line_pos", "side", "h", "note")}
                     for r in rows if r["nub"] == "Y"]
    # bench crossing
    bench_units = ("cth", "ckh", "cph", "cfh")
    rd = [r for r in rows if r["nub"] != "U"]
    bc = {}
    for key in ("unit", "hand"):
        g = collections.defaultdict(list)
        for r in rd:
            g[str(r[key])].append(r)
        bc[f"by_{key}"] = {k: dict(readable=len(v), bench_cross=sum(r["bench"] == "Y" for r in v),
                                    heights=sorted(r["bench_h"] for r in v if r["bench"] == "Y"),
                                    median_h=float(np.median([r["bench_h"] for r in v if r["bench"] == "Y"])) if any(r["bench"] == "Y" for r in v) else None,
                                    extends=dict(collections.Counter(r["bench_ext"] for r in v if r["bench"] == "Y")))
                           for k, v in sorted(g.items())}
    bench_rows = [r for r in rd if r["unit"] in bench_units]
    bc["bench_units"] = dict(readable=len(bench_rows), eye_bench_cross=sum(r["bench"] == "Y" for r in bench_rows))
    bc["eye_bench_cross_on_non_bench_units"] = [dict(id=r["id"], unit=r["unit"], word=r["word"], h=r["bench_h"])
                                                for r in rd if r["bench"] == "Y" and r["unit"] not in bench_units]
    bc["bench_units_without_eye_cross"] = [dict(id=r["id"], unit=r["unit"], word=r["word"]) for r in bench_rows if r["bench"] != "Y"]
    bc["second_midline"] = [dict(id=r["id"], unit=r["unit"], word=r["word"], note=r["note"]) for r in rd if "mid" in r["note"]]
    bc["relabelled_after_unblind"] = [r["id"] for r in rd if "relabel" in r["note"]]
    out["bench_crossing"] = bc
    C.dump(C.R33 / "eye_breakdown.json", out)
    import json
    print(json.dumps({k: v for k, v in out.items()}, indent=1, default=float)[:6000])


if __name__ == "__main__":
    main()
