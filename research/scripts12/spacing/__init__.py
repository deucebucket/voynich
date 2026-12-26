# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 12: are the Voynich words formatted right?  (issue #65)

Tests Owner's hypotheses A (respacing), B (within-unit scrambling) and C (marker
glyphs) with positive controls on Latin and Italian.  Modules:

    common      paths, lib10 import, language samples laid on the Voynich skeleton
    criteria    pass/fail criteria, written before the tests were run
    transforms  A, B and C transforms on flat word lists, and their combinations
    tokens_ops  token-level versions used on Voynich itself (respace, strip)
    stats       the statistic suite (MI ratio, rigidity, H2, lengths, next-word, TTR ...)
    segmenter   wrappers for the Rust DP unigram segmenter and a branching-entropy one
    fit         bands, detection and joint distance
"""
