# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Pass/fail criteria for round 12, written BEFORE any test was run (2026-11-18).
The report quotes these strings verbatim.  Numbers are thresholds, not results."""

N_SEEDS = 30
BAND = (2.5, 97.5)          # percentile band over the 30 seeds
DETECT_Z = 3.0              # shift needed to call a transform detected by a statistic

CORE_STATS = ["mi_ratio", "mi_within", "rigidity", "h2", "wl_mean", "wl_sd",
              "nwce_ratio", "ttr", "hapax"]
EXTRA_STATS = ["h_first", "h_last", "order_consistency", "anagram_share", "doubled_rate"]
ALL_STATS = CORE_STATS + EXTRA_STATS
LIGHT_STATS = ["mi_ratio", "mi_within", "rigidity", "h2", "wl_mean", "wl_sd"]

CRITERIA = {
    "detect": (
        "DETECTION (positive controls).  A statistic k detects transform T on language L "
        "if the 95% band (2.5 to 97.5 percentile over 30 seeded text windows) of T-applied "
        "L does not overlap the band of untransformed L, and the two means differ by more "
        "than 3 pooled standard deviations.  T is VISIBLE if at least one statistic "
        "detects it on all four language corpora, PARTLY VISIBLE if on one to three, and "
        "BLIND otherwise.  A blind transform cannot be rejected or supported for Voynich "
        "by this battery and is reported as untested."
    ),
    "consistent": (
        "CONSISTENCY.  Voynich is consistent with transform T (or combination) if, for at "
        "least one language L, every statistic of the set falls inside the 95% band of "
        "T-applied L over 30 seeds.  Reported for the core set (9 statistics) and the "
        "extended set (14).  Anything else is a fail; the number of statistics inside the "
        "band and the joint distance are reported so the size of the miss is visible."
    ),
    "A_random": (
        "A1 (random respacing).  Voynich's written spaces are distinguishable from random "
        "placement if its across/within MI ratio lies below the minimum of 30 seeded "
        "random respacings of Voynich itself (same number of words per line).  Positive "
        "control: the same must hold for each language, and respaced language must sit "
        "near ratio 1."
    ),
    "A_segmenter": (
        "A2 (unsupervised segmentation).  The segmenter is VALID if its boundary F1 on "
        "de-spaced Latin and Italian is at least 0.50 and exceeds the 97.5th percentile of "
        "its agreement with randomly respaced boundaries (30 seeds) on every language "
        "corpus.  Given a valid segmenter: hypothesis A in its strong form (written "
        "spaces unrelated to the structural units of the glyph stream) FAILS if Voynich's "
        "boundary F1 against its written spaces is at or above the lowest language F1; it "
        "is SUPPORTED if Voynich's F1 is inside the random-respacing band; in between is "
        "reported as partial.  The shift profile (F1 against written spaces moved by -2..+2 "
        "glyphs) must peak at 0 for unshifted text and at k for the shift-k control.  "
        "Uncertain spaces: reported as segmenter recall on uncertain versus certain "
        "spaces; a recall gap larger than the spread over the sampler seeds counts as a "
        "difference."
    ),
    "B_alphagram": (
        "B1 (sorting / alphagram, any key).  Sorted text has order consistency 1 by "
        "construction (every word is in canonical order under one glyph order) and no two "
        "word types that are anagrams of each other.  Voynich is consistent with strict "
        "sorting only if its order consistency is inside the band of sorted Latin/Italian "
        "(expected >= 0.999) AND its anagram share is inside that band (expected 0)."
    ),
    "B_general": (
        "B2 (every other scramble).  The CONSISTENCY criterion above, per transform.  "
        "Transforms that the DETECTION step finds blind are listed as untested."
    ),
    "C_strip": (
        "C1 (strip test, Owner's wording).  A candidate class M is SUPPORTED as markers if "
        "stripping M moves the Voynich stream toward the language values on the light set "
        "(H2, word length mean and sd, edge rigidity, MI ratio, within MI): the joint "
        "distance to the language reference must fall by more than the 97.5th percentile "
        "of 30 random removals of the same number of glyphs.  M EXPLAINS the anomaly only "
        "if the stripped stream's distance falls inside the range of the four untransformed "
        "languages.  Positive control: planted-marker Latin/Italian must return to its "
        "original values exactly when the planted markers are stripped, and a blind greedy "
        "search (strip the glyph that most reduces distance, repeat) must select exactly "
        "the planted markers; the rate at which it does is the test's power, and the rate "
        "at which it strips a glyph from unmarked language is its false-positive rate."
    ),
    "C_line": (
        "C2 (line-initial glyphs).  Statistic: share of line-initial word tokens whose "
        "type also occurs away from line start, before and after removing the first "
        "glyph.  Line-initial markers are SUPPORTED if stripping raises that share by more "
        "than the same strip applied to second-position words raises theirs, and the "
        "stripped share reaches the second-position baseline.  Positive control: a random "
        "letter planted before each line's first word in Latin/Italian."
    ),
    "joint": (
        "JOINT FIT.  Distance D(T, L) = sqrt(mean_k z_k^2), z_k = (Voynich_k - mean of "
        "T-applied L over 30 seeds) / s_k, where s_k is the standard deviation of "
        "statistic k over all 120 untransformed language samples (4 languages x 30 "
        "seeds).  The unit is therefore 'spreads between ordinary languages'.  For "
        "reference the distance of each untransformed language to the other three "
        "is reported.  The nearest (T, L) is the nearest miss."
    ),
}
