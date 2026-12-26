#!/usr/bin/env python3
"""Retest: word-length autocorrelation.

Published claim (Gaskell & Bowern 2022, CEUR-WS Vol-3313 paper 4): Voynichese has a
positive autocorrelation of word lengths, a property their human gibberish samples
share and their meaningful texts mostly lack.  Round 4 of this project found the same
number (+0.141 at lag 1) and called it "Voynich's own".

Neither source compared the statistic with the text's OWN shuffle at several
granularities, and neither asked whether the known line-position structure (Currier:
"the line is a functional entity") produces it without any word-to-word dependence.

What this script does
  1. lag 1-3 autocorrelation of word length (in glyph units), pairs never crossing a
     page, a `brk` gap, or (line variant) a line end;
  2. four own-shuffle nulls, 30 seeds each: global, within_page, within_line, and
     same_position (words permuted among tokens at the same line position on the same
     page: keeps the positional length profile, destroys sequence);
  3. the same on four language controls, Timm & Schinner's published generator output,
     Greshko's Naibbe ciphertext, two other Voynich transliterations (v101, Takahashi)
     and the uncertain-spaces-merged view;
  4. the 38 Gaskell & Bowern gibberish samples, each against its own global shuffle;
  5. POSITIVE CONTROL: an AR(1) length dependence of known strength phi is planted in
     a shuffled corpus; the script must recover it, and phi = 0 must sit in the null.

Output: results_wordlen_autocorr.json next to this file.
"""
import json
import pathlib
import random
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
import retest_common as C  # noqa: E402

L = C.L
KINDS = ["global", "within_page", "within_line", "same_position"]


def _r(x, y):
    if len(x) < 30 or x.std() == 0 or y.std() == 0:
        return 0.0
    return float(np.corrcoef(x, y)[0, 1])


def autocorr_stats(tokens):
    ln = np.array([len(t["u"]) for t in tokens], dtype=np.float64)
    out = {}
    for d in (1, 2, 3):
        m = L.pair_mask(tokens, d, "page")
        out[f"r_page_d{d}"] = _r(ln[:-d][m], ln[d:][m])
    m = L.pair_mask(tokens, 1, "line")
    out["r_line_d1"] = _r(ln[:-1][m], ln[1:][m])
    return out


def plant_ar1(tokens, phi, seed):
    """Globally shuffle (true dependence 0), then inside every page hand the words out
    so that their length ranks follow an AR(1) Gaussian series with coefficient phi."""
    base = L.shuffle_tokens(tokens, "global", seed)
    rng = np.random.default_rng(seed)
    pyr = random.Random(seed)
    out = [dict(t) for t in base]
    for idxs in L.page_units(base):
        n = len(idxs)
        z = np.empty(n)
        z[0] = rng.standard_normal()
        e = rng.standard_normal(n) * np.sqrt(1 - phi * phi)
        for k in range(1, n):
            z[k] = phi * z[k - 1] + e[k]
        words = [(len(base[i]["u"]), pyr.random(), base[i]["w"], base[i]["u"]) for i in idxs]
        words.sort()
        for rank, k in enumerate(np.argsort(z, kind="stable")):
            out[idxs[k]]["w"], out[idxs[k]]["u"] = words[rank][2], words[rank][3]
    return out


def compact(res):
    return {kind: {k: {kk: C.r4(vv) if kk != "n_seeds" else vv for kk, vv in v.items()}
                   for k, v in d.items()} for kind, d in res.items()}


def main():
    pool = C.make_pool()
    out = {"meta": {
        "statistic": "Pearson correlation of len(units) between tokens i and i+d over usable pairs",
        "n_seeds": C.N_SEEDS, "seed0": C.SEED0, "nulls": KINDS,
        "note": "language controls use the Voynich-matched pseudo line/page skeleton, so their "
                "within_line and same_position nulls are sanity checks, not line-structure tests"}}

    corpora = C.standard_corpora()
    out["corpora"] = {}
    for name, toks in corpora.items():
        res = C.against_nulls(autocorr_stats, toks, KINDS, pool)
        out["corpora"][name] = {"n_tokens": len(toks), "nulls": compact(res)}
        g = res["within_page"]["r_page_d1"]
        s = res["same_position"]["r_page_d1"]
        print(f"{name:32s} n={len(toks):6d} r1={g['real']:+.4f}  page-null {g['null_mean']:+.4f} z={g['z']:+.1f}"
              f"  samepos-null {s['null_mean']:+.4f} z={s['z']:+.1f}", flush=True)

    # natural segmentation for the controls (real sentences / verses as lines)
    out["controls_natural_segmentation"] = {}
    for name in L.LANGUAGE_CORPORA:
        toks = L.load_corpus(name, seg="natural")
        res = C.against_nulls(autocorr_stats, toks, ["global", "within_page", "within_line"], pool)
        out["controls_natural_segmentation"][name] = compact(res)
        g = res["within_line"]["r_line_d1"]
        print(f"natural {name:24s} r_line_d1={g['real']:+.4f} line-null {g['null_mean']:+.4f} z={g['z']:+.1f}", flush=True)

    # gibberish samples: short, so one null (global within the sample) each
    gib = C.load_gibberish_samples()
    rows = []
    for name, toks in gib.items():
        res = C.against_nulls(autocorr_stats, toks, ["global"], pool)["global"]["r_page_d1"]
        rows.append({"sample": name, "n_tokens": len(toks), "r1": C.r4(res["real"]),
                     "null_mean": C.r4(res["null_mean"]), "null_sd": C.r4(res["null_sd"]), "z": C.r4(res["z"])})
    r1 = np.array([r["r1"] for r in rows])
    zz = np.array([r["z"] for r in rows])
    out["gibberish_samples"] = {
        "n_samples": len(rows), "median_r1": C.r4(np.median(r1)), "mean_r1": C.r4(r1.mean()),
        "share_r1_positive": C.r4((r1 > 0).mean()), "share_z_gt_2": C.r4((zz > 2).mean()),
        "share_z_lt_minus_2": C.r4((zz < -2).mean()), "mean_z": C.r4(zz.mean()),
        "stouffer_z": C.r4(zz.sum() / np.sqrt(len(zz))), "rows": rows}
    print("gibberish:", {k: v for k, v in out["gibberish_samples"].items() if k != "rows"}, flush=True)

    # positive control
    out["positive_control"] = {}
    for base_name in ("voynich_running", "latin_caesar"):
        base = L.load_corpus(base_name)
        rows = []
        for phi in (0.0, 0.05, 0.1, 0.2, 0.4):
            planted = plant_ar1(base, phi, seed=4242)
            res = C.against_nulls(autocorr_stats, planted, ["within_page"], pool)["within_page"]["r_page_d1"]
            rows.append({"planted_phi": phi, "recovered_r1": C.r4(res["real"]),
                         "null_mean": C.r4(res["null_mean"]), "null_sd": C.r4(res["null_sd"]), "z": C.r4(res["z"])})
            print(f"positive control {base_name} phi={phi}: r1={res['real']:+.4f} z={res['z']:+.1f}", flush=True)
        out["positive_control"][base_name] = rows
    ok = all(abs(rows[0]["z"]) < 4 and rows[1]["z"] > 4
             for rows in out["positive_control"].values())
    out["positive_control"]["passed"] = bool(ok)
    out["positive_control"]["criterion"] = "phi=0 gives |z|<4 and phi=0.05 gives z>4, on both bases"

    pool.close()
    (HERE / "results_wordlen_autocorr.json").write_text(json.dumps(out, indent=1))
    print("positive control passed:", ok)


if __name__ == "__main__":
    main()
