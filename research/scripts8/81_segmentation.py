#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 8, Part B: transcription robustness.

Owner's point: every number in rounds 1-7 inherits the EVA glyph carving, and
that carving is a human decision about where one glyph ends and the next
begins. If the alphabet is carved wrong, the anomalies might be artifacts of
the carving. This script rebuilds the Voynich glyph stream from the raw EVA
letter strings under alternate segmentations and recomputes the headline
metrics with round 7's own code paths.

CARVING RULES (exact). Tokenizer: greedy longest match, left to right over
the raw EVA string; at each position try the longest unit first (4, then 3,
then 2 letters); anything not matched is a single-letter glyph.
  S0: the rounds 1-7 carving (corpora2 token['u'] lists). NOTE: S0 already
      merges ch, sh, qo and the bench forms ckh/cth/tch/pch/fch/dch/sch as
      single glyphs, but it SPLITS cph (211 string occurrences) and cfh (73)
      into single letters.
  S1: units {ch, sh, ckh, cph, cth, cfh}. Everything else single letters:
      qo splits into q+o, and tch/dch/sch/pch/fch split into letter + ch.
  S2: S1 plus {iin, aiin} as single glyphs.
  S3: S2 plus {qo, eey} as single glyphs.
Word boundaries and token order are never touched; only the glyph carving
inside words changes.

METRICS (round 7 code paths): glyph H1 and H2 (scripts/vstats.py), top-5
suffix coverage at glyph lengths 1/2/3 (scripts7/70_affixes.py section 1
counting), positional boundness index (section 4), one-edit adjacency
(vstats.near_duplicate_rate over the token stream, as in scripts7/71_strip.py),
neighbor diversity median (71_strip definition, page breaks respected).

PRE-REGISTERED PREDICTIONS (written before running):
P5. The low-entropy anomaly survives every carving: H2 stays far below
    Latin's 3.485 under S1-S3 (expected <= ~2.9).
P6. Top-5 length-2 suffix coverage drops mechanically under S2/S3 (iin/aiin/
    eey absorbed into single glyphs shifts mass to length-1 suffixes), but
    the concentration anomaly survives in combined form: a few endings
    dominate at SOME length in every carving.
P7. Boundness stays high (>= 0.75) under all carvings.
P8. One-edit adjacency stays >= 5x Latin's ~0.2% under all carvings, though
    its exact value may move either way as words shorten in glyphs.
P9. Neighbor diversity is EXACTLY invariant (0.9722 in every carving): it
    depends only on word-token identity and order, and re-carving inside
    words changes neither (the unit sequence still concatenates to the same
    raw string, so word identity is preserved bijectively). If it moves,
    the tokenizer is buggy.

S0 REPRODUCTION TARGETS (rounds 1/7): H1 3.975, H2 2.622, diversity 0.9722,
one-edit 4.54%, suffix L2 top-5 coverage 61.41%, boundness 0.7883.
"""
import json, collections, pathlib, sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts"))
from vstats import unigram_entropy, bigram_conditional_entropy, near_duplicate_rate

corpora = json.load(open(BASE / "data" / "corpora2.json"))
MINTOK = 5

UNITS = {
    "S1": {"ch", "sh", "ckh", "cph", "cth", "cfh"},
    "S2": {"ch", "sh", "ckh", "cph", "cth", "cfh", "iin", "aiin"},
    "S3": {"ch", "sh", "ckh", "cph", "cth", "cfh", "iin", "aiin", "qo", "eey"},
}


def tokenize(s, units):
    out = []
    i = 0
    while i < len(s):
        hit = None
        for L in (4, 3, 2):
            if s[i:i + L] in units:
                hit = s[i:i + L]
                break
        if hit is None:
            out.append(s[i])
            i += 1
        else:
            out.append(hit)
            i += len(hit)
    return tuple(out)


# ---- round 7 metric code, copied from scripts7/70_affixes.py and 71_strip.py ----

def suffix_top5(words):
    out = {}
    for L in (1, 2, 3):
        c = collections.Counter()
        denom = 0
        for w in words:
            if len(w) >= L:
                denom += 1
                c[w[-L:]] += 1
        top = c.most_common(15)
        out[str(L)] = {
            "cum_top5_pct": round(100 * sum(n for _, n in top[:5]) / max(denom, 1), 2),
            "top5": [["".join(a), n] for a, n in top[:5]],
            "n_distinct": len(c),
        }
    return out


def boundness(words):
    occ = collections.Counter()
    pos = collections.defaultdict(lambda: [0, 0, 0])
    for w in words:
        L = len(w)
        for i, g in enumerate(w):
            occ[g] += 1
            if i == 0:
                pos[g][0] += 1
            elif i == L - 1:
                pos[g][2] += 1
            else:
                pos[g][1] += 1
    tot = 0
    acc = 0.0
    for g, n in occ.items():
        if n >= 50:
            a, m, f = pos[g]
            acc += n * (max(a, m, f) / n)
            tot += n
    rows = []
    for g, n in occ.most_common(12):
        a, m, f = pos[g]
        rows.append({"glyph": g, "occurrences": n,
                     "pct_initial": round(100 * a / n, 1),
                     "pct_medial": round(100 * m / n, 1),
                     "pct_final": round(100 * f / n, 1)})
    return {"boundness_weighted": round(acc / tot, 4) if tot else None,
            "n_glyphs_ge50": sum(1 for n in occ.values() if n >= 50),
            "inventory_size": len(occ), "top_glyphs": rows}


def neighbor_div_median(words_str, breaks):
    counts = collections.Counter(words_str)
    left_obs, right_obs = collections.Counter(), collections.Counter()
    left_set, right_set = collections.defaultdict(set), collections.defaultdict(set)
    br = set(breaks)
    n = len(words_str)
    for i, w in enumerate(words_str):
        if i > 0 and i not in br:
            left_obs[w] += 1
            left_set[w].add(words_str[i - 1])
        if i < n - 1 and (i + 1) not in br:
            right_obs[w] += 1
            right_set[w].add(words_str[i + 1])
    divs = []
    for w, c in counts.items():
        if c < MINTOK:
            continue
        ld = len(left_set[w]) / left_obs[w] if left_obs[w] else 0.0
        rd = len(right_set[w]) / right_obs[w] if right_obs[w] else 0.0
        divs.append((ld + rd) / 2)
    divs.sort()
    if not divs:
        return None
    m = len(divs) // 2
    return divs[m] if len(divs) % 2 else (divs[m - 1] + divs[m]) / 2


def seg_metrics(words, breaks):
    glyphs = [g for w in words for g in w]
    strs = ["".join(w) for w in words]
    b = boundness(words)
    return {
        "n_glyph_tokens": len(glyphs),
        "glyph_inventory": b["inventory_size"],
        "n_glyphs_ge50": b["n_glyphs_ge50"],
        "H1": round(unigram_entropy(glyphs), 3),
        "H2": round(bigram_conditional_entropy(glyphs), 3),
        "suffix_top5": suffix_top5(words),
        "boundness_weighted": b["boundness_weighted"],
        "boundness_top_glyphs": b["top_glyphs"],
        "one_edit_pct": round(100 * near_duplicate_rate(words), 2),
        "neighbor_div_median": round(neighbor_div_median(strs, breaks), 4),
        "mean_word_len_glyphs": round(sum(len(w) for w in words) / len(words), 3),
        "word_types": len(set(words)),
    }


def main():
    corp = corpora["voynich"]
    toks = corp["tokens"]
    breaks = corp["page_breaks"]
    raw = [t["w"] for t in toks]
    results = {}
    s0 = [tuple(t["u"]) for t in toks]
    assert all("".join(w) == r for w, r in zip(s0, raw))
    results["S0"] = seg_metrics(s0, breaks)
    print("S0:", {k: results["S0"][k] for k in
                  ("H1", "H2", "boundness_weighted", "one_edit_pct", "neighbor_div_median")},
          "suffixL2 top5:", results["S0"]["suffix_top5"]["2"]["cum_top5_pct"], flush=True)
    for name in ("S1", "S2", "S3"):
        words = [tokenize(r, UNITS[name]) for r in raw]
        assert all("".join(w) == r for w, r in zip(words, raw))
        results[name] = seg_metrics(words, breaks)
        print(f"{name}:", {k: results[name][k] for k in
                           ("H1", "H2", "boundness_weighted", "one_edit_pct", "neighbor_div_median")},
              "suffixL2 top5:", results[name]["suffix_top5"]["2"]["cum_top5_pct"], flush=True)
    out = BASE / "results8" / "segmentation.json"
    out.parent.mkdir(exist_ok=True)
    json.dump(results, open(out, "w"), indent=1)
    print("wrote", out)


if __name__ == "__main__":
    main()
