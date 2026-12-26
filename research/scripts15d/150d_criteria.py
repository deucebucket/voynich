#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 15d pre-registration (issue #66, Owner's hybrid / Spanglish question).  Written before any mixture
battery number.  The Voynich 10b vector, the parents' vectors, the scale and tau are the certified round 15b/15c
numbers and were already known (read only)."""
import json, pathlib, sys
BASE = pathlib.Path(__file__).resolve().parent.parent
OUT = BASE / "results15d" / "criteria.json"
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import w15d as X  # noqa: E402
C = {
 "round": "15d", "issue": "#66 (hybrid / mixed languages), Owner: [project hypothesis, see Research Questions in the ledger]",
 "reuse": "Certified 15b/15c design unchanged: features F1-F7 and F9 (F8 weight 0), equal family weights, 10b Voynich truncated to "
          "34,873 tokens, language words laid on a seeded shuffled copy of that page/line skeleton, 30-seed nulls (within-page word "
          "shuffle and glyph-within-word shuffle), CPU only, 4 workers.  Scale s_k and tau are the round 15c values (95-corpus pool; "
          "tau 1.2087 = Greek NT/Herodotus; tau on the 15b scale 1.0902 also reported).  Mixtures are NOT added to the pool, so they "
          "do not move the scale.  Distances of the pool, the parents and the 15b/15c language+transform pairs come from results15b/15c "
          "(read only).",
 "sources": {"latin_caesar": "Caesar, De bello Gallico (non-Bible)", "latin_bede": "Bede (non-Bible; same-language control only)",
             "greek_herodotus": "Herodotus (non-Bible)", "italian_prose": "Boccaccio Decameron (non-Bible); stand-in for Spanish",
             "chinese_classical": "Classical Chinese, pinyin + tone units (mostly non-Bible)",
             "nahuatl_axolotl": "Axolotl Nahuatl corpus (non-Bible, mixed genres); the Nahuatl source for the Old World pairs",
             "nahuatl_huasteca_central_ot": "Nahuatl Huasteca Central Old Testament (BIBLE; 15c rank 2; included because pre-registered as a top-2 Americas corpus)",
             "quechua_huallaga_ot": "Quechua Huallaga Old Testament (BIBLE; 15c rank 4; top-2 Americas by 15c order of distinct families is Nahuatl and Quechua)",
             "quechua_wikipedia": "Quechua Wikipedia (non-Bible; the non-Bible Quechua for Latin+Quechua)"},
 "spanish": "No Spanish corpus exists in data15/data20 or the manifests.  Italian (Boccaccio) is the Romance stand-in; 'Italian + Nahuatl' "
            "and 'Spanish + Nahuatl' are therefore the same row.",
 "real_mixed_corpus": "Bangor Miami Spanish-English (CABank, CC BY-NC-SA) and LinCE Spanish-English were looked for.  The TalkBank download "
                      "URLs return 404 or need an account; the HF 'lince' dataset is a loader script that fetches from an external site.  "
                      "Not obtained, so no real code-switched reference is run; stated as a limit.",
 "pairs": {"forward_A_major_or_matrix_first": [list(p) for p in X.PAIRS_FWD], "reversed_roles": [list(p) for p in X.PAIRS_REV],
           "same_language_control": [list(p) for p in X.CONTROL_PAIRS],
           "coverage": "Latin+Nahuatl (Axolotl, and Huasteca OT), Greek+Nahuatl (Axolotl, Huasteca OT), Latin+Quechua (Wikipedia, Huallaga OT), "
                       "Italian+Nahuatl (Spanish stand-in), Latin+Greek, Chinese+Latin, plus all 10 pairs of the set {Chinese, Herodotus, "
                       "Caesar, Nahuatl Huasteca OT, Quechua Huallaga OT} (15c top-2 Americas by family, top-3 Old World)."},
 "grains": {
   "seg": "(a) sentence/line switching: runs of 6-20 words (uniform), language drawn per run with P(first language) = p; both streams "
          "consumed in order.  p = 0.5 and 0.7.",
   "word": "(b) word alternation: strict alternation of geometric-length runs; minor language mean run 2.0 words, major language "
           "2.0*p/(1-p) (p = 0.5 -> 2.0 / 2.0, p = 0.7 -> 4.67 / 2.0), the run-length scale of intra-sentential code-switching.",
   "matrix": "(c) matrix language = first language's stream; function words = its 100 most frequent types, kept; content types (rest) are "
             "replaced at type level by content types of the second language (rank-matched, so frequency structure is the matrix's); a random "
             "set of content types is replaced until the replaced tokens reach the target share of all tokens (0.30 and 0.50).  Achieved "
             "share is reported; the content share of the matrix caps it.",
   "fused": "(d) fused hybrid: stem of language A (A's own frequent prefix/suffix stripped; 8 prefixes of 1-2 units and 15 suffixes of 1-3 "
            "units, length-weighted counts, stem >= 2 units) + prefix/suffix pair drawn from language B's empirical pattern (including "
            "no affix), independently per token; fraction q of tokens fused (0.3, 0.5, 1.0), the rest pure A.  p in the 70/30 and 50/50 "
            "cells is read as q = 0.3 and 0.5; q = 1.0 is the full creole case.",
   "reverse": "Reversed roles (second language as matrix/major) for Axolotl+Latin, Axolotl+Greek, Quechua+Latin, Latin+Chinese, all variants "
              "except the symmetric seg50/word50.",
   "transforms": "Each mixture also with alphagram (alpha) and edge markers (mark_edge), the two best transforms of rounds 15b/15c, "
                 "applied to the mixed word list exactly as to a language (transforms.apply, seed 0)."},
 "control": {
   "composition": "Achieved share of each source in every mixture within 0.02 of target (seg, word, matrix unless capped, fused).  A failure is a "
                  "bug and the cell is dropped.",
   "same_language": "Caesar+Bede mixtures (seg50, word50, matrix30, fused50, no transform): D to the Voynich-free parent Caesar must be <= "
                    "tau (same-language texts are under tau by definition of tau) and the nearest pool corpus must be Caesar or Bede.  "
                    "If this fails the mixers distort a single language and the result is labelled NOT CERTIFIED.",
   "identification": "Untransformed seg and word mixtures (non-control pairs): at least one of the two parents among the 3 nearest pool corpora "
                     "in at least 80% of cells, and D(mix, parent) smaller than D(parentA, parentB) for both parents.  Reported for matrix "
                     "and fused as well but those are not bars (they change letter statistics by construction).  Failure means the battery "
                     "cannot see a mixture, and the verdict becomes 'battery blind to mixing at this grain'."},
 "criteria": {
   "under_tau": "D(mixture) <= tau (1.2087).  Also reported at the 15b-scale tau 1.0902 by rescaling with the 15b pool scale is NOT done (the "
                "mixture is scored on the 15c scale); the 15b-scale tau is shown only as a second line on the 15c-scale D.",
   "beyond_parents": "A mixture falls under tau 'where its parents did not' if D(mix, t) <= tau and both parents have D(parent, t) > tau for the "
                     "same transform t.  A mixture is an 'improvement' if D(mix, t) < min(D(A,t), D(B,t)) - 0.10 (0.10 = about twice the "
                     "known bootstrap spread of D, 0.05).",
   "grain": "Mean D by grain (seg, word, matrix, fused) over the 14 forward pairs at matched share (50 or 30/70 cells), per transform; paired "
            "differences against seg for the same pair; a grain effect is called when the median paired difference exceeds 0.10 and has "
            "the same sign in at least 11 of 14 pairs.",
   "ranking": "Every mixture is ranked among the 95 untransformed pool corpora and the 15b/15c language+transform pairs by D.  Bootstrap "
              "(80% pages without replacement, 60 replicates) is run for the 8 smallest-D mixtures, with the Voynich replicates and the "
              "parents' replicates of 15b/15c reused where they exist; ranks and P(D <= tau) are among that item set.",
   "feature_direction": "For each feature, the signed standardised gap to Voynich ((x - V)/s) of the parents and the mixture; a mixture moves "
                        "'toward' Voynich on a feature if |gap| shrinks by more than 0.25 s relative to the mean of its two parents.",
   "round13": "Round 13 found no code-switching beyond Currier A/B with a k-state HMM stickiness detector whose positive controls (phrase "
              "runs of 2-12 words, sentence switching) were recovered.  Link: the detector is run on the best 6 mixtures of grain seg and word "
              "(and on 2 matrix) and compared with its Voynich value (stickiness 0.284 against page shuffle 0.244).  Pure reading of existing "
              "positive controls if the detector cannot be run."},
 "no_claims": "A nearest item is a neighbour in a space of eight feature families.  A mixture under tau means the feature vector is close, not "
              "that the manuscript is a mixture of those languages.  No meaning is assigned to any string.",
}
if OUT.exists():
    sys.exit("criteria.json exists; not overwriting")
json.dump(C, open(OUT, "w"), indent=1)
print("wrote", OUT)
