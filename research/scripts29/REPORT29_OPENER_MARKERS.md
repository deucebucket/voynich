> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 29: are paragraph-opening gallows section markers or titles?

Preregistration: `PREREG29_OPENER_MARKERS.md` (binding). Scripts: `common29.py`, `291_test_a_topic_shift.py`, `292_test_b_after_gallows.py`. Numbers: `results29/test_a.json`, `results29/test_b.json`. Corpus 10b (`voynich_running`, 35,070 tokens, 740 paragraph openers, 207 pages). Issues #170 and #169. No meanings are assigned.

## Verdict

- **Test A (section-marker reading): does not hold.** As the prereg wrote the test (null permuted within page), paragraph breaks look far more topic-shifting than line breaks (z +7.6, p 0.0002, both Currier A and B). But the same test run on word-shuffled Voynich gives the same result (z +7 to +8), so that result is an artifact of shorter windows near page edges, not topic shift. With the artifact removed (null permuted within page and window-truncation class) the excess disappears: A p 0.21, B p 0.29. With only full 60/60 windows: A p 0.94, B p 0.33. Reading not supported. **Caveat on informativeness:** the Bede control passes (z +4 to +6) but the Italian control does not reach p < 0.01 in any variant, so by the prereg's own rule the test is only partly informative (it can see a Bede-sized effect, which is small; it is not shown to see an Italian one).
- **Test B (title/name vs capital): title/name reading not supported; capital reading cannot be judged.** Remainders after stripping the opener gallows are not rarer than ordinary line-initial words (one-sided p 0.36 all, 0.58 A, 0.52 B); if anything they are commoner (median log10(1+freq) 1.45 vs 1.28; two-sided p 0.011 all). Same-remainder recurrence on pages of the same section is not above the page-shuffle null (p 0.26 all, 0.88 A; B p 0.023, above the 0.01 bar). The title positive control passes. The capital positive control fails (see controls), so the capital-letter arm is uninformative, and the Voynich remainders also fail the capital criterion on its face (KS two-sided p 0.011 all).
- **Exploratory (d) mid-line p/f words:** no topic shift once the artifact is removed (all p 0.27, A 0.33, B 0.34). The controls have no genuine mid-line section starts, so this has no positive control and is low-power as a test of mid-line section marking.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

Exploratory extension, requested by the project owner before results: [project hypothesis, see Research Questions in the ledger]

## Controls (first)

| Control | Result |
|---|---|
| A positive, Bede (274 paragraph breaks; text re-flowed to Voynich line lengths) | (a)>(b) p 0.0002 in all three variants (z +4.2 to +4.6); also on full text (526 breaks, z +5.3 to +6.6). **Pass** |
| A positive, Italian (Decameron prose; 60 breaks in the matched text, 79 in the full text) | page strata p 0.17 / 0.18; truncation strata p 0.011 / 0.013; full windows p 0.016 / 0.022. **Fail** (never p < 0.01). Test A reported as only partly informative |
| A negative, Voynich words shuffled within page (3 seeds, skeleton kept) | page strata as prereg: z +7.4 to +8.0, p 0.001 (**fail: the prereg null is biased**); truncation strata: z +0.06 to +1.9, p 0.03 to 0.47 (pass); full windows: p 0.10 to 0.42 (pass) |
| B positive, synthetic title+name openers (Voynich skeleton, 6 names per section, 42 total, each name also placed 3 times mid-line) | rarer than line-initial p 0.0002, recurrence 1.00 vs null 0.42 (p 0.0002). **Pass** |
| B positive, Latin decorated capitals (first letter replaced by a marker) | Bede: only 18 of 274 remainders exist elsewhere (5 types), rarer than line-initial words (p 0.0002), so it shows the title pattern, not the capital one. Italian: 16 of 58 exist, commoner (two-sided p 0.0002). **Fail**: the "exists elsewhere" filter makes the capital pattern unreachable for natural languages. Capital arm uninformative |

## Test A tables (60-word JSD, before vs after; mean JSD in bits)

Variants: **P** = prereg as written (null permuted within page), **T** = within page and truncation class (deviation D1), **F** = both windows full 60 words (min side 60, null within page). Minimum window on each side is 10 words except F.

Paragraph breaks vs other line breaks (a vs b):

| Group | Variant | para mean | line mean | n para | z | p |
|---|---|---|---|---|---|---|
| All | P | 0.1799 | 0.1692 | 529 | +7.62 | 0.0002 |
| All | T | 0.1799 | 0.1692 | 529 | +0.85 | 0.20 |
| All | F | 0.1825 | 0.1806 | 318 | +0.07 | 0.48 |
| Currier A | P | 0.1750 | 0.1614 | 120 | +6.16 | 0.0002 |
| Currier A | T | 0.1750 | 0.1614 | 120 | +0.79 | 0.21 |
| Currier A | F | 0.1805 | 0.1843 | 16 | -1.59 | 0.94 |
| Currier B | P | 0.1816 | 0.1738 | 394 | +5.16 | 0.0002 |
| Currier B | T | 0.1816 | 0.1738 | 394 | +0.55 | 0.29 |
| Currier B | F | 0.1826 | 0.1802 | 301 | +0.44 | 0.33 |

The prereg rule (a > b at p < 0.01 in both A and B) is met only by variant P, which the negative control invalidates. It is not met under T or F. (Currier A under F has only 16 usable paragraph breaks.)

(c) line breaks before non-paragraph lines starting with a p/f gallows (all pages: 41 usable; A: 4; B: 37): mean 0.1726 vs 0.1692 (P z -0.01), T z -1.13 p 0.87, F 24 usable breaks, z -0.35. Underpowered; no effect.

Exploratory (d) vs (e): mid-line words containing a p/f gallows vs random mid-line words matched by page and position in line (bucketed 1,2,3,4,5+):

| Group | Variant | (d) mean | (e) mean | n (d) | z | p |
|---|---|---|---|---|---|---|
| All | P | 0.1765 | 0.1714 | 1036 | +5.70 | 0.0002 |
| All | T | 0.1765 | 0.1714 | 1036 | +0.61 | 0.27 |
| Currier A | P | 0.1682 | 0.1628 | 237 | +2.91 | 0.002 |
| Currier A | T | 0.1682 | 0.1628 | 237 | +0.44 | 0.33 |
| Currier B | P | 0.1791 | 0.1750 | 791 | +4.89 | 0.0002 |
| Currier B | T | 0.1791 | 0.1750 | 791 | +0.41 | 0.34 |

(F: all p 0.14, A 0.49, B 0.14.) Control sanity: mid-line sentence starts in Bede and Italian show no shift against random mid-line positions (Bede p 0.73, Italian p 0.52, matched text), so there is no positive control for (d); the variant-P (d) result is the same artifact as (a).

Descriptive, round 28 catalogue not on main: 46 lines in 10b begin with a p/f gallows word and are not paragraph starts (Currier B 41, A 5 by page language: f6r, f42r, f58v x2, f90v2). f58v line 5 is `faiir` (line 6 `qokair`); f58v also has line `psheey`. Full list: `results29/test_a.json` key `descriptive_pf_initial_nonparagraph_lines`.

## Test B tables

Remainder = opener with the first gallows glyph removed; bench forms (cth, ckh, cph, cfh) become `ch`. Literal prereg set (t, k, p, f, cth, ckh, cph, cfh as the first unit): 425 of 740 openers strip, 281 remainders exist elsewhere (159 types). Frequency = log10(1 + count among non-opener running tokens). Reference: 3,390 ordinary line-initial tokens; 1,199 label tokens (`voynich_all`, line type label). KS p by permutation (5,000).

| Group | n remainders | median freq (rem) | median (line-initial) | p rarer (one-sided) | p two-sided | recurrence obs vs null | recurrence p | vs labels p (two-sided) |
|---|---|---|---|---|---|---|---|---|
| All | 281 | 1.447 | 1.279 | 0.36 | 0.011 | 0.328 vs 0.300 | 0.26 | 0.0002 |
| Currier A | 90 | 1.447 | 1.301 | 0.58 | 0.089 | 0.611 vs 0.690 | 0.88 | 0.0002 |
| Currier B | 184 | 1.439 | 1.279 | 0.52 | 0.019 | 0.392 vs 0.281 | 0.023 | 0.0002 |

Sensitivity (extended set that also strips the gallows of tch, pch, fch units): 436 remainders (A 133, B 294); p rarer 0.21 (A 0.48, B 0.35); two-sided p 0.0002 (A 0.0008, B 0.0016); recurrence p 0.64 (A 0.32, B 0.004). Same conclusion: not rarer.

Line-initial share of the remainder's other occurrences: mean 0.107 vs 0.472 for ordinary line-initial words (KS p 0.0002). The capital control (Bede) shows the same gap (0.005 vs 0.389), so this measure does not discriminate the readings; reported for completeness.

## Limits

- The 60-word JSD is biased upward when windows are short; any comparison that does not match window length is invalid (the prereg's null as written is). The matched version has modest power: Bede paragraphs give z +4 to +6 with ~200 breaks, Italian only z +2.
- Test A cannot see a subtler topic shift than Bede's, and windows near a paragraph break include the neighbouring paragraph by design. Currier A has few full-window paragraph breaks (16).
- Section as illustration type is the corpus `se` label (7 classes) and is confounded with Currier language and scribe.
- The remainder-exists-elsewhere filter and word-frequency measure are the author's operationalisation; the capital control shows the filter cannot produce a capital pattern in Latin or Italian, so the capital arm is unjudged.
- (c) and (d) are underpowered or lack a positive control. Nothing here says what the opening gallows is, only that the section-marker and title/name predictions in the prereg are not met.

## Deviations (2026-11-21)

1. **D1 truncation-matched null.** The prereg null (boundaries permuted within page) fails its negative control (word-shuffled Voynich, z +7 to +8), because paragraph breaks sit nearer page edges where windows are shorter. Added a null stratified by page and window-truncation class (T) and a full-window-only variant (F); the prereg-as-written results (P) are reported beside them. Verdict uses T and F.
2. **Minimum window** per side of 10 words (not specified in the prereg), F uses 60.
3. **Controls:** Bede and Decameron prose natural paragraphs, re-flowed to Voynich line lengths drawn from the Voynich line-length list (seed 5), pages = natural chapters/novelle. Matched-size and full texts both run. Dante not used (verse). Italian has few paragraph breaks (60/79).
4. **Added** the page-shuffled Voynich negative control (3 seeds, 1,000 permutations) for test A.
5. **Test B operationalisation:** literal and extended gallows sets; frequency measure; label set; KS p-values by permutation; recurrence by corpus `se` label.
6. **Round 28 catalogue** is not on main; (c) is reported descriptively from the 10b p/f-initial non-paragraph lines (46).
7. **EXPLORATORY extension (d)/(e)**, requested by the project owner before results, not part of the pass rule: mid-line p/f words vs random mid-line positions matched by page, truncation class (variant T) and line position; control sanity uses mid-line sentence starts as proxy since real section starts are not marked in the control texts.
