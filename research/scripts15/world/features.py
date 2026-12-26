"""The battery.  Metrics come from lib10; nulls from lib10.null_dist with 30 seeds.

Raw statistics (module-level functions so that lib10.null_dist can call them)
  word_order_stats   needs the within-page word-shuffle null
      nwce           lib10.next_word_cond_entropy
      mi1..mi5       lib10.word_mi(d, top_k=50)
      rep2           lib10.repeated_bigram_share
      rep3           the same definition for word trigrams
      hap_li/hap_lf  hapax rate of line-initial / line-final tokens minus the overall rate
  glyph_stats        needs the glyph-within-word shuffle null
      h2, h3         lib10.H2, lib10.H3
      rigid          round 7/12 positional rigidity (occurrence-weighted mean, over units
                     with >= 50 occurrences, of the largest of the initial/medial/final
                     shares; one-unit words count as initial)
      pre_conc       share of the tokens of >= 3 units whose first two units are one of
                     the 10 most frequent such prefixes;  suf_conc the same for endings
  invariant_stats    unchanged by either shuffle: h1, h2, h3, wl_mean, wl_sd, ttr, hapax

FEATURES (what the distance uses) are built from these in `assemble`.
"""
from collections import Counter

import numpy as np

from .paths import N_SEEDS, L


def repeated_trigram_share(tokens):
    w, idx = L.word_ids(tokens)
    v = len(idx)
    m1 = L.pair_mask(tokens, 1, "page")
    m = m1[:-1] & m1[1:]
    if not m.any():
        return 0.0
    code = (w[:-2][m].astype(np.int64) * v + w[1:-1][m]) * v + w[2:][m]
    c = np.unique(code, return_counts=True)[1]
    return float(c[c > 1].sum() / c.sum())


def hapax_position(tokens):
    w, idx = L.word_ids(tokens)
    hap = np.bincount(w, minlength=len(idx))[w] == 1
    li = np.fromiter((t["li"] for t in tokens), bool, len(tokens))
    lf = np.fromiter((t["lf"] for t in tokens), bool, len(tokens))
    base = hap.mean()
    return float(hap[li].mean() - base), float(hap[lf].mean() - base)


def word_order_stats(tokens):
    out = {"nwce": L.next_word_cond_entropy(tokens), "rep2": L.repeated_bigram_share(tokens),
           "rep3": repeated_trigram_share(tokens)}
    for d in range(1, 6):
        out[f"mi{d}"] = L.word_mi(tokens, d, top_k=L.MI_TOP_K)
    out["hap_li"], out["hap_lf"] = hapax_position(tokens)
    return out


def position_stats(tokens):
    pos, pre, suf = {}, Counter(), Counter()
    for t in tokens:
        u = t["u"]
        n = len(u)
        for i, x in enumerate(u):
            c = pos.get(x)
            if c is None:
                c = pos[x] = [0, 0, 0]
            c[0 if i == 0 else (2 if i == n - 1 else 1)] += 1
        if n >= 3:
            pre[(u[0], u[1])] += 1
            suf[(u[-2], u[-1])] += 1
    acc = tot = 0
    for c in pos.values():
        s = c[0] + c[1] + c[2]
        if s >= 50:
            acc += max(c)
            tot += s
    n3 = sum(pre.values())
    top = lambda c: sum(v for _, v in c.most_common(10)) / n3 if n3 else 0.0
    return {"rigid": acc / tot if tot else 0.0, "pre_conc": top(pre), "suf_conc": top(suf)}


def glyph_stats(tokens):
    out = {"h2": L.H2(tokens), "h3": L.H3(tokens)}
    out.update(position_stats(tokens))
    return out


def invariant_stats(tokens):
    ln = np.fromiter((len(t["u"]) for t in tokens), float, len(tokens))
    return {"h1": L.H1(tokens), "h2": L.H2(tokens), "h3": L.H3(tokens), "wl_mean": float(ln.mean()),
            "wl_sd": float(ln.std()), "ttr": L.type_token_ratio(tokens), "hapax": L.hapax_share(tokens)}


def assemble(inv, wo_real, wo_null, gl_real, gl_null):
    """Feature vector from real values and null means (dicts keyed like the raw stats)."""
    r = lambda a, b: a / b if abs(b) > 1e-12 else 1.0
    return {
        "h1": inv["h1"], "h2": inv["h2"], "h3": inv["h3"],
        "h2_order": r(gl_real["h2"], gl_null["h2"]), "h3_order": r(gl_real["h3"], gl_null["h3"]),
        "wl_mean": inv["wl_mean"], "wl_sd": inv["wl_sd"],
        "rigid_lift": gl_real["rigid"] - gl_null["rigid"],
        "pre_lift": gl_real["pre_conc"] - gl_null["pre_conc"],
        "suf_lift": gl_real["suf_conc"] - gl_null["suf_conc"],
        "nwce_ratio": r(wo_real["nwce"], wo_null["nwce"]),
        "mi1_excess": wo_real["mi1"] - wo_null["mi1"], "mi2_excess": wo_real["mi2"] - wo_null["mi2"],
        "mi35_excess": float(np.mean([wo_real[f"mi{d}"] - wo_null[f"mi{d}"] for d in (3, 4, 5)])),
        "rep2_lift": wo_real["rep2"] - wo_null["rep2"], "rep3_lift": wo_real["rep3"] - wo_null["rep3"],
        "hap_li": wo_real["hap_li"] - wo_null["hap_li"], "hap_lf": wo_real["hap_lf"] - wo_null["hap_lf"],
        "ttr": inv["ttr"], "hapax": inv["hapax"],
    }


def compute(tokens, n_seeds=N_SEEDS):
    """Full battery on one corpus: {'features': {...}, 'detail': {...}}."""
    inv = invariant_stats(tokens)
    wo = L.null_dist(word_order_stats, tokens, "within_page", n_seeds)
    gl = L.null_dist(glyph_stats, tokens, "glyph_within_word", n_seeds)
    feats = assemble(inv, {k: v["real"] for k, v in wo.items()}, {k: v["null_mean"] for k, v in wo.items()},
                     {k: v["real"] for k, v in gl.items()}, {k: v["null_mean"] for k, v in gl.items()})
    slim = lambda d: {k: {x: v[x] for x in ("real", "null_mean", "null_sd", "z")} for k, v in d.items()}
    return {"features": feats, "detail": {"invariant": inv, "within_page": slim(wo), "glyph_within_word": slim(gl),
                                          "n_seeds": n_seeds, "n_tokens": len(tokens)}}


def compute_boot(tokens, seed):
    """One page-block bootstrap replicate (lib10's page resampling).

    A page drawn twice repeats its word sequences, which a shuffle applied AFTER
    resampling would destroy (the duplicated pages would be shuffled independently) and
    every repetition feature would be inflated.  So the corpus is shuffled first (one
    shuffle per null) and the SAME page draw is taken from the real and the shuffled
    corpus: both then carry the same duplication, and ratios and differences stay
    comparable with the full-data features."""
    import random
    pages = L.groups(tokens, "pg")
    rng = random.Random(seed)
    order = [rng.randrange(len(pages)) for _ in pages]
    res = L._resample_pages(tokens, pages, order)
    wsh = L._resample_pages(L.shuffle_tokens(tokens, "within_page", seed + 1), pages, order)
    gsh = L._resample_pages(L.shuffle_tokens(tokens, "glyph_within_word", seed + 2), pages, order)
    return assemble(invariant_stats(res), word_order_stats(res), word_order_stats(wsh),
                    glyph_stats(res), glyph_stats(gsh))
