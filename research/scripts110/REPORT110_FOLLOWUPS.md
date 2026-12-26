# Round 110: three review follow-ups (issues #437, #438, #376)

The preregistration is `scripts110/PREREG110_FOLLOWUPS.md` (PR #445). It was merged before any round-110 statistic was computed on the Voynich text.

- **Code:** `scripts110/1100_t1_lib.py`, `1101_t1_models.py`, `1102_t1_gates.py`, `1103_t1_voynich.py`, `1104_t1_verdict.py` (T1); `1110_t2_amounts.py`, `1111_t2_run.py` (T2); `1120_t3_shapes.py`, `1121_t3_figure.py` (T3).
- **Results:** `results110/` (`t1_*.json`, `t1_tables.md`, `t2_pools.json`, `t2_controls.json`, `t2_voynich.json`, `t3_controls.json`, `t3_at165.json`, `t3_figure.png`, run logs).
- **Order kept:** for T1, the simulations and the gates (`t1_gates_pre.json`) came before `1103`. For T2 and T3, each script wrote its control file before it computed a Voynich or @165 row.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Verdicts

**T1 (#437). On balanced Currier B halves the round-98 battery never reads "spelling rule". The formal headline is "prefix-set dependent": PFX4 is inconclusive (instrument) and PFX6 reads "selected set". The same holds in both split directions.**

The split puts whole bifolia into halves and minimises the difference in section x hand mix. The resulting TVD is 0.118; round 98's quire split, inside B, has 0.897. The FIT half (H1) has 1,181 eligible lines and the EVAL half (H2) has 789.
- **PFX6, both directions: "selected set", all gates pass.**
  - d1 (EVAL = H2): z_S 43.3, z_Cs 25.5, D 0.69. SET+WRAP fits all three, and the spelling models are rejected (z_Cs +10.9 against SPELL).
  - d2 (EVAL = H1): z_S 38.1, z_Cs 25.6, D 0.73. SET and SET+WRAP fit.
- **PFX4: the raw label is "neither as modelled" (d1) and "selected set" (d2), but both are formally inconclusive (instrument).**
  - d1: G-ss fails. Only 0.23 of the SPELL validation seeds reject SET, because SET is too broad when calibrated on H1. G-pos also fails: SPELL10 reads "spelling rule" in only 0.20 of seeds.
  - On d1 the Voynich EVAL half lies **beyond the set model on the set side**: z_S 65.9 against SET 26.6 ± 6.5, z_Cs 34.0 against 12.4 ± 4.7, D 1.40 against 0.64 ± 0.13. It sits 13 to 24 sd from every spelling model.
  - d2: every model gate passes, but the shuffled gate reads 0.83 against a required 0.90. Raw "selected set": SET fits z_S, z_Cs and D.
- **Natural layout: beyond in all four cells.** Voynich phi_ex after length matching is 0.050 to 0.104. The size-matched natural gate is 0.006 to 0.013, and round 98's gate is 0.011 to 0.012. No layout component: the wrap models are rejected on lambda.
- **Reading under the prereg's comparison rule.** In no gated cell does the battery read "neither" or "spelling rule". The cells whose gates pass read "selected set", and the ungated PFX4 cells point further to the set side than SET itself. Round 98's "neither as modelled" on EVAL is therefore not reproduced on balanced B halves; the prereg attributes it to the section-confounded quire split. Caveat: the PFX4 headline itself stays "inconclusive (instrument)".

**T2 (#438). The planted real amounts are detected in 30 of 30 seeds for every family. Voynich opener words show no amount-like signature: they repeat less than words of their own page.**

- **Positive control, corpus 10b, every opener replaced by a length-matched real amount:** amount-like in 1.00 of 30 seeds for ROM (Richmond inventories, e.g. `iijsiiijd`), ARA (Durham Household Book, e.g. `3s4d`), ABBR (recipe quantities as apothecary abbreviations, e.g. `uncij`) and MIX. The same holds at plant rates 0.5 and 0.25, and on the Bede skeleton.
- **Negative control:** Voynich body words of the same length planted at the openers are amount-like in 0.00 of 30 seeds. The shuffled Voynich control is quiet (z +0.17, p 0.89).
- **Voynich, Holm over the 4 text signatures:**

  | Signature | Observed | z | Holm p | Direction |
  |---|---|---|---|---|
  | hapax share (B-S5a) | 0.676 | +10.0 | 0.002 | more unique: the opposite of amounts |
  | top-5 share (B-S5b) | 0.057 | -3.3 | 0.004 | opposite of amounts |
  | ending concentration (B-S4) | 0.742 | -4.3 | 1 | less concentrated than body words |
  | adjacent-position MI (B-S3) | (minus) 0.742 | +7.5 | 0.002 | cannot carry the label |

  The planted amounts read hapax z -12 to -23 and ending z +11 to +15 at rate 1.0. The Voynich openers go the other way on both.
- **Verdict:** "no amount-like signature in opener words: openers repeat LESS than words of their own page". This now holds for an instrument shown to detect Roman, Arabic and abbreviated amount tokens. Round 93's result is unchanged and is now certified against a real planted control.

**T3 (#376). Inconclusive: the instrument is not specific. The preregistered label, "ordinary-glyph variant of g [non-specific]", does not separate @165 from anything.**

- @165 (corrected head + stem, PR #358 trace) is **inside the m class**:
  - clean: TI_m 0.73, closer to the m members than every m member is to its own class;
  - fast-hand: TI_m 0.87, at the 32nd percentile of members.
- @165 is also inside 20 of 22 classes (clean) and 16 of 22 (fast-hand).
- **All 22 other single-example glyphs are inside some candidate class:** 1.00 clean, 0.95 fast-hand. They are inside m alone in 0.91 of cases.
- The nearest class is g for every @165 trace in both modes. That is an artifact of the 10-member g class: in fast-hand mode g is also nearest for 26 of 28 planted-descender m crops.
- **Exploratory:** excluding g, m is the nearest class for the primary trace in both modes.
- The round-45 metric on font v3 crops separates class members from non-members only weakly (AUC 0.76 to 0.78 for m; held-out accuracy 0.38 clean and 0.23 fast-hand against chance 0.045). So "inside m" is not evidence of an m variant, and @165 is not shown to be a distinct sign either.
- **The plain alternative stays open.** Nothing here contradicts it, and @165 is not an outlier from m.

## T1 detail (balanced Currier B split)

The split (`results110/t1_split.json`, `1100_t1_lib.balanced_assignment`): 21 Currier B bifolia, each assigned to H1 or H2 whole. The assignment is the exhaustive-search minimum of the (section x hand) TVD of eligible lines, each half >= 40%.

| Stratum (section, hand) | H1 lines | H2 lines |
|---|---|---|
| stars, 3 | 451 (0.38) | 311 (0.39) |
| biological, 2 | 390 (0.33) | 250 (0.32) |
| herbal, 2 | 124 (0.105) | 85 (0.108) |
| text_only, 2 | 101 | 43 |
| cosmological, 2 | 51 | 0 |
| herbal, 3 / herbal, 5 / text_only, 5 / stars, ? | 0 / 32 / 0 / 32 | 48 / 19 / 27 / 0 |

Calibration on FIT:
- d1 PFX4: R_prereg 0.469, SET q 0.462, SPELL map 10 stems.
- d1 PFX6: R_prereg 0.482, q 0.550.
- d2 PFX4: R_prereg 0.546, q 0.538, map 6 stems.
- d2 PFX6: R_prereg 0.570, q 0.620.

Voynich EVAL half against the model distributions (30 calibration seeds; Holm over 20 cells; full tables in `results110/t1_tables.md`):

| Cell | lambda | z_S | z_Cs | D | B18 | Models fitting z_S / z_Cs / D | Gates | Label |
|---|---|---|---|---|---|---|---|---|
| d1 PFX4 (EVAL H2) | 1.030 | 65.9 | 34.0 | 1.40 | 2 | none / none / none (SET z +6.0 / +4.6 / +5.7) | G-ss FAIL (0.23), G-pos 0.20 | inconclusive (raw neither) |
| d1 PFX6 | 1.032 | 43.3 | 25.5 | 0.69 | 2 | SET+WRAP / SET+WRAP / SET, SET+WRAP | all pass | **selected set** |
| d2 PFX4 (EVAL H1) | 1.040 | 60.6 | 24.4 | 0.88 | 9 | SET, SET+WRAP (all three) | shuffled 0.83 FAIL | inconclusive (raw selected set) |
| d2 PFX6 | 0.993 | 38.1 | 25.6 | 0.73 | 5 | SPELL, SET, SET+WRAP / SET, SET+WRAP / SET, SET+WRAP | all pass | **selected set** |

Instrument gates (validation seeds):
- **Own fit:** 0.87 to 1.00 in every cell.
- **G-ss:** passes in three cells. In d1 PFX4 it fails on SPELL -> SET (0.23).
- **G-pos (SPELL10):** 0.20, 0.80, 0.90 and 1.00.
- **Shuffled gate:** 0.97, 0.93, 0.83 and 0.93.
- **G-lay:** passes everywhere.
- **Timm:** passes everywhere.

Natural-text separation (phi_ex after length matching; size-matched gate from the first pages of Herbarium, Pittura and Pliny reaching the EVAL line count, own 30-replicate null):

| Cell | Voynich phi_ex LM | g_nat size-matched | g_nat round 98 | Beyond natural layout |
|---|---|---|---|---|
| d1 PFX4 | 0.104 | 0.006 | 0.012 | yes |
| d1 PFX6 | 0.061 | 0.006 | 0.011 | yes |
| d2 PFX4 | 0.078 | 0.012 | 0.012 | yes |
| d2 PFX6 | 0.050 | 0.013 | 0.011 | yes |

Part A, PFX4 (200-replicate null): d1 EVAL R_prereg 0.546, C z +42.5, B +10.5, S +65.9, P +35.6, Cs +34.0; d1 FIT (= d2 EVAL) C +32.7, S +60.6, Cs +24.4; all Currier B C +70.1, S +116.9, Cs +47.3. All are Holm-significant.

**Compared with round 98:**
- Round 98's Currier B EVAL (quire split) read "selected set" under PFX4.
- Both balanced halves carry a departure at least as strong as round 98's FIT half (z_Cs 32.7, D 1.23), and they differ between each other in strength.
- H2 has the stronger departure (D 1.40), and it is where SET is too broad for the gates.

## T2 detail

Amount pools (`results110/t2_pools.json`; every token is one entry's amount written as one word):

| Family | Source | Types | Tokens | Top tokens |
|---|---|---|---|---|
| ROM | Richmond inventories | 292 | 1,639 | `iiijd` 83, `ijs` 74, `xijd` 69, `iijsiiijd` 65 |
| ARA | Durham Household Book | 690 | 5,988 | `4d` 672, `2d` 374, `6d` 350, `3s4d` 322 |
| ABBR | Forme of Cury, 1587/1588 recipes | 38 | 367 | `manj` 79, `libj` 58, `uncj` 49, `cochj` 30 |

Exact length match: 0.95 to 1.00 on corpus 10b (ABBR on Bede 0.67).

Controls (`results110/t2_controls.json`; median z over 30 seeds):

| Plant | Rate | Amount-like share | hapax z | top-5 z | ending z | adjacent-MI z |
|---|---|---|---|---|---|---|
| ROM | 1.0 / 0.5 / 0.25 | 1.00 / 1.00 / 1.00 | -20.7 / -1.7 / +5.4 | +20.0 / +5.1 / -1.9 | +15.1 / +10.5 / +7.3 | +16.1 / +12.4 / +10.2 |
| ARA | 1.0 / 0.5 / 0.25 | 1.00 / 1.00 / 1.00 | -12.2 / +5.1 / +10.1 | +6.0 / -1.5 / -3.8 | +14.8 / +10.5 / +7.3 | +12.9 / +9.5 / +7.2 |
| ABBR | 1.0 / 0.5 / 0.25 | 1.00 / 1.00 / 1.00 | -23.2 / -4.4 / +3.2 | +40.7 / +15.4 / +3.1 | +15.1 / +10.9 / +7.6 | -0.4 / +1.4 / +2.5 |
| MIX | 1.0 / 0.5 / 0.25 | 1.00 / 1.00 / 1.00 | -12.4 / +3.4 / +8.4 | +7.2 / -0.6 / -4.0 | +11.4 / +7.7 / +5.3 | -26.1 / -17.7 / -12.0 |
| Bede base, all four | 1.0 | 1.00 | -20.7 to -30.3 | +5.9 to +56.1 | +29.6 to +35.7 | |
| NEG (Voynich body words) | 1.0 | 0.00 | +6.3 | -1.0 | -0.1 | -0.8 |

Text controls (hapax z, p): Latin -0.46 (0.66), Italian +1.60 (0.13), substitution Latin -0.49 (0.61), Timm -0.09 (0.94), shuffled Voynich +0.17 (0.89). The gates G2-pos (all families and MIX), G2-neg and the shuffled-quiet rule pass.

**Note on what detects.**
- At rate 1.0, the hapax and top-5 signatures and the ending signature all fire.
- At rates 0.5 and 0.25, the hapax share moves the other way: when only part of the openers are amounts, the amounts add opener diversity. Detection then rests on the ending concentration, which is computed over the planted rows only. A partial amount layer would therefore be found only through B-S4 on the rows that carry it.
- For Voynich, B-S4 uses round 93's gallows-opener rows and reads z -4.3: opener endings are less concentrated than body words of the same gallows and length.
- Round 93's 28-comparison result is unchanged (B-S5a z +9.95, Holm p 0.014).

## T3 detail

Classes are font v3 crops (`scripts95/951_masters.py crops`, rebuilt with unchanged code). They are clean as font v3 defines it. Members and held-out crops were drawn by seed 110500. 22 classes have >= 10 members. Members: m 56 (held-out 28), g 10 (4), and 60 for the others (d, l, r, y, n, s and so on).

Controls (`results110/t3_controls.json`):

| Control | Clean | Fast-hand |
|---|---|---|
| Held-out nearest-class accuracy (chance 0.045; gate >= 0.136) | 0.377 pass | 0.231 pass |
| Held-out inside own class | 0.915 | 0.924 |
| Planted-descender m inside m (gate >= 0.80) | 0.89 pass | 0.96 pass |
| Planted-descender m nearest m | 0.18 | 0.00 (g 26 of 28) |
| Unplanted held-out m: inside m / nearest m | 0.86 / 0.25 | 0.86 / 0.00 |
| Member vs non-member AUC, m | 0.78 | 0.76 |
| Singletons inside any candidate class (> 0.5 means non-specific) | 1.00 | 0.95 |
| Singletons inside m | 0.91 | 0.91 |

@165 (`results110/t3_at165.json`; TI = query median distance / median member LOO score; percentile among m members):

| Trace | Mode | TI m | TI d | TI l | TI r | TI y | TI n | Percentile in m | Nearest (next) | Inside m |
|---|---|---|---|---|---|---|---|---|---|---|
| corrected head + stem (primary) | clean | 0.73 | 1.05 | 0.92 | 1.13 | 0.86 | 1.39 | 0.00 | g (m) | yes |
| corrected head + stem (primary) | fast-hand | 0.87 | 0.96 | 1.08 | 1.42 | 0.96 | 1.56 | 0.32 | g (m) | yes |
| head + stem + foot | clean | 1.23 | 1.17 | 1.37 | 1.65 | 1.37 | 1.86 | 0.75 | g | yes |
| head + stem + foot | fast-hand | 1.21 | 1.46 | 1.28 | 1.48 | 1.18 | 1.74 | 0.77 | g | yes |
| without diagonal | clean | 0.97 | 0.85 | 1.14 | 1.85 | 1.23 | 1.61 | 0.32 | g | yes |
| without diagonal | fast-hand | 1.05 | 0.92 | 1.20 | 1.95 | 1.32 | 1.69 | 0.57 | g | yes |
| with diagonal (foreign ink) | clean | 1.09 | 1.14 | 1.21 | 1.57 | 1.31 | 1.74 | 0.54 | g | yes |
| with diagonal (foreign ink) | fast-hand | 0.84 | 1.19 | 0.95 | 1.12 | 0.96 | 1.51 | 0.25 | g | yes |
| v2 svg | clean | 0.74 | 1.03 | 1.00 | 1.23 | 0.90 | 1.47 | 0.00 | g | yes |
| v2 svg | fast-hand | 0.88 | 0.92 | 1.13 | 1.49 | 1.00 | 1.61 | 0.34 | g | yes |

The issue's predictions:
- **Distinct sign** (TI above 2 for every glyph): not met. No TI exceeds 1.95.
- **Variant** (TI near 1 for one final glyph): met for m, but not specifically. TI is near or below 1 for several classes, and the singletons are inside m at 0.91.

Figure: `results110/t3_figure.png` shows the traces, 8 members each of m, g, d and y, and TI per candidate. It also shows why the classes are wide: the "clean" crops still carry neighbour ink and blots.

## Limits

- **T1.**
  - Bifolium granularity: Currier B has 21 bifolia, so the mixes cannot match exactly (TVD 0.118). The stratum differences sit in the one-bifolium strata (cosmological, herbal hand 3, text-only hand 5).
  - The halves are unequal (1,181 and 789 lines).
  - PFX4 is gated out in both directions, for different reasons. The PFX4 conclusion therefore rests on the raw labels and the model distances, not on a certified label.
  - SPELL10's weak recovery on d1 (0.20) shows the planted 10-stem rule calibrated on H1 is not separable from the set there. That is part of the instrument, not of the text.
- **T2.**
  - ARA forms are as printed in Raine's 1844 edition. ABBR spellings apply a documented convention (Cappelli, *Lexicon abbreviaturarum*, 1899) to attested recipe quantities; they are not transcribed abbreviations.
  - Planted tokens are Latin-alphabet strings. A cipher-alphabet amount system (other glyphs for digits) is outside this control, as is Version A (the gallows shape).
  - The issue's "label the primary labeller blind" concerns round 93's Version-A gallows labels and is not addressed here.
- **T3.**
  - The round-45 metric on font v3 crops does not separate glyph classes well (AUC about 0.77). With that spread, a 95th-percentile "inside" rule covers most shapes.
  - A sharper instrument is needed before the plain alternative can be decided. Candidates: registered skeleton overlap against the m master, or a metric validated on held-out crops at AUC >= 0.9.
  - Context (does `cho` + {l, r, m, y} occur where `cho@165` stands) was not tested.

## Deviations (2026-11-22)

- **D1 (T3).** The sub-variant crop sets `f_flatbar`, `f_hook`, `p_flatbar`, `p_hook`, `t_flatbar`, `t_hook` and the `para_*` crops were not used as classes. They duplicate f, p and t. The prereg said "all other font v3 crop classes"; it did not exclude them.
- **D2 (T2).** Seeds for the sensitivity rates and the Bede plants were not given in the prereg. They are 110300 + 100f + j + 10,000 x (rate index), and 130300 + 100f + j.
- **D3 (T2).** For Voynich, B-S3 uses round 93's own pool fallback (same gallows and length, else the word itself), and B-S4 uses its 3-unit fallback, as in round 93. This took two passes of draws (seeds 110100, 110101).
- **D4 (T3, exploratory).** "Nearest excluding g" is post hoc. It is reported, not used for the label.
- **D5 (T1).** For both prefix sets, d2's EVAL half (H1) is the same corpus as d1's FIT half, scored once with the same seeds.
