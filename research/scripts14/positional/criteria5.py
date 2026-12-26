"""Pass/fail criteria for test 5 (key-indicator hypothesis), written 2026-11-18 BEFORE
any test-5 code was run, but AFTER tests 1 to 4 had produced results.  What was already
known when this was written: paragraph-first words are once-only 49% of the time and
start with p/pch/t/tch 70% of the time; they do not recur in their own paragraph.
Nothing about the relation between a paragraph's first word and its body had been
measured."""

N_PERM5 = 1000
SEED5 = 1450
Z5 = 4.0
MIN_BODY = 10            # a paragraph is used if its body (all words after the first) has >= 10 words
WINDOWS = [(1, 5), (6, 10), (11, 20), (21, 40), (41, 10 ** 6)]   # body word index, 1 = second word
FEATURES = ["first_unit", "length_bin", "last_unit", "same_word", "one_edit"]
BODIES = ["glyph", "word"]

CRITERIA5 = {
    "statistics": (
        "STATISTICS.  Paragraphs are grouped by a feature of their first word: first "
        "glyph, length bin (<=3, 4, 5, 6, 7, >=8 units), last glyph (classes with fewer "
        "than 5 paragraphs are pooled).  Group statistic: plug-in mutual information "
        "between group and symbol over body tokens, for body glyphs and for body words "
        "(100 commonest types plus OTHER).  Pair statistics: mean cosine similarity of "
        "body count vectors over paragraph pairs whose first words are identical "
        "(same_word) or one edit apart (one_edit).  5 features x 2 body codings = 10 "
        "pre-specified statistics."
    ),
    "nulls": (
        "NULLS (1000 permutations each).  The first words are permuted among "
        "paragraphs (a) inside strata of section x Currier language x hand "
        "(stratified), (b) inside one page (same_page; paragraphs on pages with a "
        "single paragraph stay fixed), (c) freely (unstratified, reported only to "
        "show the size of the confound)."
    ),
    "K1_key_effect": (
        "K1 (5a).  The paragraph-first word PREDICTS THE BODY if at least one of the "
        "10 statistics has z > 4 under BOTH the stratified and the same_page null.  "
        "With 10 statistics z > 4 is conservative.  A statistic that passes only the "
        "unstratified null is a section/language/hand confound, not a key effect."
    ),
    "K2_decay": (
        "K2 (5b).  The dependence is AUTOKEY-LIKE (decaying) if, for a statistic that "
        "passes K1 or passes in the first window, the stratified z is > 4 in body "
        "words 1 to 5 and below 2 in every window beyond word 20.  The same "
        "statistics are also computed on the rest of the first line against all "
        "later lines."
    ),
    "K3_rekeying": (
        "K3 (direct check of per-paragraph re-keying; added by the analyst, stated "
        "before running).  Under any letter-level cipher re-keyed per paragraph, word "
        "types cannot be shared between paragraphs with different keys beyond chance.  "
        "Statistic: share of body tokens whose word type also occurs in the body of "
        "another paragraph.  Voynich is INCONSISTENT with per-paragraph re-keying of "
        "a letter-level cipher if its share is within 0.10 of the unkeyed language "
        "controls' range or above it, while every keyed positive control falls at "
        "least 0.30 below its own plaintext."
    ),
    "PK_positive_controls": (
        "PK.  Each language control on the Voynich skeleton (713 paragraphs) gets a "
        "key word as first word of every paragraph; the key words repeat with the "
        "same multiplicities as the Voynich paragraph-first words.  (i) MONO: body "
        "enciphered with the keyword-mixed alphabet of its key word.  (ii) VIGENERE: "
        "body enciphered with its key word.  Both must pass K1 on all four languages.  "
        "(iii) DECAY: Vigenere with the paragraph key on the first 10 body words and "
        "one fixed key after that must pass K2.  (iv) TITLES, NO KEY: the same key "
        "words (and, separately, unique name-like titles) with the body left in "
        "plaintext must NOT pass K1 (all 10 statistics |z| < 4 under both nulls).  "
        "(v) CONFOUND: a text made of Bede paragraphs and Caesar paragraphs whose "
        "first words come from two different pools (a-l for Bede, m-z for Caesar), "
        "no keying: the unstratified null must show z > 4 on at least one statistic "
        "and the stratified null (stratum = source text) must show |z| < 4 on all."
    ),
    "limits": (
        "LIMITS stated in advance.  Feature groupings can only see a key scheme in "
        "which similar indicator words give similar keys.  The same_word statistic "
        "sees any deterministic scheme, but only through the paragraphs whose first "
        "word repeats.  A scheme in which the key is unrelated to the visible first "
        "word is outside test 5a and is addressed only by K3."
    ),
}
