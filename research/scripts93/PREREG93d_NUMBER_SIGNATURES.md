> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 93 addendum 3 (2026-11-22): referent-free number signatures of the opener gallows

Addendum to `PREREG93_OPENER_GALLOWS.md` (#361), `PREREG93b_CISTERCIAN.md` (#362), `PREREG93c_NUMBER_MATCH.md` (#363). Written and merged **before any opener has been labelled**.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

The referent is unknown, so these signatures ask whether the opener readings behave like recorded amounts at all, whatever they count.

## Readings

M1 (primary), M2, M3 readings from PREREG93b; places = thousands (QBL), hundreds (QBR), tens (QTL), units (QTR).

## Signatures

| Code | Signature | Statistic | Null |
|---|---|---|---|
| S1 | **Roundness**: real amounts are often rounded, so lower places are empty when a higher place is filled | share of readings with a non-zero place above units whose lower places are all zero, among readings with a non-zero place above units | shuffled-part openers: each quadrant permuted independently across openers (1,999 draws) |
| S2 | **Leading digit** (Benford-type) for readings ≥ 10 | mean absolute deviation of the leading-digit shares from Benford; lower = more amount-like | shuffled-part openers |
| S3 | Slot independence (digit-like) | step 5(a) of the main prereg; reported here, not counted again | |
| S4a | **Number + unit sign**: the opener is followed by a small set of signs | share of the three commonest units directly after the opener gallows in its word (end of word counts as "#") | word-initial gallows of the same letter in paragraph bodies (not first lines), matched by letter, 1,999 draws of the same size |
| S4b | The following sign depends on the reading | mutual information between the M1 reading class (merged below 5 cases) and the following unit | following units permuted within section (1,999) |
| S5 | **Repetition structure** of amounts (a few values recur often, many once) | share of openers carrying one of the 5 commonest readings, and Gini of reading frequencies | shuffled-part openers |

Family: S1, S2, S5 under M1, M2, M3 (9) + S4a + S4b (M1) = **11 comparisons**, Holm over the 11. Each result reports observed, null mean, sd, z, ratio, one-sided p and the Holm-adjusted p.

## Positive and negative controls

- **Account controls** from `data63/units63.json` (round 63): amounts of `tariff_1550` and `tcp_tables` entries, parsed from their roman numerals and li/s/d units into pence, laid one amount per Voynich paragraph opener in book order (repeating the list if it is shorter), encoded into quadrant labels by inverting M1, with 0.15 label noise:
  - **exact** amounts;
  - **rounded** amounts (only the top non-zero place kept, the project owner's rounded-number idea);
  - each followed by a **unit sign** (a fixed following unit in 90% of openers, else a random one).
  Required: the rounded control shows S1, both show S5, the exact control shows S2, both show S4a and S4b; each in ≥ 80% of 200 simulations.
- **Random decorative openers** (step 5 control, slots from the observed marginals, following units from the observed distribution): flagged in ≤ 5% of 200 simulations for every signature.
- A signature whose positive control fails is labelled underpowered.

## Verdict rule

"Amount-like signature (not certified)" for a signature Holm-significant on Voynich with its controls passing. If none: "the opener readings show no referent-free number signature under the fixed mappings". No reading is offered as a quantity, date or meaning.
