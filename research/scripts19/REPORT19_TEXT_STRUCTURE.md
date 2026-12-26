# Round 19: text-structure battery (#45 doubling, #100 line-end / refrain / template, #99 operator decay vs scope)

**Setup**
- **Corpus:** `lib10.load_corpus(version="10b")`. Voynich is `voynich_running`: 35,070 tokens, 207 pages, 4,130 lines, 740 paragraph openers.
- **Controls:** Bede, Caesar, Dante and Italian prose on the Voynich-matched skeleton. Natural-segmentation views were added for the line-end tests.
- **Nulls:** within-page word shuffle, 100 seeds for tests 1 and 2, 30 seeds for test 3. z = (real − null mean) / null sd. No word is given a meaning.
- **Pre-registration:** `results19/criteria.json` was written before any Voynich number. Amendments 2 and 5 were made after seeing Voynich results and are labelled post-hoc. The thresholds themselves never changed.

## Summary

| Test | Key numbers against nulls | Controls | Verdict |
|---|---|---|---|
| 1 Doubling | 285 exact same-line repeats vs 221.2±14.4 (ratio 1.29, z +4.4); near-copies around doubles 0.302 vs 0.211 (z +3.8); runs not longer than chance (z +1.4) | all pass | Above chance but concentrated in a few words: chol z +5.5 and qokeedy z +4.2 over, daiin z −3.4 under. Near-copies cluster around doubles. No geometric run-length decay. |
| 2 Line-end / refrain / template | am 57 line-final vs E 8.7 (z +17.7); dy z +10.8; 15 enriched words in total. Refrain R ratio 1.15 (z +1.0). Template S1 1.19, S2 1.13. | all pass | A line-end glyph-ending class, not a refrain, no fixed-frame chant. |
| 3 Operator vs scope | Paragraph-initial gallows words: once-only is a step (decay vs step z −2.9). Ending, prefix and length change but decay and step are not separated (paired z −0.1 to +0.9). Gallows use and glyph-class shares are unchanged. Mid-text: no rightward decay specific to p/f or t/k. | all pass | Scope fits once-only. Nothing separates a decay operator from a short scope for the other properties. |

## Test 1: doubling (#45)

The event is adjacent identical words on the same line with no brk flag between them.

**Controls (all pass)**
- Bede, Caesar, Dante and Italian prose have 2, 0, 15 and 17 doubles against nulls of 114.7, 109.1, 261.7 and 258.4 (z −10 to −15). All four avoid doubling.
- Planted reduplication, strong (p 0.35 on the words ad, est, qui, cum, ut): 5 of 5 planted words flagged, 0 false flags. Whole-text z was +83 in the first run and +53 in the final run.
- Planted reduplication, weak (p 0.06):
  - The whole-text rate gives z −1.85, because Latin's strong avoidance baseline hides the plant.
  - The per-word test still finds 4 of 5 planted words, with 0 false flags.
  - This is a detection limit, with no pass/fail rule.
- Unplanted Bede: 0 words flagged over.
- Copy-and-modify generator on the Voynich skeleton, with Latin words:
  - Doubles: 1,238 vs 83.8.
  - Near-copies around doubles: ratio 5.7, z +15.2.
  - Adjacent near-copy rate: 0.161 vs 0.012.

**Voynich**
- **Rate:** 285 vs 221.17±14.36 (ratio 1.289, z +4.44), so excess is supported. The issue probe's 287 (ratio 1.30) reproduces on the corrected corpus.
- **Run length:**
  - Runs of 2, 3 and 4+ are 264, 9 and 1, against nulls of 210.9, 4.75 and 0.25.
  - P(3+ given 2+) is 0.0365 vs 0.0232 (z +1.4), below the z ≥ 3 rule. There is no intensity-scale decay, though the counts are tiny.
- **Position:**
  - Mid-line pairs: 248 vs 160.8 (z +7.4).
  - Line-initial pairs: 14 vs 29.5 (z −3.0).
  - Line-final pairs: 23 vs 30.4 (z −1.3).
  - Doubles avoid line edges, which argues against a formulaic opening or closing double (the "amen amen" idea).
- **Page-local selectivity:** 25 words have E ≥ 2, and the shuffles produce 0.01 false flags per corpus.
  - Over: chol 24 vs E 8.1 (×2.98, z +5.5) and qokeedy 18 vs 6.9 (×2.61, z +4.2).
  - Under: daiin 11 vs 29.4 (×0.37, z −3.4).
  - Just below the z ≥ 4 rule: qokedy z +3.8 and qokeey z +3.0.
  - chedy and ol are unremarkable once expectation is page-local.
- **Stability across A/B and sections:**
  - The pre-registered Spearman statistic is nearly undefined. Only 4 to 9 words have E ≥ 1 in both subsets, and A vs B is undefined.
  - The section mean rho is 0.68 vs a null of 0.005±0.30 (z +2.2), so by the rule it is not_stable (underpowered).
  - The doubled words are dialect-specific. chol, chor and shol double in A (chol 23 vs E 7.5 in A, 1 vs 0.5 in B). The qok- words double in B (qokeedy 18 vs 6.9 in B, 0 in A). Each is about 2.3 to 3 times its own expectation inside its own dialect.
  - A shared doubled word class across A and B cannot be tested at word level.
  - The post-hoc replication statistic (discover in one subset, replicate in the other) gave ratios of 1.5 to 3.4 in 6 of 8 directions, with z only +0.2 to +2.6. It is suggestive, not established.
- **Copy-and-modify signature:**
  - Tokens inside doubles that have a one-edit neighbour within ±3 words: 0.302 vs 0.211±0.024 (ratio 1.43, z +3.8). The signature is supported.
  - Adjacent one-edit pair rate: 0.0463 vs 0.0336 (z +12.6).
  - The generator gave ratios of 5.7 and 13.4, so this is a much weaker version of the Timm-style effect.

## Test 2: line-end words, refrain, template (#100)

**Controls (all pass)**
- Language controls on the pseudo skeleton: 0 enriched line-final words, 0.02 to 0.03 false flags per shuffle, refrain ratios 0.87 to 1.05, and no template.
- Natural-segmentation reference: Dante verse lines give 1 enriched word (volto, 64%). Template S1 is 1.15 to 1.45 (z +3.6 to +5.9) with S2 about 1.0, so sentence-position alignment arises in real text without locality.
- Planted refrain: R ratio 2.66 (z +57.6), and all 3 refrain words were flagged.
- Enrichment without clustering (`sed` at 6% of line ends): `sed` flagged, but R ratio 0.998, so no refrain is called. The line-order null separates the two cases.
- Template, strong (f 0.60 with 15% per-line frame drift): S1 138.6 (z +4,010) and S2 1.52 (z +26.8).
- Template, weak (f 0.15): S1 16.2 and S2 1.33, still detected. Info only.
- Static page-wide frame: S1 123 and S2 1.012, the alignment-without-locality pattern. Info only.

**Voynich**
- **Line-final enrichment:** 267 words have n ≥ 20; 15 are enriched and 3 depleted. The analytic sd matches the empirical shuffle sd (am 2.74 vs 2.95).
  - am: 57 of 73 line-final vs E 8.7 (×6.6, z +17.7).
  - dam: z +14.7. oly: z +13.5. qokam: z +11.3.
  - dy: 87 of 245 vs 31.3 (×2.78, z +10.8). otam: z +10.7.
  - okam, ldy, om, oldy, sy, lol, daly, lo and dal: z +4.5 to +10.
  - Depleted: chol (5 of 379 vs 49.9, z −6.9), qokeedy (z −5.5) and chor (z −4.7).
  - daiin is not enriched: 128 vs 105 (×1.21, z +2.4).
  - The enriched set is a family of -m, -y and -ly endings, not one word.
- **Paragraph-final enrichment:** only olor is enriched (5 of 27, z +6.7). am has z +1.7 and dy z +0.8, so the line-end words are not paragraph-end words.
- **Refrain:**
  - R is 35 vs 30.48±4.36 under the line-order null (ratio 1.15, z +1.0), so there is no refrain.
  - The three-line run count R3 is 5 vs 1.89 (z +2.4, descriptive).
  - Per word: am 3 vs 2.06, dy 1 vs 2.37, daiin 8 vs 9.83, ol 4 vs 1.24 (z +3.1, 4 events).
  - Line-initial words show R ratio 0.53 (z −2.6).
- **Template:**
  - S1 (same-index vs other-index near-copy rate): 0.0540 vs 0.0450, ratio to null 1.19 (z +6.9).
  - S2 (consecutive vs page-distant lines): ratio to null 1.13 (z +4.3).
  - Both z values pass but both ratios are below 1.30, so the verdict is weak_or_none.
  - This is far below the weak planted template (S1 16.2). S1 also sits inside the natural-text range of 1.15 to 1.45.
  - No fixed frame with a changing slot is supported, though local near-copying is mildly real.

## Test 3: operator decay vs scope (#99)

**Method**
- **Anchors:** 426 paragraph-initial tokens whose first unit is a gallows unit. The window is d = 1..20 within the paragraph.
- **Models:** null, step_line (flat over the anchor's line), step_k, and decay (exp(−λ(d−1))).
- **Fitting:** 5-fold cross-validation by page, scored on held-out likelihood.
- **Properties:** ending, prefix, gallows use, class shares, length, once-only, and a pmi_lift proxy for the conditional-entropy lift.

**Controls (all pass)**
- Unmodified Bede: nothing credited.
- Synthetic decay operator (ending rewritten with p = 0.8^(d−1)):
  - Verdict decay, decay vs step_line z +33.7.
  - Fitted λ 0.20, true 0.223.
  - Prefix and length stay clean.
- Flat heading line: verdict step, decay minus step_line z −39.1.
- Mid-text decay after p/f words: decay_right chosen, right minus left z +36.7.
- Unmodified mid-text Bede: nothing credited.
- Derived properties (vowel share, once-only, pmi_lift) also respond to an ending rewrite, so amendment 4 limited the clean-property rule to prefix and length.
- For held-out likelihood differences the ratio field is meaningless, so I used z.

**Voynich, paragraph-initial gallows anchors**

| Property | Verdict | z best vs null | z vs shuffle null | z vs line-initial pseudo-anchors (post-hoc) | Decay minus step, paired z |
|---|---|---|---|---|---|
| ending | ambiguous | +4.6 | +11.7 | +5.8 | −0.1 |
| prefix | ambiguous | +5.3 | +16.5 | +5.0 | +0.9 |
| length | ambiguous | +2.9 | +9.4 | +12.8 | +0.2 |
| once-only | **step** | +6.3 | +58 | +39.9 | **−2.9** |
| pmi_lift | step (artifact) | +13.4 | +56.7 | +28.1 | −2.0 |
| pmi without the d=1 observation (post-hoc) | no effect | +0.2 | +0.1 | −0.1 | |
| gallows use, gallows / bench / vowel shares | no effect | ≤ +2.6 | | | |

- **Robustness:**
  - All 740 openers give the same pattern, with once-only a step at z −3.5.
  - The line-initial baseline anchors show no effect.
- **Once-only:** this reproduces the issue's "flat over the first line, stops at the line break" probe with a proper null.
- **Ending, prefix and length:** these change near the opener, with fits around k = 6 words or λ = 0.15 to 0.2. The data cannot choose between decay and a short scope for them.
- **pmi_lift:** its effect comes only from the d = +1 observation, whose predecessor is the anchor itself. With that word dropped there is no effect.

**Mid-text p/f/t/k-initial words** (window ±4, same line)
- **p/f-initial (229 anchors):** nothing credited. This test is underpowered, so "no effect" is a detection statement at this sample size, not proof of absence.
- **t/k-initial (2,181 anchors):**
  - The strong effects are leftward, with λ 2.5, so only the word before the anchor.
  - These are gallows use (z +67 vs pseudo-anchors), gallows share (+42), length (+35), bench share (+18) and ending (+11.5).
  - The rightward-only effects are weak (ending +4.2, gallows use +4.0, bench share +8.8, once-only +4.4) with fitted λ about 0.1, i.e. nearly flat over 4 words, not a decay.
  - A ch/sh/d-initial reference with the same count gives similar rightward gallows-use and gallows-share effects (z +6.5, +6.9).
  - So there is no decay on the following words that is specific to p/f or t/k. The leftward effect is adjacency co-occurrence, the opposite direction of an operator.

**Verdict:** scope (first-line flat) fits once-only. Ending, prefix and length cannot separate decay from step. No mid-text operator.

## Deviations, all disclosed

1. **Amendment 1 (before any Voynich number):** the planted class first used 12 random words with Bede count 120 to 600. 3 of 12 had E < 2 and were untestable, giving recall 0.75 with 0 false flags. I replaced it with the fixed list ad, est, qui, cum, ut (recall 5/5).
2. **Amendment 2 (post-hoc):** the pre-registered stability rho was nearly undefined, so I added the discover-and-replicate statistic. The pre-registered verdict (not_stable) stands.
3. **Amendment 3 (before Voynich test 2):** the template frame drifts by 15% per line so the locality statistic is defined. The static frame was run as info only.
4. **Amendment 4 (before Voynich test 3):** the pass rule on other properties was limited to prefix and length. A driver argument-order bug was fixed before any run that counted.
5. **Amendment 5 (post-hoc, after the first Voynich operator run):** I added the pmi variant without the d = 1 observation. I also added pseudo-anchor nulls matched on line geometry, and equal-size reference anchors. The pre-registered verdicts are reported unchanged next to them.
6. **Not run:** the matched comparison of paragraphs opened by t/k vs p/f, named in #99, was left out as small-n.
7. **Anchor definition:** "first unit is a gallows unit" gives 426 of 740 openers. The issue's 84% could not be reproduced, so the all-opener analysis is the robustness check.
8. **pmi_lift** is a cross-fitted bigram-PMI proxy for the next-word conditional-entropy lift.

## Left open
- The faithful Timm and Schinner generator comparison.
- A real medieval charm or litany text as a positive control for refrain and doubling.
- More p/f anchors.
- Paragraph-N vs N+1 alignment.
