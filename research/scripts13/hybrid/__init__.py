"""Round 13: hybrid/stratified vocabulary (#66), compounds (#67), repeated phrases (#68).

Modules
  common     paths, lib10 import, type tables, null summaries, JSON output
  markovmix  mixture of first-order glyph Markov chains over word types (EM, CV, BIC)
  features   type-level feature vectors (n-gram profile, affixes, length, position) + GMM
  nullgen    single-model type generators (order 1 and order 2), length matched
  controls   positive-control corpus builders for all three issues
  compounds  split of long types into attested shorter types
  normalize  root normalizations (truncation, affix stripping, stemmers)
  phrases    exact / normalized / one-edit / line-aligned repeat statistics
No meanings are assigned anywhere; every statistic is over glyph strings.
"""
