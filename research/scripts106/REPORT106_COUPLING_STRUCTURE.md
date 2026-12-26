# Round 106: coupling structure, five discriminating tests from Gemini's second look

Preregistered in `scripts106/PREREG106_COUPLING_STRUCTURE.md` (PR #427) and its addendum A (PR #428), both merged before any round-106 statistic was computed. Code: `scripts106/` (`common106.py`, `1061_t1_reset.py`, `1062_t2_within_hand.py`, `1063_t3_wrapped_verse.py`, `1064_t4_wrap.py`, `1065_t5_keys.py`, `1066_t4_mapping_check.py`, `1069_verdict.py`). Results: `results106/` (`t1_reset.json`, `t2_within_hand.json`, `t3_wrapped_verse.json`, `t4_wrap.json`, `t4_mapping_check.json`, `t5_keys.json`, `verdict.json`, `tables.md`, run logs). CPU only, at most 2 processes, `nice -n 10`; every test ran in under 5 minutes.

**Source of the tests:** Gemini's second-look review (`var/review_in/gemini_second_look_2026-11-22.pdf`), Section 5 tests #6, #4, #7, #3 and #8, run here as T1-T5 with Gemini's predictions, controls, expected effects and falsifiers. Section 4 ranks two families as tied on the certified constraints: Rank 1, a line-composed slot/table generator with neighbour coupling, and Rank 2, line-bounded entry or prose text under a structured encoding with positional edge rules. Section 8 asks for tests that separate them.

No decipherment is claimed and no meanings are assigned. "Entry", "verse", "wrap" and "key" name statistical profiles and generator families.

## Verdicts

| test (Gemini #) | gate | result vs Gemini's prediction / falsifier | family |
|---|---|---|---|
| T1 (#6) paragraph reset | **failed** (instrument not certified) | Voynich (R82, cited, not rerun): across/within excess ratio 1.25, no drop. Real entry lists on the 10b skeleton reset in the point estimate (Culpeper -0.76, herbals 0.55) but reach only PARDROP z +2.0 / +0.7, so at 535 across-pairs R82's instrument cannot certify a "no drop" | descriptive lean to Rank 1/4: Voynich keeps significant coupling across breaks (across z +4.2), every entry/prose positive stays at z <= 2.0 |
| T2 (#4) within-hand core vs edge | passed | **Gemini's falsifier met.** D74: CORE in both hands (R 0.13, 0.08). D74x: hand 1 herbal A vs pharma A EDGE (R 3.41), hand 3 herbal B vs stars B BOTH (R 1.84) | does not separate Rank 1 and Rank 2; removes hand as the source of the section effect; core/edge attribution is a carving choice |
| T3 (#7) layout-broken verse | **failed** (prose under W2 is LAG-STRUCTURED) | On the certified layout W1 (verse poured on the Voynich line skeleton) every verse text loses its period: max periodic z 1.1-2.3 against 22-85 unwrapped. Preregistered label "partially blind" because W2 left Dante partly aligned | R80's verse elimination is blind to verse laid out like Voynich's lines; layout-broken verse is reopened within Rank 2 |
| T4 (#3) wrap falsifier | passed | **Gemini's falsifier met: rho_w -0.057** (image, 1,028 pairs, 90 pages; CI -0.18 to +0.09) while every wrap control gives +0.36 to +0.45. Unchanged after the round-46 mapping fix (-0.067) and on the text measure over 207 pages (-0.045, 3,337 pairs) | against running text with word wrap; does not separate Rank 1 from line-bounded Rank 2 (both predict no wrap) |
| T5 (#8) page/bifolium keys | **failed** (Timm exceeds most keyed ciphers) | R91 T3b/ISO are **blind** to bifolium and section keys (T3b 1.00-1.02 on all 10 keyed corpora). BIF-RAJ detects every key (z 14-1054), but the Timm copy generator scores higher than most keys (scope B ratio 37.3), so "above the negative range" cannot certify a key. Voynich scope B 8.19 (z +87): above plain texts (<= 2.23), below every bifolium-keyed cipher (10.7-60.3) and Timm | not decided; R91's "no key" does not reach page- or bifolium-level keys |

## T1 (Gemini #6): paragraph-boundary reset, positive control for R82

Gemini: "Under entry-based text (Rank 2/3), lag-1 interior ED1/LEX coupling drops sharply across paragraph breaks"; falsified if "Across-paragraph ED1 coupling equals within-paragraph coupling (ratio >= 0.90)".

**R82 already ran this test** on corpus 10b with the same measures and null (coordinator note; `docs/review/GEMINI2_RESPONSE.md`). Following addendum A, Voynich was not rerun. R82 (`results82/measures.json`): ED1 within z +12.1, across z +4.2, excess (obs/null - 1) 0.19 within and 0.24 across, excess ratio 1.25 (NO RESET by the rule). R82's gate G4 failed because its real-paragraph controls had no within-paragraph ED1 coupling. T1 runs R82's unchanged `common82.measure` on the controls R82 lacked.

| text (3,388 within / 535 across pairs unless noted) | ED1 within z | across z | excess ratio | dz | PARDROP z | label | LEX excess ratio, PARDROP z |
|---|---|---|---|---|---|---|---|
| P4 Culpeper entries on skeleton | +3.8 | -0.9 | -0.76 | +4.7 | +2.0 | PARTIAL | 0.14, +2.5 |
| P5 herbal entries (1552, 1694) on skeleton | +5.7 | +0.9 | 0.55 | +4.8 | +0.7 | PARTIAL | 0.31, +2.6 |
| P6 Pliny paragraphs on skeleton | +4.7 | +2.0 | 1.31 | +2.7 | -0.4 | NO RESET | -0.51, +3.6 |
| P1 Culpeper own layout (16 across pairs) | +3.9 | -0.3 | -0.67 | +4.2 | +0.7 | PARTIAL | -1.53, +0.8 |
| N1 Culpeper concatenated on skeleton | +2.5 | +1.9 | 1.91 | +0.7 | -0.9 | NO COUPLING | 1.04, -0.2 |
| N2 Bede continuous on skeleton | +3.1 | +1.1 | 1.15 | +2.0 | -0.1 | NO RESET | 1.09, -0.2 |
| N3 DRIFT (page random walk) | +36.3 | +16.7 | 1.47 | +19.6 | -5.2 | NO RESET | 1.07, -1.9 |
| **Voynich (R82)** | **+12.1** | **+4.2** | **1.25** | **+7.9** | **-0.8** | **NO RESET** | 0.90, +0.2 |

- **Gate failed** (0 of 3 skeleton positives RESET; N1 has too little ED1 coupling to classify). The entries do reset in the point estimates (ED1 ratio -0.76 and 0.55; LEX 0.14 and 0.31 with PARDROP z +2.5 / +2.6), but at 535 across-pairs a true reset gives ED1 PARDROP z of only +0.7 to +2.0. R82's Voynich "no drop" (PARDROP z -0.8) is therefore not a powered rejection of a reset, and stays descriptive.
- **Gemini's dz criterion is confounded by pair counts.** Voynich has dz +7.9, and DRIFT, which copies across breaks by construction, has dz +19.6: dz grows with within-paragraph coupling because within pairs are six times as many. The excess ratio carries the question.
- **What the controls do show:** in every entry and prose positive the across-break coupling stays at z <= +2.0 (ED1), while Voynich keeps ED1 z +4.2 across breaks with an excess at least as large as within. Descriptively Voynich behaves like the continuous texts (N2, N3), not like entries laid on the same skeleton. Prose paragraphs (P6, Pliny) reset on LEX but not on ED1, so they are a weak positive.
- Family: a reset would have favoured Rank 2/3. The descriptive pattern favours coupling that ignores paragraph breaks (Rank 1 with a coupling rule, or Rank 4), not certified.

## T2 (Gemini #4): within-hand cross-section core vs edge (R84b)

Gemini: "Core/edge ratio R < 0.5 within Hand 1 and Hand 3 under both carvings"; falsified if "R reverses under D74x or vanishes within Hand 1 / Hand 3".

| carving | pair | label | R | z IF | z C | pages X/Y | tokens X/Y |
|---|---|---|---|---|---|---|---|
| D74 | H1 herbal A vs pharma A | CORE | 0.13 | +3.2 | +5.4 | 95/16 | 8,029/2,339 |
| D74 | H3 herbal B vs stars B | CORE | 0.08 | +4.6 | +12.7 | 6/22 | 535/10,429 |
| D74 | ref pooled A vs B | CORE | 0.18 | +57.7 | +47.2 | 114/83 | 11,336/23,184 |
| D74 | ref herbal A vs herbal B | CORE | 0.21 | +21.4 | +25.4 | 95/32 | 8,029/3,476 |
| D74x | **H1 herbal A vs pharma A** | **EDGE** | **3.41** | +9.0 | +3.2 | 95/16 | |
| D74x | **H3 herbal B vs stars B** | **BOTH** | **1.84** | +11.0 | +8.9 | 6/22 | |
| D74x | ref pooled A vs B | BOTH | 1.95 | +67.7 | +45.2 | | |
| D74x | ref herbal A vs herbal B | BOTH | 2.84 | +30.9 | +15.5 | | |

Controls (both carvings): multi-table generator PC-C (core tables differ) CORE (R 0.00), PC-E (edge tables differ) EDGE (R inf); within-section random page splits NONE in 10/10 for both hands; Culpeper simples vs compounds CORE with 1-letter edges (R 0.01) and BOTH with 3-letter edges (R 0.74). The instrument (page units, rarefied, 200 permutations) reproduces R84's pooled R (0.18 and 1.95 here; 0.18 and 1.98 in R84).

- **Gemini's falsifier is met.** Within one scribe the section difference is CORE under single-glyph edges in both hands and reverses under the 3-glyph carving (hand 1 EDGE R 3.41, hand 3 BOTH R 1.84). R84's pattern is not a hand confound (it holds within hand 1 and within hand 3), but "the difference is in the cores" is a statement about the carving. With multi-glyph edges (qok-, ot-, -edy, -aiin ...) most of the section difference sits in word-initial and word-final glyph runs.
- Culpeper is a caution: an English single-author topic shift is CORE with 1-letter edges and BOTH (R 0.74) with 3-letter edges, because longer edge strings absorb topic vocabulary too. Voynich's D74x R (1.8-3.4) is above Culpeper's.
- Family: a section effect within one hand fits a Rank-1 generator with per-section tables or edge sets and a Rank-2/3 text whose sections change topic and phrasing. Not separated.
- Hand 3 herbal B is 535 tokens on 6 pages of one bifolium; its rows are page-level and rarefied to 535 tokens.

## T3 (Gemini #7): layout-broken verse

Gemini: "If wrapped verse drops to z < 2, R80 verse rejection is blind to layout-broken verse"; falsified if "Wrapped verse stays z > 10".

| text | U (own lines) | W1 (Voynich line skeleton) | W2 (width wrap) |
|---|---|---|---|
| Tang | LAG, maxPer +22.4 (RHY PER_2) DETECTED | ADJ, +2.3 WEAK | FLAT, +2.3 WEAK |
| Kiều | LAG, +64.3 (LEN NM) DETECTED | ADJ, +1.1 BLIND | ADJ, +0.9 BLIND |
| Dante | LAG, +85.5 (RHY NM) DETECTED | ADJ, +1.8 BLIND | LAG, +11.4 (RHY PER_2) DETECTED |
| hymns (Latin) | ADJ, +3.0 WEAK | ADJ, +0.6 BLIND | ADJ, +0.6 BLIND |
| Bede (prose) | ADJ, +0.8 | ADJ, +1.7 | ADJ, +1.2 |
| Pliny (prose) | ADJ, +1.0 | ADJ, +0.5 | **LAG, +8.4 (GLY PER_2)** |

- **Gate failed** on one cell: Pliny wrapped at W2 is LAG-STRUCTURED through GLY PER_2 (GLY rises with line length, R80 limits), so W2 labels are not certified. U (3 of 4 verse texts LAG-STRUCTURED) and prose under W1 pass.
- **On W1, the layout matched to Voynich's own lines, R80 cannot see verse.** All three verse texts detected under U fall to maxPer 1.1-2.3; the rhyme and length periods vanish (Dante RHY NM +85.5 to 0.0; Kiều LEN NM +64.3 to -4.2). Their remaining ADJACENT profile (LEX/ED1 at lag 1) is the same kind as Voynich's.
- Dante under W2 stays detected because the Voynich-matched width (40 letters) is close to Dante's own verse length, so wrapped lines stay nearly aligned with verses. That is a property of W2 for this text.
- Preregistered label: "partially blind" (Kiều BLIND under both). Reading on the certified layout: **R80's "no verse" holds only for verse whose metrical lines are the manuscript lines.** Family: this reopens a layout-broken verse source within Rank 2; C1 (closed lines) and T4 (no wrap) still constrain it.

## T4 (Gemini #3): room on line n vs first word of line n+1

Gemini: "Positive Spearman rho >= +0.15"; falsified if "rho <= 0 while WRAP/natural texts show rho >= +0.15". As the prereg states, greedy wrap predicts that **more** room at the end of line n goes with a **longer** first word on line n+1 (the word that did not fit); Gemini's wording ("tight margin ... longer first word") reads the other way. The controls fix the sign: every wrapped text is positive.

| text | pairs | rho_w | z | 95% CI | next first-word length by room third (least, mid, most) |
|---|---|---|---|---|---|
| WRAP sim Bede (R73 engine, Voynich capacities) | 3,923 | +0.453 | +21.1 | +0.42 to +0.49 | 6.18, 7.00, 8.97 |
| WRAP sim Dante | 3,923 | +0.418 | +19.7 | +0.38 to +0.45 | 4.07, 4.60, 6.39 |
| German Herbarium, own lines | 1,645 | +0.383 | +15.1 | +0.34 to +0.43 | 5.02, 5.46, 7.34 |
| Della Pittura, own lines | 2,014 | +0.356 | +15.3 | +0.31 to +0.40 | 5.03, 5.64, 7.34 |
| SET (wrapped Bede, random line-initial words) | 3,923 | +0.005 | +0.2 | -0.03 to +0.05 | 4.72, 4.80, 4.67 |
| shuffled Voynich (image room) | 1,028 | -0.034 | -0.6 | -0.13 to +0.08 | 3.96, 4.02, 4.11 |
| **Voynich, image, all boxed lines (primary)** | **1,028** | **-0.057** | **-1.1** | **-0.18 to +0.09** | **4.22, 4.30, 4.25** |
| Voynich, image, indent <= 3 (R73 set) | 798 | -0.084 | -1.4 | -0.18 to +0.05 | 4.31, 4.31, 4.24 |
| Voynich, text room, all 207 pages | 3,337 | -0.045 | -1.9 | -0.09 to +0.00 | 4.51, 4.46, 4.49 |
| Voynich, image, 22 suspect pages excluded (D-T4) | 818 | -0.067 | -1.1 | -0.20 to +0.08 | |

- **Gate passed; Gemini's falsifier is met.** Voynich shows no wrap signature: the first word of a line has the same length whether the previous line ended with much room or none, on the image measure and on the transcription measure over every page. A wrap component of the size every wrapped text shows (+0.36 to +0.45) is excluded by the CI.
- This sharpens round 88: R88's length signature (line-start words longer, lambda 1.083, fitting "WRAP" and "SET+WRAP") is not produced by wrap. Line-initial words are longer, but not because long words were pushed down from a full line. Line starts behave like a positional set (C3a), not like overflow.
- Family: no wrap is what both line-composed Rank 1 and line-bounded Rank 2 predict. It counts against running text laid out with word wrap (unformatted prose, encoded or not) and adds to C1. It does not separate Rank 1 from Rank 2.

## T5 (Gemini #8): page / bifolium / section keys vs R91

Gemini: "Bifolium rank-aligned JSD exceeds Timm/plain range at z > 10"; falsified if "Voynich matches plain/Timm while real nomenclators fire cleanly".

Keyed systems from `lib104.encipher` with Lavinde parameters (homophones for n, r and the vowels; 6 nulls at 10%; nomenclator to 20% coverage), every key's signs mapped one-to-one into a shared pool (29-63 signs). Ratio (z), 200-seed nulls; full table in `results106/tables.md`.

| corpus | R91 T3b | R91 ISO | BIF-S (all bifolia) | BIF-B (within section x Currier) |
|---|---|---|---|---|
| plain Latin / Italian | 1.018 / 1.032 | 0.998 / 0.999 | 2.01 / 1.54 | 2.17 / 1.51 |
| single-key substitution Latin | 1.016 | 0.998 | 2.01 | 2.15 |
| Timm | 1.225 (+43.5) | 0.834 (-59) | 16.46 | **37.34** |
| two-text Latin (Bede on A, Caesar on B) | 0.997 | 1.000 | 6.37 | 2.23 |
| K1-HOM (one homophonic key) Lat / It | 1.013 / 1.020 | 0.999 / 1.000 | 1.59 / 1.33 | 1.64 / 1.31 |
| KB-HOM (key per bifolium) Lat / It | 1.004 / 1.010 | 0.990 / 0.999 | 24.5 / 13.4 | 52.3 / 23.1 |
| KB-NOM (+ nulls, nomenclator) Lat / It | 1.003 / 1.011 | 0.996 / 0.999 | 22.0 / 11.7 | 60.3 / 24.6 |
| KB-PART (3 letters change per bifolium) Lat / It | 1.011 / 1.018 | 0.995 / 0.998 | 20.4 / 9.5 | 20.9 / 10.7 |
| KS-HOM (key per section) Lat / It | 1.012 / 1.019 | 0.998 / 0.999 | 39.5 / 15.2 | 4.6 / 2.0 |
| **Voynich** | **1.187 (+16.9)** | 1.000 (-2.7) | **18.64 (+224)** | **8.19 (+87)** |

- **R91 T3b and ISO cannot see keys that change by bifolium or section.** All ten keyed corpora give T3b 1.00-1.02 (plain-text range) and ISO 0.99-1.00. This follows from the design: their token null shuffles words within the page, and a page-level key survives that shuffle. Gemini's question is answered: R91's "no per-paragraph key" says nothing about keys held per page, bifolium or section.
- **BIF-RAJ sees every key** (z 14-1054; single keys stay at plain level, 1.3-2.2), **but the gate failed** because the Timm copy generator, which has no key, scores above most keys on scope B (37.3; it copies within a small window, so bifolia drift apart). The preregistered rule (exceed every negative) cannot certify a key, and local copying and per-bifolium keys are not separable with this statistic.
- **Voynich**, descriptively: scope B 8.19 (z +87) sits above plain, substitution and two-text Latin (<= 2.23), below every bifolium-keyed cipher (10.7-60.3) and far below Timm. Scope S 18.6 exceeds Timm and the two-text control (6.4), but Voynich sections and Currier languages differ in glyph use for reasons already measured (R84, T2), so scope S is not read as a key. Gemini's falsifier cannot be applied: Voynich lies between plain text and the keys, and the gate failed.
- Family: bears on the "structured encoding" component of Rank 2/3 (keys changing by page), not on Rank 1 vs Rank 2. Not decided.

## Family discrimination, summed up

- No test separates Rank 1 from Rank 2 under its preregistered rule. The two certified results (T2, T4) both meet Gemini's falsifiers, and both constrain the two families equally:
  - T4 removes word wrap: Voynich lines are not running text broken where room runs out. Both families assume line-bounded units and survive; running prose of any kind does not.
  - T2 removes hand as the cause of R84's section effect and shows that "cores, not edges" depends on the carving. Section-specific tables (Rank 1) and section-specific topic or phrasing (Rank 2/3) both fit.
- T1 leans to Rank 1/4 descriptively: entry lists laid on the same skeleton lose their across-break coupling and Voynich does not (across ED1 z +4.2, excess ratio 1.25). This is the closest the round comes to discriminating, but the instrument is too weak at 535 across-pairs (gate failed).
- T3 widens Rank 2: R80's verse elimination does not reach verse written continuously across lines.
- T5 exposes a blind spot in R91 and leaves page-level keys open; copying drift and keys are not separable with BIF-RAJ.

## Deviations

- **Addendum A (PR #428, before any statistic):** T1 narrowed to the positive control R82 lacked; Voynich numbers cited from R82, not rerun; classification taken from R82's PARDROP fields (no page bootstrap).
- **D-T4 (2026-11-22, after the T4 run):** round 46 (PR #430) reported that the line-box to ZL line mapping is off by one on f31r, f35r, f49r and f57r; all four are in T4's image set. `1066_t4_mapping_check.py` runs a +-1-line signature test (box width vs transcribed line length at offsets -1 / 0 / +1) on all 90 pages: f49r is confirmed shifted (r -0.37 at offset 0, +0.66 at -1); f31r and f57r fit best at offset 0; f35r is ambiguous (0.43 vs 0.49). The test flags 18 further pages (f7r, f10v, f15v, f16v, f18v, f21r, f23v, f26r, f27v, f30r, f33r, f34v, f50v, f54r, f55r, f55v, f93v, f96r), many probably noise (small pages; drawings change line widths). All 22 were excluded together as a conservative check: rho_w -0.067 (818 pairs, 68 pages); indent <= 3 -0.106; named four only -0.058. The text measure, which uses no boxes, gives -0.045. The T4 conclusion does not depend on the mapping.
- T5 R91 token nulls use 200 seeds (R91: 1999), as preregistered.
- T3 prose gate: the failing cell is GLY PER_2 in W2 Pliny; no rule was changed after seeing it, and W2 labels are reported as not certified.

## Limits

- One transcription (ZL, corpus 10b). T4's image measure rests on R22 boxes for 90 pages, mostly herbal A hand 1; the text measure covers all 207 pages and agrees.
- T1's controls are English and Latin; Voynich's coupling is ED1-heavy, which English entries have little of (N1 within z only +2.5).
- T2's hand-3 herbal B cell is 535 tokens on one bifolium.
- T3's W2 width matched Voynich words per line and happened to match Dante's verse length; other widths were not run.
- T5's keyed systems use Lavinde parameters with a shared sign pool; real 15th-century nomenclators may differ (larger code lists, frequency-weighted homophones). Timm's bifolium drift shows that any per-bifolium key statistic must first be separated from local copying.
