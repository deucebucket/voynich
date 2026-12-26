> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 24 preregistration: paint as a sorting line, ink-only, and the later writings

Written 2026-11-21 after the data build (PR #163, `data24/`) and before any round-24 text statistic. Deviations go in a dated "Deviations" section with the reason.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

## Data

`data24/later_writings.json` (49 entries), `data24/paint_map.json` (204 pages; per-page pigment shares and 4x3 grid; per-line pigment on 90 pages), `data24/ink_only_*manifest.json`. Corpus 10b. f115r's hand=None tokens are a metadata gap and are treated as main text.

## Tests

**T1. Colour as a sorting line (text).** Pages get a colour profile (dominant pigment class; and the pigment-share vector). Question: does the text differ by colour profile beyond what section and Currier language already explain?
- Statistic: the round-15b feature vector and the round-23 frame scores per colour group; between-group distance.
- Null: permute colour profiles across pages *within the same section and Currier language* (≥ 30 seeds, ideally 1,000). A colour effect counts only at z ≥ 3 against that null.
- Positive control: section labels permuted the same way must show the known section effect (if they don't, the statistic is too weak and T1 is reported as uninformative).
- Line level (90 pages): lines on/next to each pigment vs others, same within-page permutation null.

**T2. Colour as a held-out axis for round 23.** Add H5 = fit on pages of one dominant pigment, test on the others, using only round-23 variants whose method passed. Same Voynich pass rule as round 23.

**T3. Ink-only (paint assumed later).** Re-run the round-22 glyph pipeline and the round-21 plant-part counts on the ink-only pages. Report how much each changes vs the painted pages. Pass/fail is not applicable; it is a robustness check. Any round-21/22 result that flips on ink-only is flagged.

**T4. Does paint follow the text or the drawing?** Paint-over-text flags (114 lines, low confidence) and the 9 colour annotations: tabulate pages where paint covers ink or ignores outlines. Descriptive only; checked by eye on a sample before quoting.

**T5. Later writings vs main text.** For Voynich-script later items (f116v words, f17r line, f66r column, margin marks where readable): are their words and glyph patterns typical of the main text?
- Statistic: per item, the share of its words found in the main vocabulary and its glyph-bigram log-likelihood under a model trained on the main text.
- Nulls: (a) random main-text word strings of the same length (≥ 1,000 draws) for "typical"; (b) Timm-style generated strings and shuffled-glyph words for "atypical".
- Reported per item with an exact percentile. Latin-script items (month names, colour words, German words) are not scored against Voynich statistics; they are tabulated with readings and checked for any page-level relation (e.g. month names vs zodiac page order, #124).

## Multiple comparisons

Holm correction within each test family (T1, T5).

## Not claimed

No meanings. A colour effect would say text and paint co-vary, not what either means.

## Order

Runs after round 23 (#158). Round 25 (#161) may run alongside if cores allow.
