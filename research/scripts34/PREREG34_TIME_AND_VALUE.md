> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 34 preregistration: 4/o as time pieces, gallows and bench as values

Written 2026-11-21, before any round-34 measurement. Deviations go in a dated "Deviations" section.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

("P things" = gallows k t p f and their variants; "H things" = the bench ch/sh and bench gallows cth ckh cph cfh, cf. his Pisces/Hatter-mark equation `h4o`.)

## Hypothesis (H-log)

The text is a fast-written log: each entry carries a time marker built with 4/o (qo, o-initial units) and values built with gallows and bench signs.

## Predictions, each with a pass rule (corpus 10b, paragraph text; nulls ≥ 1,000 permutations unless stated)

- **P1 value signs combine like digits.** In words containing a gallows or bench sign, the identity of that sign carries little information about the rest of the word (normalised mutual information between sign class and the word remainder) — LOWER than for the letter in the same slot in Latin/Italian controls and lower than a within-text shuffle of sign classes predicts structure for. Pass: Voynich NMI below the 5th percentile of the control-language distribution AND below the shuffle-matched expectation.
- **P2 values vary between entries more than within.** Gallows/bench classes differ more between consecutive lines/paragraphs than within a line (entry-level change), beyond a within-page shuffle. Pass: p < 0.01 in both Currier A and B.
- **P3 time markers are regular.** qo-words (and o-initial words) are spaced more regularly than chance: per-line count closer to one-per-line (lower variance-to-mean ratio) than a within-page shuffle. Pass: p < 0.01 in both A and B.
- **P4 time markers carry the cycle.** Among qo-words, the glyph that follows qo (k, t, e, d, l, ...) changes along the text in a sequential or cyclic way (transition structure beyond first-order frequency) more than a within-section order shuffle. Pass: p < 0.01.

## Positive and negative controls (must behave as expected before any Voynich verdict)

- **Positive:** simulate a log of the same size and line/paragraph skeleton: entries = time marker (a prefix sign + a cyclic day/sign piece) + 1-3 value tokens (Cistercian-style composite digit signs written as glyph strings) + a few unit/item words, with repeated items; rendered through a fast-hand simplification. P1-P4 must PASS on it.
- **Negative:** Latin (Bede), Italian prose, and the Timm-style generated text through the same pipeline; P1-P4 must FAIL on the languages (or the prediction is not specific to logs).
- If a prediction passes on the negative controls or fails on the positive, it is reported as uninformative and not applied to Voynich.

## Verdict rule

H-log is "supported" only if ≥ 3 of the 4 predictions pass on Voynich with both controls behaving as required; "not supported" if ≤ 1 passes; otherwise "mixed". No numeric or calendar value is assigned to any glyph either way.
