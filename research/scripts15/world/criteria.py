"""Metric weights and pass/fail rules.  Written to results15/criteria15.json by
152_criteria.py BEFORE the battery is run; nothing here is tuned on results."""

# nine families, weight 1 each; inside a family the weight is split evenly
FAMILIES = {
    "F1 glyph entropy level (raw)": ["h1", "h2", "h3"],
    "F2 glyph ordering constraint (vs glyph shuffle)": ["h2_order", "h3_order"],
    "F3 word length": ["wl_mean", "wl_sd"],
    "F4 positional rigidity and affix concentration (vs glyph shuffle)": ["rigid_lift", "pre_lift", "suf_lift"],
    "F5 next-word conditional entropy (ratio to within-page shuffle)": ["nwce_ratio"],
    "F6 top-50 word MI decay (excess over within-page shuffle)": ["mi1_excess", "mi2_excess", "mi35_excess"],
    "F7 repeated n-grams (lift over within-page shuffle)": ["rep2_lift", "rep3_lift"],
    "F8 hapax by line position (vs within-page shuffle)": ["hap_li", "hap_lf"],
    "F9 vocabulary at equal size (raw)": ["ttr", "hapax"],
}
FEATURES = [f for fs in FAMILIES.values() for f in fs]
WEIGHTS = {f: 1.0 / (len(FAMILIES) * len(fs)) for fs in FAMILIES.values() for f in fs}

SIZES = {"full": 34873, "mid": 20000, "half": 10000}
N_BOOT = 60
TOP_PAIRS_BOOT = 20

RULES = {
    "distance": "D(a,b) = sqrt(sum_k w_k ((a_k - b_k)/s_k)^2), sum_k w_k = 1; s_k = standard deviation of "
                "feature k over the base pool (primary-scheme, untransformed language corpora) at the same "
                "corpus size.  Voynich and transformed corpora do not enter s_k.",
    "sizes": "full = 34,873 tokens on the voynich_running skeleton (pages in a seeded order, as in round 10); "
             "mid = 20,000 tokens (for corpora shorter than 34,873); half = 10,000 tokens (positive control). "
             "Corpora are only compared with corpora of the same size.",
    "PC (must pass first)": "Each base corpus with >= 20,000 tokens is split into a first and a last 10,000-token "
                            "sample.  The held-out (last) sample must be nearest to the first sample of its own "
                            "corpus among the first samples of all base corpora plus Voynich.  PASS if top-1 >= 0.80 "
                            "and top-3 >= 0.95; Voynich's own held-out half must also rank its other half first. "
                            "If PC fails, the rankings are reported as NOT CERTIFIED.",
    "PC lenient": "Also reported: top-1 counting any corpus of the same language (Latin/Latin, Italian/Italian, "
                  "Greek/Greek, Coptic/Coptic) as a hit.  The strict rate is the criterion.",
    "match threshold": "tau = the largest full-size distance between two different texts of the same language in "
                       "the pool (Bede/Caesar, Dante/Decameron, Greek NT/Herodotus).  A language or "
                       "language+transform pair is called a statistical neighbour of Voynich only if D <= tau.  "
                       "Above tau it is 'nearest, but not near'.",
    "rank resolution": "Page-block bootstrap, 60 replicates, both sides resampled.  The top-ranked item is "
                       "'resolved' if it is rank 1 in >= 70% of replicates; otherwise the set of items that are "
                       "rank 1 in >= 5% of replicates is reported as tied.",
    "romanization sensitivity": "For each corpus with an alternate scheme: d_scheme = D(primary, alternate) and the "
                                "change in D to Voynich.  A language is 'script-dominated' if d_scheme exceeds the "
                                "median nearest-neighbour distance between different base languages; its rank is "
                                "then reported under both schemes and neither is preferred.",
    "transforms": "Each transform is applied to every base corpus with >= 34,873 tokens (primary scheme).  "
                  "Bootstrap is run for Voynich, every base corpus, every alternate scheme, and the 20 "
                  "language+transform pairs with the smallest point distance.",
    "no claims": "A nearest item is a statistical neighbour in this metric space.  It is not a reading, a "
                 "language identification, or evidence of meaning.",
}
