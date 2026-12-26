> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 93 addendum 5 (2026-11-22): deviations after independent review 3 (`review/REVIEW_80_94.md`, PR #379)

Written and merged **after the v2 eye labels started and before any round-93 Voynich statistic was computed** (no test script has been run on real labels). Applies to PREREG93 (#361), 93b (#362), 93c (#363), 93d (#364), 93e (#365). Where a test changes, the original form is also run and reported, marked "as first preregistered".

## Deviation 1: unreachable digits (93b, and the digit-space controls of 93c/93d)

The quadrant codebook can only write these digits (M1): thousands 0, 1, 2; hundreds 0, 2, 9; tens 0, 1, 3, 4, 5, 7, 9; units 0, 1, 3, 5, 7, 9 (M2 and M3 differ slightly; the script prints the sets). So:

- **93b (a) year band** cannot be met by any reading (no hundreds digit 3 or 4): it is reported as **untestable by construction**, with the value 0, and removed from the family. The project owner's "1399" cannot be written under any of the three mappings; his compound sign's reading under each is still reported as the named case.
- **93b (c) within-page ±1 step** is restricted to pairs where both a value and its neighbour ±1 are reachable; the statistic is the share of consecutive within-page pairs whose readings are **adjacent in the sorted list of reachable values** (the codebook's own "next number"), null unchanged.
- **All positive controls in digit space** (93b, 93c K1, 93d account lists, step-5 Cistercian book) are rebuilt **from reachable values only**: each place's digit is replaced by the nearest reachable digit in that place (0 stays 0, a non-zero digit maps to the nearest non-zero reachable digit, ties to the lower), then label noise is applied **within the reachable set**. 93b's control becomes a book whose readings are drawn from the reachable set and increase through the book.
- The original (unreachable-digit) controls are also run and reported, marked as such.

## Deviation 2: fixed-inventory comparator (93d)

The repetition (S5) and roundness (S1) signatures can fire for any small inventory of whole signs. Added:

- **Sign-alphabet comparators** (must NOT be called amount-like): (i) each opener's eye form (k, t, p, f, bench, split, composite, other) given one fixed reachable quadrant tuple, with 0.15 within-reachable label noise; (ii) Latin (Bede) paragraph-initial letters laid on the 10b skeleton, each letter one fixed tuple, same noise. 200 simulations each.
- A signature that fires (p < 0.05) for a comparator in ≥ 20% of simulations is labelled **non-specific** and cannot support "amount-like".
- **93d verdict rule tightened**: "amount-like (not certified)" now also requires step-5 (a) slot MI near its independence null (p ≥ 0.05), i.e. the readings are not just a fixed inventory.

## Deviation 3: multiplicity

The families are: step 3 (up to 45; the prereg's "40" counted P8 once), step 5 (6), 93b (3 after deviation 1), 93c (120), 93d (11), 93e (28). Each result is reported with **Holm within its family and Holm over all families together**; the report gives both and the total count.

## Deviation 4: labellers

Both the primary and the blind second labeller are agent sessions (same model family). Kappa between them measures consistency, not independent human agreement; the report says so. The primary labeller saw the first line's transcription while labelling, which can couple labels to the word-based predictors P6 and P8; the report flags those tests. A first labelling pass (v1, smaller crops) was discarded before any test because its fine labels failed the gate (kappa ≤ 0.38 for LE, QTR, QTL; AT/BW/QBR all "none"); its agreement table is kept as `results93/kappa_v1_discarded.json`. No stroke tracer is on main (`tools/` has no `stroketrace`), so no independent instrument is available this round.

## Verdict wording

Every number verdict says "under the three fixed mappings and this codebook"; a negative there does not exclude other mappings.
