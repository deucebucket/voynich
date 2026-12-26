> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Independent review, rounds 80 to 94 (plus PR #358 and the @165 provenance note)

Reviewed at origin/main `5954482` (2026-11-22), following `docs/review/FABLE_REVIEW_PROMPT.md`. Read-only on the research tree; spot reruns only (1 to 2 threads, niced, CPU). No published report, script, results file, registry file or preregistration was edited. Everything here is new files under `review/`.

**Scope.** Rounds with a merged report: 80, 81, 82, 83, 84, 85, 86, 87, 88, 91. Also PR #358 (`results30/canon`, @165 foreign-stroke fix).

**Pending, not graded** (no report merged at the snapshot; designs are assessed in section 8):
- 89 (section omnibus), 90 (ring starts), 92 (rotated twins), 93 with addenda b to e (opener gallows, numbers), 94 (opener slots, closers, daiin): preregistration only.
- 44b: prereg and scripts on main; partial transfer logs only in the working tree.
- 46: prereg and build scripts on main; line and split files only in the working tree.
- @165 composite test and `PROVENANCE_165.md`: on branch `exp/165-composite`, not merged.

**Where the detail is.** Spot reruns: `review/checks80/`. Reference fixes: `review/fixes80/`. Registry patch: `review/patches/board_80_94.patch`. The check scripts need the data files that are not in git (`data10/corpora10b.json`, `ledger/sources/`, `results22/work/`, `library/`; `check87*.py` also needs `results87/final_glyphs.pkl` from `scripts87/870_build.py`). The PR #358 pair score was rerun with `ONLY165=1 python3 tools/glyphs/pair_hudd.py` and the output file restored. `explore_G_by_ink_gap.py` is an exploratory pilot, not a preregistered test.

**Overall.** No round is broken in the sense of code that departs from its preregistration, and every key number that was rerun reproduced. The worst fault of review 2 (a verdict label that overrides a failed gate) is fixed in the reports and in the README: every row now leads with the preregistered verdict. Four faults remain or are new:

1. One shared data choice moves a headline. The stem family used in rounds 72 and 88 misses most prefixed forms of ch- and sh-stems. With the family corrected, round 88's direction ("selected set, spelling rule rejected") does not hold on its primary scored set.
2. Seven of ten rounds end "inconclusive" because a gate failed on a wrong prediction about a control. Their content then lives in post hoc "secondary readings", which the board and the ranking consume.
3. Several rejections are of a model that was too narrow to succeed, or use a statistic that is biased toward the label it returned (83, 84, 88).
4. The strongest finding (closed lines) is still not separated from a simpler reading. An exploratory pilot in this review shows the glyph dependence across a word space falls steeply with the width of the ink gap.

No decipherment is claimed or implied anywhere below. Statements are numbers against controls.

## 1. Verdict table

Grades: sound / sound with caveats / verdict overstated / verdict understated / broken.

| Round | Grade | Reason | Spot check: reported vs reproduced |
|---|---|---|---|
| 80 | sound with caveats | Preregistered class (inconclusive, instrument) is honoured. The secondary reading reproduces. "Decays within about 3 lines" is true of one-edit variants only: exact shared words are as high at lag 2 as at lag 1. "Removes independent lines from rank 1" rests on generators added after the gate was read (D1). | LEX L1 z +6.3, ED1 +12.2, ratios 1.21 / 1.19 vs +6.0, +13.4, 1.21 / 1.19 (60 null seeds) |
| 81 | sound with caveats | The best-built round in the range: gate passes, a planted-habit control, a degraded-print reference. The README headline ("spaces are in the ink") goes one step past the preregistered verdict (mixed). | Anchored AUC 0.981 / after final class 0.971 / after others 0.958 vs 0.985 / 0.972 / 0.969 (every third line, aligner retrained) |
| 82 | sound with caveats | Three of six gates failed; the two readable criteria (slot alignment, exact spans) are read correctly. Everything else is five post hoc deviations. The no-direction result is exact and is the most useful number. | DIR 0.493 (2,852 of 5,784) vs identical |
| 83 | **verdict overstated** | "The family fails" is a statement about a final-only positional sign and about the source text. With a separate initial sign in half of the words the same partitions reach both F1 and edge lock-in (review check). The preregistered verdict (inconclusive) is right. | F1 0.857, edge 0.371 (IT) / 0.341 (LA) vs identical |
| 84 | sound with caveats | Preregistered verdict (inconclusive) honoured; "decomposition-dependent" is stated. The CORE label comes from a ratio of raw bits, which favours the component with more entropy. Per bit of entropy the same data read BOTH. | Core excess 0.213, edge configuration 0.038, R 0.18 vs 0.2132, 0.0382, 0.18 (30 permutations) |
| 85 | sound with caveats | Class correctly withheld. The page null is anti-conservative on all five standard negatives (13 to 27% false positives), so only the two large effects (B, frequency) carry weight. One control method was changed after its first run (disclosed). | B 0.203 vs null 0.158 (z +7.6), S4 0.083 vs 0.097 vs 0.203 / 0.156 (+7.3), 0.083 / 0.095 (100 draws) |
| 86 | sound with caveats; coupling leg understated, reading overstated | The coupling family passed every one of its own gates; only the edge family failed. So "glyph dependence at drawing gaps is at break level" is better supported than the preregistered class says. But "the unit is the run of writing" does not follow: the reference junctions are matched on page and position, not on gap width, and the dependence falls with gap width inside ordinary lines too (pilot, section 2.4). | Gap G z +1.0, matched within-line +8.7, break +0.2, D z +4.3 vs +1.01, +10.3 (3 draws), +0.07, +4.35 |
| 87 | sound | Controls pass, label "undecided (power)" follows the rule. The one "open discrepancy" (left-edge gap flat) is explained by a review check: that measure is biased by the final glyph's own width. | Tail AUC m/g vs other finals 0.472 vs 0.474 |
| 88 | **verdict overstated** | Code follows the prereg and the numbers reproduce. The stem family is wrong for ch- and sh-stems (unit carving plus a prefix set without y). Corrected, the primary scored set sits between the two models, nearer the spelling rule on conservation and dispersion. | EVAL C z +27.4, S +26.7, Cs +21.5, phi_ex 0.090, D 0.89, B18 11 vs +25.5, +29.0, +21.6, 0.090, 0.892, 11 (30 nulls) |
| 91 | sound with caveats | All keyed controls pass. The report departs from the preregistered label ("per-paragraph encoding, not linked to the opener") because the Timm control matches it. The departure is in the conservative direction and is argued from a control, but it is a departure. | T1a z +1.76, T1c +3.01, T5a +7.78, T5b -1.64, T4 66 vs +1.77, +3.09, +8.07, -1.70, 66 (200 permutations) |
| PR #358 | sound as a data fix | The foreign-stroke call is measured (stroke width, darkness, collinearity). The pair score it reports is exploratory and unstable to tracing, and scores a hypothesis the owner did not propose. | Hudd 93 rank 58 / 3 / 29 / 45 (clean), 87 / 96 / 115 / 161 (fast-hand) for the four traces: identical |
| 89, 90, 92, 93, 94, 44b, 46, @165 composite | pending | See scope and section 8. | n/a |

## 2. Top 5 problems by impact

### 1. The line-start stem family misses most prefixed ch- and sh-forms (rounds 72, 88; K44, C3b; also in review 2)

Rounds 72 and 88 define the family of a stem X as X plus u + X for u in `PFX_V = ("s", "d", "t", "o", "sh")` (`scripts72/721_conservation.py:25`; `scripts88/880_lib.py:62-73`, `:92`). Two shared choices empty the families of ch-initial stems:

- **Unit carving.** lib10 writes d + ch, t + ch and s + ch as one unit (`scripts10/lib10.py:76`, `dch`, `tch`, `sch`). So `dchedy` is (dch, e, d, y) and is never counted in the family of chedy.
- **Prefix set.** y is not in the set. It is the most enriched line-start first unit after s: 0.175 of line starts against 0.036 mid-line. `dch` is at 0.040 against 0.004. The two units that are in the set and should not be, o and sh, are depleted at line start (0.155 against 0.209; 0.056 against 0.092). (`review/checks80/check88_y_prefix.py`.)

Effect on the published numbers (full corpus counts; EVAL statistics length-matched, prereg R, 30 nulls; `review/fixes80/r88_family_carving.py`, `r88_family_carving_D.py`):

| | Published (lib10 units, s/d/t/o/sh) | Units re-carved, same prefix set | Re-carved, prefix set s/d/t/y |
|---|---|---|---|
| chedy at line start: bare / prefixed | 6 / 1 on the full corpus (plus 38 as dch-, tch-, sch- and 7 as y- that are not counted); 4 / 0 on EVAL | 4 / 22 (EVAL) | 4 / 26 (EVAL) |
| chedy family ratio (EVAL) | 0.11 | 0.69 | 0.92 |
| chol family ratio (EVAL) | 0.34 | 0.75 | 0.74 |
| Stem conservation z_Cs (M3) | 21.6 | 15.3 | **5.3** |
| Ratio dispersion D (M4) | 0.89 | 0.79 | **0.38** |
| Departure phi_ex | 0.090 | 0.051 | 0.058 |
| R (prefixed share of line starts) | 0.18 | 0.25 | 0.39 |
| Spelling-rule model, re-calibrated (10 seeds): M3 / M4 | 0.5 ± 1.0 / 0.27 ± 0.05 | | 0.8 ± 1.0 / 0.30 ± 0.06 |
| Selected-set model, re-calibrated (10 seeds): M3 / M4 | 24.5 ± 5.3 / 0.61 ± 0.11 | | 22.2 ± 5.1 / 0.63 ± 0.08 |

Under the corrected family the Voynich EVAL values are 4.4 sd above the spelling rule and 3.3 sd below the selected set on conservation, and 1.3 sd above the spelling rule and 3.1 sd below the set on dispersion. The published statement "spelling rule rejected on every prefix measure (Holm p < 1e-25); the data sit on the set side, beyond it" (`scripts88/REPORT88_LINE_START_72B.md:9`) does not survive. "Some families (the ch-/edy-families, with no prefixed partner) are avoided at the line start" (`:9`) is the artefact itself: those families do have prefixed partners, written as one unit.

What still stands: the departure is not layout (natural line-broken texts go to zero under length matching); the short a- and o-stems are over-represented at line start (aiin 1.5, ain 2.2, or 2.1, ol 1.25 on EVAL); qok- words stay bare and are mildly depleted (0.68 to 0.97); o and sh are not line-start prefixes. The full corpus is more set-like than EVAL (z_Cs 26.7, D 0.69 with the corrected family), so the two halves differ and the section-confounded quire split matters here.

Impact: K44, C3b, the README rows for 72 and 88, `line-initial-glyph-marker.yaml`, and review 2's own C3b wording ("edy-family 0.16, chedy 0.11") all quote the artefact. The 10-seed model comparison here is indicative, not a rerun: a preregistered 88b is test 2 in section 5 (#371).

### 2. Gates fail on mis-predicted controls, and the board then runs on post hoc secondary readings (rounds 80, 82, 83, 84, 85, 86, 88)

| Round | Gate that failed | Why | Where the content went |
|---|---|---|---|
| 80 | G2, G3 | The round-53 generators were assumed line-independent; they walk a table across lines. LEN is inherited from the skeleton. | "Secondary reading", D1 and D2 (`scripts80/REPORT80_LINE_LAG.md:15`, `:99-102`) |
| 82 | G2, G4, G5 | Planted direction too weak; no real-paragraph control has a paragraph drop; gsc3 cannot show the predicted DT. | D1 to D5 (`scripts82/REPORT82_LINE_COUPLING.md:20`) |
| 83 | Positive control, both arms | Two halves of one text differ in type/token by more than the yardstick. | "On the metrics the controls did validate" |
| 84 | PC-LE, swap test | The control compared two passages of Bede; the closure formula rewarded overshoot. | D1, D2 (`scripts84/REPORT84_AB_EDGES_CORES.md:8`) |
| 85 | a2 classifier control; five skeleton negatives | Null assumes labels exchangeable with page text; false-positive rate 13 to 27%. | "Descriptive lean" |
| 86 | LINE | Edge-test null too narrow (control z sd 1.6 to 1.8). | D3, D4 (`scripts86/REPORT86_GAP_CLOSURE.md:16`) |
| 88 | G-lay; shuffled lambda; Timm full | A 10-stem rule cannot make enough prefixed mass; shuffled base has lambda 0.985, not 1. | "Descriptively" |

The reports label all of this correctly. That is the review-2 fix working. But the cost has moved, not gone:

- Only 81, 87 and 91 deliver a preregistered verdict from a passing instrument. The other seven are, by the house rule, descriptive.
- The board and the README then build on the descriptive part: "Removes 'independent lines' from rank 1 and 'verse' from rank 2" (`README.md:93`); K42's new caveat "the unit is the uninterrupted run of writing" (`hypotheses/constraints/k42-closed-lines.yaml`, round-86 caveat); `currier-ab-edge-rewrite.yaml:30` leads its "rejected" evidence with round 84.
- Every one of these failures was a wrong prediction about a control, and controls are not blind data. A control-only pilot before the preregistration is merged would have caught each of them.
- The preregistration PRs are opened and merged by the same session within 5 to 7 seconds (for example #337, #349), and the results PR follows 7 to 20 minutes later in five of ten rounds (80, 81, 82, 84, 87). Ten preregistered rounds were merged in 4 hours 15 minutes. The preregistrations are dated analysis plans, not witnessed registrations; nothing in the repository shows which commit a result was computed from.

Impact: the certified list in section 4 gains little from ten rounds. Most of what was learned is in the "candidate" column.

### 3. Rejections of models too narrow to succeed, and labels the statistic was biased to return (rounds 83, 84, 88, 91)

- **83, split p.** "One final-sign rate cannot give both F1 and edge lock-in" (`scripts83/REPORT83_SQUEEZE_FINAL_SIGN.md:17`). Edge lock-in is I(unit; first / interior / last) / H(position) (`scripts76/common76.py:186`): it counts word-initial lock-in as much as word-final. The family has no initial sign (the report's own limit, `:177`). With the final sign at 0.75 and a separate initial alphabet in a fraction q of words, at the published partitions:

  | | F1 | edge | h2 (not refitted) |
  |---|---|---|---|
  | Voynich EVAL | 0.855 | 0.533 | 2.595 |
  | IT, q 0 (published) | 0.857 | 0.371 | 2.626 |
  | IT, q 0.5 | 0.857 | 0.531 | 2.907 |
  | LA, q 0.5 to 0.6 | 0.857 | 0.513 to 0.556 | 2.90 |

  (`review/checks80/check83_initial_sign.py`.) F1 does not move, edge reaches Voynich. "The family fails on these metrics" (`:33`) is a statement about final-only signs.
- **83, coupling.** A squeeze is a word-by-word map, so the lag-1 one-edit coupling of the output is that of the source. Decameron and Bede laid in lines have about none (1.03, 1.12 unsqueezed). That is a source filter, like word length in round 76.
- **84, R.** R = E_IF / E_core in raw bits (`scripts84/common84.py:280`). The core has 9.04 bits of entropy, the edge configuration 3.66. The round's own both-planted control reads CORE (PC-B, R 0.12; `REPORT84:51`). Per bit of component entropy the pooled ratio is 0.44, inside the BOTH band, the same label as the multi-glyph decomposition (`review/checks80/check84.py`). The narrow statement that stands: a respelling of the ten round-74 edge glyphs carries at most 15% of the word-level divergence.
- **88, spelling rule.** The model prefixes only words that are already the bare stem at the line start, so its prefixed mass is bounded: R 0.03 to 0.05 against Voynich 0.18 (`REPORT88:68`). Its rejection on prefix-specific selection is by construction. The selected-set model is a re-description of the line-start type distribution of the other half; that it fits S is close to automatic.
- **91, label.** The preregistered rule had no Timm range check for T3b, so the rule returned "per-paragraph encoding". The report overrode it (`scripts91/REPORT91_OPENER_KEY.md:11`). Right call, wrong mechanism: the rule should have been fixed in the prereg.

Impact: three registry entries carry a narrower result than their text suggests. The squeeze leg of rank 2 is not removed.

### 4. The strongest finding still does not separate the contenders, and may be a distance effect

Rounds 80 and 86 were meant to split rank 1 (line-composed generator) from rank 2 (line-bounded text). They did not:

- Round 80 removes one generator implementation and verse. Entries and prose-like lines show the same adjacency profile as Voynich (Bede on the skeleton LEX L1 +7.3 against Voynich +6.3).
- Round 86's reading is that the unit of closure is the run of writing. Its reference junctions are matched on page and position bucket (`scripts86/common86.py:287-289`), not on how far apart the two words are written. A drawing gap is, before anything else, a wide gap.

**Exploratory pilot (not preregistered; `review/checks80/explore_G_by_ink_gap.py`).** Round 81's junction records give the ink gap at every transcribed space on 90 pages. Round 70's measure G (dependence between the last unit of a word and the first unit of the next) by third of the ink gap, certain spaces only, within-page permutation null:

| In-line certain spaces (anchored) | n | median gap (piece widths) | G excess (bits) | z |
|---|---|---|---|---|
| Narrow third | 739 | 0.60 | 0.31 | +23.9 |
| Middle third | 742 | 0.97 | 0.11 | +9.7 |
| Wide third | 732 | 1.37 | 0.03 | +2.6 |
| Uncertain (comma) spaces | 237 | 0.43 | 0.45 | +11.1 |
| For scale, round 86 at n 748: within-line / drawing gap / line break | | | | +8.7 / +1.0 / +0.2 |

With the gap residualised on the two flanking glyphs (a control for glyph-specific spacing) the thirds give +18.3 / +16.7 / +6.6. It is not line position (early / middle / late thirds of the line: +9.1 / +12.6 / +11.9).

Caveats: this is a pilot on 90 pages, 65% herbal A hand 1; selecting on the gap can itself induce dependence between the flanking glyphs, which would inflate the narrow third; the kerning control halves the gradient. What it shows is enough to reopen the reading: a large share of the "within-line dependence" sits at narrowly written word pairs, and the widest in-line spaces are already most of the way to "closed". Whether line breaks and drawing gaps are more closed than their distance predicts is untested. If they are not, C1 says "tokens written close together are not independent units" and says nothing about lines as units of composition. That would also touch C10 (word order inside the line) and the meaning of C2.

Impact: the gap between ranks 1 and 2 is still not carried by a certified constraint, and the constraint both ranks were built around needs test 1 (#370) before more is built on it.

### 5. The pending owner-hypothesis rounds have design faults that are cheap to fix before they run (93, 94)

Detail in section 8. In short:

- **93b.** The codebook cannot produce the digits the tests need. The hundreds quadrant has values none, low bar, bowl, other (`scripts93/PREREG93b_CISTERCIAN.md:23`), mapped to 0, 2, 9 (`:34`, `:40`). The year band 1300 to 1500 needs a hundreds digit of 3 or 4. The observed share is 0 by construction; so is the owner's proposed year value. The positive control "encoded into the quadrant labels by inverting M1" (`:52`) writes labels the labeller can never produce, so it passes in a regime the data cannot enter.
- **93d.** Roundness, leading digit and repetition are tested against "each quadrant permuted independently across openers" (`scripts93/PREREG93d_NUMBER_SIGNATURES.md:19-24`). Gallows are a small inventory of whole signs, so their quadrants are dependent and the five commonest readings will cover most openers. S5 fires for any fixed alphabet. The random-decoration control has the same independence as the null and cannot guard against this.
- **94 E2.** Inter-daiin gap regularity is tested against a within-page token shuffle (`scripts94/PREREG94_OPENER_SLOTS_CLOSERS.md:81`). daiin prefers line edges (19.7% line-start, 15.9% line-end; disclosed in the prereg). A word tied to line edges has gaps near multiples of the line length, which a token shuffle destroys. E2 can fire with no terminator.
- **93 labellers.** Primary and "blind" second labeller are both agent sessions (`scripts93/PREREG93_OPENER_GALLOWS.md:56-57`). Review 1 and review 2 both flagged this. Kappa between two sessions of one model is consistency.

Impact: as written, 93b can only return "no numeral structure" and 93d can return "amount-like" for a plain alphabet. Both outcomes would be entered on the board against or for the owner's hypothesis without having tested it.

## 3. Synthesis

### What rounds 80 to 91 add, after audit

| Stated outcome | After audit |
|---|---|
| Neighbouring lines are coupled; no verse period (80) | **Holds as a measurement.** One-edit variant excess 19% at lag 1, in all six cells, both halves (1.192 / 1.184, round 83), bifolium null. Exact shared words do not decay from lag 1 to lag 2 (ratios 1.21, 1.25). No end-slot period (RHY NM -0.4 against +19 to +93 in verse). Preregistered class: inconclusive. |
| The coupling is undirected, position-free, sharper than drift for variants (82) | **Slot alignment and exact spans: readable, null.** Direction: exact (0.493, n 5,784) and informative against gsc3 and Timm copying, but its gate failed on one of two controls. Drift part: descriptive. |
| The word-end spaces are in the ink (81) | **Holds for the question asked** (transcriber habit after final-class glyphs: no). The page has a graded gap, not a two-mode space (Ashman D 1.12 against 3.04 in print). 90 pages. |
| A squeeze with a partial final sign fails (83) | **Narrower.** A final-only sign fails edge lock-in. Initial plus final signs are untested and reach it in a review check. Coupling is a source property. |
| The A/B difference sits in the cores (84) | **Label depends on the decomposition and on the ratio.** Both components differ (z +18, +25). Stands: not a respelling of ten edge glyphs alone. |
| Labels are a selection, not a respelling (85) | **Candidate.** No respelled pairs (0.083 against null 0.097 and 0.19 to 0.23 under spelling). Labels use vocabulary rare in paragraphs (47% of tokens are types seen at most once elsewhere, against 27%). Class withheld. |
| Drawing gaps close the text like line breaks (86) | **Measurement holds, reading does not yet.** G at gaps +1.0 against +8.7 matched. Not matched on gap width; see problem 4. G only (P, W have no power). Herbal pages. |
| No ink-extent artefact in the m/g gradient (87) | **Holds, and the left-edge discrepancy is explained.** A wide final glyph "leans roomy" on the left-edge gap by construction (wide against narrow OR 0.62) and not on the raw gap (0.99). Within width strata the m/g OR is 1.65 and 1.85 (`review/checks80/check87_width.py`). Still one hand, OR 1.3 to 1.5, hand 2 at 0.87. |
| Line-start forms are a selected set, not a spelling rule (88) | **Not robust** (problem 1). |
| The opener is not a key (91) | **Holds, narrow rejection.** Controls pass at 25% keyed paragraphs. Openers are set apart: 39% of opener types occur in any body. |

### Line grammar

| Finding | Status | Evidence |
|---|---|---|
| No dependence across the line break | **Robust as a measurement; meaning open** | Unchanged from review 2. New: dependence inside the line falls with ink gap width (pilot). |
| Glyph dependence at drawing gaps is at break level | **Strong candidate** | Round 86 coupling family, all own gates pass, reproduced. Not matched on gap width. |
| Neighbouring lines share one-edit variants beyond the page | **Robust as a measurement** | Rounds 80, 82, 83; three reruns here. |
| No rhyme-slot or line-length period | **Robust at powered sizes** | Verse controls pass G1; 8 of 8 blocks for Tang and Dante. |
| First glyphs of adjacent lines alternate | **Consistent, now replicated on corpus 10b** | FST L1 z -6.3 (ratio 0.54), NM +5.8; shuffled control flat. Review 2 had this as "not retested". |
| Line-start words carry a front unit s / d / t / y, stem-dependently | **Robust as a distribution** | S, P survive every correction; with the corrected family R is about 0.4. |
| Line-start: selected set vs spelling rule | **Open again** | Problem 1. |
| o and sh are line-start prefixes | **Not supported** (unchanged) | Both depleted at line start. |
| Line-final m/g room gradient in the images | **Fragile, artefact routes closed** | Tail and width excluded; one hand. |
| Line-per-entry list | **Excluded on slot alignment** | Round 82 G1 passes; EDGE_x -1.1 against +7.4 in price lists. Entries written as running text are not excluded. |

### Twins and copying

- No rarity direction in one-edit pairs between adjacent lines (0.493). Every copy-and-mutate generator built so far has one (0.54 to 0.65). This extends K47 from same-line twins to adjacent lines.
- The direction test rejects only copiers whose mutations make rarer forms. A copier that mutates onto common forms leaves about 0.51. Not excluded.
- Variant chains across three lines (z +9.4) are not specific: entries, prose and short-scale drift chain too.

### Word-break predictability

- C2 is now tied to the ink on 90 pages, in four hands. The one-glyph rule predicts ink boundaries at F1 0.774 against 0.837 for transcribed boundaries on the same junctions.
- The gap is graded. Uncertain spaces and transcriber disagreements sit at 0.35 to 0.43 piece widths. An image-only space definition agrees with ZL at F1 0.87 to 0.89.
- Together with the pilot in problem 4: the transcription's binary space hides a continuum, and the dependence between neighbouring tokens follows that continuum. This is the "word carving as a degree of freedom" direction the README lists as open.

### Section, scribe and Currier effects

- A and B differ in cores and in edges, pooled and with section held fixed (herbal). Initial edges do not differ within herbal (z +1.0).
- Hand is still not fixed anywhere with power. The hand-3 stars cell has 2 A pages.
- Line-start behaviour differs by language: Currier A's line-start departure is mostly bare-word depletion with little prefix-specific selection (z_S +4.5 against +79 in B). This A/B contrast was computed with the faulty family and needs the 88b rerun before it is used.
- Round 89 (the powered section test) is pending. Nothing new is certified on sections.

### Script shapes and pictures

- Nothing tested in this range. Rounds 90, 92 and 93 are pending.
- PR #358 is a correction to one glyph master. It shows that an interline contact is common on cramped pages (7 in 23 line pairs on f66r, 47 in 42 on f76r), so single-crop odd codes are fragile shapes.

### Contradictions between rounds

| A | B | Which is right |
|---|---|---|
| Round 88: ch- and edy-families avoided at line start (0.07 to 0.11) | Review fix: chedy 0.92, shedy 1.19 with d/t/s/y counted | The fix; the families are prefixed, not avoided |
| Rounds 72, 88, review 2: prefix set s/d/t/o/sh (or s/d/t) | Round 86 table: line-first words are y-initial 15% against 3.6% mid-line | y belongs in the set; o and sh do not |
| Round 86: after a gap, t- is depleted (0.1%) | Units: t + ch is written `tch` | Not a contradiction until `tch`, `dch`, `sch` are split; check in 86b |
| Round 80 report: coupling "decays within about 3 lines" | LEX ratio 1.21 at lag 1, 1.25 at lag 2 | True for one-edit variants, not for exact words |
| Round 83: squeeze family fails edge lock-in | Review check: initial sign at 0.5 reaches 0.53 | The family as built; not squeezes with positional signs |
| Round 84: cores carry the A/B difference | Round 84 D74x: BOTH; per-entropy ratio 0.44 | BOTH |
| Round 87 report: left-edge gap "not understood" | Review check: biased by final-glyph width | Resolved; the raw and body gaps are the right measures |
| Round 86 reading: the unit is the run of writing | Pilot: dependence falls with ink gap inside lines | Open; test 1 |
| Round 91 prereg label: per-paragraph encoding | Round 91 report: paragraph-level glyph drift, as Timm | The report |

### Shared-code and shared-data dependencies

- **lib10 unit carving** (`dch`, `tch`, `sch`, `pch`, `fch` as single units) enters every statistic defined on "first unit" or "prefix + stem": rounds 51, 53, 70, 72, 86 (edge shares, START score), 88, and the preregistered 94 (slot1, slot2, onset). Round 94's "gallows units" include `tch` and `pch`, which hides the d- and s-prefixed ch-forms in the same way.
- **Round 22 alignment** (90 pages, purity 0.79) carries 81 and 87 and the pilot here. Its anchored subset is the clean-writing third of junctions.
- **Round 53 generators** are the "rank 1 as built". Round 80 showed they are not what they were described as. Any statement about "a line-composed generator" in rounds 53 to 79 refers to a table walk with a period of about 4.7 lines.
- **The page null** treats lines, labels or openers as exchangeable within a page. Rounds 85 and 91 both show it is anti-conservative under local dependence (Timm fires most opener tests; 13 to 27% false positives on label tests).
- **The quire FIT/EVAL split** is section-confounded. Round 88 with the corrected family reads differently on EVAL (z_Cs 5.3) and on the full corpus (26.7).

## 4. Re-ranked board

### Constraints after rounds 80 to 91

Certified = controls passed, the null uses the right unit, the preregistered stop rule is respected. "Strong candidate" = the measurement reproduces and its own controls pass, but the round's preregistered class is inconclusive.

| # | Constraint | Status | Change since review 2 | Source |
|---|---|---|---|---|
| C1 | No dependence across the line break at glyph, penultimate-glyph or word-pair level. | Certified as a measurement | Meaning narrowed again: inside the line the dependence falls with ink gap width (pilot). "The line is a unit of composition" is not certified. | 51, 70, 74; pilot |
| C1b | Glyph dependence across drawing gaps inside a line is at break level (G z +1.0 against +8.7 matched; undecorated junctions -0.1 against +7.6). Herbal pages, G only. | Strong candidate | New. Not matched on gap width. | 86 |
| C2 | The previous glyph alone predicts a word break at F1 0.855. The spaces after final-class glyphs are ink gaps, not transcriber habit (AUC 0.97 anchored, 0.82 all, 90 pages); the gap is graded, not two-mode. | Certified | "Not yet shown in the ink" removed. | 44, 58, 74, 81 |
| C3a | Line-start words carry a front unit s, d, t or y (d, t, s before ch are written dch, tch, sch) in about 40% of eligible lines; bare forms of the affected stems are correspondingly rare. | Certified as a distribution | Reworded. Replaces "bare common stems are depleted". | 51, 72, 88, review fix |
| C3b | Which front unit depends on the stem (P z +21). The short a- and o-stems (aiin, ain, or, ol) are over-represented at line start (1.25 to 2.2); qok- words stay bare. o and sh carry no line-start excess. | Certified as a distribution | "Selected set" withdrawn; "chedy 0.11, edy-family 0.16" withdrawn. Spelling rule vs set: open. | 72, 88, review fix |
| C3c | First glyphs of adjacent lines alternate (FST lag-1 ratio 0.54, z -6.3). | Consistent | Replicated on corpus 10b with a position-stratified null. | 51, 53, 80 |
| C4 | Open line-final m/g class; rate 0.09 to 0.30 by section x Currier; flat with text fullness. A weak image room gradient (OR 1.3 to 1.5) is not a tail or width artefact; one hand. | Certified (class); candidate (gradient) | Artefact routes closed. | 47, 63, 73, 87 |
| C5 | h2 about 2.6 with words of about 4.1 units and type/token 0.25. | Certified | Unchanged. Round 83 adds: a squeeze that matches h2 does it with 12 to 14 signs and 2.7 bits of unigram entropy against 79 signs and 4.0 bits. | 37, 54, 58, 76, 83 |
| C6 | Twin pair shares 0.54 / 0.25; no copy direction, in the same line or between adjacent lines (0.493, n 5,784). | Certified (same line); strong candidate (adjacent lines) | Extended. | 37, 51, 54, 82 |
| C7 | No corpus within the own-half spread; vocabulary 3 to 10 times a syllable inventory. | Certified | Unchanged. | 15b, 79 |
| C8 | A and B share word-end machinery and differ in h2, in cores and in edges; a respelling of the ten round-74 edge glyphs carries at most 15% of the divergence; no context-preserving rewrite with 8 or fewer edge rules. | Certified (75, 74); strong candidate (84) | Extended. "Cores carry it" not adopted. | 38, 42, 74, 75, 84 |
| C9 | Label words are o-, ot/ok-rich and qo-poor against the same page's paragraph text. They are not the page's words respelled (pair rate at null) and they draw on vocabulary rare in paragraphs. | Certified (register); candidate (mechanism) | Extended. | 18, 43, 78, 85 |
| C10 | The transcribed word order carries word-to-word structure inside the line (ratio 0.971). | Certified | Unchanged. Untested by ink gap. | 21, 49 |
| C11 | Neighbouring lines of a paragraph share one-edit variants beyond a position-stratified page shuffle (ratio 1.19, z +12; all six cells; both halves; bifolium null), as strongly across a paragraph break as inside one. Exact-word sharing is flat over lags 1 to 2. No rhyme-slot or length period. | Certified as a measurement | New. Mechanism (undirected copying, variant drift, production session) open. | 80, 82, 83 |
| C12 | The visible opener does not set its paragraph's alphabet, nulls, reading order or doubled word. Openers are set-apart words (39% of types occur in bodies) and do not echo their paragraph. | Certified (narrow rejection) | New. | 14, 29, 91 |

Not certified, carried as candidates: label selection lean (85), ring o-register (78), m/g image gradient (73, 87), slot-free and span-free coupling as an argument against entries (82), drift explains exact-word sharing (82), early / late zodiac label vocabulary (71).

### Ranking of the surviving families

Review 2 split the field by source: composed line by line, or line-bounded text under an encoding. Rounds 80 to 86 were designed to separate those two and did not. What they changed is what each family now has to do.

| Rank | Family | Meets | Fails or must add | Untested prediction |
|---|---|---|---|---|
| 1 | Generator composed in physical runs (`rugg-table-grille` plus a line grammar; any process that restarts when the pen stops) | C1 and C1b by construction; C2 by inheritance (not evidence); C4 as a rate parameter | C11: the generators as built give the wrong sign (table walk, LEX z -14 and -28 at lags 1 to 2) or nothing (pointer re-drawn). It needs an undirected, position-free variant coupling between neighbouring lines. C5 (h2 3.0 to 3.1). C10. C3: a stem-dependent front unit at the line start. | Dependence across in-line spaces is flat in ink gap width and drops only at gaps and breaks (test 1). Coupling follows writing order across a page turn (test 9). |
| 2 | Run-bounded or line-bounded text under an encoding with positional signs (`verbose-cipher-naibbe`, `many-to-one-t9-squeeze`) | C1 by source if the source is one item per run; C10; C2; C5 in part (squeeze h2 2.62, word length matched) | Verse sources excluded (no period). Line-per-entry lists excluded (no slot alignment). C1b, if it stands, excludes text that runs on across a drawing. A final-only sign fails edge lock-in; initial plus final is untested. C5 in full: 12 to 14 signs against 79. C7. | A pair of rates (initial, final) that matches F1, edge, h2 and unigram entropy together (test 4). Entries written as running text with a coupled source. |
| 3 | Copy-and-vary generator (`timm-schinner-generator`, `local-copy-near-repeats`) | C11 in shape (monotone adjacency); near-repeat density | Strength 4 times Voynich's at the published setting; a rarity direction at every strength tried, where Voynich has none (C6); C1 unless copying never crosses a break; T3b-type paragraph drift it does reproduce. | A copier whose mutations land on existing common forms: direction about 0.51, coupling 1.19, both at one rate. |
| 4 | Abbreviation shorthand of running prose (`latin-scribal-abbreviation`) | C6 asymmetry from the source | C1, C2, C4, C5, C7 as in review 2. | Unchanged. |

**There is still no certified gap between ranks 1 and 2.** The order reflects one thing: C1b, a strong candidate, is natural for a process that composes while writing and awkward for a text that existed before the page was laid out. If test 1 shows closure is a distance effect, C1 and C1b stop separating anything, running text comes back into scope for every family, and the ranking has to be rebuilt on C5, C7, C10 and C11.

Movement since review 2: the verse form of rank 2 and the line-per-entry form are gone. Rank 1 "as built in rounds 47 and 53" is contradicted on C11; rank 1 as a family is not. Copy-and-vary gains C11 in shape and loses on direction.

### Rejected in 80 to 91 with passing controls (narrow scope stated)

- `paragraph-opener-key`: a key visible in the opener's first glyph, glyph content or length, for alphabet, nulls, reading order or doubled word (91).
- Line-per-entry lists with slot-aligned frames (82, criterion A1, gate G1 passed).
- Verse with an end-slot or line-length period at Voynich's sizes, under any encoding that keeps word endings (80, G1 and G4 passed; the round's class is inconclusive on other gates, so candidate grade).
- "The word-end spaces after final-class glyphs are a transcriber habit" (81).
- "The m/g image gradient is a tail artefact" (87).

### Blind or inconclusive: must not be entered as rejected

- 83: squeezes with positional signs (positive control failed; family final-only).
- 84: respelling versus separate tables (instrument not certified; label ratio-dependent).
- 85: spelling versus selection class.
- 88: spelling rule versus selected set (family artefact); layout statement (gate failed).
- 82: drift, direction, paragraph-drop criteria.
- 80: "independent lines" as a property of the generator family (one implementation, added post hoc).

### Board edits required

| Entry | Edit |
|---|---|
| K44, C3a / C3b | Erratum for the stem family; withdraw "chedy 0.11, edy-family 0.16" and "set side". Patch: `review/patches/board_80_94.patch`. |
| `line-initial-glyph-marker.yaml:30` | "fit a selected line-start set over word wrap, not a stem-dependent spelling rule" to "front unit s/d/t/y in about 40% of eligible lines, stem-dependent; spelling rule vs selected set undecided". Same patch. |
| K42 | Add the gap-width caveat to the round-86 sentence. Same patch. |
| `many-to-one-t9-squeeze.yaml:34` | Add: final-only; initial plus final reaches edge in a review check; coupling is a source property. Same patch. |
| `currier-ab-edge-rewrite.yaml:30` | State that "rejected" rests on round 75; round 84 is inconclusive and its ratio is biased to CORE. Same patch. |
| New K49 | Lag-1 line coupling (C11). Rounds 80 and 82 are in five registry files and in no constraint. |
| New K50 | Opener not a key, openers set apart (C12); or extend K01 / K28. |
| K43 | "the spaces are in the ink" to "spaces after final-class glyphs are ink gaps, not habit; gap graded; preregistered verdict mixed". |
| `hypotheses/convergence.md:3` | Still "as of rounds 1 to 79". Rank 1 still lists "periodic line-lag overlap; full dependence across drawing gaps; A/B as different tables" as untested. Replace with section 4 above. |
| `README.md` "Work in progress" | Does not list the preregistered rounds 89, 90, 92, 93, 94 or 44b, 46. |
| `README.md:94`, `:96`, `:97`, `:99`, `:101` | Wording per section 6. |
| Issues | #324 to #330 and #332 have merged rounds and are still open. Close with a pointer to the round and to this review. #331 and #333 stay open (89, 90 pending). |

## 5. New tests

All use existing data. Each needs a preregistration before any Voynich number, with the controls piloted first (section 6, shared items). Tests 1, 2 and 3 can falsify the strongest current findings (C1 / K42, C3 as "selected set", C1b).

| # | Test | Prediction | Positive / negative control | Expected effect | Discriminates |
|---|---|---|---|---|---|
| 1 (#370) | **Is closure a distance effect?** G, P and W at in-line spaces by ink gap width (five bins, gap residualised on the flanking glyphs), with drawing gaps and line breaks placed on the same curve. 90 aligned pages. | Composition unit: flat across in-line bins, a step down only at gaps and breaks. Distance: monotone decay; gaps and breaks on the extrapolated curve. | Pos: Voynich with 20% of words split at a random internal position and given a narrow gap (dependence must concentrate in the narrow bin). Neg: Ollanta print (uniform spaces, flat); labels permuted within line. Collider check: bins drawn at random with the same glyph-pair mix. | Pilot: z +24 / +10 / +3 by third (+18 / +17 / +7 residualised) at n about 735. | **Falsifier of K42 as "lines are units"** and of round 86's reading. Decides whether C1 separates anything. |
| 2 (#371) | **Round 88b: line-start families with a corrected carving.** dch, tch, sch split; prefix set chosen by a preregistered rule on FIT (first units with line-start / mid-line rate ratio above 1.5); spelling model allowed to act on any word; set model calibrated on FIT. EVAL and full, per Currier language. | Spelling rule: family ratios near 1 for at least 14 of 18 stems, conservation within the model's spread. Set: dispersion above 0.6. | Pos: planted stem-dependent rule on 10 stems; planted set. Neg: natural line-broken texts, shuffled, Timm. | Review fix: z_Cs 5.3, D 0.38 on EVAL against 0.8 / 0.30 (rule) and 22 / 0.63 (set). | **Falsifier of the "selected set" reading (C3b).** Positional spelling against line-start vocabulary. |
| 3 (#372) | **Reading order around drawings.** For lines cut once by a drawing, one-edit and exact-word coupling (the C11 instrument) between left and right segments: same line, same side of adjacent lines, crossed. | Line written across the drawing: same-line left-right coupling at least as high as same-side. Columns written separately: same-side above same-line. Runs unrelated: all at the page level. | Pos: prose laid on the Voynich layout row-wise and column-wise around the gaps. Neg: segments shuffled within page. | Lag-1 ratio 1.19 for the favoured pairing against 1.0 for the other. | **Falsifier of round 86's "run after run in line order".** Tells a restart from a different writing order. |
| 4 (#373) | **Squeeze with initial and final positional signs (83b).** Rates (q, p) and K fitted on FIT; unigram entropy and inventory added to the distance; source with adjacent-line coupling (accounts or inventories, length-matched). | Viable: one (q, p, K) matches F1, edge, h2, word length and unigram entropy within tolerance. Not viable: h2 or unigram entropy miss whenever edge matches. | Pos: planted K 9, q 0.5, p 0.75, same family, halves of one text matched on type/token before the split. Neg: shuffled Voynich; final-only. | Review check: edge 0.37 to 0.53 as q goes 0 to 0.5, h2 2.63 to 2.91 unrefitted. | Keeps or removes the squeeze leg of rank 2. |
| 5 (#374) | **A/B edges and cores with a calibrated ratio (84b).** Excess per bit of component entropy; edge inventory derived per the round-74 rule at 1, 2 and 3 glyphs; both-planted control must read BOTH. | Respelling: edges above cores per bit at every edge length. Tables: cores above edges at every length. | Pos: PC-E, PC-C, PC-B (must read EDGE, CORE, BOTH). Neg: A halves, B halves, Bede halves in block order. | Per-bit ratio 0.44 now; a pure respelling gives above 3. | What rounds 75 and 84 could not: respelling against separate tables. |
| 6 (#375) | **Capacity of the opener gallows as a number.** Entropy of the reliable label vector per opener (bits), against the bits a count of each candidate property needs; rank association only, on a quire-split held-out half. | A number: label entropy of at least 5 bits and a monotone link to one property on held-out. A small alphabet: under 3 bits, no link. | Pos: a simulated book whose openers encode paragraph length through the labels the codebook can actually produce. Neg: a fixed alphabet of 6 signs drawn at random. | 2 to 3 bits expected from 8 opener classes. | Tests the owner's number hypothesis without a digit mapping. Replaces 93b (a), (c). |
| 7 (#376) | **@165 as a variant of an ordinary final glyph.** Crop-level distance of each @165 trace to crops of m, l, r, y and to the composite; position test: does `cho` + final glyph predict the line's remaining words as other `cho-` words do. | Variant: within the crop-to-crop spread of one final glyph, and nearer than any composite. New sign: outside every glyph's spread. | Pos: a real m crop with a planted descender. Neg: the other single-example codes. | TI near 1 for a variant, above 2 for a distinct sign. | The plain alternative to the composite hypothesis. v101 gives @165 the code it gives the last glyph of `dam` on the same line. |
| 8 (#377) | **daiin as a terminator, corrected.** Gap regularity against a shuffle that keeps each token's line-position class; daiin ranked among 30 frequency-matched words on the same statistic; after-word start-likeness scored against paragraph-body sentence-like starts, not line starts. | Terminator: daiin in the lowest 10% of comparators on gap dispersion and after-words differ from comparators'. Not: mid-rank. | Pos: the planted period text of round 94. Neg: a planted line-edge-preferring word with no terminator role (must not fire). | Period control CV about 0.6 against 1.0 for random placement. | The owner's period hypothesis for daiin without the line-edge artefact. |
| 9 (#378) | **What carries the line coupling: sight or state?** C11 across the page boundary: last lines of a page against the first lines of the facing page, of the page after a turn, and of the conjugate leaf. | Copying from visible text: coupled across a facing opening, not across a turn. Writer state or session: coupled across a turn in writing order. Page-local process: neither. | Pos: gsc3 with a window that spans pages; drift simulation across pages. Neg: pages permuted within quire. | Ratio 1.19 against 1.0 at about 200 page junctions (power to be computed first). | Copy-and-vary against generator state against production drift for C11. |

Still open from earlier reviews: #294, #296, #297, #331 (round 89), #333 (round 90).

## 6. Fix list

No published report, script, results file or preregistration is changed. Fixes are corrected wording, addenda, rerun specs and reference scripts.

### Overstated rounds

| Round | Minimal fix | File |
|---|---|---|
| 88 (and 72) | Wording: "Line-start words carry a front unit s, d, t or y in about 40% of eligible lines (d, t, s before ch are written as the units dch, tch, sch). The published stem family did not count these or y, so its family ratios for ch- and edy-stems (0.07 to 0.34) and its 'set side' label are withdrawn. With the family corrected, EVAL stem conservation is z 5.3 and dispersion 0.38, between a spelling rule (0.8, 0.30) and a selected set (22, 0.63). Not layout (natural texts go to zero under length matching). Spelling rule against selected set: undecided." Rerun as 88b (test 2) into `results88b/`. | `review/fixes80/r88_family_carving.py`, `r88_family_carving_D.py`, `review/checks80/check88_y_prefix.py` |
| 83 | Drop "Grade. The family fails on these metrics." Wording: "A final-only positional sign cannot give both F1 and edge lock-in. An initial sign was not built; in a review check an initial sign in half of the words reaches edge 0.53 with F1 unchanged. The coupling miss is a property of the two source texts." | `review/checks80/check83_initial_sign.py` |

### Caveated rounds: corrected wording

| Round | Correction | File |
|---|---|---|
| 80 | "One-edit variants decay within about 3 lines; exact shared words are as high at lag 2 as at lag 1 (ratios 1.21, 1.25)." Replace "removes independent lines from rank 1" by "contradicts the round-47/53 implementation". | `review/checks80/check80_82.py` |
| 81 | README headline: "Spaces after final-class glyphs are ink gaps, not transcriber habit (criterion B); no clean two-mode space (criterion A mixed)." | `review/checks80/check81.py` |
| 84 | "Both components differ. With single-glyph edges the raw-bit ratio is 0.18; per bit of component entropy it is 0.44; with multi-glyph edges 1.98. Label: BOTH. Stands: not a respelling of ten edge glyphs." | `review/checks80/check84.py` |
| 86 | "Glyph dependence at 748 drawing gaps is at break level against page- and position-matched junctions (coupling family, all own gates passed). Not matched on gap width; dependence inside the line also falls with gap width. 'The unit is the run of writing' is a reading, not a result." Add a gap-width-matched reference (test 1). Split dch / tch / sch before the after-gap first-unit table. | `review/checks80/check86.py`, `explore_G_by_ink_gap.py` |
| 87 | Replace "R_left is not understood" by "the left-edge gap contains the final glyph's own width: wide against narrow final glyphs give OR 0.62 on it and 0.99 on the raw gap; within width strata m/g gives 1.65 and 1.85". | `review/checks80/check87_width.py` |
| 91 | State the label deviation in the Deviations section (it is in the Verdict only). | |

### Pending rounds: addenda to write before running

| Round | Addendum |
|---|---|
| 93b | Withdraw (a) year band and (c) step-by-one as unreachable under the codebook; say so. Report the reachable value set of each mapping. Build every positive control from labels the codebook can produce. Keep (b) rank order. Report the named case as "not representable" where it is. |
| 93d | Permute quadrants within opener form, or require slot independence (step 5a) before S1, S2, S5 can count. Add a negative control: a fixed alphabet of 6 composite signs drawn at random. It must not be flagged. |
| 93 (all) | Second labeller of another model family or a person on the 20% sample; until then report kappa as consistency. Primary labeller without the transcription, or run P6 to P8 on the blind subset as a sensitivity check. Split paragraphs by quire into two halves before labelling; a "candidate" must hold in both. State the total count: 209 comparisons in six Holm families. |
| 94 | E2: null that keeps each token's line-position class, and daiin ranked among frequency-matched comparators. E1: state that it tests "the next word looks like a line start", which is the hypothesis only if line starts are sentence starts. Split dch / tch / sch in slot1 and slot2. D1 to D3: add a three-way comparison with mid-line words. Say in advance that odaiin (2 of 741 paragraph ends) cannot support "paragraph end". |
| 90 | Add at least 10 real rings whose start is unambiguous by eye, as a real-image positive control; synthetic validation alone repeats round 78's weakness. |
| 44b | Review 1's third calibrator is still not added. Flag when it reports. |

### Shared items

| Item | Fix |
|---|---|
| Control pilot | Before a preregistration is merged, run the controls and the gates on them (controls are not blind data) and record the gate outcome in the prereg. Only Voynich numbers stay unseen. |
| Gates per family | A round with independent instrument families states a gate and a verdict per family (86 is the example). |
| Provenance of a run | Each results JSON records the commit hash of the prereg it ran under and wall-clock start and end. Controls and Voynich in separate commits. |
| Unit carving | Any statistic on a "first unit" or "prefix + stem" splits dch, tch, sch, pch, fch first, or shows both carvings. |
| Prefix set | Derived by rule from line-start / mid-line rate ratios on FIT, not listed by hand. |
| Ratios of information | Report per bit of component entropy next to raw bits; a both-planted control must read BOTH. |
| Method rules | Review 2's stop-rule item is followed in practice but is not in `README.md` "Method rules". Add it. |

## 7. Follow-through on review 2 (`review/REVIEW_69_79.md`, PR #334; applied by PR #335, commit `bd1df86`)

### Applied correctly

- README: a Review 2 grade on the rows for 49, 61d and 69 to 79; 72 relabelled to the preregistered class with the R erratum; 76 to partial; 75 label note; `README.md:112` now says "at or above".
- Board: rounds 61d, 69, 71, 75, 77, 78 entered; `many-to-one-t9-squeeze` G4 to partial; `carving-transcription-robustness` G2 to detectable; K42, K43, K44, K45 amended; K48 added; K45 given one definition; `convergence.md` rewritten around the source split.
- `data15/manifest15.json` is tracked.
- Eight of the ten proposed tests were preregistered and run within the day (#324 as 80 and 82, #325 as 86, #326 as 81, #327 as 88, #328 as 87, #329 as 84, #330 as 83, #332 as 85). #331 and #333 are preregistered (89, 90).
- Issues #288 to #293 and #295 are closed.

### Applied with an error, or not applied

| Item | State |
|---|---|
| Stop rule in the method rules | Not added to `README.md` "Method rules". Followed in every report. |
| `glyph-composition-bench-gallows` G2 | Still "untested" (`hypotheses/registry/glyph-composition-bench-gallows.yaml:22`); review 1 asked for blind. |
| Rerun specs into new results directories (65b, 66b, 38 block null, 47 contrast, 59, 62, 63, 55) | None run. |
| Prefix set rule ("s/d/t, not s/d/t/o/sh") | Round 88 kept s/d/t/o/sh for comparability. Review 2's rule was itself incomplete: it missed y and the carving. |
| Blind readers of another model family | Not done; round 93 plans two agent labellers again. |
| State the split in each report | Done in 83, 84, 88; not needed elsewhere. |
| 44b third calibrator | Not added. |
| Issues for completed proposals | #324 to #330, #332 open. |
| Board currency | Rounds 80 to 91 were entered in their own commits (good). `convergence.md` and the README work-in-progress list are stale (section 4). No constraint for C11 or C12. |

### Did rounds 80 to 91 avoid review 2's top five?

| Problem | In 80 to 91 |
|---|---|
| Verdict labels overriding a failed gate | **Avoided in reports and README.** Every row leads with the preregistered verdict. Residue: the 81 headline, 83's "Grade", registry wording for 84 and 88, and rank statements built on secondary readings. |
| Findings that do not separate the contenders | **Recurs.** 80 and 86 were built to separate ranks 1 and 2 and did not; C1's meaning is less settled than before (problem 4). |
| Controls and nulls in the wrong regime | **Recurs in new forms.** 83 (final-only family; control halves that differ), 84 PC-LE (two passages), 85 (page null under local dependence), 88 (spelling model that cannot reach R), 80 (generators not line-independent). All disclosed. Good examples: 81's planted-habit and degraded-print controls, 87's planted tails on real masks. |
| Results true by construction, undisclosed deviations | **Partly recurs.** 84's ratio, 88's set model and family, 83's split p. No undisclosed deviation was found; deviations are dated and listed in every report. |
| Stale board | **Mostly avoided.** Registry updated per round. `convergence.md`, work-in-progress and issue states are stale. |

## 8. The owner's live hypotheses, and whether the tests designed for them are sound

Stated in the preregistrations. Nothing below says a hypothesis is wrong; it says what the planned test can and cannot show.

### Paragraph-opener gallows as numbers or a count (round 93, addenda b to e; pending)

> [project hypothesis, see Research Questions in the ledger]

Sound: mappings fixed before any label; controls with label noise; nulls that keep hand and section clustering (within page, pages within quire); the main prereg permutes within opener form; "candidate, not certified" wording.

Not sound as written:

1. **Unreachable digits (93b).** Reachable values under M1: thousands 0, 1, 2; hundreds 0, 2, 9; tens 0, 1, 3, 4, 5, 7, 9; units 0, 1, 3, 5, 7, 9. That is 378 numbers. No reading can fall in 1300 to 1500, "1399" cannot be written, and two readings can differ by exactly 1 only in a few cases. Tests (a) and (c) are decided before any label exists; their positive controls pass because they are written in digits the codebook lacks.
2. **Fixed-inventory artefact (93d).** A small set of whole signs passes S5 and probably S1 against an independent-quadrant null. The verdict rule of 93d does not require slot independence first.
3. **Asymmetry.** Three hand-made mappings out of a very large space. A positive would be informative. A negative says only that these three mappings show nothing. The verdict text says "under the fixed mappings", and the board entry must too.
4. **Labellers** of one model family; the primary sees the transcription of the first line while labelling features that are then tested against word-based predictors (P6, P8).
5. **Multiplicity** across families (40 + 6 + 4 + 120 + 11 + 28).

The referent-free version of the owner's idea is test 6: how many bits do the opener shapes carry, and does any ordered property track them on held-out pages. Round 91 already gives one input: the opener's gallows class does not track the body's glyph profile (T1a z +1.8).

### daiin as a period, odaiin as a paragraph end (round 94; pending)

> [project hypothesis, see Research Questions in the ledger]

Sound: the key control is right (paragraph-final against line-final, since daiin-like words are enriched at every line end); a specificity control (PC-LINEEND must not fire); cross-fitted scores; a comparator matched on the -iin ending (E1c); strata and bifolium nulls; the limits section says odaiin has no power.

Not sound as written:

1. **E2** fires for any word with a line-edge preference (problem 5). It needs a position-preserving null and comparator words.
2. **E1** scores the word after daiin for "line-start-likeness". That is the hypothesis only if line starts are sentence starts. In this manuscript line-start forms are positional (C3), and they partly reappear after drawing gaps. A real terminator need not be followed by a line-start form. E1 can support, not refute.
3. **odaiin** is settled by the disclosed counts: 2 of 741 paragraph ends, 81% mid-line. The general form of the idea (a closing class beyond the line-final class) is what D1 and D2 test, and that is the right test.
4. **Carving**: slot1 and slot2 inherit `tch`, `pch`, `dch`.
5. **Known constraint to state in advance**: adjacent-word structure is weak everywhere (C10 ratio 0.971), so "sentence-like stretches" has little to work with; and daiin daiin doubles (11) put gaps of zero into E2.

### @165 as a merchant mark merged with a rotated 8 (PR #358; `exp/165-composite`, pending)

> [project hypothesis, see Research Questions in the ledger]

On PR #358:

- The foreign-stroke call is well supported: one connected component with the y above at a low threshold, collinear, stroke width 4.6 px against 3.8 for the glyph's own strokes, darkness 61 against 36 to 44. The f4r reference case and the audit of 41 single-crop glyphs are proportionate.
- The pair score on main tests "Hudd 93 alone resembles @165", which the owner did not propose. The note that says so (`results30/canon/PROVENANCE_165.md`) is on the unmerged branch. Until it is merged, `results30/canon/README.md:148`, `pair_165_hudd93.json` and `CHANGELOG.md:8` misstate where the idea came from. Merge the note on its own, ahead of the composite results.
- The four traces of the same glyph rank Hudd 93 at 58, 3, 29 and 45 of 488 (clean) and 87, 96, 115, 161 (fast-hand). The score is set by the tracing decision. No single-crop pair score should be quoted as evidence in either direction.

On the composite preregistration (`PREREG_composite_165.md`):

- Sound: declared exploratory; the search freedom (141,120 composites per mark) is given equally to all 488 marks, to 830 null letters, to 30 other Voynich glyphs in place of d, and to 22 other single-example targets; a planted positive control with a pass mark; a reading rule that needs both render modes.
- Weak points: (i) the target has one exemplar, traced three times while the comparison was known, and which strokes are its own is still open (stem and the `o` of line 12). Run the search on every candidate trace and require agreement. (ii) Null (c), "is @165 better reproduced than the other single-example glyphs", is the control that matters and is only "context" in the reading rule. Make it a condition. (iii) Even a pass is one glyph in 170,000 and cannot support a trade-book reading. A trade-book reading predicts where marks sit (entry heads, margins, next to quantities), and @165 sits at the end of an ordinary word (`cho` + @165) in a herbal paragraph.
- The plain alternative has not been tested: v101 gives @165 the same code as the final glyph of `dam` on the same line. Test 7 compares "variant of an ordinary final glyph with a long descender" with the composite on the same metric.

### Other pending designs, briefly

- **89 (section omnibus).** Sound. Power is measured before any Voynich pair; pairs that cannot reach the Holm threshold are named in advance. The vocabulary block is not independent of form (stated).
- **90 (ring starts).** The aligner is validated on synthetic rings only. Round 78 failed on real images, not on synthetic ones. Add real rings with an unambiguous start.
- **92 (rotated twins).** Sound. The rule was piloted on Latin only; every null script gets the same 144 transforms; crop-level confirmation is required. Masters of single-crop glyphs are fragile (PR #358 shows why); the prereg already labels them "candidate".
