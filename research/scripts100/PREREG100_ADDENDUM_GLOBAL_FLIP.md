> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 100 addendum 3 (dated exploratory, 2026-11-22): are most matches explained by flips?

the project owner asked: [project hypothesis, see Research Questions in the ledger]

His saves so far:
- Lavinde 'R type': flipped both ways (180 deg).
- 'Pi2': vertical flip.
- 'Y?': vertical flip.
- Equation C of round 99 (ckh against the libra, or pound, sign): vertical flip.
- 'Oncia': vertical flip + 75 deg.

Written before any of the fits below were computed. Exploratory: raw p, no Holm.

## Test

Every source set (primary, secondary, and the cipher sets of addendum 1) is fitted to the 27 Voynich targets five times:
- four times with **one global orientation** applied to all its signs: identity, vertical flip (mirTB), horizontal flip (mirLR), 180 deg. The 14 modifications stay free within that orientation, and merges are left out;
- once with a **per-pair free flip**: each pair takes the best of the four orientations at no grammar cost (the chance-inflated baseline).

Same MDL objective, k, subsets and lambda 20 as the main test.

## Readouts

- Gain and excess over the pooled null for each of the five fits. The null is 200 complexity-matched pseudo-script replicates under the same five fits.
- The best global orientation, and the spread (best minus runner-up global orientation):
  - p of the spread against the pseudo-scripts' spreads;
  - rank of the spread among the coherent null scripts.
- How often each orientation is best across the coherent null scripts (a transform that helps every script is not evidence).
- Free-flip inflation: free-flip gain minus identity gain, for the set and for the null.

A "written upside down" derivation predicts a large spread in favour of one orientation, beyond the null spreads. Chance matching with per-pair flip freedom predicts free-flip inflation of the same size as in the null, and no stand-out global orientation.
