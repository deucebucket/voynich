# Fork C: rounds 38, 40, 42, 43, 48, 59 (section / scribe / text-vs-picture)

All spot reruns: 1 thread, nice 10, functions imported from the origin/main worktree, reduced permutations. Scripts are in `review/fixes/round38_t1_block_null.py`, `round42_bifolium_language_vs_hand.py`, `round43_opener_line_initial_control.py`, `round59_roots_m7_serial_check.py` (each takes the repo root as argv[1]; round 59 needs `library/` from the main tree for page sizes).

Corpus version: 38, 42, 48, 59 use corpus 10b through `lib10`. 40 parses the ZL file directly with the round-18 parser. 43 reads `data/eva_words.jsonl` (the round-1 source, not `data10/`).

## 1. Verdict table

| Round | Grade | One-line reason | Spot check: reported vs reproduced |
|---|---|---|---|
| 38 | sound with caveats | Verdict "section effect only" stands, but the T1 "pass at p 0.004" assumes pages are exchangeable; pharma is two contiguous runs of pages, and a contiguity-aware null gives p about 0.01 to 0.04. T1 is also non-specific: 9 of 23 common units "pass" it. | T1 Currier A: 45.7 vs 23.9, z 2.99, p 0.0037 reported; 45.7 vs 23.9, z 2.89, p 0.0045 reproduced (2,000 perms) |
| 40 | sound with caveats | Null honestly labelled weak; both preregistered power gates failed and the report says so. Nothing is claimed that the numbers do not carry. | F76-F75 LCS 4, null mean 3.48, p 0.47 reported; 4, 3.47, 0.46 reproduced |
| 42 | sound with caveats | Habits and seriation correctly called underpowered / uninformative. The "clearest result" (one scribe per bifolium) is true but is the long-known Currier-language-by-bifolium fact: the same test passes for `$L` alone. | Bifolium agreement 50/50, null 38.8, p 0.0001 reported; 50/50, 38.76, p 0.0005 (2,000 perms) reproduced. Currier language: 46/46, null 36.0 |
| 43 | verdict understated (openers); rest sound | The control the report says it did not run (ordinary line-initial words) goes the opposite way: `ot`/`ok` is depleted at paragraph line starts (ratio 0.2 to 0.8), so the ring-opener excess is not the general line-start habit. Split into two groups, the non-zodiac half "just misses" 0.005; pooled it is 47/79 vs 24.3. | Openers: zodiac 27/36, non-zodiac 20/43 reported; total 47/79 vs expected 24.3 reproduced (group split differs only by which pages are called zodiac) |
| 48 | sound with caveats | Mantel correctly called uninformative. "Identity-validated" rests on 4 pairs through an OR rule while the 28-link test fails (0.51); the prose "consistent with H-independent" leans on a picture metric that does not recognise the same plant. Label test R1 is clean. | R1: 0 of 20 label words on the matched herbal page reported; 0 of 20 reproduced from corpus 10b + `results48/repeats.json` |
| 59 | sound with caveats | "Candidate, not certified" is the right label. The one hit is at the edge (family-wise 0.035, negative-control rate 7%), and drops to 0.06 with page order as a covariate. | roots vs words in first line, rater A only: rho +0.317, family-wise 0.033 reported; +0.317, 0.038 reproduced (3,000 perms) |

No round in this group is broken. None has a verdict that is overstated in its headline.

## 2. Problems per round

### Round 38

1. **Page-permutation null treats pages as exchangeable, and the control that was meant to check this cannot.** `scripts38/common38.py:220-259` (`t1`) moves the pharma label to a random set of 16 pages. The 16 pharma pages are two contiguous runs (positions 90-95 and 104-113 of the 114 Currier A pages). `scripts38/common38.py:167-188` lays Bede and Italian on a *shuffled* skeleton, so those control pages have no page-to-page continuity by construction, and the Timm control was vacuous (report D1, `REPORT38_WEIGHT_SIGN.md:160-163`). `REPORT38_WEIGHT_SIGN.md:60` then concludes "the page-permutation null is not too liberal". That is not shown. Spot rerun: among contiguous 16-page blocks of non-pharma Currier A pages, 2.4% exceed the one-sided 1% page-permutation critical value, and at least one block has a larger ckh excess (D 24.8) than the pharma pages (D 21.8). A block null puts T1 at roughly p 0.013 to 0.036, not 0.004. Round 42 found the same thing independently (Timm passes the page-permutation omnibus, `REPORT42_SCRIBES.md:30,35`), so rounds 38 and 42 contradict each other on whether this null is liberal. Impact: T1 does not pass its own p < 0.01 gate under a fair null; the verdict would move from "section effect only" to "not supported". The practical conclusion (not a weight sign) is unchanged.
2. **T1 is not specific to ckh.** Same page-permutation test, two-sided, on every unit with rate at least 10 per 1,000 in Currier A: 9 of 23 give p < 0.01 (e, tch, t, k, o, ckh, cth, dch, h). The report shows this for cth and tch only (`REPORT38_WEIGHT_SIGN.md:84-85`). "T1 passes" is close to "pharma pages differ from herbal A pages", which was known.
3. **Three cells are one test.** The cells have 114, 112 and 111 pages with the same 16 pharma pages (`scripts38/383_voynich.py:10-15`). "p < 0.01 in all three cells" (`REPORT38_WEIGHT_SIGN.md:78`) is one result stated three times.
4. Fine: T2/T3 code matches the prereg; Celsus positive and `ad` negative controls behave; deviations D1-D3 are disclosed; the exploratory ckh-for-cth trade is labelled exploratory.

### Round 40

1. Both power gates failed (pair-level LCS 16% vs 80%; Jaccard plant 0% vs 80%) and the negative control fell outside its band on the conservative side. All disclosed (`REPORT40_SEQUENCES_LABELS.md` Controls). By the house rule a failed positive control means "uninformative", and the README row says "Null". For Part B primaries "uninformative" is the accurate word; Part A is saved only by the family-level statistic (94.5%), which was preregistered as a secondary.
2. The f76r even-spacing result (p 0.007) is one of three gap tests and descriptive; the report says so.
3. Fine: code matches the prereg; same-composition shuffles give Voynich and null equal freedom.

### Round 42

1. **Bifolium result is not new and not independent of Currier language.** `scripts42/423_codicology.py:34-52` permutes hands among leaves within a quire. Run on `$L` instead of `$H` it gives 46/46 against 36.0 (p 0.0005). Hand 1 is Currier A and hands 2, 3, 5 are B, so in quires D, E, G the hand result *is* the language result; only quire F (hands 5 and 2, both B) and H add anything. Davis's attribution is also not blind to the bifolium. `REPORT42_SCRIBES.md:11` calls it "the clearest result" without saying it restates Currier (1976). Impact: do not count it as a new certified structural fact on the board.
2. The planted habit was sized without a power calculation (`scripts42/420_habits.py:190`): 30% of about 10 `ckh` tokens on 6 pages. The Bede plant that passes (`420_habits.py:201`) introduces a letter that never otherwise occurs, so it is not a matched positive control. "Underpowered" is the right label; the Bede row should not be read as showing the pipeline works at realistic sizes.
3. Fine: Voynich HB omnibus (z 4.4, p 0.0018) correctly not credited to scribes because Timm passes; seriation correctly withheld; A to B correctly called uninformative, not inconsistent; deviations disclosed.

### Round 43

1. **Missing control was cheap and changes the reading of the opener result.** `scripts43/430_rings.py:164-183` compares each ring's first word with a random word of the same ring. `REPORT43_RINGS_MONTHS.md:62` says no control against ordinary line-initial words was run. Run here on `data/eva_words.jsonl`: paragraph lines of 5+ words start with `ot`/`ok` 191 times against 402.7 expected from their own words; by section the ratio is 0.21 to 0.79. Rings: 47 against 24.3. Ring starts therefore behave like labels (round 18: o- prefix z +25), not like line starts. The split into zodiac (p 0.0001) and non-zodiac (p 0.0055 against alpha 0.005) hides a single pooled effect in the same direction.
2. Residual caveat that stops this being certified: where a ring "starts" is the transcriber's choice (`REPORT43_RINGS_MONTHS.md` Limits). Needs the image check proposed in section 5.
3. Uses `data/eva_words.jsonl`, not `data10/` (`scripts43/430_rings.py:12`). The round-10 rules say controls and corpora come from `data10/`. Ring loci are few and the words are raw EVA, so the effect on numbers should be small, but it is a house-rule miss.
4. The R2 bigram excess (41 vs 24.3) has no control against non-ring text; the report says so and does not claim it.
5. Part B (months): arithmetic only; fine. The "ends in" convention rests on one sentence in a repo summary; labelled.

### Round 48

1. **Validation rule lets 4 pairs outvote 28 links.** `scripts48/481_picture.py:222-224`: V1 *or* V2. V1 (28 fragment links) gives 0.51, p 0.45; V2 gives 0.77 on 4 pairs, p 0.028, one of three validation tests with no correction. The honest reading is "not validated". The report hedges ("only just", `REPORT48_TEXT_PICTURE.md:11,58`) but then lists "picture-similar pages do not have more similar text" as support for H-independent (`REPORT48_TEXT_PICTURE.md:14,18`). With a metric that cannot find the same plant twice, that bullet carries no weight in either direction.
2. **PC-sim cannot test the picture metric.** `scripts48/482_text_mantel.py:161-171` builds the planted "plants" from clusters of the same picture distance matrix, so it passes for any matrix, including noise. It shows the Mantel machinery works, nothing more.
3. PC-herbal failure and the post-hoc covariate removal: handled correctly (verdict stays "uninformative", exploratory label kept).
4. Stratum 2/B r 0.21, p 0.018 is disclosed as exploratory and uncorrected. Fine.
5. Fine: R1/R2 label tests match the prereg, the *Cruydeboeck* control passes, 0 of 20 reproduces. R1 is the informative part of the round: it can only see name-level sharing (null expects 0.6 hits), and says so.

### Round 59

1. The single hit is marginal. Raw p 0.0006 from 10,000 permutations is about 6 exceedances; Holm 0.047 could land either side of 0.05 on another seed. The negative-control false-positive rate is 7.0% at nominal 5% (`REPORT59_PLANT_COUNTS.md:261`). Adding bound page order as a covariate (spot rerun) gives rho +0.302, family-wise 0.06. Serial correlation is not the cause (lag-1 autocorrelation of both residual series is under 0.05; a circular-shift null gives family-wise 0.02).
2. Four separate families were run (A1 78 pairs, A2 exact 36, A2 +-1 36, B 24). One family-wise 0.035 across four families is expected about 13% of the time. The report's label already reflects this.
3. `draw_share` in tenths with A-B Spearman 0.51 is a weak proxy for the text block, so the layout explanation the report offers is not controlled. Labelled as untested.
4. Blindness: raters saw whole page images, text included, but no text statistic; a root count biased by the first line's word count is not plausible. Counts were hashed before the text script ran. Fine. Both raters are the same model family (disclosed).
5. Fine: Test B planted keys recovered 9 of 9; no key beats a constant k.

## 3. Minimal fixes

No round here needs a code diff to a published script. Rerun specs, as new files:

- **Round 38 (T1 null).** Add a contiguity-aware null beside the page permutation: within the cell, compare the pharma D with D for every contiguous block of 16 non-pharma pages in bound order (or permute at the bifolium level using ZL `$Q`/`$B`), and report the share of all units with rate at least 10 per 1,000 that pass the same test. Corrected rule: T1 counts as passed only if it passes the block null. Script: `review/fixes/round38_t1_block_null.py`. Corrected sentence for a review note: "T1 p is 0.004 under page permutation and about 0.01 to 0.04 under a contiguous-block null; 9 of 23 common units pass the same page-permutation test."
- **Round 42 (codicology).** Report the same agreement test for `$L`, and the hand test restricted to bifolia in quires that have two hands of the same Currier language (F, H). Script: `review/fixes/round42_bifolium_language_vs_hand.py`.
- **Round 43 (openers).** Add the line-initial control and the pooled test; state the opener result as "ring openers are label-like (o+t/k), opposite to paragraph line starts, pending an image check of ring start points". Script: `review/fixes/round43_opener_line_initial_control.py`.
- **Round 48.** Corrected rule: identity validation requires V1 (the larger test), or V2 with at least 10 pairs; otherwise "not validated". Drop the Mantel bullet from the H-independent summary.
- **Round 59.** Rerun A1 with 100,000 permutations and bound page order as a covariate before the roots link is quoted anywhere. Script: `review/fixes/round59_roots_m7_serial_check.py`.

## 4. Cross-round notes for synthesis

- **Artefact of a shared choice: page-level permutation.** Rounds 38, 42, 48 and 59 all permute pages (within hand x Currier strata) as if exchangeable. Round 42's Timm result and the round 38 block rerun show this is liberal for unit frequencies, because neighbouring pages resemble each other. It did not matter for 48 and 59 (their statistics are near zero or show no serial correlation), but any future "section X is enriched in Y" claim needs a block or bifolium null. Rounds 38 and 42 state opposite conclusions about the same null.
- **Robust:** section differences inside one scribe are as large as differences between scribes (round 42 P1: ckh share 0.65 vs 0.29 inside hand 1; round 38 reproduces 45.7 vs 23.9 per 1,000). So "scribe habit" and "section effect" cannot be separated with the current page counts, and nothing in these rounds certifies a scribe habit.
- **Robust:** the ckh excess on pharma pages is a ckh-for-cth trade with the bench total flat (round 38 exploratory; consistent with round 42's ckh share). It is one of many unit shifts between pharma and herbal A pages.
- **Robust within its limit:** labels of copied pharma plants do not reappear in the matched herbal page's text (round 48 R1, 0 of 20), and pharma labels do not share vocabulary with zodiac/biological labels above chance (round 40 B, weak test). Both agree with round 18 (labels have their own word shape). Neither can see sharing weaker than a plant name.
- **Fragile:** roots vs first-line words (round 59); stratum 2/B picture-text r 0.21 (round 48); f76r marker spacing (round 40).
- **New from this review:** ring openers are label-like and the opposite of paragraph line starts (round 43 data plus the control run here). This ties rings to the label word class, and bears on the "line-start prefix" finding of round 51: the o- prefix behaves differently at ring starts and at paragraph line starts.
- **Pictures:** no test in this group has a validated picture measure. Round 48's metric fails on documented copies; round 59's counts are reliable (ICC 0.71 to 0.96) but measure layout as much as plants. Nothing here supports or refutes "the text is about the picture" beyond the name-level label test.
- **Not new:** one scribe per bifolium (round 42) restates language-by-bifolium.

## 5. Ideas for new tests

1. **Ring start points from the images.** Prediction: if ring text has a real start, the first word in ZL order sits at a drawn marker or a visible gap, and `ot`/`ok` words stay enriched at that point under any rotation-invariant rule (largest inter-word gap). Positive control: plant an opener at the largest gap in shuffled rings. Negative: rotate each ring's start at random; the excess must vanish. Expected effect: 47/79 vs 24 now; if it is a transcriber artefact it falls to about 24 under the gap rule. Separates label/list readings (rings are item lists with a head word) from continuous-text readings.
2. **Block-null section map for every unit and word-class.** Prediction: under a bifolium-level permutation, the number of units whose rate differs between sections drops sharply for Currier A herbal vs pharma but not for A vs B. Positive control: plant a 30% unit swap on the pharma bifolia. Negative: Timm text on the true (unshuffled) skeleton must not pass. Expected: 9 of 23 units pass today; a fair null should leave 2 to 4. Separates "content differs by section" (many units survive) from "drift along the writing order" (few survive), which is the choice between a content-bearing text and a self-copying generator.
3. **Pharma label to herbal page, at glyph-fragment level.** Round 48 R1 needs the whole word. Test whether the label's longest glyph n-gram (4+ units) is enriched in the matched herbal page against the 10 length-matched pages. Positive control: *Cruydeboeck* plant-name stems with inflection changed. Negative: permuted links. Expected effect if labels are inflected or abbreviated names: 4 to 6 of 20 links against about 1.5. Separates "labels are names used in the text in altered form" from "labels are a separate word class with no tie to the page text".
