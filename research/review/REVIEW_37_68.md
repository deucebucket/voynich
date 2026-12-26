# Independent review, rounds 37 to 68

Reviewed at origin/main `898ec8c` (2026-11-21), following `docs/review/FABLE_REVIEW_PROMPT.md`. Read-only on the research tree; spot reruns only (1 thread, niced). No published report, script or results file was edited. Everything here is in `review/`.

**Scope.** Rounds 37-45, 47, 48, 50-68, 61b. Round 56 is data only and was audited as a catalogue.

**Pending, not reviewed** (no results or report merged at the snapshot):
- 44b: prereg and scripts only. Design read; see Part B.
- 46: prereg and build scripts only.
- 49: prereg and `common49.py` only.
- 61c: prereg and a synthetic-only pilot. Design read; see Part D.
- 69: prereg merged in `d46f982`, after the snapshot.

**Where the detail is.** This file gives the verdicts, the main problems and the synthesis. Every problem with its file:line is in the six part files:

| Part | Rounds | File |
|---|---|---|
| A | 37, 47, 53, 54, 58 | `review/parts/PART_A_simulators_line_grammar_37_47_53_54_58.md` |
| B | 44, 50, 51, 52, 62, 63 (+44b prereg) | `review/parts/PART_B_text_statistics_44_50_51_52_62_63.md` |
| C | 38, 40, 42, 43, 48, 59 | `review/parts/PART_C_section_scribe_picture_38_40_42_43_48_59.md` |
| D | 41, 45, 55, 57, 61, 61b (+61c prereg) | `review/parts/PART_D_shapes_marks_41_45_55_57_61_61b.md` |
| E | 39, 56, 60, 64-68 | `review/parts/PART_E_pictures_39_56_60_64_65_66_67_68.md` |
| F | round-22 alignments, line boxes, corpus 10b, 15b battery, scoreboard | `review/parts/PART_F_foundations_scoreboard.md` |

**Overall.** No round is broken. The arithmetic is clean: every key number I reran reproduced. The reporting is unusually honest about failed controls. The faults are in three places: a shared scoring rule that carries no information, nulls that permute the wrong unit, and positive controls that pass in a regime the Voynich text is not in. Two shared instruments are broken as used (the "N of 23" count and tau 1.09 as a pass gate). The scoreboard has not been updated for 26 merged rounds and contradicts one of them.

No decipherment is claimed or implied anywhere below. Statements are numbers against controls.

## 1. Verdict table

Grades: sound / sound with caveats / verdict overstated / verdict understated / broken.

| Round | Grade | Reason | Spot check: reported vs reproduced |
|---|---|---|---|
| 37 | sound with caveats | Verdict follows. No family had a line mechanism, so "the line is where all fail" is by design. Count rule is uncalibrated (problem 1). | 17 fingerprint entries (h2 2.6074, M10 15, M11 17, M23 27.81): identical |
| 38 | sound with caveats | "Section effect only" stands. T1's p 0.004 assumes exchangeable pages; a contiguous-block null gives about 0.01-0.04, and 9 of 23 common units pass the same test. | 45.7 vs 23.9, p 0.0037 vs 45.7 vs 23.9, p 0.0045 |
| 39 | sound with caveats | Nulls reported as nulls. Verdict 5 is worded as a finding at p 0.09; a hand-picked rosette was added to the primary family test. | p 0.014 vs 0.0139 (0.036 without the rosette) |
| 40 | sound with caveats | Weak null, labelled weak; both power gates failed and are disclosed. | LCS 4, null 3.48, p 0.47 vs 4, 3.47, 0.46 |
| 41 | sound with caveats; README overstated | Flag+orb null has power 0.20; the preregistered 30% plant was not detected and was replaced post hoc. README says "not a coupling". | joint 5, null 5.8 ± 1.5 vs 5, 5.80, 1.52 |
| 42 | sound with caveats | "Underpowered" labels are right. The "one scribe per bifolium" result restates Currier language by bifolium. | 50/50, null 38.8 vs 50/50, 38.76 (language alone 46/46, null 36.0) |
| 43 | verdict understated (openers) | The control the report skipped goes the other way: paragraph lines start with `ot`/`ok` 191 times vs 402.7 expected; rings 47 vs 24.3. Rest sound. | 27/36 + 20/43 vs pooled 47/79, expected 24.3 |
| 44 | sound with caveats | "No language certified" follows. The Nahuatl positive control is void: source and target are the same text. | boundary F1 0.8771 vs 0.8771 |
| 45 | sound with caveats | "No match" follows; "farther" does not. The set test cannot detect a related alphabet (0 of 35 null scripts reach p < 0.05). | D 0.19 vs 0.1925; 6/83, 9/83 match |
| 47 | sound with caveats | "Not tied to space" holds only for the preregistered contrast (z -1.58); G vs all other lines gives z -2.36. Rule E has no reflow. | A1 z -1.58 vs -1.58; A5 1.087 vs 1.087 |
| 48 | sound with caveats | Mantel rightly uninformative. Picture metric "validated" on 4 pairs by an OR rule while the 28-link test fails. | R1 0 of 20 vs 0 of 20 |
| 50 | sound with caveats | Null is far from every threshold. The A1 thresholds were set from the control runs, so "all six pass their gates" is by construction. | rhyme 1.00/1.02/1.09 vs 0.98/1.03/1.09 |
| 51 | sound with caveats; headline 1 mildly overstated | Numbers exact. "Prefix + ordinary word" is not separated from "line-start vocabulary"; the shuffle gate failed (+2.04, disclosed). | PSTRIP z +9.0 vs +9.06; C1 0.0641 vs 0.0641 |
| 52 | sound | Positive control failed, Voynich not run, reported as such. | gate recomputed from run records: identical |
| 53 | sound with caveats | "Equal" is honest. Undisclosed EVAL leak in word material (12 becomes 10 without it) and an unreported ceiling. | Y1-Y7 reproduced; 12 vs 12 recounted |
| 54 | verdict overstated (mild) | "Improves" (13 vs 12) sits at the self-ceiling and ties shuffled Voynich. verbLat's 15 comes from seed variance. | 13/15/14 exact; 7/7/4 with seed sd removed |
| 55 | sound with caveats | Verdict follows. Ductus controls true by construction; f116v is one weak reference; the only "pass" (C6) uses decoys not matched for section. | M1 0.164/0.104/0.171 match; Fisher p 2.4e-6 match |
| 56 | sound with caveats (data) | Honest catalogue. Part tags are hypothesis-aware and adjacency was filled five ways; not measurements. | 1,058 entries, 475 tagged: match |
| 57 | sound with caveats; sub-test B overstated | Family tests careful. 57B negative control fails (2 of 10 random-letter queries at p < 0.003), verdict still says "weak support". | share 0.691, null 0.430 vs 0.6906, 0.4297 |
| 58 | sound with caveats | Raw-value trade-off is real. The joint-match gate is not passed by the Voynich control itself (`VOY_orig`, M5 z -7.4); not flagged. | AUC 0.990/0.987, F1 0.665: exact |
| 59 | sound with caveats | "Candidate, not certified" is right. Falls to family-wise 0.06 with page order as a covariate. | rho +0.317, 0.033 vs +0.317, 0.038 |
| 60 | sound with caveats | T1, T2, T4 uninformative; only T3 under the same-page null is a real null. | 25/31/9 of 171 pairs: exact |
| 61 | sound with caveats | "Not shown" is right. Untouched d crops match their own master only 60% of the time, so the 40% gate was close to unattainable; baseline not reported. | S_d 0.497/0.677, 16.6%: match |
| 61b | sound with caveats | "Not interpretable" honoured in the report, not in the README (Holm p printed). The models do not fit real gallows at all. | r_d 0.151/0.027, PC1 0.71: match |
| 62 | sound with caveats | Positive control has 3% standalone unit tokens; the Voynich class is 66% of tokens with signs fused into words. No power shown for that case. | 66.1%, d 18.5/22.3%, S -0.041 z -3.3: match |
| 63 | sound with caveats | Tests only a one-entry-per-line catalogue with a closed set of repeated end words. | m/g C1 0.176, C3 0.708: match |
| 64 | sound with caveats | Position nulls well controlled. "Sign properties: no link" is untestable: minimum attainable p 0.0079 against a 50-test Holm family. | chi-square 14.4 vs 14.43; rho -0.73 vs -0.731 |
| 65 | verdict overstated (item 4) | Ring-text o-initial "Holm 0.0014" permutes nine rings of one page as independent. With pages as units, rank p 0.148. | 0.62/0.36 vs 0.617/0.356 |
| 66 | verdict overstated (p-values) | Null permutes single figures; the unit is the pool. "Bluer downstream" p 0.0001 becomes 0.043. Direction of the verdict stands; chroma stays ≤ 0.0005. | F1-F4 exact |
| 67 | sound with caveats | Only A2 (chest) is an informative null. A1 and V1-V4 are uninformative by the prereg's own rule. | V1 0.0898/0.1227, z -3.78: exact |
| 68 | sound with caveats | Lexicon and circularity flags were fixed after seeing which IDs match. "Untestable with these ID lists" is the accurate label. | A2 p 0.0059 vs 0.00588 |
| 61c, 44b, 46, 49, 69 | pending | See scope. | n/a |

Shared instruments (graded in Part F):

| Instrument | Grade | Reason |
|---|---|---|
| Corpus 10b | sound | No version mixing in 37-68. Round 37 targets match a 10b recomputation to four places. |
| "N of 23" count | broken as a ranking | Real Voynich scores 13 of 23 against itself (reproduced with `review/fixes/rescore_ceiling_53_54_58.py`). |
| 15b ranking | sound with caveats | K15 survives: nearest language at 1.44. |
| tau 1.09 as a pass gate | broken | It is one outlier pair; 38% of different-language pairs fall within it. |
| Round-22 alignments, round-30 masters | sound with caveats | 90 pages only (66 herbal A hand 1); label purity 0.79. |
| Line boxes | sound with caveats | Same 90 pages; row-to-line identity validated by count only. |
| Scoreboard | logic sound, content stale | 26 merged rounds not entered; one direct contradiction. |

## 2. Top 5 problems by impact

### 1. The "N of 23 metrics" count carries no information (rounds 37, 47, 53, 54, 58)

- Rule: `scripts37/372_score.py:41-55`, reused at `scripts53/534_score.py:44-58,104-105`, `scripts54/543_score.py:49-51`, `scripts58/583_score.py:68-69`. A metric "reproduces" if |z| ≤ 2 with the simulator's seed sd in the denominator.
- The Voynich FIT half scored against the Voynich EVAL half reproduces 13 of 23 (20 of 34). No report states this. Published scores of 12 to 15 are at or above what the real text achieves.
- Noisy settings pass because their sd is large. With the seed sd removed: W_verbLat 15 becomes 7, LG_grille 12 becomes 8, I_learn 12 becomes 3.
- Within-page shuffled Voynich scores 13, the same as the selected simulators.
- The quire split (DEGNOST vs ABCFHIJMQ) is also a section split, which is why the ceiling is low (`scripts53/PREREG53_LINE_GRAMMAR.md:14`).
- Round 53 also leaks EVAL: `scripts53/sim53.py:74` draws word pools built on the whole corpus (`scripts37/sim37.py:40-75`), while `scripts53/REPORT53_LINE_GRAMMAR.md:121` says the fit is blind. Round 54 shows the cost (12 becomes 10).
- Impact: every "equal", "improves", "most held-out metrics" and family ranking is void. The per-metric findings (which mechanism can produce which raw value) stand.

### 2. Nulls permute the wrong unit (rounds 66, 65, 64, 38, 42)

- Round 66: `scripts66/664_tests.py:41-54` permutes figures within a page; figures in one pool share hop and water. Pool-level null sd is 0.205 against 0.082. The negative control (`:318-330`, `:370`) uses the same permutation and cannot catch it.
- Round 65: `scripts65/653_rings.py:40-53` treats nine rings of one page as independent. Three of 26 other pages match or exceed the rosette page, including f85r2 on the same foldout.
- Round 38: `scripts38/common38.py:220-259` permutes pages as exchangeable; pharma pages are two contiguous runs. `scripts38/REPORT38_WEIGHT_SIGN.md:60` says the null "is not too liberal"; round 42 says the opposite of the same null (`scripts42/REPORT42_SCRIBES.md:30,35`).
- Impact: three headline p-values (66 "opposite p 0.0001", 65 "Holm 0.0014", 38 "p 0.004") are too small by one to two orders of magnitude. No verdict direction changes.

### 3. Positive controls that are void, tautological, or in the wrong regime (rounds 44, 48, 50, 55, 57B, 62, 63)

- Round 44: target `nahuatl_guerrero_nt` (`scripts44/lm44.py:182`) and source `nahuatl_nt` (`:56`) share 20,822 of 21,540 word 5-grams. `scripts44/REPORT44_LM_TRANSFER.md:8,101` says "passes both positive controls cleanly".
- Round 48: `scripts48/481_picture.py:222-224` lets a 4-pair test override a failed 28-link test; the planted control (`scripts48/482_text_mantel.py:161-171`) is built from the same matrix.
- Round 62: control validated on standalone unit tokens at 3%; Voynich class is 66% of tokens (`scripts62/common62.py:36`).
- Round 63: simulated catalogue uses 4 fixed unit words (`scripts63/631_run.py:38-40`), exactly what the top features reward (`scripts63/lib63.py:104-124`); the Voynich m/g class has 333 types.
- Round 57B: negative control fails, verdict keeps "weak support".
- Round 55: `scripts55/553_verdict.py:39` keeps C2 informative although its metric fails on f116v itself.
- Impact: the nulls of 62 and 63 are narrower than their headlines. Round 44's rank variant has one clean control, not two.

### 4. The image foundation is narrow and noisy, and the f/p instrument has failed three times (rounds 45, 57B, 61, 61b, 61c)

- Every "Voynich glyph shape" is from 90 pages, 66 of them herbal A hand 1 (`results22/work/voynich_manifest.json`). No report says so.
- About one aligned crop in five carries the wrong label (`scripts22/REPORT22_GLYPH_FONT.md:67-68,78`). Of 24 `f` crops, none lands in an `f` class.
- The round-45 metric names an untouched d crop correctly 60% of the time and an o crop 33% (`results61/dist.npz`, crops stored at `scripts61/610_crops.py:196`). Rounds 45, 57B and 61 share it, so their agreement is not independent.
- Round 61b: median d-model cost is 0.76 on true d composites and 1.46 / 1.60 / 1.75 on real f / p / k. Real f/p are called d more often (74%) than planted d (71%).
- `README.md:69-70` still prints Holm p-values for tests the reports call not interpretable.
- 61c's P1 (`scripts61c/61c2_tests.py:99-107`) compares f/p with k/t, so a pass still could not credit a d.

### 5. The scoreboard is stale and contradicts the line-grammar rounds

- Only five registry files cite any round ≥ 37.
- `hypotheses/registry/line-initial-glyph-marker.yaml:25-30` is **rejected** (round 12, a global null-glyph test). Rounds 51 and 53 build on a positional line-start prefix. Direct contradiction.
- No K-code exists for any line-grammar finding, so none can constrain a contender.
- `verbose-cipher-naibbe` and `timm-schinner-generator` are G4-rejected on one published sample each while their own verdicts say the family is untested.
- K40 cites the registry file as its own evidence (`hypotheses/constraints/k40-ckh-pharma.yaml`).
- `ckh-pound-lead` still says "not yet measured" (round 38 is done).
- Round 37's M24 calls tau "the same-language threshold" (`scripts37/PREREG37_SIMULATORS.md:95`). It is the Greek NT / Herodotus pair alone (`scripts15b/153b_rank.py:48-49`); the other two pairs are 0.39. Voynich's own-half distance is 0.12.
- Risk for the catch-up: rounds 40, 42, 48, 52, 60, 61, 61b, 66 (preregistered direction), 67 A1 and 68 must be entered as **blind**, not rejected.

## 3. Synthesis

### Line grammar

| Finding | Status | Evidence |
|---|---|---|
| Closed lines: no glyph-level dependence across the line break | **Robust** | Round 51 C1 at null across the break (reproduced). Equal-power control in this review: breaks z +0.1 (n 3,283), interior junctions z +34. With features the edge rules do not touch: interior +11.7, break -0.3. Holds on the EVAL half (0.0 vs +18). |
| Line-start depletion of bare stems | **Robust as a distribution** | aiin 0 at line start vs 39 expected. Transfers across the quire split (Y3 0.19-0.21). |
| "Prefix added to an ordinary word" | **Fragile** | Conservation holds for ar (97 vs 97) and shedy (53 vs 53.5), fails for aiin-words (253 vs 166) and chedy (21 vs 81). Round 51's own B4 says a fixed vocabulary reproduces M11 and prefixing does not. |
| First-glyph alternation between adjacent lines | **Robust in size, post hoc in origin** | z -11; both halves (Y6 0.48-0.52). Strongest in Currier A / hand 1, the opposite section profile to the prefix effect. |
| Line-end m/g class | **Robust as a class** | 17.6% of lines end in m/g; 70.8% of m/g tokens are line-final; 333 types. |
| "Line-end marker is not tied to space" | **Fragile** | z -1.58 or -2.36 by contrast; 90 herbal pages; rate varies 0.04 to 0.33 by section x Currier. |
| Line-first words are longer | **Artefact of word wrap** | 1.087, z +11; a plain wrapping scribe gives 1.26, a printed herbal 1.20. |

"Closed" means no glyph-level continuation. It does not mean independent lines: round 51 C3 (copy z +2.2), round 3's vertical one-edit enrichment and round 19's cross-line repeat depletion all show lines know about their neighbours.

Rounds 53-54 pool the prefix effect (Currier B, hands 2-3) and the alternation effect (Currier A, hand 1) into one "line grammar". They are two effects with opposite section profiles.

### Twins

- qo/o and ch/sh pair shares (0.54, 0.25) are not produced by any mechanism unless calibrated to them. Robust.
- No copy direction and weak clustering (1.16, same as identical repeats 1.17). This speaks against self-citation with mutation. One caveat: every "Timm does not do X" result uses one generator implementation.
- Twin rate is lower at both line edges (z -8). A position effect again.

### Word-break predictability

- The strongest quantitative fact in the range, and stronger than reported. Boundary F1 is 0.89 at order 5 (round 44) and **0.86 from the previous glyph alone**, against 0.00 for Dante and 0.26 for Bede at the same base rate (spot rerun, fold 0).
- A local model trained on FIT quires predicts EVAL breaks at AUC 0.987 (round 58, reproduced).
- Spaces are close to a deterministic function of the neighbouring glyphs. Word ends are marked by a small glyph class.
- Consequence for method: nulls that permute whole words are fair; nulls that permute glyphs are not.

### Section and scribe effects

- Section differences inside one scribe are as large as differences between scribes (round 42: ckh share 0.65 vs 0.29 inside hand 1). Nothing in 37-68 certifies a scribe habit.
- The ckh excess on pharma pages is real and non-specific: a ckh-for-cth trade with the bench total flat, one of many unit shifts.
- Pooled "Voynich" numbers in the line-grammar rounds average over at least two regimes.
- "One scribe per bifolium" is not new.

### Script shapes

- No tested sign system is closer to the Voynich glyph set than letters of unrelated scripts (round 45). Weak statement: the test detects only near-identical inventories.
- The page is pen-written with an ordinary right-hand axis (133-134 degrees on all pages tested) and is not mirrored (rounds 55, 16b). Robust.
- Anything about f/p containing a d is unmeasured. The subgroup direction (flat bar vs hook) reverses between 61 and 61b.

### Pictures

- No picture round produced a certified positive for any content reading. The informative nulls are few: 60-T3, 64 position runs, 65 label sharing along connectors, 67 chest, 48 R1 (label of a copied plant on the matched herbal page, 0 of 20).
- Bath water chroma falls down the page on 13 of 16 pages. It is page height, not the pipe network. Robust at pool level.
- Zodiac tub/clothing convention steps between Taurus and Gemini; position within the wheel carries nothing detectable.
- Ring openers are label-like (`ot`/`ok` 47 of 79 vs 24.3 expected) and the opposite of paragraph line starts (191 vs 402.7). New from this review; not certifiable until ring start points are checked on the images.
- Every "blind second reader" is an agent session of the same model family. High kappa is consistency, not validity.

### Contradictions between rounds

| A | B | Which is right |
|---|---|---|
| Round 38: page-permutation null "is not too liberal" | Round 42: Timm passes it | Round 42 |
| Round 51 v1: prefix + ordinary word | Round 51 B4: only a fixed vocabulary reproduces M11 | Open; test 2 below |
| Round 53: "12 of 23 held-out" | Round 54 `W_grilleF_G53`: 10 without the leak | Round 54 |
| Round 54: verbose cipher reproduces doubling | Round 58: doubling depends on repeated passages | Round 58 |
| Round 47: one fixed positional end marker | Rounds 53/54: marker rate does not transfer between sections | Both; the one-rule summary is wrong |
| Round 24b: bath water "uninformative" | Round 66: "not supported, runs the other way" | Neither as worded: duller with height holds; "bluer downstream" is weak |
| Round 65: o excess "coincides with a different hand" | Corpus metadata: 62 of 72 other rings are hand 4 | Metadata |
| Board: line-initial-glyph-marker rejected | Rounds 51/53 | Rounds 51/53 |

### The four foundations asked about

- **Round-22 alignments:** fine as a drawing tool. As a measurement base they are 90 mostly herbal-A pages with 0.79 label purity, and masters are regularised twice (`tools/glyphs/eva_canon.py:317`). The clipped-glyph fix (PR #254) is merged; round 45 ran before it but on v1 glyphs, so it is unaffected.
- **Line boxes:** only round 47 A1 uses them. Right edge is the 90th percentile of ink extent (`scripts47/471_lineend.py:42-70`), which plant drawings confound.
- **Corpus 10b:** sound. All text rounds use it. Rounds 43 and 65 read `data/eva_words.jsonl` (round-1 source) instead and should be rebuilt on 10b.
- **15b battery:** K15 is a strong negative and survives. tau is not a pass gate. The battery is blind to line position (F8 dropped), so M24 cannot credit or penalise a line grammar. `data15/manifest15.json` is untracked, so `153b_rank.py` fails on a clean checkout.

## 4. Re-ranked board

Ranked on certified results only. A result counts as certified if its controls passed, its null uses the right unit, and it does not rest on the "N of 23" count or on tau as a pass gate.

### Certified constraints any contender must meet

| # | Constraint | Source |
|---|---|---|
| C1 | No glyph-level dependence across the line break; strong dependence inside the line | 51, this review |
| C2 | Word ends marked by a small glyph class; previous glyph alone gives boundary F1 0.86 | 44, 58, this review |
| C3 | Bare common stems depleted at line start; first glyphs of adjacent lines alternate | 51, 53 |
| C4 | Open line-final m/g class (333 types), rate varying fourfold by section | 47, 54, 63 |
| C5 | h2 about 2.6 together with mean word length about 4.1 units and type/token 0.25 | 37, 54, 58 (raw values) |
| C6 | Twin pair shares 0.54 / 0.25 with a positional qo/o asymmetry; no copy direction | 37, 51, 54 |
| C7 | Nearest of 41 language corpora at 1.44, farther than 34 of 35 languages are from another language | 15b |
| C8 | Section effect at least as large as scribe effect | 38, 42 |
| C9 | Labels and ring openers have their own word shape | 18, 43 |

### Ranking of the surviving explanatory families

| Rank | Family (board entries) | Meets | Fails | Untested prediction |
|---|---|---|---|---|
| 1 | Line-composed slot or table generator (`rugg-table-grille` plus a line grammar) | C1, C2, C3, C4 by construction; word shape | C5 (h2 3.0-3.1); C6 asymmetry at a third of Voynich's | Zero carry-over across the break for every interior feature in every section (test 1). Line-start family totals need not conserve (test 2). |
| 2 | Verbose or squeezed encoding of running text with line-edge rules (`verbose-cipher-naibbe`, `many-to-one-t9-squeeze`) | C5 in part (only source reaching h2 2.70, hapax, Zipf) | Word length 8-11 units; C2 unless the table has terminal groups; C1 so far (interior carry-over -0.3 where running text predicts +5 to +10, exploratory) | Carry-over reappears after edge stripping (test 1). One-glyph boundary F1 near its plaintext's unless groups are position-specific (test 4). |
| 3 | Abbreviation shorthand (`latin-scribal-abbreviation`) | C6 asymmetry (from the source text) | C5; C7; C1 so far | A room gradient for line-end forms, strongest where lines are tight (test 3). Carry-over across breaks. |
| 4 | Copy-and-vary generator (`timm-schinner-generator`, `local-copy-near-repeats`) | Near-repeat density | C6 (twins have no direction, cluster no more than identical repeats); C1 for a multi-line copier | Vertical copy sources concentrated within the line or page; tested with one implementation only |

The gap between ranks 1 and 2 rests on one exploratory spot check (C1 with edge-stripped features). Test 1 is the preregistered version and can reverse the order.

### Rejected in 37-68 with passing controls (narrow scope stated)

- `ckh-pound-lead`: section effect only (38).
- `verse-chant-refrain`: no exact-word verse or refrain signature (50).
- `embedded-quantities-numerals`, d / gallows denominations: not as standalone unit words (62); fused signs untested.
- `glossary-label-list` as a one-entry-per-line catalogue with closed end words (63); paragraph-level entries untested.
- `traced-press-copy-rtl-original`: not mirrored, ductus like direct writing (55); C6 unexplained.
- `selective-taboo-concealment`: chest arm only (67 A2).

### Blind: must not be entered as rejected

40 (margin sequences), 42 (scribe habits, seriation), 48 (text about picture, Mantel arm), 52 (punctuation, tone tags), 60 (held pairs T1/T2/T4), 61 and 61b (f/p as d), 64 T5 (sign properties), 66 (greener/darker downstream), 67 A1 and V1-V4, 68 (name puns), 44 (closest language), 41 (flag+orb coupling).

### Board edits required

- Reopen `line-initial-glyph-marker` as G4 partial; narrow K14 for it.
- `verbose-cipher-naibbe`, `timm-schinner-generator`: G4 rejected becomes G4 partial.
- Add K-codes for C1, C2, C3 after test 1 and test 2 report. Write one definition of the line-end class first (K05 says "-m, -y, -ly", round 37 scores one unit, round 47 says "-m/-g").
- Replace the M24 pass rule by a multiple of Voynich's own-half distance; keep tau as a reference line.
- Fix K40's circular citation; update `ckh-pound-lead`.
- Full table of stale entries: Part F, section 5.

## 5. New tests

All use existing data. Each needs a prereg before any Voynich number. Tests 1, 2 and 3 can falsify the strongest current finding (the line grammar: closed lines, line-start prefix, positional line-end marker).

| # | Test | Prediction | Positive / negative control | Expected effect | Discriminates |
|---|---|---|---|---|---|
| 1 (#288) | Edge-stripped carry-over across the line break, per section x Currier cell, section-stratified split | Line-composed text: zero dependence for interior features (penultimate unit, second unit, stripped stem, word identity). Running text with edge rewrite: dependence returns | Pos: Bede/Dante on the skeleton with round-53 line-start and line-end rules applied on top (dependence must reappear after stripping). Neg: shuffled Voynich | Running text: z +5 to +10 at n 3,283 (interior is +9 to +12). Spot check: -0.3, +0.2 | Rank 1 vs ranks 2, 3. **Falsifier of "closed lines"** |
| 2 (#289) | Conservation at the line start | Added prefix: count(X) + count(u+X) at line start equals the mid-line expectation, stem by stem. Line-start vocabulary: family totals depart | Pos: round-51 SIGN scribe (must conserve). Neg: LEX-real, a lexicon of real s-/d-/t-initial types (must not) | Prefixing: ratio 1.00, sd about 0.08 per stem. Exploratory spread: 0.26 to 2.5 | Operation vs vocabulary. **Falsifier of "prefix + ordinary word"**. Prereg on FIT, score on EVAL |
| 3 (#290) | Room gradient for line-final m/g with a reflowing scribe | Space-driven: P(m/g) rises as remaining room falls, within section x Currier x hand. Positional marker: flat | Pos: reflowing S+ scribe. Neg: positional-marker simulator | OR 1.3-1.6 per third of room; pooled G vs all others reaches about 80% power at OR 1.5 | Abbreviation vs generator. **Falsifier of round 47's headline** |
| 4 (#291) | One-glyph word-boundary signal across contenders | Voynich F1 0.86 from the previous glyph. Slot/grille near 1; languages and letter ciphers below 0.3; verbose cipher high only with position-specific groups | Pos: pinyin (0.99), a text with a planted terminal class. Neg: Dante 0.00, Bede 0.26, noise | Gap above 0.5 F1 | Every contender; cheapest test here (round 44 code) |
| 5 (#292) | Is curved or isolated layout the o-rich register? Within-page ring vs paragraph text, with ring start points taken from the images | Layout-driven: ring and label starts o-initial +0.15 to +0.25 above the same page's other text, at a start chosen by a rotation-invariant rule (largest gap). Transcriber artefact: excess vanishes | Pos: Bede page with a planted 0.2 o-prefix on "ring" lines. Neg: random ring rotation; paragraph-vs-paragraph split | 47/79 vs 24 now; falls to about 24 if artefact | Label word class (lexical) vs positional rule; ties C9 to C3 |
| 6 (#293) | Bifolium-block null for section differences, every unit and word class | Content differs by section: many units survive a block null. Drift along writing order: few do | Pos: 30% unit swap planted on pharma bifolia. Neg: Timm on the true skeleton must not pass | 9 of 23 units pass today; a fair null should leave 2 to 4 | Content-bearing text vs self-copying generator; replaces the liberal null of 38/42 |
| 7 (#294) | Bath paint: painting campaign or content? Pool hue and chroma by bifolium | Campaign: pools on conjoint leaves alike (ICC ≥ 0.4). Content: about 0 once hops are matched | Pos: per-bifolium hue offset of 1 sd through the round-66 renderer. Neg: bifolium labels permuted within quire | ICC 0.4 vs 0 | Painting order vs `bath-water-downstream-dirtier` and round 69's groups; can falsify the surviving chroma finding |
| 8 (#295) | Does the zodiac text step where the drawing convention steps (Taurus / Gemini)? | Production phase: o-initial rate, label length, opener share shift at that boundary. Content: drawing changes, text does not | Pos: planted 0.15 shift at a random boundary. Neg: labels shuffled across panels | 0.10 to 0.20 in o-initial share | Production effects vs picture-content readings |
| 9 (#296) | Gallows as additive strokes: registered difference images per hand | Additive: p minus f registers onto t minus k (IoU ≥ 0.5) and ink length orders k < t, f < p in every hand | Pos: Cistercian numerals, Hudd same-person pairs at distance 1. Neg: random letter pairs of matched ink length | IoU ≥ 0.5 vs ≤ 0.2 | Composition contenders vs four unrelated shapes; avoids the failed d-template instrument |
| 10 (#297) | Pharma label to herbal page at glyph-fragment level | Labels are altered names: longest 4+ unit n-gram of the label enriched on the matched herbal page | Pos: *Cruydeboeck* plant-name stems with inflection changed. Neg: permuted links | 4 to 6 of 20 links vs about 1.5 | Labels as names vs a separate word class |

Longer specifications for each are in the part files (A section 5, B section 5, C section 5, D section 5, E section 5).

## 6. Fix list

No published report, script or results file is changed. Fixes are corrected rules, rerun specs into new results files, and reference scripts in `review/fixes/`.

### Overstated rounds

| Round | Minimal fix | File |
|---|---|---|
| 54 (and 53, 58, wording of 37, 47) | Report every count beside the Voynich self-ceiling and the shuffled-Voynich count. Score with sd_V only, or an equivalence test with a stated margin per metric. Rank by distance, not count. No "improves/equal" below the seed-to-seed sd of the count. | `review/fixes/rescore_ceiling_53_54_58.py` (reads published `scores.json`, writes nothing) |
| 53 | Corrected statement: "12 with full-corpus word material, 10 with FIT-only material". Add a split stratified within section x Currier x hand; keep the quire split as the harder transfer test. | Part A |
| 65 item 4 | Unit is the page. Report the rank of the rosette page among 27 pages. Drop "Holm 0.0014" and the hand explanation. Rebuild on corpus 10b. Into `results65b/`. | `review/fixes/r65_page_level.py` |
| 66 p-values | Permute at pool level for F1-F4, P1-P4 and the negative control; plant the positive control with per-pool noise. Into `results66b/`. Wording: "duller downstream holds at pool level and is explained by height; bluer/lighter is a weak exploratory trend (p about 0.02-0.04)". | `review/fixes/r66_pool_cluster_null.py` |
| 57 sub-test B | A query-specific claim needs the statistic to exceed that of ≥ 95% of null-letter queries (200 draws). README wording. | `review/patches/round41_57_readme_wording.patch` |
| 41 (README) | "No coupling seen, but the test is underpowered (power 0.20)". | same patch |
| 51 headline 1 | "Line-initial enriched types are one unit longer than common mid-line words and the bare forms are depleted; prefix and vocabulary readings are not separated." Then test 2. | Part B |

### Understated round

| Round | Minimal fix | File |
|---|---|---|
| 43 openers | Add the line-initial control and the pooled test. State: "ring openers are label-like, opposite to paragraph line starts, pending an image check of ring start points". Rebuild on 10b. | `review/fixes/round43_opener_line_initial_control.py` |

### Caveated rounds: corrected rules

| Round | Corrected rule or rerun | File |
|---|---|---|
| 38 | T1 passes only if it passes a contiguous-block or bifolium null; report how many units pass the same test. | `review/fixes/round38_t1_block_null.py` |
| 42 | Report the bifolium test for Currier language beside hand. | `review/fixes/round42_bifolium_language_vs_hand.py` |
| 44 | "One clean positive control passes; the Nahuatl control is void." Add the order-2 boundary F1 table as a new results file. | Part B |
| 44b (before it reports) | Add a third calibrator (order-2 glyph-Markov resample of Voynich words). State that the Timm-calibrated advantage equals the raw one when Timm gains are about 0. | Part B |
| 47 | "No space effect of OR ≥ 2; G vs all other lines z -2.4, weak effect indicated, not certified." Replace rule E by a reflowing scribe. | `review/fixes/r47_a1_contrast_sensitivity.py` |
| 48 | Identity validation needs V1, or V2 with ≥ 10 pairs. Drop the Mantel bullet from the H-independent summary. | Part C |
| 50 | "The six A1 rules were set from the control runs." Add a refrain control with one-glyph variation. | Part B |
| 55 | C2 leaves the Holm family. C6 rerun with same-section decoys ≥ 3 folios away, unflipped facing page, one host per opening. | Part D |
| 58 | The joint match must first be passed by a Voynich control; until then quote raw values only. | Part A |
| 59 | Rerun A1 with 100,000 permutations and bound page order as a covariate before the roots link is quoted. | `review/fixes/round59_roots_m7_serial_check.py` |
| 61 | Report the untouched-crop baseline (d 60%, o 33%). T3 is "d and f/p do not alternate in word frames", not a test of the composite reading. | Part D |
| 61b / 61c | Add absolute fit before reading P1. If 61c's controls fail, stop this instrument. Remove raw Holm p of uninterpretable tests from `README.md:69-70`. | `review/fixes/abs_fit_61b.py` |
| 62 | Scope: "not supported for standalone unit words; fused signs untested". Rerun Culpeper with unit signs attached as pseudo-letters and diluted to 20 / 40 / 66% of tokens. | Part B |
| 63 | Scope: "no one-entry-per-line catalogue with a closed set of end words". Add an open value class control and a paragraph-unit version. | Part B |
| 64 | T5: "untestable under the 50-test family", or its own 12-test family with a planted control. | Part E |
| 39 | Verdict 5: "not shown (p 0.09)". Family test quoted as 0.014 to 0.036. Fix the f70v1/f70v2 panel names downstream. | Part E |
| 68 | Status "untestable with the existing ID lists". | Part E |
| 60, 67 | Carry forward as uninformative (60 T1/T2/T4; 67 A1, V1-V4) and informative null (60 T3; 67 A2). | Part E |

### Shared instruments

| Item | Fix | File |
|---|---|---|
| tau | Report the three pair values. M24 pass rule becomes a multiple of Voynich's own-half distance. Commit `data15/manifest15.json`. | `review/checks/tau_check.py` |
| Corpus version | Rounds 43 and 65 to corpus 10b. | `review/checks/corpus_version_metrics.py` |
| Image rounds | State the 90-page coverage and 0.79 label purity in every crop-based report. Audit crop labels for f/p by eye before any further shape test. | Part F |
| Round 37 nulls | `N_SHUF = 10` and `nseeds=2` (`scripts37/common37.py:35,107-108`) are below the 30-seed house rule. | Part F |
| Scoreboard | Registry edits per section 4 and Part F section 5; regenerate. | Part F |

### Patches and scripts in this branch

- `review/patches/round41_57_readme_wording.patch`: README rows 41 and 57. Applies with `git apply --check` on `898ec8c`. Not applied; the coordinator decides.
- `review/fixes/*.py`: reference implementations. New files only; none writes into `resultsN/`.
- `review/checks/`: the spot-rerun scripts behind the verdict table.
