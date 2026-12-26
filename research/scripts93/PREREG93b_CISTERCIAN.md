> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 93 addendum (2026-11-22): opener gallows read as Cistercian-style numerals

Addendum to `scripts93/PREREG93_OPENER_GALLOWS.md` (PR #361). Written and merged **before any opener has been labelled** and before any round-93 Voynich statistic. The mappings below are fixed now and are not changed after looking.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

(about his compound sign: a t-top plus a half t joined by a low bar plus a right bowl, in the context of reading opener gallows as Cistercian numerals.)

## Cistercian numerals (reference)

One vertical staff; four quadrants: units top-right, tens top-left, hundreds bottom-right, thousands bottom-left. In the units quadrant: 1 = bar at the top, 2 = bar lower down, 3 = diagonal falling from the top, 4 = diagonal rising to the top, 5 = 1+4 (a triangle), 6 = a vertical at the outer edge, 7 = 1+6, 8 = 2+6, 9 = 1+2+6 (a closed box). The other quadrants mirror this.

## Added labels (quadrant codebook)

The **staff** is the tallest stem of the opener (the one carrying the roof, or the left stem of a two-legged gallows if no stem is taller). Each quadrant around it is labelled from the crop:

| Code | Quadrant | Values |
|---|---|---|
| QTR | top right | none, top bar (roof with no end turn), round closed loop, pointed (triangular) loop, bar with terminal curl/turn-down, diagonal |
| QTL | top left | none, bar, round closed loop, pointed loop, hook, curl, diagonal |
| QBR | bottom right | none, low bar, bowl (loop hanging down and back), other |
| QBL | bottom left | none, low bar, half t joined by a bar, other |

These are added to the step-2 codebook and get the same blind second labeller and kappa ≥ 0.60 gate.

## Fixed mappings (quadrant label → digit)

| Label | M1 primary (box) | M2 alternate (triangle) | M3 alternate (strict strokes) |
|---|---|---|---|
| none | 0 | 0 | 0 |
| top bar / bar | 1 | 1 | 1 |
| low bar | 2 | 2 | 2 |
| diagonal | 3 | 3 | 3 |
| hook | 4 | 4 | 4 |
| pointed loop | 5 | 5 | 5 |
| bar with terminal curl/turn-down | 7 | 7 | 7 |
| round closed loop | 9 | 5 | 9 |
| bowl | 9 | 9 | 8 |
| half t joined by a bar | 1 | 1 | 1 |
| curl | 7 | 7 | 6 |
| other | 0 | 0 | 0 |

Number = 1000·QBL + 100·QBR + 10·QTL + QTR.

## Tests (family of 4, Holm; plus the named case)

- **(a) Year band**: share of readings in 1300-1500 under M1, against (i) shuffled-part openers (each quadrant permuted independently across openers, 1,999 draws) and (ii) the step-5 random decorative book (200 simulations). M2 and M3 reported alongside, not in the family.
- **(b) Monotone order**: Spearman of the M1 reading against book order and against order within section, nulls as in step 5 (within-page order permuted; pages permuted within quire), 1,999 draws.
- **(c) Within-page step**: share of consecutive openers within a page whose M1 readings differ by exactly 1, against the within-page order null.
- **Positive control**: the step-5 Cistercian book with entry numbers drawn as years 1300-1500 increasing through the book, encoded into the quadrant labels by inverting M1 (with 0.15 label noise and 5% misnumbering): must be detected by (a) and (b) in ≥ 80% of 200 simulations; the random decorative book must be flagged in ≤ 5%.
- **(d) Named case**: the project owner's compound sign (his crop `b1aa050d`), once located: its reading under M1, M2 and M3, reported as a single case (the project owner proposed 1399). One reading is not evidence either way.

## Verdict rule

"Numeral-like" only if (a) or (b) is Holm-significant under M1 with the positive control passing; otherwise "no numeral structure detected under the fixed mappings". No reading is offered as a date or a meaning.
