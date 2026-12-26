#!/usr/bin/env python3
"""Stage 4: which gallows extend, paragraph starts against ordinary line starts, per hand and
section, and the style-vs-content length model.  Writes results17/secondary.json."""
import sys, json, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from gallows17 import config as C, stats as S, model as MD, transcript as T


def L(r):
    return (r["stroke"]["xr"] - r["stroke"]["leg"]) / r["p"]


def desc(rs):
    if not rs:
        return dict(n=0)
    v = np.array([L(r) for r in rs])
    return dict(n=len(rs), median=float(np.median(v)), q25=float(np.percentile(v, 25)), q75=float(np.percentile(v, 75)),
                max=float(v.max()), extended=int((v >= C.EXTENDED_MIN).sum()), extended_share=float((v >= C.EXTENDED_MIN).mean()))


def perm_diff(a, b, n=C.N_PERM, seed=C.SEED):
    """One-sided permutation p for median(a) > median(b)."""
    rng = np.random.default_rng(seed)
    a, b = np.asarray(a), np.asarray(b)
    obs = np.median(a) - np.median(b)
    z = np.concatenate([a, b])
    c = 0
    for _ in range(n):
        rng.shuffle(z)
        c += (np.median(z[:len(a)]) - np.median(z[len(a):])) >= obs
    return float(obs), float((1 + c) / (1 + n))


def main():
    D = json.loads((C.RESULTS / "measure.json").read_text())
    recs = D["records"]
    ok = [r for r in recs if r.get("stroke") and r["stroke"]["noise"] <= C.MAX_NOISE]
    pi = [r for r in ok if r["pi"]]
    li = [r for r in ok if not r["pi"]]
    out = {}
    allpi = [r for r in recs if r["pi"]]
    out["paragraph_starts"] = dict(
        n=len(allpi), first_word_has_gallows=sum(r["gallows_i"] is not None for r in allpi),
        gallows_is_first_symbol=sum(r["gallows_i"] == 0 for r in allpi),
        first_symbols=dict(collections.Counter(r["units"][0][0] for r in allpi).most_common()),
        traced_clean=len(pi))
    # ---- which gallows extend at all ----
    out["by_gallows_paragraph_start"] = {g: desc([r for r in pi if r["gallows"] == g]) for g in sorted(set(r["gallows"] for r in pi))}
    out["by_gallows_other_line_start"] = {g: desc([r for r in li if r["gallows"] == g]) for g in sorted(set(r["gallows"] for r in li))}
    # ---- paragraph start vs ordinary line start, same trace conditions ----
    cmp_ = {}
    for name, sel in (("under writing (clipped zone)", lambda r: r["stroke"]["clipped"]), ("free space above", lambda r: not r["stroke"]["clipped"])):
        a, b = [L(r) for r in pi if sel(r)], [L(r) for r in li if sel(r)]
        d = dict(paragraph_start=desc([r for r in pi if sel(r)]), other_line_start=desc([r for r in li if sel(r)]))
        if len(a) >= 5 and len(b) >= 5:
            d["median_diff"], d["p"] = perm_diff(a, b)
        cmp_[name] = d
    out["paragraph_vs_line_start"] = cmp_
    # ---- every gallows on mapped lines (construction measurements), by position ----
    forms = [(r, f) for r in recs if r.get("forms") for f in r["forms"]]
    pos = collections.defaultdict(list)
    for r, f in forms:
        key = "paragraph-initial word" if (r["pi"] and f["w"] == 0) else ("line-initial word" if f["w"] == 0 else "mid-line")
        pos[(f["type"], key)].append(f["length"])
    out["all_gallows_length_by_position"] = {f"{t} | {k}": dict(n=len(v), median=float(np.median(v)), q90=float(np.percentile(v, 90)),
                                                                 share_ge_1=float(np.mean(np.array(v) >= 1.0)))
                                              for (t, k), v in sorted(pos.items()) if len(v) >= 5}
    # ---- per hand / section / language ----
    out["by_group"] = {f"{k}={v}": desc([r for r in pi if str(r[k]) == v]) for k in ("hd", "se", "cu") for v in sorted(set(str(r[k]) for r in pi))}
    out["angle"] = dict(n=sum(r["stroke"]["angle"] is not None for r in pi),
                        median_deg=float(np.median([r["stroke"]["angle"] for r in pi if r["stroke"]["angle"] is not None])),
                        iqr_deg=[float(x) for x in np.percentile([r["stroke"]["angle"] for r in pi if r["stroke"]["angle"] is not None], [25, 75])])
    out["end_form"] = dict(all=dict(collections.Counter(r["stroke"]["end_form"] for r in pi)),
                           extended=dict(collections.Counter(r["stroke"]["end_form"] for r in pi if L(r) >= C.EXTENDED_MIN)))
    # ---- length model ----
    psz = T.paragraph_sizes()
    def feats(rs, with_image_content):
        y = np.array([L(r) for r in rs])
        groups = [r["page"] for r in rs]
        blocks = {}
        gal, _ = MD.onehot([r["gallows"] for r in rs], "gallows")
        blocks["base"] = gal
        hd, _ = MD.onehot([r["hd"] for r in rs], "hand")
        se, _ = MD.onehot([r["se"] for r in rs], "section")
        num = np.array([[(r["geo"]["x1"] - r["geo"]["x0"]) / r["p"], (max(r["geo"]["x1"], r["stroke"]["leg"]) - r["stroke"]["leg"]) / r["p"],
                         float(r["geo"]["top"]), float(r["stroke"]["clipped"]), r["stroke"]["space_above"]] for r in rs])
        blocks["style"] = np.hstack([gal, hd, se, num])
        cont = [[len(r["units"][0]), r["gallows_i"], len(r["units"][1]) if len(r["units"]) > 1 else 0, len(r["units"]),
                 psz.get(r["par"], (0, 0))[0], psz.get(r["par"], (0, 0))[1]] for r in rs]
        if with_image_content:
            for row, r in zip(cont, rs):
                b = r["blobs"]
                row += [(b[0][1] - b[0][0]) / r["p"], (r["g2"][0] - r["stroke"]["leg"]) / r["p"], (b[1][1] - r["stroke"]["leg"]) / r["p"],
                        ((b[2][0] if len(b) > 2 else b[1][1]) - r["stroke"]["leg"]) / r["p"]]
        blocks["style+content"] = np.hstack([blocks["style"], np.array(cont, float)])
        blocks["content only"] = np.hstack([gal, np.array(cont, float)])
        blocks["median only"] = np.zeros((len(rs), 0))
        return y, groups, blocks
    lm = {}
    for name, rs, img in (("A: all traced paragraph starts, transcription content", pi, False),
                          ("B: mapped paragraph starts, content incl. word positions on the page", S.usable(allpi, tiers=("count", "prefix")), True)):
        if len(rs) < 25:
            lm[name] = dict(n=len(rs), note="too few")
            continue
        y, groups, blocks = feats(rs, img)
        res = dict(n=len(rs), n_pages=len(set(groups)), target="length in line heights")
        for kind in ("ridge", "forest"):
            errs = {k: MD.oof_abs_error(X, y, groups, kind) for k, X in blocks.items()}
            res[kind] = dict(mae={k: float(v.mean()) for k, v in errs.items()},
                             content_vs_style=MD.compare(errs["style"], errs["style+content"], groups),
                             style_vs_median=MD.compare(errs["median only"], errs["style"], groups),
                             content_only_vs_median=MD.compare(errs["median only"], errs["content only"], groups))
        res["verdict"] = "content adds" if all(res[k]["content_vs_style"]["rel_change"] <= -0.10 and res[k]["content_vs_style"]["ci95"][1] < 0
                                               for k in ("ridge", "forest")) else "content does not add to style"
        lm[name] = res
    out["length_model"] = lm
    # simple correlates of length among paragraph starts (Spearman)
    from gallows17.pagegeom import spearman
    y = [L(r) for r in pi]
    out["length_correlates_spearman"] = {
        "glyphs in gallows word": spearman(y, [len(r["units"][0]) for r in pi]),
        "paragraph lines": spearman(y, [psz.get(r["par"], (0, 0))[0] for r in pi]),
        "paragraph words": spearman(y, [psz.get(r["par"], (0, 0))[1] for r in pi]),
        "line width (line heights)": spearman(y, [(r["geo"]["x1"] - r["geo"]["x0"]) / r["p"] for r in pi]),
        "free space above": spearman(y, [r["stroke"]["space_above"] for r in pi]),
        "first line of block": spearman(y, [float(r["geo"]["top"]) for r in pi])}
    (C.RESULTS / "secondary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
