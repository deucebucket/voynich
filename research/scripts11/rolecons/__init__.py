"""rolecons: paragraph role-consensus experiment (round 11).

Modules
  paths      project directories
  conllu     CoNLL-U reader (surface tokens, gold UPOS/feats/deprel)
  slots      UPOS+features -> coarse role slots
  treebanks  registry: where each treebank's documents / sentence order come from
  segment    paragraph and document proxies, splits, coherence diagnostic
  blind      opaque type ids, position bins, context groups, shuffles, pseudo-lines
  structure  the placement model (position + geometric-decay neighbour kernel): gold fit and scoring
  kernel     ctypes wrapper around the Rust Gibbs kernel (scripts11/kernel_rs)
  metrics    many-to-one, V-measure, entropies, repeated/singleton splits
  baselines  random and frequency-only baselines
  runner     process-pool helper
"""
