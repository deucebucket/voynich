#!/usr/bin/env python3
"""Stage 5: the stroke as a scope marker.  Spans in glyph units, boundary test, recurrence,
spanned-vs-unspanned composition, end forms and hooks.  Writes results17/scope.json.
Glyph sequences are EVA symbol strings; nothing is read as language."""
import sys, json, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from gallows17 import config as C, stats as S, scope as SC


def build(recs):
    rows = []
    for r in recs:
        flat = SC.flatten(r)
        g0 = r["gallows_i"]                                   # flattened index of the gallows (it is in word 0)
        e = max(SC.span_end(flat, r["stroke"]["xr"]), g0 + 1)
        B = SC.boundaries(r)
        rows.append(dict(r=r, flat=flat, g0=g0, e=e, B=B, n=len(flat), span=e - g0,
                         syms=[f[2] for f in flat], word=[f[0] for f in flat]))
    return rows


def at(row, e):
    return row["B"].get(e)


def seg(row, e):
    return tuple(row["syms"][row["g0"]:e])


def recurrence(segs):
    c = collections.Counter(s for s in segs if len(s) >= 2)
    k = [s for s in segs if len(s) >= 2]
    return (sum(c[s] >= 2 for s in k) / len(k)) if k else 0.0


def tvd(rows, ends):
    """Total variation distance between the glyph distributions of the spanned and the unspanned
    parts of the words a span cuts (the gallows itself excluded)."""
    a, b = collections.Counter(), collections.Counter()
    for row, e in zip(rows, ends):
        if e >= row["n"] or row["word"][e] != row["word"][e - 1]:
            continue                                           # ends at a word gap: nothing is cut
        w = row["word"][e]
        for i in range(row["n"]):
            if row["word"][i] == w and i != row["g0"]:
                (a if i < e else b)[row["syms"][i]] += 1
    na, nb = sum(a.values()), sum(b.values())
    if not na or not nb:
        return None, a, b
    return 0.5 * sum(abs(a[k] / na - b[k] / nb) for k in set(a) | set(b)), a, b


def null_ends(rows, rng, mode):
    """Redrawn span ends.  'swap': span lengths (glyphs) swapped between paragraphs;
    'uniform': span length uniform between the shortest and longest observed.  Both are clipped
    to the checked part of the line."""
    spans = np.array([row["span"] for row in rows])
    if mode == "swap":
        new = rng.permutation(spans)
    else:
        new = rng.integers(spans.min(), spans.max() + 1, len(rows))
    return [min(row["g0"] + int(s), row["n"]) for row, s in zip(rows, new)]


def analyse(rows, n=C.N_PERM, seed=C.SEED):
    rng = np.random.default_rng(seed)
    ends = [row["e"] for row in rows]
    obs = dict(boundary=np.mean([at(r, e) is not None for r, e in zip(rows, ends)]),
               gap=np.mean([at(r, e) == "gap" for r, e in zip(rows, ends)]),
               ending=np.mean([at(r, e) == "ending" for r, e in zip(rows, ends)]),
               recurrence=recurrence([seg(r, e) for r, e in zip(rows, ends)]))
    t, a, b = tvd(rows, ends)
    obs["tvd"] = t
    out = dict(n=len(rows), observed={k: (None if v is None else float(v)) for k, v in obs.items()},
               spanned_glyphs=dict(a.most_common(12)), unspanned_glyphs=dict(b.most_common(12)), nulls={})
    for mode in ("swap", "uniform"):
        acc = collections.defaultdict(list)
        for _ in range(n):
            ne = null_ends(rows, rng, mode)
            acc["boundary"].append(np.mean([at(r, e) is not None for r, e in zip(rows, ne)]))
            acc["gap"].append(np.mean([at(r, e) == "gap" for r, e in zip(rows, ne)]))
            acc["ending"].append(np.mean([at(r, e) == "ending" for r, e in zip(rows, ne)]))
            acc["recurrence"].append(recurrence([seg(r, e) for r, e in zip(rows, ne)]))
            tv = tvd(rows, ne)[0]
            if tv is not None:
                acc["tvd"].append(tv)
        out["nulls"][mode] = {k: dict(mean=float(np.mean(v)), p_upper=(None if obs[k] is None else S.p_upper(obs[k], v))) for k, v in acc.items()}
    # recurrence against equal-length segments drawn anywhere on the same lines (the issue's wording)
    rec_null = []
    for _ in range(n):
        segs = []
        for row in rows:
            L = row["span"]
            st = int(rng.integers(0, max(1, row["n"] - L + 1)))
            segs.append(tuple(row["syms"][st:st + L]))
        rec_null.append(recurrence(segs))
    out["nulls"]["same_line_segments"] = dict(recurrence=dict(mean=float(np.mean(rec_null)), p_upper=S.p_upper(obs["recurrence"], rec_null)),
                                              note="real spans all start at a paragraph-initial gallows, random segments do not; this null is easy to beat for that reason alone")
    return out


def hooks(rows, n=C.N_PERM, seed=C.SEED + 5):
    rng = np.random.default_rng(seed)
    H = [row for row in rows if row["r"]["stroke"]["end_form"] in ("downturned", "both")]
    out = dict(n_hooked=len(H), end_forms=dict(collections.Counter(row["r"]["stroke"]["end_form"] for row in rows)))
    if len(H) < 3:
        return out
    outside = lambda row, e: (row["syms"][e] if e < row["n"] else "(end of checked words)")
    obs_b = np.mean([at(r, r["e"]) is not None for r in H])
    obs_o = np.mean([outside(r, r["e"]) == "o" for r in H])
    obs_out = collections.Counter(outside(r, r["e"]) for r in H)
    nb, no, exp = [], [], collections.Counter()
    for _ in range(n):
        ne = null_ends(H, rng, "swap")
        nb.append(np.mean([at(r, e) is not None for r, e in zip(H, ne)]))
        no.append(np.mean([outside(r, e) == "o" for r, e in zip(H, ne)]))
        for r, e in zip(H, ne):
            exp[outside(r, e)] += 1
    out.update(boundary_share=float(obs_b), boundary_null=float(np.mean(nb)), boundary_p=S.p_upper(obs_b, nb),
               o_just_outside_share=float(obs_o), o_null=float(np.mean(no)), o_p=S.p_upper(obs_o, no),
               glyph_just_outside=dict(obs_out.most_common()), glyph_just_outside_expected={k: round(v / n, 2) for k, v in exp.most_common(12)},
               cases=[dict(line_id=r["r"]["line_id"], span="".join(seg(r, r["e"])), outside=outside(r, r["e"]),
                           boundary=at(r, r["e"]), form=r["r"]["stroke"]["end_form"],
                           drop_x_minus_nearest_glyph_edge_px=float(min(abs(r["r"]["stroke"]["xr"] - f[3]) for f in r["flat"])))
                      for r in H])
    return out


def main():
    recs = [r for r in json.loads((C.RESULTS / "measure.json").read_text())["records"] if r["pi"]]
    L = lambda r: (r["stroke"]["xr"] - r["stroke"]["leg"]) / r["p"]
    out = {}
    for name, tiers in (("primary_set", ("count",)), ("both_tiers", ("count", "prefix"))):
        U = [r for r in S.usable(recs, tiers=tiers) if r["gallows_i"] is not None]
        rows = build(U)
        d = dict(all=analyse(rows), hooks=hooks(rows))
        ext = [row for row in rows if L(row["r"]) >= C.EXTENDED_MIN]
        if len(ext) >= 5:
            d["extended"] = analyse(ext)
            d["hooks_extended"] = hooks(ext)
        free = [row for row in rows if not row["r"]["stroke"]["clipped"]]
        if len(free) >= 5:
            d["unclipped"] = analyse(free)
        d["span_glyph_counts"] = dict(sorted(collections.Counter(row["span"] - 1 for row in rows).items()))
        d["spans"] = [dict(line_id=row["r"]["line_id"], gallows=row["r"]["gallows"], span="".join(seg(row, row["e"])),
                           string=SC.spanned_string(row["flat"], row["g0"], row["e"]), glyphs_after_gallows=row["span"] - 1,
                           words_reached=row["word"][row["e"] - 1] + 1, ends_at=at(row, row["e"]) or "inside a word",
                           rest_of_word="".join(s for s, w in zip(row["syms"][row["e"]:], row["word"][row["e"]:]) if w == row["word"][row["e"] - 1]),
                           length=round(L(row["r"]), 2), end_form=row["r"]["stroke"]["end_form"], clipped=row["r"]["stroke"]["clipped"])
                      for row in rows]
        out[name] = d
    (C.RESULTS / "scope.json").write_text(json.dumps(out, indent=1))
    for name, d in out.items():
        print("==", name)
        for k in ("all", "extended", "unclipped"):
            if k in d:
                print(k, d[k]["n"], d[k]["observed"])
                for m, v in d[k]["nulls"].items():
                    print("    ", m, {a: b for a, b in v.items() if a != "note"})
        print("span glyph counts", d["span_glyph_counts"])
        print("hooks", {k: v for k, v in d["hooks"].items() if k != "cases"})
        if "hooks_extended" in d:
            print("hooks ext", {k: v for k, v in d["hooks_extended"].items() if k != "cases"})
    for s in out["primary_set"]["spans"]:
        print(s)


if __name__ == "__main__":
    main()
