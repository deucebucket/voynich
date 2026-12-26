> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 93 addendum 2 (2026-11-22): does the opener's number match a countable property?

Addendum to `PREREG93_OPENER_GALLOWS.md` (PR #361) and `PREREG93b_CISTERCIAN.md` (PR #362). Written and merged **before any opener has been labelled**; the number readings, the property list and the statistics are fixed here.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

## Opener numbers (5)

| Code | Number |
|---|---|
| N1 | M1 reading (PREREG93b, primary box mapping) |
| N2 | M2 reading (triangle mapping) |
| N3 | M3 reading (strict-stroke mapping) |
| N4 | head loops (LP) |
| N5 | parts count (step-5 complexity: number of non-base slots) |

## Countable properties (12), listed before reading

| Code | Property | Level | Source |
|---|---|---|---|
| K1 | words in the paragraph | paragraph | corpus 10b |
| K2 | lines in the paragraph | paragraph | corpus 10b |
| K3 | glyphs (units) in the first line | paragraph | corpus 10b |
| K4 | paragraph index on the page (1-based) | paragraph | corpus 10b |
| K5 | running paragraph number in the book | paragraph | corpus 10b order |
| K6 | running paragraph number within its section | paragraph | corpus 10b order |
| K7 | folio number (the foliation in the page id, e.g. f23v = 23) | page | page id |
| K8 | page sequence number (scan order of the page images) | page | image file order |
| K9 | plant parts on the page, total of leaves, flowers, petals, roots, stems, knots | page (herbal) | `results59/counts.json` primary |
| K10 | leaves on the page | page (herbal) | `results59/counts.json` primary |
| K11 | catalogued objects on the page | page (bath and others) | `data56/objects/catalogue_eye.json` |
| K12 | figures on the page | page (19 bath pages) | `data66/network_<page>.json` |

## Statistics

For each of the 5 × 12 = **60 pairs**, over the openers where both are defined:

- **exact-match rate** (opener number = property), and
- **Spearman rank correlation**.

That is **120 comparisons**, Holm over all 120. The count is reported in the result so multiplicity can be judged.

Nulls (1,999 draws each; mean, sd, z, ratio, one-sided p, upper tail for matches and two-sided for Spearman):

- paragraph-level properties (K1-K6): opener numbers permuted within page (pages with ≥ 2 readable openers) and, separately, within section; the larger p is used;
- page-level properties (K7-K12): opener numbers permuted within section;
- the step-5 random decorative-opener book (200 simulations): its pairs must stay at the nominal rate (≤ 5% flagged).

**Positive control**: a simulated book whose openers encode K1 (paragraph word count, capped at 9999) through M1, inverted into quadrant labels with 0.15 label noise; and one encoding K4 through N4 (loops = paragraph index) with the same noise. Required: the encoded pair is Holm-significant in ≥ 80% of 200 simulations. If not, that pair type is labelled underpowered.

## Verdict rule

"Number link candidate (not certified)" only for a pair Holm-significant over the 120 with its null passing; otherwise "no opener number matches a counted property". No reading is presented as a meaning.
