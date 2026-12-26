> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Independent review, rounds 69 to 79 (plus 49 and 61d)

Reviewed at origin/main `0c9cfa7` (2026-11-21), following `docs/review/FABLE_REVIEW_PROMPT.md`. Read-only on the research tree; spot reruns only (1 thread, niced). No published report, script, results file or registry file was edited. Everything here is new files under `review/`.

**Scope.** Rounds 49, 61d, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79. Rounds 49 and 61d were merged after the first review (`review/REVIEW_37_68.md`, PR #298).

**Pending, not reviewed** (no report merged at the snapshot):
- 44b: prereg and scripts on main; partial transfer logs exist only in the working tree.
- 46: prereg and build scripts on main; line and split files exist only in the working tree.

**Where the detail is.** Every problem with its file:line is in the part files.

| Part | Rounds | File |
|---|---|---|
| A | 70, 72, 73, 79 | `review/parts69/PART_A_line_grammar_70_72_73_79.md` |
| B | 49, 74, 75, 76, 77 | `review/parts69/PART_B_text_encodings_49_74_75_76_77.md` |
| C | 61d, 69, 71, 78 | `review/parts69/PART_C_pictures_shapes_layout_61d_69_71_78.md` |

Spot-rerun scripts are in `review/checks69/`, reference fixes in `review/fixes69/`, one registry patch in `review/patches/`.

**Overall.** No round is broken. Every key number that was rerun reproduced. In all 13 rounds the prereg commit precedes the results commit. The first review's worst faults (the "N of 23" count, tau as a gate, figure-level and ring-level nulls) are gone. Three faults remain or are new:

1. Verdict labels that go past the prereg's own stop rule when a control gate fails (72, 76, 75).
2. The two strongest findings (closed lines, the word-end glyph class) are robust as measurements but do not separate the top contenders. Verse is closed in the same way, and simulators built from Voynich chunks inherit the boundary signal.
3. The board went stale again within hours: six of the 13 rounds are not in the registry.

Three of the six points the coordinator listed as outcomes need a narrower wording. They are marked in section 3.

No decipherment is claimed or implied anywhere below. Statements are numbers against controls.

## 1. Verdict table

Grades: sound / sound with caveats / verdict overstated / verdict understated / broken.

| Round | Grade | Reason | Spot check: reported vs reproduced |
|---|---|---|---|
| 49 | sound with caveats | "No tested reading order helps" follows, and is stronger than reported: the search recovers a columnar key from Voynich itself in 6 of 6 runs (review check). The z of -10 to -24 against shuffled nulls is a regime mismatch, not evidence. | nwce ratio 0.9714, best order 0.9959 vs 0.97140, 0.99594 |
| 61d | sound with caveats | "Not interpretable" follows the rule. The planted d sits beside the staff, not fused into it, so the 70% detection is a ceiling. Three judges of one model family. | d-composites 42/60, f/p 17/150 vs k/t 9/150, z +1.66, p 0.069: identical |
| 69 | sound with caveats; headline mildly overstated | Nulls permute the right unit. The one drawn attribute that clusters ("posture") is box aspect, partly set by the enclosure, like colour. Exploratory F-test p-values leak into the reading. | C9 eta² 0.609 vs null 0.430; C1 p 0.61: match |
| 70 | sound with caveats | Closure holds, and the null at the break is informative: edge words couple to their in-line neighbours at full strength (review check). It excludes running prose with edge rules, not text composed line by line. | S0 G +0.02, W -0.07 vs +0.06, -0.01 (300 perms) |
| 71 | sound with caveats; understated for o-initial | "Weak test" is right for the 17-test family. The specific prediction (a 0.15 o-initial step at Taurus / Gemini) is excluded for ring text and unlikely for labels (p 0.028), by an equivalence check that was not preregistered. | label vocabulary p 0.0051, block p 0.0071; o-initial 0.718 / 0.423: identical |
| 72 | **verdict overstated** | Reported as "falsified"; the prereg stop rule says "inconclusive" once LEX-real fails its gate. R in the code is not the prereg's R. Natural line-broken texts fail the conservation statistic at the same effect size. The stem-selection results (S, P) survive all three corrections. | EVAL C 363.9, z +37.0 vs 363.9, z +36.2 (30 nulls) |
| 73 | sound with caveats | "Qualified, not certified" is right. The image gradient rests mostly on 25 g-final lines. The section x Currier marker model reproduces the half split by construction. | OR 1.51, z +2.93 vs 1.508, +2.90; text OR 1.04 vs 1.04 |
| 74 | sound with caveats | A and C hold. C is four independent transcriptions, not five, and five of six carvings leave the final unit unchanged. One sentence of B is backwards. | F1 0.855, Bede 0.249, FSG 0.857; h2 2.604 to 2.880: identical |
| 75 | **verdict overstated (label)** | Numbers exact. "Separate vocabularies favored" names an alternative that was not tested; the evidence is that one family of ≤ 8 edge rules fails. Delta-rho does not discriminate. | G 0.0947, Delta-rho -0.0111, C_nb z 2.50, 53 pairs: identical |
| 76 | **verdict overstated (registry, item 2)** | Top line ("inconclusive as a positive test") is right. The registry enters G4 rejected although the positive control failed. The F1 negative tested only the 0% and 100% final-sign variants; 75% gives 0.855. | word length 4.244 vs 3.995, z -6.2; F1 0.000 / 1.000: identical |
| 77 | sound with caveats | "Undecided, method fails its positive control" is honest. Two sentences read a powerless null as a finding. | N=2000 cell means for biological B and herbal A: identical to 4 decimals |
| 78 | sound with caveats; ring part overstated | Label register: certified grade (page as unit, two nulls, in-regime plant, negatives pass). Ring register: a candidate (8 pages, 7 of one hand). The image lock is unstable. "Layout, not word class" was not tested. | rings +0.175 (8 pages, 7 up), labels +0.258 (33, 29 up), openers 45/79 vs 23.6: identical |
| 79 | sound with caveats; secondary overstated | Verdict of record ("inconclusive (instrument)") is right. "Isolating not preferred" depends on how the word-length measure is weighted. | D(Vietnamese, tone letters) 22.8; group medians 47.9 / 36.3 / 70.6 / 78.3: identical |
| 44b, 46 | pending | See scope. | n/a |

## 2. Top 5 problems by impact

### 1. Verdict labels that override a failed control gate (rounds 72, 76, 75)

- **72.** `scripts72/PREREG72_LINE_START_CONSERVATION.md:66`: "If ADD or LEX-real fails, no Voynich verdict beyond 'inconclusive'". LEX-real failed (median rho 0.08 against 0.5; `results72/verdict.json` has `"instrument_ok": false`). The report still leads with "falsified as stated" (`scripts72/REPORT72_LINE_START_CONSERVATION.md` verdict 1), and `README.md:85`, `hypotheses/constraints/k44-line-start-bare-stem-depletion.yaml:13` and `hypotheses/registry/line-initial-glyph-marker.yaml:26,30` repeat it.
- **76.** `hypotheses/registry/many-to-one-t9-squeeze.yaml:31` sets G4 "rejected" while G2 in the same file records that the positive control failed. House rule: a failed positive control makes the round blind, not a rejection.
- **75.** The label is preregistered (`scripts75/PREREG75_AB_MAPPING.md:86`), so the report follows its rule. But the rule names a positive alternative when one mapping family fails. No control shows a signature that separate vocabularies have and a rewrite lacks.
- Impact: three board entries and three README rows state more than was shown. The underlying numbers are sound.

### 2. The two strongest findings do not separate the top contenders

- **Closed lines.** Round 79's lines part (`scripts79/REPORT79_ISOLATING_PROFILE.md:193-207`) shows natural verse is closed at the word-pair level: Tang poems W -0.3 at the break against +37.7 inside the line; Truyện Kiều +1.7 against +67.3. Round 70 excludes running prose with Voynich-rate edge rules. It does not exclude natural text whose line is a self-contained unit. K42 has one "compatible" cell, for the grille (`hypotheses/constraints/k42-closed-lines.yaml:21`), and the first review's rank 1 vs rank 2 gap rested on this.
- **Boundary F1.** "Reach Voynich: grille/slot 12/12, self-citation 22/23" (`README.md:87`) are simulators that build words from Voynich chunks. They inherit the final-unit distribution. The report says so (`scripts74/REPORT74_BOUNDARY_CORES_CARVING.md:9`), but the README and K43 list it as a family result. Reaching F1 is necessary for these families, not evidence for them.
- A separate final sign in about 75% of words also gives F1 0.855 on a squeezed Italian text (`review/checks69/B/check76.py`). So C2 does not exclude a squeeze either.
- Impact: the ranking in section 4 has no certified gap between ranks 1 and 2.

### 3. Controls and nulls in the wrong regime, in new forms (rounds 72, 76, 61d, 49)

- **72.** The null is "a random page word plus an independent prefix". Natural line-broken texts with no prefix reject it at Voynich's effect size (phi_ex 0.10 to 0.13 against 0.13 to 0.15; C z +24, +36, +525). Line-start words are 9% longer (word wrap); length matching takes C from z +35.5 to +24.8 (`review/fixes69/r72_length_matched_conservation.py`).
- **76.** "The positive control matched F1, so this negative can be read" (`scripts76/REPORT76_T9_SQUEEZE.md:10`): both sides are 0 by construction. The tolerance for word length (s_m 0.040, from page halvings of one Voynich half) is tighter than the gap between two halves of Caesar (5.4 s_m). "Fails the triangle" says only that Bede and Dante do not have 4.24 letters per word.
- **61d.** The planted d is drawn beside the staff (`scripts61d/PREREG61d_GALLOWS_BLIND_EYE.md:22`), cleaner than any real fused form.
- **49.** The gain null starts from text with no structure; any transposition of a structured text loses structure. The z values measure only that.
- Failed positive controls were reported as such in 71, 77, 74 B, 69 (text side) and 76's top line. That is the house rule working.

### 4. Results that hold by construction, and one undisclosed deviation (rounds 72, 73, 74, 78, 69)

- **72.** `scripts72/721_conservation.py:136-145` returns R = 1 - one_r; the prereg (`:30`) says R is the sum of the clipped r_u, and the null (`:317-327`) injects the clipped rates. Observed and null use different R: EVAL 0.114 vs 0.179, hand 2 0.040 vs 0.237. "Hand 2 has almost no shift (R 0.04) yet a large departure" (`REPORT72:144`) is an artefact. rho falls from 1.13 to 0.68. Significance is unchanged (z +35.5).
- **73.** The marker with section x Currier rates "reproduces the half split and clustering" because it is given the observed cell rates. `README.md:86` and K45 drop that caveat.
- **74.** RF1b is ZL-derived (`scripts74/743_carving.py:92-93`): four independent transcriptions, Currier on 131 pages. Carvings E1 to E4 leave the final unit identical in ≥ 99.7% of words, so "F1 robust in six carvings" is close to automatic. "Inside the core the text is more ordered than at the edges" (`REPORT74:10`) is backwards: edge-involving transitions carry 1.08 bits, interior 2.10 (`review/checks69/B/check74.py`). The AUC "separations" pool seeds of one setting as independent.
- **78.** Of 23 rings that lock in any of the four published settings, one locks in all four, and its start word still changes (`review/fixes69/r78_lock_stability.py`). The 7-ring opener counts carry no weight.
- **69.** "Posture" is box aspect (`scripts69/693_tests.py:47`). Blind-reader ARI 0.90 counts all-singleton pages as 1.0 (`scripts69/lib69.py:79-80`); without them 0.86.

### 5. The board is stale again and has two wrong gates

- Not in any registry or constraint file: rounds 61d, 69, 71, 75, 77, 78. Round 49 is not in K17 or `keyed-read-order-transposition.yaml`.
- `many-to-one-t9-squeeze.yaml:31`: G4 rejected with a failed positive control (problem 1).
- `carving-transcription-robustness.yaml:22`: G2 still "blind" (round 8 audit) while its verdict cites round 74.
- `hypotheses/convergence.md:3` still says "as of rounds 1 to 68".
- `README.md:70` prints p 0.0001 (soft score) for 61d, a round whose control failed. The first review asked for exactly this to be removed for 61b/61c.
- `README.md:102` says published counts "are at or below the ceiling"; the first review said "at or above what the real text achieves".

## 3. Synthesis

### What the coordinator's six outcomes look like after audit

| Stated outcome | After audit |
|---|---|
| Closed lines survived falsification | **Holds.** Narrower meaning: excludes running prose with edge rules; verse is closed too. |
| Line-start "added prefix" was falsified | **Overstated as a label.** Preregistered class: inconclusive. What stands: the s/d/t line-start forms are stem-selected and the prefix depends on the stem. A free unit added to any word is not supported. |
| Line-end is a section x Currier rate marker | **Descriptive, not tested.** Rate varies 0.09 to 0.30 by cell; flat with text fullness. The model fits by construction. |
| Boundary F1 robust across transcriptions | **Holds.** Four independent transcribers (not five), 0.853 to 0.864. All are people reading spaces; see test 3. |
| A/B not rewrite-related | **Narrower.** No context-preserving rewrite with ≤ 8 edge rules. Internal or diffuse respelling and "same generator, different tables" are untested. |
| Layout-linked o-register | **Labels certified, rings a candidate.** Layout vs word class is not separated; the evidence leans to word selection. |

### Line grammar

| Finding | Status | Evidence |
|---|---|---|
| No dependence across the line break (glyph, penultimate glyph, word pair) | **Robust** | Rounds 51, 70, 74. Five edge strippings, both halves, six cells, four independent transcriptions. Edge words couple in-line at full strength: after the line-first word G z +40.7, W +11.3; before the line-final word +35.5, +8.1; break +0.06, -0.01 (`review/checks69/A/check70_edge_power.py`). |
| "Closed" means "composed line by line by a generator" | **Fragile** | Verse gives the same pattern (round 79, two texts, not preregistered). |
| Bare common stems depleted at line start | **Robust as a distribution** | Unchanged from review 1. |
| Line-start s/d/t forms are stem-selected; prefix depends on the stem | **Robust** | S z +28.4 (+24.3 length-matched), P z +22.6. aiin 1.90, ain 2.91, air 2.76 against edy-family 0.16, chedy 0.11. Natural texts do not show S (+1.6, +2.1). |
| o and sh are line-start prefixes | **Not supported** | r_o = r_sh = 0 in every scored set. Rounds 51, 53 and 70 used s/d/t/o/sh; round 53's line-start rule is mis-specified. |
| Stem mass not conserved (statistic C) | **Not diagnostic** | Natural line-broken texts fail it equally. |
| Vocabulary vs stem-dependent spelling at line start | **Open** | Class inconclusive. Test 4. |
| Line-final m/g rate flat with text fullness within page | **Robust** | OR 1.04 (CI 0.92 to 1.18), planted OR 1.3 detected 100%. |
| Line-final m/g room gradient in the images | **Fragile** | OR 1.51 on 90 pages; g OR 2.45 (25 lines), m alone 1.27 (z +1.6). Ink extent of the final glyph untested. Test 5. |
| m/g rate set by section x Currier | **Descriptive** | Threefold cell variation; a global space rule fails the half split (0.004 vs 0.098) and page clustering (1.05 vs 2.15). |
| First-glyph alternation of adjacent lines | **Unchanged** | Not retested in 69 to 79. |

### Twins

Not retested. One note from round 76: same-line doubling is mostly frequency (within-page shuffle keeps 7.23 of 9.03 on a 10-seed mean), with an order excess of about 1.25. That agrees with K06 (1.29). The report's "instrument check failed" used one shuffle and the wrong yardstick (`scripts76/761_calibrate.py:123`).

### Word-break predictability

- F1 0.855 from the previous glyph alone; 0.857 in Currier A, 0.852 in B; both halves; four independent transcriptions. The most robust number in the project.
- It is a function of the final unit. Edge transitions are the most predictable part of the word (1.08 bits against 2.10 interior).
- Among 124 languages only pinyin (0.984) and Vietnamese (0.847) reach it. Isolating orthographies are the only natural-language family that C2 does not exclude.
- It is also reached by: any simulator built from Voynich chunks (inherited), a verbose scheme with a dedicated final group (3 of 29 settings), a squeeze with a separate final sign in about 75% of words.
- Not yet shown: that the spaces are in the ink. All transcribers may space after n, y, m by habit. Test 3.

### Word order

Round 49 adds a certified fact: the transcribed order carries word-to-word structure (next-word conditional entropy ratio 0.971 against the within-page shuffle, z -30). A shuffle that keeps line-first, line-last and interior slots separate explains none of it (`review/checks69/B/check49.py`). With closed lines, this structure lives inside the line. No page or paragraph transposition of the tested families improves it. Direction is untested (reverse orders fail their positive controls).

### Section, scribe and Currier effects

- Nothing new is certified. Round 77 has no power at 3 to 12 bifolia per section; it neither confirms nor weakens rounds 38 and 42.
- Currier A and B share the word-end machinery (F1 and the edge class are identical) and differ in h2 (2.72 against 2.42) and in frequent vocabulary.
- Every bifolium is pure A or pure B. A is hand 1 throughout, so "language" and "hand" cannot be separated; the one hand-fixed cell has 3 rule pairs.

### Script shapes

- Four instruments (61, 61b, 61c, 61d) show the same small lean, f/p above k/t (61d: 11.3% against 6.0%, p 0.069). None shows a recognisable figure-8. A clean d beside a staff is seen 70% of the time; f/p 11%.
- Close the line "f/p visibly contain an 8 at this scan resolution": not supported, with a ceiling of about 0.24 on the visible rate. "An 8 below scan resolution" cannot be tested on these scans.
- Nothing else about shapes was tested in this range. #296 (additive strokes) is still open.

### Pictures

- Bath: pools are drawing units for water colour and box shape, both partly set by the enclosure. The attributes the project owner named (headwear, items, held objects) do not cluster by group (p 0.60, 0.12, Holm 0.31). The text side is untested (controls 62%, 3.5%, 0%).
- Zodiac: the drawing convention steps at the f71v / f72r1 leaf boundary (cut 4), not at Taurus / Gemini (cut 5). This refines round 64 and points to production, not sign content. No 0.15 o-initial step in ring text at cut 5.
- Labels: o-initial +0.258 against the same page's paragraph text (33 pages, 29 up, Holm 0.002); ot/ok +0.17, qo -0.15. It is a selection among existing word types: on types shared with paragraphs the label o-initial rate is 0.53 against 0.20, and 20 of 641 label o-words look like a dropped q (`review/checks69/C/chk78_lexical.py`).
- Rings: same direction on 8 pages, 7 of them hand 4; bifolium block p 0.063. Candidate.
- Ring openers: replicate in transliteration order on corpus 10b (45 of 79 against 23.6), cannot be checked from the images with the current lock.

### Contradictions between rounds

| A | B | Which is right |
|---|---|---|
| Round 70 / K42: closure favours a line-composed generator | Round 79 lines part: verse is closed too | Both; K42's reading is too narrow |
| Rounds 51, 53, 70: line-start prefix set s/d/t/o/sh | Round 72: r_o = r_sh = 0 | Round 72 |
| Round 72 report: "falsified" | Round 72 prereg stop rule: "inconclusive" | The prereg |
| Round 47: one positional end marker | Round 73: threefold cell variation in rate | Round 73 (descriptive) |
| Round 76 report top line: inconclusive | Registry: G4 rejected | The report |
| Round 76: "doubling mostly frequency, check failed" | K06: order excess 1.29 | No conflict: 10-seed ratio 1.25 |
| Round 74 B: cores more ordered than edges | Review check: edges 1.08 bits, interior 2.10 | Review check |
| Round 64: zodiac convention steps Taurus / Gemini | Round 71: steps at cut 4, a leaf boundary | Round 71 |
| Round 78 report: "layout, not word class" | Shared-type check: selection among types | Open; test 9 |

### Shared-code and shared-data dependencies

- All text rounds use corpus 10b. Good.
- Rounds 70 and 79 share `scripts70/701_edge_stripped.py`; a fault there would move both.
- Rounds 72 and 73 use the section-confounded quire split; round 70 uses a section-stratified split. FIT / EVAL comparisons across these rounds mean different things.
- Round 73's image test and round 61d's composites rest on the round-22 base: 90 pages, 66 herbal A hand 1, label purity 0.79. Round 73 says so; 61d attributes its control misses to bad d crops.
- Round 74's families are the project's own simulator sets. "Verbose 3 of 29" is a statement about those 29 settings.

## 4. Re-ranked board

Ranked on certified results only: controls passed, the null uses the right unit, the prereg stop rule is respected.

### Certified constraints

| # | Constraint | Change since review 1 | Source |
|---|---|---|---|
| C1 | No dependence across the line break at glyph, penultimate-glyph or word-pair level; full-strength dependence inside the line, including at edge words. Four independent transcriptions. | Survived a preregistered falsification attempt. Scope narrowed: also true of verse. | 51, 70, 74, review checks |
| C2 | The previous glyph alone predicts a word break at F1 0.855; same in A and B; 0.853 to 0.864 under four transcribers. | Robust across transcribers. Not yet shown in the ink. | 44, 58, 74 |
| C3a | Bare common stems are depleted at line start. | Unchanged. | 51, 53 |
| C3b | Line-start s/d/t forms concentrate on a few stems and the prefix depends on the stem. o and sh carry no line-start excess. | New. Replaces "prefix + ordinary word". Vocabulary vs spelling rule open. | 72 (S, P), review fix |
| C3c | First glyphs of adjacent lines alternate. | Unchanged, not retested. | 51, 53 |
| C4 | Open line-final m/g class (333 types); rate 0.09 to 0.30 by section x Currier; flat with text fullness within page. | "Not tied to space" replaced by "no text-level space effect; a weak image gradient is unresolved". | 47, 63, 73 |
| C5 | h2 about 2.6 with words of about 4.1 units and type/token 0.25. | Unchanged. No letter merge changes word length (analytic). | 37, 54, 58, 76 |
| C6 | Twin pair shares 0.54 / 0.25; no copy direction. | Unchanged, not retested. | 37, 51, 54 |
| C7 | Nearest of 41 languages at 1.44. On a seven-measure structural profile with own-half calibration, the nearest of 17 corpora is 12.3 times Voynich's own-half threshold. Type/token 0.296 and hapax 0.205 at 11,000 tokens against 0.03 to 0.10 and 0.002 to 0.031 for one-syllable-per-word romanizations. | Extended by 79. | 15b, 79 |
| C8 | Section effect at least as large as scribe effect; A and B share word-end machinery, differ in h2 and frequent vocabulary; no context-preserving rewrite with ≤ 8 edge rules links them. | Extended by 74, 75. Hand 1 = A confound stands. | 38, 42, 74, 75 |
| C9 | Label words are o-, ot/ok-rich and qo-poor against the same page's paragraph text (+0.258, 33 pages). | Now certified within page with pages as units. Rings: candidate. | 18, 43, 78 |
| C10 | The transcribed word order carries word-to-word structure inside the line (ratio 0.971, z -30); no tested page or paragraph transposition improves it. | New. | 21, 49, review checks |

Not certified, carried as candidates: ring o-register (78), m/g image room gradient (73), early / late zodiac label vocabulary (71), bath posture by pool (69), "isolating type nearest on word-internal measures" (79, weighting-dependent).

### Ranking of the surviving families

The first review ranked by family. Round 70 shows the more useful split is the **source**: text composed line by line, or running text broken into lines. Running text with edge rules is contradicted by C1 whatever the encoding (prose with Voynich-rate edge rules recovers carry-over in 100% of seeds).

| Rank | Family (board entries) | Meets | Fails | Untested prediction |
|---|---|---|---|---|
| 1 | Line-composed slot or table generator (`rugg-table-grille` plus a line grammar) | C1 by construction; C2 by inheritance from Voynich chunks (not evidence); C4 as a rate parameter per section | C5 (h2 3.0 to 3.1); C6 asymmetry; C10 unless within-line word order is modelled; C3b needs a stem-selected line-start set, not a prefix operator | No periodic line-lag overlap (test 1). Full dependence across drawing gaps inside a line (test 2). A/B as different tables: cores differ as well as edges (test 6). |
| 2 | Line-bounded text (verse, entries, formula lines) under a verbose or squeezed encoding (`verbose-cipher-naibbe`, `many-to-one-t9-squeeze` with a final sign) | C1 by source (verse closure); C10; C2 with a dedicated final group or a final sign in about 75% of words; C5 in part (a 7-key Italian squeeze gives h2 2.610 and type/token 0.422 against 2.595 and 0.432 on the same held-out pages; verbose h2 2.70) | Word length for verbose (8 to 11 units); C3b and C6 unexplained; C7 (no source identified within the own-half spread) | Line-lag parallelism (test 1). One final-sign rate matching F1 and edge lock-in together (test 7). Never tested with a line-bounded source: every run used prose on the Voynich skeleton. |
| 3 | Copy-and-vary generator (`timm-schinner-generator`, `local-copy-near-repeats`) | Near-repeat density; C2 by inheritance (22 of 23 settings built from Voynich chunks) | C6 (no copy direction, one implementation); C1 unless copying never crosses a line break; the published round-23 Timm sample has F1 0.000 | Copy sources confined to the same line; section "drift" passes b = 1 and fails b = 2 (test 8) |
| 4 | Abbreviation shorthand of running prose (`latin-scribal-abbreviation`) | C6 asymmetry from the source | C1 (running prose); C2 (0 of 12 settings, best 0.78); C4 (a reflowing abbreviating scribe gives OR 3.7 and no half split or page clustering); C5; C7 | Only a line-bounded source with a closed final-sign class could recover it. Real scribal abbreviation still untested. |

**The gap between ranks 1 and 2 is not carried by any certified constraint.** Review 1 put it on C1. Both families now meet C1. The order above reflects only that rank 2 has never been built with a line-bounded source, so it has met fewer tests. Tests 1, 2 and 7 can reverse it.

Movement since review 1: abbreviation drops to last (three new failures). Copy-and-vary stays third. The verbose family is split: its running-prose form is contradicted by C1; its line-bounded form is untested.

### Rejected in 49, 61d, 69 to 79 with passing controls (narrow scope stated)

- `keyed-read-order-transposition`: page and paragraph transpositions of the tested families, key length ≤ 8 (49; in-regime control added by this review). Direction untested.
- `isolating-syllabic-language`, as written with one syllable per word: vocabulary 3 to 10 times any syllable inventory tried (79). Under an encoding: blind.
- "f/p visibly contain a figure-8 at scan resolution" (61d, with the ceiling caveat).
- "A free unit added to any ordinary word at line start" (72: S and P, ADD control passes).
- "A 0.15 o-initial step in zodiac ring text at Taurus / Gemini" (71, equivalence check, candidate grade).
- "A context-preserving A to B rewrite with ≤ 8 edge rules" (75; in-regime power about 50%).

### Blind: must not be entered as rejected

- 76 (squeeze mechanism): positive control failed. Bede and Dante are excluded as sources by word length; that is a source filter.
- 77 (section vs drift): no power.
- 71 (the other 16 measures).
- 69 text side (T1, L1, M1).
- 74 B (core-only entropy): control failed by design.
- 78 ring openers from the images.
- 79 encoded isolating language (PC2 failed).
- 72 three-way class.

### Board edits required

| Entry | Edit |
|---|---|
| `many-to-one-t9-squeeze.yaml:31` | G4 rejected to **partial**. Text: "Bede and Dante excluded as sources by word length (analytic). 0% and 100% final-sign variants miss F1; partial rates untested (0.75 gives 0.855). Positive control failed." Patch: `review/patches/board_69_79_gate_status.patch`. |
| `carving-transcription-robustness.yaml:22` | G2 blind to **detectable** (round 74 re-carved controls). Text: "four independent transcriptions; carvings test C1, and C2 only through E5". Same patch. |
| `line-initial-glyph-marker.yaml:26,30`, K44 `:13` | "falsified as stated" to "preregistered class inconclusive; a free added unit is not supported (S, P); stem-selected, stem-dependent". Add the R erratum. |
| K42 | Add: "also what line-bounded verse gives (round 79). Excludes running prose with edge rules, not text composed line by line." Add `compatible` cells for verbose and squeeze contenders scoped to a line-bounded source; `contradicts`, scope leg, for `latin-scribal-abbreviation` as running prose. |
| K43 | "five transliterations" to "four independent". Add: "inherited by any simulator built from Voynich chunks; a 75% final-sign squeeze reaches it". |
| K45 | Add: "image gradient carried by g (25 lines), ink extent untested; section-rate model fits by construction". |
| K17, `keyed-read-order-transposition.yaml` | Add round 49 and the in-regime control. |
| K03 / K30 | Add round 78: labels certified within page; rings candidate. |
| New K48 | Word-to-word order structure inside the line (C10). |
| `isolating-syllabic-language.yaml` | Verdict to lead with "inconclusive; nothing within the own-half spread; type order depends on weighting". |
| New or existing entries for 61d, 69, 71, 75, 77 | `flat-bar-vs-hook-gallows` and `glyph-composition-bench-gallows` cite 61c, 61d (stay blind; the visible-8 leg closed). `bath-water-downstream-dirtier` and a groups entry cite 69. `zodiac-figures-follow-sign-properties.yaml:31` cites 71 and the cut-4 step. A Currier A/B entry for 75. 77 on `page-level-vocabulary-clustering` as blind. |
| `convergence.md:3` | "rounds 1 to 79"; replace the three-family paragraph by the source split above. |
| `README.md:70, 85, 86, 87, 88, 91, 92, 102` | Wording per section 6. |

## 5. New tests

All use existing data. Each needs a prereg before any Voynich number. Tests 1, 2 and 3 can falsify the strongest current findings (K42 as "the line is the unit", K43 as a property of the page).

| # | Test | Prediction | Positive / negative control | Expected effect | Discriminates |
|---|---|---|---|---|---|
| 1 (#324) | Line-lag overlap: interior-word and one-edit overlap between lines n and n+k, k = 1 to 3, against a line-order shuffle within page | Verse or parallel entries: excess at lag 2 or a fixed period. Generator with a drifting pool: monotone decay. Independent lines: null at all lags | Pos: Tang poems, Truyện Kiều, Dante terzine. Neg: Bede, Pliny on their own lines; Timm; shuffled Voynich | Verse lag-2 z ≥ +3 at 1,500 lines | Rank 1 vs rank 2. **Can falsify "independent lines"** |
| 2 (#325) | Closure at drawing gaps inside a line (627 `<->` junctions in ZL) | Line is the unit: gap junctions behave like within-line junctions. Run of writing is the unit: gap junctions null like breaks, with edge vocabulary either side | Pos: prose on the skeleton with edge rules applied at gaps. Neg: same without rules; shuffled Voynich | G z about +15 if open, about 0 if closed, at n 627 | **Falsifier of K42's reading**; decides how a line grammar is written |
| 3 (#326) | Are the word-end spaces in the ink? Pixel gaps between aligned glyph boxes against the final glyph class, on the 90 aligned pages | In the ink: gap width bimodal, AUC gap to final class ≥ 0.85, uncertain spaces between the modes. Convention: AUC ≤ 0.7 | Pos: round-30 font lines rendered at known gaps. Neg: glyph labels permuted within line | AUC 0.85 against 0.7 | **Falsifier of K43 as a page property** |
| 4 (#327) | Line-start forms: stem-dependent spelling rule or selected set. Round 72b with the prereg R, length-matched reference, natural-text-calibrated gate | Spelling rule: family ratio about 1 per stem at its own prefix. Selected set: ratios unrelated to frequency | Pos: planted stem-dependent rule on 10 stems. Neg: LEX-freq, ADD | Now 4 of 18 stems near 1; a rule predicts ≥ 14 of 18 | Positional spelling vs line-start vocabulary |
| 5 (#328) | Ink-extent control for the m/g image gradient | Real room effect: OR stays about 1.5 and appears for m. Artefact: about 1.0 | Pos: Bede with margin abbreviation. Neg: fixed marker with a wide final glyph | OR 1.5 against 1.0 | Any space effect at all (abbreviation) vs pure rate marker |
| 6 (#329) | Currier A vs B: Jensen-Shannon divergence of edge units and of stripped cores against bifolium label permutation | Respelling: edges differ, cores do not (ratio > 3). Separate tables: both differ (ratio about 1) | Pos: planted edge rules; planted internal respelling. Neg: A halves, B halves | Ratio > 3 against about 1 | What round 75 could not: respelling vs separate tables |
| 7 (#330) | Squeeze with a partial final-sign rate and a word-length-matched source (76b) | Viable: one rate (about 0.75) matches F1 and edge lock-in with h2 in tolerance. Not viable: the two need different rates | Pos: Caesar with known K 9, p 0.75, recovered within 0.1. Neg: shuffled Voynich, plain squeeze | F1 moves 0.08 per 0.1 of rate | Keeps or removes the squeeze leg of rank 2 |
| 8 (#331) | Omnibus section contrast with power: one Mahalanobis statistic per pair, bifolium blocks b = 1 and b = 2 (77b) | Content: pairs exceed the null at both b. Drift: pass at b = 1, fail at b = 2 | Pos: 4-fold and 2-fold plants must reach z ≥ 3. Neg: within-cell halves; Timm | Plant gains 1.5 to 2 in z | Section as content vs generator drift |
| 9 (#332) | Label o-register: within-page variant pairs (o-X in labels, qo-X or ch-X in paragraphs) | Layout spelling: pair rate well above null. Word class: at null | Pos: planted 50% qo to o on label loci. Neg: labels shuffled across pages | 0.25 against 0.03 | Positional rule vs lexical class for C9 |
| 10 (#333) | Ring starts with a validated, stable aligner (78b) | Real opener effect: ot/ok share about 0.57 at image-locked starts. Artefact: about 0.30 | Pos: rings with a drawn start marker, ≥ 80% recovered. Neg: random rotation | Power > 0.9 with 30 locked rings | Marked ring start vs transcriber's choice |

Still open from review 1: #294 (bath paint by bifolium), #296 (gallows as additive strokes), #297 (pharma label fragments). Issues #288, #289, #290, #291, #292, #293 and #295 have merged rounds and should be closed with a pointer to the round and to this review.

## 6. Fix list

No published report, script or results file is changed. Fixes are corrected wording, rerun specs into new results directories, and reference scripts.

### Overstated rounds

| Round | Minimal fix | File |
|---|---|---|
| 72 | Wording: "Preregistered class inconclusive (LEX-real failed the rho gate). Stem mass is not conserved (C z +37; +25 length-matched), but natural line-broken texts fail C too. The prefixed line-start forms are stem-selected and the prefix depends on the stem (S z +28, P z +23). A unit added to any ordinary word is not supported. Vocabulary vs spelling rule not decided." Erratum: R was 1 - one_r; drop the hand-2 sentence; quote rho 0.68, uncalibrated. Rerun into `results72b/` (test 4). | `review/fixes69/r72_length_matched_conservation.py`, `review/checks69/A/check72_R_definition.py` |
| 75 | Wording: "No context-preserving edge rewrite found: up to 8 prefix/suffix rules raise held-out coverage 0.332 to 0.427, but mapped pairs do not keep neighbours beyond page co-location, line position or rank. The rules close 14% of the gap; unrelated English vs Italian 12%. Not tested: internal or diffuse respelling, a shared generator with different tables." Drop Delta-rho or quote it beside the unrelated pair's +0.22. | `review/checks69/B/check75.py` |
| 76 | Registry G4 to partial. `REPORT76:10` reading: "F1 is 0 or 1 by construction in the tested variants; a partial final-sign rate reaches 0.855." Quote the 10-seed doubling mean. Rerun into `results76b/` (test 7). | `review/patches/board_69_79_gate_status.patch`, `review/checks69/B/check76.py` |
| 78 (rings, #292 answer) | Wording: "Label words are o-, ot/ok-rich and qo-poor against paragraph words within page (33 pages, certified). Rings show the same direction on 8 pages, 7 of one hand (candidate). The excess is a selection among existing word types; layout vs word class is not separated. Ring openers unresolved; the image lock is not stable across thresholds." | `review/fixes69/r78_lock_stability.py`, `review/checks69/C/chk78_lexical.py` |
| 79 (README headline) | Lead with: "inconclusive; nothing within the own-half spread; vocabulary 3 to 10 times a syllable inventory; the order of language types depends on the weighting of word length (ties under the preregistered cap)". | `review/checks69/A/check79_D_groups.py` |
| 69 (headline) | "Water colour and box shape cluster by pool, both partly set by the enclosure; the attributes the project owner named do not cluster; the text side is untested." Keep the exploratory F test out of the reading. Report ARI 0.86 without singleton pages. | `review/checks69/C/chk69.py` |

### Understated round

| Round | Minimal fix | File |
|---|---|---|
| 71 | Add: "A 0.15 o-initial step at Taurus / Gemini is excluded for ring text and unlikely for labels (p 0.028); not preregistered, candidate. The drawing step is at cut 4, a leaf boundary." | `review/checks69/C/chk71.py` |

### Caveated rounds: corrected wording

| Round | Correction | File |
|---|---|---|
| 49 | Drop "z -10 to -24" or label it "against an unstructured null". Add the in-regime key recovery (6 of 6) and the position-preserving null (0% explained). | `review/checks69/B/check49.py` |
| 61d | Remove p 0.0001 from `README.md:70`. State: "judges are three sessions of one model; agreement is consistency". Close the visible-8 leg. | Part C |
| 70 | Add to the README row and K42: "verse gives the same closure". Add a verse control to any future closure test. | `review/checks69/A/check70_edge_power.py` |
| 73 | "Image gradient carried by g (25 lines), ink extent untested; text flat; the section-rate model fits by construction." | `review/checks69/A/check73_gradient.py` |
| 74 | B: "Edge transitions are the most predictable (1.08 bits against 2.10 interior)." C: "four independent transcriptions; for F1 the carvings are informative only through E5". A: "reaching F1 is inherited by simulators built from Voynich chunks". | `review/checks69/B/check74.py` |
| 77 | `REPORT77:8`: "no power at this number of bifolia; not evidence of drift". `:10`: "halves give none, as expected without power". Rerun as test 8. | `review/checks69/B/check77.py` |

### Shared items

| Item | Fix |
|---|---|
| Board | Edits in section 4; regenerate `SCOREBOARD.md` and `constraint_matrix.json`. |
| Stop rules | Add to the method rules: a verdict label may not exceed the prereg stop rule; findings outside it go under a heading "exploratory (outside the preregistered verdict)". |
| Prefix set | Any new line-grammar simulator uses s/d/t with stem-dependent rates, not s/d/t/o/sh. |
| Blind readers | Until a reader of another model family or a person is added, report agent agreement as "consistency". |
| Split | State in each report whether FIT / EVAL is the quire split or the section-stratified split. |

## 7. Follow-through on review 1 (PR #298, applied by PR #301)

### Applied correctly

- README: a review grade on the rows for rounds 37 to 68; wording patch for 41 and 57; Holm p withdrawn for 61b / 61c; self-ceiling note on 53, 54, 58; corrected units for 38, 65, 66; review section added.
- Board: 26 rounds entered; `line-initial-glyph-marker` reopened as G4 partial; `verbose-cipher-naibbe` and `timm-schinner-generator` moved from rejected to partial; blind results entered as blind (40, 42, 48, 52, 60, 61, 61b, 66 direction, 68, 64 T5); K40's circular citation fixed; `ckh-pound-lead`, `traced-press-copy-rtl-original`, `embedded-quantities-numerals`, `selective-taboo-concealment` updated; K42 to K47 added.
- Seven of the ten proposed tests were preregistered and run within the day: #288 (70), #289 (72), #290 (73), #291 (74), #292 (78), #293 (77), #295 (71).

### Applied with an error, or not applied

| Item | State |
|---|---|
| README problem 1 wording | `README.md:102` says "at or below the ceiling"; the review said at or above. |
| `glyph-composition-bench-gallows` | G2 still "untested"; the review asked for blind. Verdict text is right. |
| One definition of the line-end class before promoting K45 | Not done; K45 still lists three descriptions. |
| Rerun specs into new results directories (65b, 66b, 38 block null, 47 contrast, 59 with 100,000 permutations, 62 dilution, 63 open class, 55 C6) | None run. The README carries the corrected numbers from the review scripts. |
| `data15/manifest15.json` | Still untracked; `153b_rank.py` still fails on a clean checkout. |
| 44b third calibrator | Not added (the prereg was merged before the review). Flag when 44b reports. |
| Rounds 43 and 65 on corpus 10b | 43's opener count replicated on 10b by round 78 (45 of 79). 65 not rebuilt. |
| Issues for completed proposals | #288 to #293 and #295 still open. |

### Did the new rounds avoid the first review's top five?

| Problem | In 49, 61d, 69 to 79 |
|---|---|
| "N of 23" counts, tau as a gate | **Avoided.** Round 76 scores against the Voynich own-half spread and says so; round 79 calibrates on own halves, not tau. |
| Wrong-unit nulls | **Mostly avoided.** Pages as units in 78, bifolium labels in 75 and 77, leaf-side blocks in 71, pools in 69. Left: 74's AUC over seeds, 76's page-half yardstick for a between-text comparison, 61d items clustered up to 4 per page. |
| Void or wrong-regime controls | **Recurs** in 72, 76 and 61d (problem 3). Failed controls are disclosed in 71, 77, 74 B, 76 and 69. |
| Same-model blind readers | **Recurs.** 61d: three sessions of one model, stated, kappa called "good". 69: an agent reader on 4 pages, two of them trivial. 78: bands drawn by the author after seeing first and last words (disclosed). |
| Stale board | **Recurs.** Six rounds missing, two wrong gates (problem 5). |

## 8. Assessment of the outside audit (`docs/review/gemini_audit_2026-11-21.html`)

The document was written against commit `1d22341`, before rounds 49, 61d and 69 to 79 and before the board catch-up. It is mostly a restatement of `REVIEW_37_68.md` plus cross-tabulations of the corpus. Its ranking is review 1's ranking; it adds no independent evidence to it.

### Claims that hold

| Claim | Check |
|---|---|
| Hand, Currier and section cross-tabulation: hand 1 writes 112 of 114 Currier A pages; hand 2 is 46 pages, all B, including all 19 biological; hand 4 has 26 of 27 pages without a Currier label; stars 11,643 tokens on 25 pages against herbal 11,587 on 129 | All reproduced exactly on corpus 10b (`review/checks69/gemini_claims_check.py`) |
| Edge lock-in: qo 99.4% initial (5,302), q 97.8%, dch 80.9%, sh 71.5%, ch 70.2%; n 98.5% final, m 96.3%, g 92.2%, y 87.8%, r 77.2%; 167,038 glyph tokens, 123 units | Reproduced exactly |
| chedy 496 B / 1 A, qokeedy 307 / 0, shedy 425 / 2 | Reproduced exactly |
| "Hands, Currier languages and sections are tightly confounded"; only herbal B holds section and language fixed | Holds. Rounds 75 and 77 ran into exactly this |
| Control failures in rounds 11, 15, 16, 21, 23, 24b, 25, 28, 33, 36-T2, 44, 48, 52 and the 61 series | Match the reports |
| Simulator numbers for rounds 37, 53, 54, 58 (h2 2.70, hapax 0.691, Zipf -0.71, word length 11.2; 1 of 7 to 7 of 7 on Y1 to Y7; self-ceiling 13 of 23) | Match |
| Carving robustness needed other transliterations | Right at the time; done in round 74 |
| Image rounds rest on 90 pages, label purity 0.79 | Matches review 1 |

### Claims that are wrong or overstated

| Claim | Why |
|---|---|
| Title and lede: two falsification tests "will decide what the Voynich text really is" and "tell us immediately" whether it is line-generated or encoded running language | Both ran (70, 72). Closure held, but verse is closed too; the prefix test's class is inconclusive. Neither decided between the families. The dichotomy left out line-bounded natural text |
| "Push closer to decipherment" | Against the house rules; nothing in the battery is a step toward a reading |
| Round 45's set test "detects 0 of 35 genuinely related alphabets" | The 35 were null scripts used as pseudo-sets, not related alphabets |
| "Blind second readers in rounds 60, 64, 65 and 66 were agent sessions" | Round 65 had no second reader. Round 67 did and is omitted |
| `many-to-one-t9-squeeze`: "G0 unstated (only random 8-key probe run)" | Rounds 37 and 47 had already run 8-key squeezes of Bede (round 47 with line rules). There is no gate G0. It read a stale registry |
| "Pool-level segmentation (done in R66)" as a completed fix | Round 66 outlined pools but its nulls permuted single figures; that was review 1's finding |
| "Seventeen rounds went blind" | Its own list names 28 rounds or sub-tests; 62 and 63 are narrow rejections, not blind |
| Rounds 4 and 9 "withdrawn" | The repo says "unreliable"; nothing was withdrawn |
| "Five scribes map almost one-to-one onto distinct sections" | Its own table shows hand 2 on herbal (20), biological (19), cosmological (3) and text (4) pages, and hand 3 on herbal (8) and stars (24) |
| The d 40% / o 67% misclassification attributed to round 45 | Measured by review 1 on round 61's crops with the shared metric |
| Round 58 word length "4.1 to 4.3" for re-spaced verbose Italian | 3.85 to 4.36, over Bede, Italian and Pliny syllable settings |
| Glyph table "40 of 130 untraced" | True for the v2 table; v1 has 70 |

### Its five proposed tests

All five were run. None behaved as the document predicted.

| Proposal | Round | Outcome against its prediction |
|---|---|---|
| One-glyph F1 "discriminates every contender cleanly in under a minute" | 74 A | Splits the simulators into two groups; the high group inherits the signal from Voynich chunks |
| Core-only entropy, Latin with planted markers "must recover about 3.4 bits" | 74 B | Control failed by design (Bede shorter than Voynich, planted markers under the n ≥ 100 floor) |
| A/B bijection: "two related dialects vs two independent cipher tables" | 75 | A false two-way choice; the round could only show that one edge-rule family fails |
| T9 sweep with a squeezed Latin control that "must fall within Voynich's own-half distance" | 76 | That control specification is the wrong yardstick and is why the control failed |
| Token-matched stars vs herbal at 10,000 tokens | 77 | Missed that the unit is the bifolium (6 for stars); no power |

Useful contribution: the confound table and the edge lock-in table are correct and worth keeping. As an audit it is a careful reader of review 1, not an independent check: it reran nothing in the repo and inherited the stale board.
