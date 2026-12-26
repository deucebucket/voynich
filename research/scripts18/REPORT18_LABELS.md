> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 18: label tests (issue #106)

the project owner's observations led here (labels on plants, jars, women; [project hypothesis, see Research Questions in the ledger]). The report is transcribed by the controller from the agent's final message, because its file write was refused. Script: `scripts18/180_label_tests.py`; results: `results18/labels.json`. No meanings are assigned to any word.

## Key results (ZL, main)

**Test 1, label shape.** The null draws paragraph words matched on section and glyph length (1,023 label tokens). Labels differ strongly from it:

| Property | Label share | Null | z |
|---|---|---|---|
| starts with `o` | 0.522 | 0.210 | +25.5 |
| starts with `ot` | 0.172 | 0.038 | +22.6 |
| starts with `ok` | 0.164 | 0.070 | +12.1 |
| starts with `qo` | 0.009 | 0.104 | -10.2 |
| starts with `ch` | 0.066 | 0.143 | -7.1 |
| starts with `d` | 0.092 | 0.098 | -0.6 |
| mean length | 4.90 | 4.26 | +12.8 |

- The `o` excess holds in zodiac (+22.1), biological (+10.7) and pharmaceutical (+9.9) labels, but not in the "other" labels (+0.6).
- The "other" labels are mostly 1-3 glyph items (mean length 2.4), so they are a different kind of label.

**Test 2, sharing across sections.** The biological and pharmaceutical overlap is 19 words, matching the probe. It is not above any of the four nulls:

| Null | Expected overlap | z |
|---|---|---|
| frequency-weighted, o-shape-enforced paragraph pool | 55.6 | -8.7 |
| frequency-weighted, whole vocabulary | 26.2 | -1.9 |
| uniform over types, same shape pool | 20.5 | -0.4 |
| the two label sets pooled and re-split at random | 18.9 | +0.03 |

- Zodiac vs pharmaceutical (37) and zodiac vs biological (33) are also at or below the nulls. The z range is -6.8 to -0.4 on the first three nulls; the re-split null gives -2.1 and -0.4.
- The shared words are mostly short and common (dar, dary, darary, okor, otaly, r, y and similar).

**Test 3, labels in running text.** 59% of label tokens occur somewhere in paragraph text exactly.

| Measure (500 half-splits, vs paragraph words matched on section and length) | Observed | Null | Paired z |
|---|---|---|---|
| exact word in the other half, tokens | 0.533 | 0.670 | -6.5 |
| exact word in the other half, types | 0.459 | 0.548 | -3.5 |
| exact word or first n-2 glyphs match, tokens | 0.753 | 0.764 | -0.5 |

- Labels appear less often as exact words than matched paragraph words do. They appear equally often once a first n-2 glyph match is allowed.

**Test 4, repeats across pages.**

- 81 page pairs share 2 or more labels, against a null mean of 101 within section (z -2.7) and 131 across all pages (z -5.0). So there are no more repeats than shuffling gives.
- No pair is significant once all 84 are considered. The null always contains a pair sharing 3 or more.
- **f88r/f99v shares only 2 labels in ZL (otaly, otoky), not 3.** ZL has `otoldy` on f99v, not `otaldy`. The probe's `otor` came from a label split across a gap (`otor<->chy`), which I joined into one word.
- The pair-specific p for f88r/f99v is 0.022, uncorrected.
- f88r also shares okol and otaldy with f101v (p 0.011).
- All pairs sharing 2 or more are listed with their words in the JSON for the visual check.

**Test 5, zodiac position alignment.** There are 12 panels, 299 label lines and 37 recurring words (90 occurrence pairs).

- The share of pairs at the same line index is 0.011 against a null of 0.035 (z -1.3). In the ring variant it is -0.7.
- No alignment. One side finding: within-ring positions differ more than the null (z +2.3).

## Controls

The synthetic labelled herbal is built from Bede's Latin: 44 folios with about 500 running-text tokens each.

**Positive control.** It plants nominative `-us` name labels, a core of 30 names shared by biological and pharmaceutical labels, fixed zodiac positions, and 4 page pairs sharing 5 names. In the running text the names appear only inflected. All of it is detected:

- Test 1: `-us` ending z +66.7. The decoy first-letter shares stay within +-1.4.
- Test 2: sharing z +34 on the whole-vocabulary null (+23 to +24 with a different synthetic build).
- Test 3: exact-word z -14.1, and the stem match goes the other way.
- Test 4: pair-specific p about 0.001-0.003 for all four planted pairs.
- Test 5: z +26.4.
- The pool-c null (re-split labels) is not built to see a planted shared core, and shows -1.7.

**Negative control.** Labels are random tokens of the same section's running text. Across 12 seeds the mean z is within +-0.3 and at most 8% of runs exceed |z| of 2 for tests 1, 2, 4 and 5. Test 3 (exact word in the other half) is the exception, with a residual bias of about +2 z. That bias works against the Voynich deficit, so the real result is conservative.

Two caveats on the setup:
- The planted-pair control is only reasonably powered when 5 of about 10 labels are shared. In an earlier trial with 3 planted, the p was 0.09-0.11.
- Pair-specific p-values are not corrected for the 84 pairs examined.

## Parsing decisions

- Words with `?`, `!` or `*` are excluded (16 label tokens).
- `.` and `,` both split words.
- `<->` joins the two halves of one label in label lines, unless a new label index follows it. In paragraph lines it is a word break.
- `@NNN;` rare glyphs are kept as single opaque units.
- Zodiac paragraph text is only 504 tokens. A sensitivity run with the zodiac pool widened to paragraph plus circular and radial text gives the same direction.

Not covered: the annotation of women and vessel attributes the issue describes, and any reading of the labels.
