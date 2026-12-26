# Part A: line grammar, rounds 70, 72, 73, 79

Reviewed in a detached checkout of origin/main (`rev6979`).
I followed `docs/review/FABLE_REVIEW_PROMPT.md`: Task 1, plus the per-round part of Task 5.
The rounds were checked against the five problem types in `review/REVIEW_37_68.md`.

Spot reruns: 1 thread, `nice -n 10`.
Every check imports the published functions and writes nothing under `results*/` or `data*/`.
The check scripts are in `review/checks69/A/`. One reference fix is in `review/fixes69/`.
One gitignored input was missing from the checkout: `results22/work/voynich_manifest.json`, which round 73 H1 needs.
I symlinked it read-only from the main tree.

No decipherment is claimed. Everything below is numbers against controls.

## 0. Verdict table

| Round | Grade | One-line reason | Spot check: reported vs reproduced |
|---|---|---|---|
| 70 | sound with caveats | The verdict follows. Edge words couple to their in-line neighbours at full strength, so the null at the break is informative. Closure does not separate a generator from line-bounded natural text (round 79 verse). | S0 G +0.02 / W -0.07 / Sc W +0.11 vs +0.06 / -0.01 / +0.19 (300 perms). Edge-junction power: new (below) |
| 72 | verdict overstated | Reported as "falsified" although the prereg's own stop rule says "inconclusive". R in the obs model is not the prereg's R (undisclosed). The null has no word-wrap / length structure, and natural line-broken texts reject it at the same effect size. S and P survive the fixes. | EVAL C 363.9, R 0.1145, z +37.0 vs 363.9, 0.1145, z +36.2 (30 nulls). Prereg R: z +35.5, rho 0.68 (not 1.13). Length-matched: C z +24.8, S +24.3, phi_ex 0.090 |
| 73 | sound with caveats | The preregistered category is right and labelled "not certified". The image gradient rests mostly on 25 g-final lines on herbal pages. PMc reproduces the half split by construction. | H1 z +2.93, OR 1.51, P by third .119/.180/.203 vs z +2.90, OR 1.508, identical P. H2 z +0.66, OR 1.04 vs +0.70, 1.04 |
| 79 | sound with caveats (secondary verdict overstated) | The verdict of record ("inconclusive (instrument)") is right. The secondary "isolating not preferred" is decided by the weighting of the length measure: the group order ties under the preregistered cap and reverses on word-internal measures. The lines part is an important negative for round 70's reading. | D(viet_tone) 22.8, group medians 47.9 / 36.3 / 70.6 / 78.3 / 157.1: identical. Cap 10: 8.33 / 8.47 / 8.29 / 9.86 / 9.69 |

Git order: in every round the prereg merge comes before the results commit.

| Round | Prereg merged | Results committed | Gap |
|---|---|---|---|
| 70 | 15:44 | 15:53 | 9 min |
| 72 | 16:00 | 16:27 | 27 min |
| 73 | 16:01 | 16:10 | 9 min |
| 79 | 16:37 | 16:50 | 13 min |

Git cannot show whether any number was computed before the prereg.
Round 72's prereg itself discloses a "setup probe" of line-initial first-unit counts (`scripts72/PREREG72_LINE_START_CONSERVATION.md:13`).
That disclosure is good practice.

## 1. Round 70: edge-stripped carry-over across the line break (#288)

### Does the code do what the prereg says?

Yes.
- `transform` (`scripts70/701_edge_stripped.py:115-132`) implements S0, Sa, Sb, Sb2, Sc and Sd as tabled in `PREREG70:28-35`.
- The junction pairs use the same transform (`:103-112`, `:236-238`).
- W is leave-page-out, as preregistered (`:182-187`).
- The null permutes B* within page with A* fixed (`:209`).
- The 15-test Holm family is built at `:272-274`.

Two deviations, both minor:
- The within-line reference draws from all paragraph lines (`junction_records`, `:103-112`), including paragraph-first lines and lines with fewer than 3 words. The breaks come from round-51 eligible lines only. This changes the reference z little.
- The reference used 500 permutations per draw. This is disclosed (REPORT70 Limits).

### Controls

- C1 instrument: 5 of 5 texts pass.
- C2 masking and recovery is a genuine positive control. I checked whether recovery passes only through W, which the edge rules never mask (`review/checks69/A/check70_recovery_without_W.py`). It does not. Excluding W, recovery is 27-30 of 30 seeds for all five main texts (Coloquios 9 of 30).
- C2 masking is weak: Dante keeps a median S0 G z of +10.6 with the rules applied.
- C3 (Voynich lines reordered within paragraph) passes at its limit, 3 of 30 seeds (REPORT70 Notes).
- C4 and C5 are clean.

### Power in the Voynich regime

This is the main question I added. Voynich line-first and line-final words are a special vocabulary (round 72, K44, K45). If edge words were never attested as within-line pairs, W = 0 at the break would carry no information.

I scored within-line junctions right after the line-first word and right before the line-final word, at the break n and per page (`check70_edge_power.py`):

| junction | G z | P z | W z |
|---|---|---|---|
| after line-first word (k = 1) | +40.7 | +14.9 | +11.3 |
| before line-final word (k = n-1) | +35.5 | +10.9 | +8.1 |
| interior (2+ words each side) | +35.6 | +12.1 | +12.5 |
| line break (S0) | +0.06 | -0.43 | -0.01 |

Edge words couple to their in-line neighbours as strongly as interior words do. So the break null is a real absence, not a blind spot. This strengthens the round.

### Nulls, leakage, multiplicity

- The unit is the break pair, permuted within page. That is the right unit.
- The FIT half only calibrates the prose rules. No leakage.
- Holm over 15, and over 90 for the cells. Fine.
- The verdict follows the rule: Holm min 0.37 full, 1.00 EVAL, 0.135 cells.

### Problem types 1-5

1. No count or tau gate.
2. Right unit.
3. The positive controls are prose only. None has a line-bounded unit such as verse, entries or recipes. See the caveat below.
4. No image data.
5. The README row (`README.md:83`) and K42 match the report.

### Caveat that changes the interpretation, not the verdict

Round 79's lines part (`scripts79/REPORT79_ISOLATING_PROFILE.md:193-207`, `results79/lines.json`) shows the same closure in natural verse:

| text | W break z | W within-line z |
|---|---|---|
| Tang poems | -0.3 | +37.7 |
| Truyện Kiều | +1.7 | +67.3 |

Prose carries over.

So "closure holds" excludes running text with decorated edges, which is what round 70 tested. It does not separate a line-composed generator (review rank 1) from natural text whose line is a self-contained unit (verse, list entries, formula lines).

Two statements overreach:
- REPORT70:92: "Edge rules of the size the Voynich actually shows cannot turn running text into the observed closure." This is correct as written.
- K42's single compatible cell (`hypotheses/constraints/k42-closed-lines.yaml:21`) and the review's rank-1 vs rank-2 gap overread it.

### Fix (wording only)

Add to K42 and the README row:

"Closure is also what line-bounded verse gives at the word-pair level (round 79: Tang poems, Truyện Kiều). Round 70 excludes running prose with edge rules, not text composed line by line, whether generated or natural."

Add a verse or line-entry positive control to any future closure test.

Grade: **sound with caveats.**

## 2. Round 72: line-start conservation, prefix operation vs vocabulary (#289)

### Problem 1: the verdict contradicts the prereg's own stop rule

`PREREG72:66`: "If ADD or LEX-real fails, no Voynich verdict beyond 'inconclusive (the instrument cannot separate an added prefix from a vocabulary at this size)'."

LEX-real failed (median rho 0.08 against the required 0.5; REPORT72:93, D1). Yet:
- REPORT72:89 headlines "Round 51 headline 1 is falsified as stated".
- The README (`README.md:85`) says "Headline 1 falsified as stated".
- K44 (`hypotheses/constraints/k44-line-start-bare-stem-depletion.yaml:13`) and `line-initial-glyph-marker.yaml:26,30` repeat it.

D1 argues that the C significance test passed both of its calibrations. That is true: ADD flagged 1 of 30, LEX-real 26 of 30. But the prereg made the whole verdict conditional on both gates. That re-scoping is a post-hoc deviation and must be labelled as one.

### Problem 2: undisclosed deviation in R

`PREREG72:30` says "r_u ... clipped at 0; R recomputed as the sum".
`fit_model` (`scripts72/721_conservation.py:136-145`) returns R = 1 - one_r instead. That equals the sum of the unclipped r_u, and r_o and r_sh are negative.

Meanwhile the null (`_null_one`, `:317-322`; `score`, `:327`) injects the clipped r_u. So the observed statistics use one R and the null replicates another (`check72_R_definition.py`, from `results72/voynich.json`):

| scored set | obs R | sum of clipped r_u = null R |
|---|---|---|
| EVAL | 0.114 | 0.179 |
| full | 0.182 | 0.219 |
| hand 2 | 0.040 | 0.237 |

Consequences:
- **REPORT72:144** says "Hand 2 has almost no first-unit shift (R 0.04) yet a large departure", and its rho is 3.19. That is an artefact: positive r_s and r_d offset by negative r_o and r_sh.
- The rho values (1.13 EVAL, 0.80 full) are inflated. With the prereg's R, EVAL rho is 0.68.
- Significance is not affected. With the prereg's R, EVAL C z is +35.5 against +36.2 under the published R (30 nulls each).
- Minor: the ADD gate in `723_verdict.py:32` compares the recovered R with the sum of r_u (0.251). REPORT72:112 says "injected 0.236" and explains the gap with a shuffle effect. ADD in fact recovers the injected rate almost exactly (0.254 vs 0.251).

### Problem 3: the null and the ADD control lack the line-start structure that natural texts have

The null is "line start = a random page word plus an independent prefix". Natural line-broken texts with no prefix reject it:

| text | C z | phi_ex |
|---|---|---|
| Herbarium | +24 | 0.10 |
| Pittura | +36 | 0.13 |
| Pliny | +525 | 0.12 |
| Voynich | +37 | 0.13-0.15 |

(REPORT72:122-124.) So C, the "primary" statistic, cannot tell a vocabulary from ordinary line-position selection. REPORT72 verdict 6 says this, but verdicts 1 and 5 are worded as if C were diagnostic.

One known selection is word wrap. Line-first words are longer (K45 caveat; round 47).
`check72_length.py`: non-P line-start words average 4.43 units against 4.05 mid-line (ratio 1.095). Stems of 6-8 units are over-represented 1.3-1.8x.

`review/fixes69/r72_length_matched_conservation.py` reweights the mid-line reference by unit length to match the line-start non-P words. It refits that margin in every null and uses the prereg's R. EVAL, 30 nulls:

| version | C z | S z | phi_ex |
|---|---|---|---|
| published (prereg R) | +35.5 | +31.0 | 0.121 |
| length-matched | +24.8 | +24.3 | 0.090 |

About a quarter of the departure is length. Conservation still fails, and the prefix-specific part (S) survives almost intact.

### What stands

Verdicts 2-4 (selected stems under s/d/t, a stem-dependent prefix, no o/sh excess) survive both fixes.
- S and P are the statistics the natural texts do not show (S +1.6 and +2.1).
- The per-stem table (REPORT72:150-170) is the substantive result: aiin/ain/air families at 1.9-2.9, ch- and edy-families at 0.1-0.36.
- One caveat on P: mid-line u+X words already show more stem-prefix dependence (MI 1.29) than line starts (0.69). REPORT72:91 reports both, so P z means "beyond an independent operation", not "more stem-bound than mid-line".

### Problem types 1-5

1. None.
2. The null unit (word, within page) is right, but the null has the wrong regime (no wrap, no position effects).
3. ADD and LEX are in a regime without natural line-start selection. The natural texts show C is non-specific.
4. None.
5. README, K44 and the registry overstate "falsified".

### Minimal fix

1. **Wording** (README row, K44, `line-initial-glyph-marker.yaml`, REPORT72 verdict line in any successor):

   "Preregistered class: inconclusive (LEX-real failed the rho gate). Calibrated finding (exploratory scope, D1): stem token mass is not conserved at the line start (C z +37 EVAL; +25 after length matching). The prefixed line-start forms concentrate on a few stems (aiin/ain/air/ar with s/d/t; l/r/k-words with o), and the prefix depends on the stem (S z +28, P z +23). Natural line-broken texts also fail C at a similar effect size, but not S. 'A unit added to any ordinary word' is not supported. Vocabulary vs stem-dependent spelling is not decided."

2. **Errata note:** R was 1 - one_r, not the sum of the clipped r_u. Drop the hand-2 "R 0.04" sentence. Quote rho only with the prereg R (EVAL 0.68), and say it is uncalibrated.

3. **Rerun spec** into `results72b/`, never `results72/`:
   - `fit_model` returns the sum of the clipped r_u.
   - Add the length-matched variant as a preregistered secondary.
   - Add a natural-text-calibrated rho: replace LEX-real's rho gate by the Herbarium/Pittura phi_ex distribution.
   - 200 nulls for Voynich.

Grade: **verdict overstated.**

## 3. Round 73: room gradient for line-final m/g (#290)

### Does the code do what the prereg says?

Yes.
- Within-page thirds by rank (`scripts73/common73.py:48-66`).
- Trend statistic with a vectorised within-page permutation (`:69-99`).
- Page fixed-effect logit with a page bootstrap (`:102-152`).
- The decision rule is coded literally (`734_verdict.py:29-41`).

The verdict category ("weak room component, class not space-driven") and the "not certified" label are correct. The NC-marker text control was 26/30. The 200-seed diagnostic (D2) is disclosed and does not change the label. Honest.

### Controls

- PC-plant at OR 1.3 and 1.5 on the real thirds is an in-regime power control. This is exactly what round 47 lacked. Good.
- PC-Latin (OR 3.4-6.7) is far out of regime, but it is not used for the "flat" claim.
- Timm has no m/g, so the class is empty. Disclosed (D1).

### Problem 1: H1 rests mostly on 25 g-final lines

The image test has a different end glyph as its class in each row below (`check73_gradient.py`; same functions, 2,000 perms):

| class | n lines | z | OR |
|---|---|---|---|
| g | 25 | +2.93 | 2.45 |
| m | 107 | +1.57 | 1.27 |
| n | 165 | +1.22 | 1.17 |
| y | 282 | -1.46 | 0.86 |
| r | 68 | -2.08 | 0.68 |

- The m/g gradient is mostly g.
- n (not in the class) leans the same way as m.
- -y and -r lines lean the other way.

That pattern fits an ink-extent artefact as well as a room rule. The image gap uses x1, the right end of the ink, and glyphs with long exit strokes reduce the gap. REPORT73 Limits flags this (line 177) but leaves it untested.

Per-line glyph width relative to page median: G 1.026, Y 1.004, O 1.023. No gross width difference.

Statement 1, "a room gradient is present" (REPORT73:94), should carry these caveats: "concentrated in g (n 25), on 88 mostly herbal pages".

### Problem 2: PMc reproduces O2 by construction

PMc uses the observed cell rates (`733_reflow.py:172-176`), and the quire halves are section-confounded (review problem 1).

- The report says "by construction" at line 98.
- Its README sentence does not: "a marker with section x Currier rates reproduces both" (`README.md:86`, and K45).

"The class is a positional end class whose rate is set by section x Currier" (REPORT73:100) is a decomposition, not a test. O2 and O3 reject only space models with one global propensity. A space rule whose propensity varies by section would pass O2.

The evidence against a section-varying room rule is H2. It is flat within pages, so within section x Currier x hand, with a CI to 1.18. Herbal B even reverses (OR 0.66). That is the argument to lead with.

### Nulls and leakage

- Labels are permuted within page. That is the right unit, and the page fixed effects absorb the threefold cell variation.
- No fit/test leakage. The reflow calibrations use separate seeds.
- D3 and the cells are labelled exploratory.

### Problem types 1-5

1. None.
2. Right unit.
3. PC-plant is in regime.
4. Narrow image base: H1 is on 88 pages, mostly herbal A hand 1. The report states the page count but not the herbal-A concentration in the headline.
5. The README and K45 drop "by construction" and the g concentration.

### Fix (wording)

"Image gap (88 boxed, mostly herbal pages): OR 1.51 per third (Holm 0.004), carried mainly by g-final lines (n 25, OR 2.45; m alone OR 1.27, z +1.6). Not distinguished from a final-glyph ink-extent effect. Text fullness over all pages: flat (OR 1.04, CI 0.92-1.18), also within section x Currier. Global room rules do not reproduce the quire-half split. Section-specific marker rates do, by construction."

Then a final-glyph ink-extent check (idea 2 below) before any certification.

Grade: **sound with caveats.**

## 4. Round 79: isolating-language structural profile (#43, #291), including the lines part

### Does the code do what the prereg says?

Yes.
- Measures in `scripts79/791_profile.py:42-153`.
- Own-half calibration, D, T95 and the rule in `793_verdict.py:36-125`.
- The verdict of record is "inconclusive (instrument)", because NEG1 failed. D1's diagnosis is correct: a contiguous first-11k sample was compared with page-mixed halves, and the same-page check gives D 0.03.
- The round does not use tau 1.09. That fixes review problem 1 for the 15b-type comparison.

### Problem: the composite D re-creates the weighting problem

D is a mean of per-measure distances, each scaled by the median distance between Voynich's own random page halves.
- LEN has a tiny own scale (JS 0.0006), so it dominates D: d LEN 69-959 against d F1 12-148.
- The group order behind the secondary verdict depends on that weighting (`check79_D_groups.py`):

| D variant | T95 | nearest | ISO median | TON median | AGG | INF | SYL |
|---|---|---|---|---|---|---|---|
| prereg D | 1.85 | viet_tone 22.8 | 47.9 | 36.3 | 70.6 | 78.3 | 157.1 |
| cap 10 (prereg robustness) | 1.85 | burmese_rom 7.6 | 8.33 | 8.47 | 8.29 | 9.86 | 9.69 |
| without TTR/HAP | 1.63 | viet_tone 21.7 | 56.1 | 44.7 | 96.6 | 101.2 | 206.3 |
| word-internal only (F1, H2IN, EDGE, SLOT) | 1.64 | pinyin_bible_num 9.4 | 15.4 | 18.0 | 53.0 | 44.4 | 18.1 |

- Under the preregistered cap the groups are tied.
- On word-internal order alone, ISO is preferred.

So "isolating not preferred" (`README.md:92` headline, REPORT79:98) is fragile.

What is robust:
1. No corpus comes within the own-half spread under any variant.
2. The vocabulary mismatch: TTR 0.296 against 0.03-0.10, a 3-10x gap far beyond genre spread.

The TON group is two languages (Yoruba x2, Ewe). The ISO median is pulled up by deliberately bad spelling variants (pinyin_plain, pinyin_marks). The report's best-variant check (38.6 vs 33.9) addresses the second point only.

### Other points

- The own-half T95 is from random page halves, and pages are clustered by section. T95 is too tight (A vs B gives 7.93). Disclosed. The conclusion "nothing within spread" holds even against T_AB.
- PC2 failed: verbose-encoded pinyin looks like Latin. The round is blind to an encoded isolating language. Correctly disclosed and carried into the registry (G2).
- Units differ between corpora: letters vs EVA units. H2IN, EDGE and SLOT depend on the carving. Disclosed.
- **Lines part.** G has no power on isolating verse (within-line z 1.6-2.2). Real Kiều and line-permuted Kiều are indistinguishable. The report says so (REPORT79:205).
  - The W result (verse closed, prose open) is the more informative one, and it bears on round 70 (see section 1).
  - It is unpreregistered and has n of 2 verse texts. Keep it as a lead, not a constraint.

### Problem types 1-5

1. D is a new composite with an uncalibrated weighting, the same family as the "N of 23" problem.
2. Glyph shuffles within words are the correct null for word-internal measures. Random page halves are an optimistic own spread.
3. PC2 failed and was honoured.
4. None.
5. The README headline leads with the fragile secondary result. The registry verdict (`isolating-syllabic-language.yaml:30`) is worded well.

### Fix (wording)

README headline:

"Preregistered: inconclusive (instrument). No corpus within Voynich's own-half spread under any weighting. Voynich's vocabulary (TTR 0.30, hapax 0.21) is 3-10x a syllable inventory, so 'one word = one romanized syllable, written as is' does not fit. The order of language types depends on the weighting (ties under the cap; isolating nearest on word-internal measures)."

Future composites need a weighting fixed before the data, for example equal-rank or capped, and should report every variant.

Grade: **sound with caveats.** The verdict of record is right. The secondary line is overstated.

## 5. Synthesis for the four rounds

### (a) Closed lines

- **Robust as a measurement.** Rounds 51, 70, 74 and this review agree. G, P and W are all null at the break and strong inside the line, under five edge strippings, five transliterations (round 74), both halves and all cells.
- The power check above shows the null is informative for the special edge vocabulary too.
- **Interpretation is narrower than K42 implies.** It excludes running prose with Voynich-rate edge decoration. It does not exclude line-bounded natural composition (verse, entries); round 79 W shows that pattern.
- Lines still know their neighbours: round 70 Sd W +2.0 nominal, round 51 C3, round 3.

### (b) Line-start "added prefix" vs line-start vocabulary

- "A unit added to any word" fails on the prefix-specific statistics S and P. These survive the R correction and length matching.
- The family-mass statistic C is not diagnostic, because natural line-broken texts fail it at Voynich's effect size.
- o and sh carry no line-start excess. That contradicts the prefix set used by rounds 51, 53 and 70 (s/d/t/o/sh).
  - Round 70's prose control inserted o and h at 41% of prefix draws. That makes its masking harder, not easier, so round 70 is unaffected.
  - Round 53's line-start rule and any simulator built on "prefix + ordinary word" are mis-specified.
- Open: a selected set vs a stem-dependent spelling rule. This is the next test (idea 1).

### (c) Line-end m/g and section x Currier vs space

- The rate varies threefold by cell (0.09-0.30). It is flat with text fullness within pages. Global space rules fail the half split and the clustering.
- One weak image gradient remains. It is concentrated in 25 g lines on herbal pages, and an ink-extent artefact is untested.
- Round 47's "not tied to space" was too strong for the images and right for the text.
- **Contradiction with 47/53/54:** a single positional marker (round 47) cannot give the threefold cell variation. Rounds 53/54 already showed the rate does not transfer between quire halves. Round 73 attributes that to cell composition by construction, not by test.

### (d) Isolating profile

- Word-internal order resembles isolating romanizations (F1, edge lock-in, h2). Vocabulary richness resembles agglutinative or inflected text.
- No corpus has both, and nothing is within the own spread.
- Encoded isolating languages are untested (PC2 blind).

### Robust, fragile, artefacts of shared code or data

| finding | status | note |
|---|---|---|
| Closure at the break (G, P, W) | robust | edge-junction power shown here |
| Closure means "line-composed" | fragile | verse gives the same W pattern (79, unpreregistered, n 2) |
| Stem-selected, stem-dependent line-start prefixes (S, P) | robust | survives R fix and length matching |
| Non-conservation of family mass (C) | not diagnostic | natural texts fail it equally |
| "R 0.04 in hand 2" and rho values | artefact | R-definition mismatch in shared `fit_model` |
| m/g text gradient flat | robust | in-regime power 100% at OR 1.3 |
| m/g image gradient | fragile | 25 g lines; ink extent untested; 90-page round-22 base |
| m/g rate set by section x Currier | descriptive | PMc by construction; half split is section-confounded |
| Isolating "not preferred" | fragile | weighting-dependent |
| Vocabulary 3-10x a syllable inventory | robust | |

Shared dependencies:
- All four rounds use corpus 10b and the round-51 eligible-line definition.
- Rounds 70 and 79 share `701_edge_stripped.py`.
- Round 73 uses the round-22 boxes.
- Rounds 72 and 73 use the section-confounded quire split. Round 70 uses a section-stratified split. Cross-round FIT/EVAL comparisons therefore mean different things.

## 6. New discriminating tests (existing data)

### 1. Selected set vs stem-dependent spelling at the line start

**Prediction:**
- A spelling rule maps each mid-line stem X to a line-start form f(X) with a fixed prefix.
- The line-start family total of X then equals its length-matched mid-line expectation stem by stem: ratio about 1, but at the stem's chosen prefix only.
- A selected set gives family ratios unrelated to mid-line frequency: aiin 1.9 vs chedy 0.11 now.

**Statistic:** the correlation across stems between log family ratio (length-matched) and log mid-line frequency, plus the share of stems with ratio within ±2 Poisson sd of 1.

**Controls:**
- Positive: shuffled Voynich plus a stem-dependent prefix map fitted on FIT, which must give ratios about 1.
- Negative: LEX-freq, which must give ratios far from 1.

**Expected effect:** spelling rule, about 80% of stems within ±2 sd. Set, under 40%. Now 4 of the 18 stems listed in REPORT72:150-170 (22%), all of them qok- words, before length matching.

### 2. Ink-extent control for the m/g image gradient

**Prediction:**
- If the gap reflects room, then on lines that end in g or m, the distance from the start of the last glyph to the margin also shrinks with tightness.
- If it reflects a long exit stroke, the gradient vanishes when x1 is replaced by the left edge of the final glyph.

**Data:** round-22 glyph crops and positions on the 90 pages.

**Controls:**
- Positive: a planted 1.5 OR on glyph-start gaps.
- Negative: -y lines (OR 0.86 now).

**Expected effect:** room predicts an unchanged OR of about 1.5. Artefact predicts an OR of about 1.0, mainly from g.

### 3. Verse-vs-generator test of closure inside the line

**Prediction:**
- Line-bounded natural verse keeps word-pair attestation (W) across the break between couplet partners at lag 2 lines. It also shows parallel structure: line k and line k+2 share more word-position pairs than k and k+1.
- A line-at-a-time generator shows neither.

**Statistic:** W and position-matched word overlap at line lags 1, 2 and 3, against within-page line permutation.

**Controls:**
- Positive: Tang poems and Kiều, where lag-2 parallelism must be detected.
- Negative: round-70 C3 closed-line Voynich, plus a Timm-style or grille generator.

**Expected effect:** verse gives lag-2 z of +3 or more. A generator gives about 0.

This separates the two surviving readings of K42.

## 7. Spot checks not run

- Round 70 C2-C5 seeded controls were not rerun. I recomputed the W-free recovery share from `results70/controls.json` instead.
- Round 73 reflow (S+, S~, PM, PMc) was not rerun. It is costly, so I checked the code path only.
- Round 79 corpora: `data79/corpora` is not in the checkout. The check recomputes D from `results79/profile.json` rather than rebuilding the corpora.
- Round 79 lines: not rerun. The Voynich row reuses round 70's code and matches round 70 (+0.04 vs +0.02 at 500 permutations).

## Files

- `review/checks69/A/check70_edge_power.py`
- `review/checks69/A/check70_recovery_without_W.py`
- `review/checks69/A/check72_R_definition.py`
- `review/checks69/A/check72_length.py`
- `review/checks69/A/check73_gradient.py`
- `review/checks69/A/check79_D_groups.py`
- `review/fixes69/r72_length_matched_conservation.py`
- Symlink added for input only: `results22/work`, pointing to the main tree, read-only.
