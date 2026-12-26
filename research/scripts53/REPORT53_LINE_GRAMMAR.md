# Round 53: a line-grammar simulator family, fitted on half the quires, scored on the other half

Preregistration: `scripts53/PREREG53_LINE_GRAMMAR.md` (PR #246, merged before any measurement). Code: `scripts53/` (`common53.py`, `sim53.py`, `531_fit.py`, `532_run.py`, `533_controls.py`, `534_score.py`). Outputs: `results53/` (`fit.json`, `fit_log.txt`, `fingerprints.jsonl`, `splits.jsonl`, `controls.json`, `controls_log.txt`, `full_y_extras.json`, `scores.json`, `tables.md`, `run_log.txt`). Refs #155, #188, #240. Follows rounds 37, 47 and 51.

No decipherment is claimed and no meanings are assigned. "Reproduces" means a simulator's mean lands within 2 combined sd of the Voynich value (round-37 rule). It does not mean the manuscript was made that way.

## Verdict

1. **On the held-out quires the line grammar ties round 47 on the 23-metric count and beats it on the line metrics.** The setting selected on the FIT quires is `LG_grille`: grille words per section x Currier, plus within-line junction, prefix+stem line start, first-glyph alternation, line-end map and independent twin variation. On the EVAL quires it reproduces **12 of 23** (M1-M23). Round 47's `grille_cell_EO` also reproduces 12 of 23 under the same protocol. By the preregistered rule the verdict is **"equal"**, not "improves". On all 34 entries (M1-M23, X1-X4, Y1-Y7) it reproduces **21 against 14**, and it reproduces **all seven new line metrics (Y1-Y7) against 1**. On the full corpus, with parameters still from FIT only, `LG_gscL` reproduces 12 of 23, equal to round 47's 12. It reproduces 18 of 34 against 16, and its 15b distance is 1.73 against 19.3.
2. **The "closed line" can be built.** The simulator generates each line independently and conditions a word only on its neighbour inside the line. That gives Voynich's signature: no word-edge dependence across the break, together with strong dependence inside the line. Across the break (Y1), Voynich EVAL has z -0.02 and every LG setting -0.2 to +2.5, all reproduced. Inside the line (Y2), Voynich has z +75 and the LG settings with the junction rule 71 to 92, reproduced. `LG_abbr`, which keeps Pliny's own junctions, has too little dependence inside the line (z +10). Round 47's `grille_cell_EO` carries dependence across the break (Y1 z +10). Round 51's `gsc_LSV_LE_TM4` has almost none inside the line (Y2 z +6). Dropping the junction rule loses Y2 (z +20). Bede, Dante and the hyphenating scribe all carry dependence across the break (Y1 z +6.5, +31, +24, full corpus).
3. **The line-start rule works as prefix + common stem.** The FIT estimate is q = 0.171. About 17% of line-first words are added as s/d/t/o/sh + aiin, ain, air, ar, or, ol, shedy or o. A bare stem drawn at the line start gets a prefix with probability c = 0.67. This reproduces the line-start prefix+stem share (Y3: Voynich EVAL 0.189; LG settings 0.185 to 0.204). On EVAL it also reproduces line-initial enriched words, M11 (Voynich 4 on this half; `LG_grille` 3.5, `LG_abbr` 4.5, `LG_gscL` 7.8). Round 51 did not run this rule. Without it (`LG_gscL_noLS`), Y3 falls to 0.010 and line-first distinctiveness M21 is lost. Only `LG_grille` and `LG_abbr` reproduce the ratio form Y4. In the other settings almost no prefix+stem words occur mid-line, so the ratio overshoots (8 to 10 against 2.5).
4. **Alternation fitted at lag 1 predicts part of lag 2.** With a = 0.5, a line whose first glyph repeats the line above is regenerated half of the time. That gives Y6 0.49 to 0.57 against Voynich 0.48. Lag 2 was not fitted. It comes out at 1.00 to 1.18 against Voynich 1.20, within 2 combined sd in every LG setting that has ALT. In most of them it still falls short of the Voynich excess; only `LG_gsc3` reaches 1.18. Avoiding a lag-1 repeat explains some of the lag-2 repeat, not all of it. Without ALT, Y6, Y7 and M11 are lost.
5. **Still failing out of sample (selected `LG_grille`, EVAL):** h2 conditional entropy (3.08 vs 2.62), type/token and hapax (the grille vocabulary is far too small), Zipf slope, doubling ratio M8 (4.2 vs 1.2), line-final enriched words M10 (0.3 vs 6), qo/o twin share M12 (overshoots, 0.78 vs 0.55), qo/o positional asymmetry M16, slot constraint P1 M18, paragraph-opener once-only share M20, line-last distinctiveness M22 (0.075 vs 0.045), share of lines ending in m/g X2 (0.25 vs 0.14) and line-first word length X4 (1.03 vs 1.08). No LG setting reproduces these on EVAL: h2, Zipf (except abbr), M8, M10, M16, M18, M20, M22, X2, X4.
6. **The line end does not transfer between the quire halves.** The share of lines ending in m/g is 0.242 on the FIT quires and 0.144 on the EVAL quires. Line-last distinctiveness is 0.085 against 0.045, and line-initial enriched words 10 against 4. The line-end map fitted on FIT reproduces M22 on FIT (`LG_grille` 0.078 vs 0.085) and overshoots on EVAL. The line-end marker is a fixed rule within a part of the book, but its rate differs between parts. FIT holds hand 3/stars and the pharmaceutical quires; EVAL holds biological and most of herbal A. A single fixed rate cannot fit both.

## Design in brief

- **Quire split** (metadata only, fixed in the prereg): FIT = quires D, E, G, N, O, S, T (19,783 tokens); EVAL = A, B, C, F, H, I, J, M, Q (15,287). Every simulator generates the whole corpus on the 10b skeleton. Scores use only the tokens of the half's pages, for Voynich and simulator alike. sd_V comes from 20 page halvings within the half.
- **FIT estimates** (`results53/fit.json`):
  - junction table T (last unit → next first unit) inside lines;
  - prefix+stem excess table: largest s+aiin 31, s+ain 20, s+ar 16 and s+or 12 excess tokens; q = 0.171;
  - bare-stem conversion c = 0.666;
  - line-start first-unit excess map: y, dch, s, d, t, tch, p, sch; total 0.42;
  - line-end excess map: m 0.205, g 0.027, d 0.015; total 0.25.
- **Calibrated on FIT** (one pass, one seed-0 corpus per grid point):
  - lambda = 1 for grille, gscL and gsc3 (abbr keeps its own junctions);
  - p_qo/p_ch = 0.10/0.05 (grille), 0.05/0.05 (gscL), 0.10/0.10 (gsc3), 0.5/0.5 (abbr);
  - a = 0.5 for all four bases.

## Results, EVAL half (headline)

| rank | setting | M1-M23 | excl. M14/15/19 | X1-X4 | Y1-Y7 | all 34 | D |
|---|---|---|---|---|---|---|---|
| 1 | grille_cell_EO (r47) | 12 | 9 | 1 | 1 | 14 | 4.61 |
| 2 | **LG_grille** (selected on FIT) | **12** | 9 | 2 | **7** | **21** | 5.41 |
| 3 | LG_gscL | 10 | 7 | 2 | 5 | 17 | 4.94 |
| 4 | LG_gscL_noALT | 9 | 6 | 2 | 4 | 15 | 4.96 |
| 5 | gsc_LSV_LE_TM4 (r51) | 9 | 8 | 2 | 3 | 14 | 4.99 |
| 6 | LG_gscL_noLS | 9 | 6 | 2 | 5 | 16 | 5.65 |
| 7 | LG_gscL_noLE | 9 | 7 | 2 | 5 | 16 | 5.84 |
| 8 | LG_gsc3 | 8 | 7 | 2 | 6 | 16 | 4.84 |
| 9 | LG_abbr | 8 | 6 | 2 | 6 | 16 | 5.06 |
| 10 | LG_gscL_noJ | 8 | 6 | 2 | 5 | 15 | 5.33 |
| 11 | LG_gscL_noTW | 8 | 6 | 2 | 6 | 16 | 5.46 |

FIT half (selection; comparison rows not eligible), M1-M23: grille_cell_EO 14; **LG_grille 13** (22 of 34); LG_gscL 11; LG_gsc3 10; LG_gscL_noALT 10; LG_gscL_noJ 9; LG_gscL_noLS 9; LG_abbr 8; LG_gscL_noLE 8; gsc_LSV_LE_TM4 7; LG_gscL_noTW 6.

### Line metrics on EVAL, mean (z)

| metric | Voynich EVAL | LG_grille | LG_gscL | LG_gscL_noJ | LG_gscL_noLS | LG_gscL_noALT | grille_cell_EO | gsc_LSV_LE_TM4 |
|---|---|---|---|---|---|---|---|---|
| Y1 cross-line dependence (z) | -0.02 | 1.21 (-0.9) | -0.08 (0.1) | 2.51 (-1.6) | 1.13 (-1.0) | 0.15 (-0.2) | **10.0 (-6.6)** | 0.08 (-0.1) |
| Y2 within-line dependence (z) | 74.9 | 77.4 (-0.2) | 80.8 (-0.6) | **19.7 (7.7)** | 77.0 (-0.2) | 74.9 (0.0) | 161 (-3.4) | **6.3 (11.1)** |
| Y3 prefix+stem share at line start | 0.189 | 0.187 (0.1) | 0.195 (-0.4) | 0.192 (-0.2) | **0.010 (17.1)** | 0.204 (-1.0) | 0.012 (16.4) | 0.014 (14.7) |
| Y4 prefix+stem first/middle ratio | 2.48 | 16.9 (-0.8) | 9.06 (-2.5) | 8.45 (-3.9) | 0.80 (5.7) | 8.29 (-4.0) | 1.07 (2.4) | 1.07 (2.2) |
| Y5 bare-stem first/middle ratio | 0.315 | 0.253 (0.3) | 0.102 (2.2) | 0.138 (1.7) | 0.752 (-1.3) | 0.163 (1.3) | 1.04 (-0.4) | 1.28 (-0.8) |
| Y6 same first glyph, lag 1 | 0.481 | 0.508 (-0.4) | 0.496 (-0.2) | 0.506 (-0.3) | 0.487 (-0.1) | **0.988 (-5.9)** | 0.997 (-5.9) | 1.06 (-7.3) |
| Y7 same first glyph, lag 2 | 1.201 | 1.039 (1.6) | 1.048 (1.9) | 1.030 (1.9) | 0.993 (1.8) | 0.964 (2.7) | 0.965 (2.2) | 1.016 (1.6) |
| M11 line-initial enriched | 4.0 | 3.5 (0.4) | 7.8 (-1.7) | 7.5 (-2.2) | 4.0 (0.0) | 7.9 (-2.1) | 0.2 (4.1) | 6.9 (-1.5) |
| M21 line-first JS | 0.116 | 0.145 (-1.6) | 0.130 (-0.9) | 0.128 (-0.9) | 0.015 (12.4) | 0.121 (-0.3) | 0.115 (0.1) | 0.014 (9.9) |
| M22 line-last JS | 0.045 | 0.075 (-3.3) | 0.069 (-3.1) | 0.075 (-3.0) | 0.068 (-2.5) | 0.072 (-2.2) | 0.183 (-3.1) | 0.042 (0.4) |
| M10 line-final enriched | 6.0 | 0.3 (5.9) | 0.4 (6.5) | 0.4 (6.5) | 0.5 (6.3) | 0.6 (5.5) | 10.2 (-2.0) | 0.0 (8.7) |
| M12 qo/o twin share | 0.549 | 0.779 (-4.7) | 0.450 (3.4) | 0.442 (2.6) | 0.479 (1.9) | 0.454 (2.7) | 0.261 (4.5) | 0.439 (4.1) |
| M13 ch/sh twin share | 0.270 | 0.263 (0.2) | 0.197 (3.2) | 0.193 (3.3) | 0.214 (2.4) | 0.200 (3.2) | 0.081 (6.7) | 0.242 (1.3) |
| X2 lines ending m/g | 0.144 | 0.254 (-3.9) | 0.255 (-4.7) | 0.256 (-5.0) | 0.254 (-5.2) | 0.247 (-4.0) | 0.528 (-4.5) | 0.200 (-2.9) |
| X4 line-first / middle length | 1.079 | 1.033 (3.3) | 1.017 (4.0) | 1.014 (4.6) | 0.994 (5.7) | 1.013 (4.1) | 1.063 (1.2) | 1.001 (2.5) |

All 34 metrics for all 11 settings: `results53/tables.md`.

### Ablations (EVAL, against LG_gscL; each keeps LG_gscL's calibrated values)

| dropped rule | M1-M23 | all 34 | lost | gained |
|---|---|---|---|---|
| J within-line junction | 8 | 15 | Y2, M11, M5 word length, M15 | M17, Y5 |
| LS line start | 9 | 16 | Y3, M21, M3 type/token | M12, Y5 |
| ALT alternation | 9 | 15 | Y6, Y7, M11 | Y5 |
| LE line end | 9 | 16 | M23 (-m class), M5, M15 | M13, M17 |
| TW twin variation | 8 | 16 | M5, M15 | Y4 |

Each rule leaves its own trace:
- J: Y2;
- LS: Y3 and M21;
- ALT: Y6 and Y7;
- LE: M23, and X2 drops to 0.03 without it.

Dropping TW changes M12/M13 little at gscL's small calibrated p (0.05). So noTW is the hardest setting to tell apart from LG_gscL (see G3 below).

## Full corpus (secondary; parameters from FIT only)

These rows are scored against round 47's Voynich values and split sd. For Y1-Y7 the Voynich values are the full-corpus ones (`controls.json`), with an sd from 20 full-corpus page halvings (`full_y_extras.json`).

| setting | M1-M23 | X1-X4 | Y1-Y7 | all 34 | D | 15b D |
|---|---|---|---|---|---|---|
| LG_gscL | **12** | 2 | 4 | **18** | 5.30 | **1.73** |
| grille_cell_EO (r47 record) | 12 | 1 | 3 | 16 | 5.70 | 19.3 (r47) |
| LG_grille | 11 | 2 | 6 | 19 | 5.67 | 4.97 |
| LG_abbr | 8 | 2 | 5 | 15 | 5.48 | 2.44 |
| LG_gsc3 | 8 | 2 | 5 | 15 | 5.64 | 1.58 |
| gsc_LSV_LE_TM4 (r51 record) | 7 | 3 | 3 | 13 | 5.79 | 1.74 (r51) |

On the full corpus LG_gscL fails h2, hapax, Zipf, M8, M9, M10, M12, M16, M17, M18 and M20.

## Controls

- **Y metrics on the full corpus** (`results53/controls_log.txt`):
  - Voynich: Y1 -0.07, Y2 +181, Y3 0.208, Y4 3.18, Y5 0.32, Y6 0.52, Y7 1.16.
  - Within-page shuffled Voynich (10 seeds): Y1 -0.38 ± 1.23, Y2 +0.18, Y4 1.05, Y5 0.92, Y6 1.00, Y7 1.02. All preregistered checks pass.
  - Bede: Y1 +6.5, Y6 1.03. Dante: Y1 +30.8, Y6 0.92. Encrypted Bede gives the same values as Bede. Timm: Y1 +0.3, Y2 +0.6, Y6 1.21.
  - Positive controls: HYP gives Y1 +24.2 (pass) and ALT gives Y6 0.52 (pass). **SIGN gives Y4 0.77, below the shuffle (fail).** SIGN prefixes random words and turns existing prefix+stem words into something else, so it is the wrong control for Y4.
  - Added after the fact (deviation D1): PSTEM plants prefix+stem words on 20% of line starts. It gives Y3 0.278 and Y4 3.52 against the shuffle's 0.081 and 1.05 (pass). Y4 is marked "validated only by the deviation control". PSTEM also gives Y1 +3.0 against a shuffle sd of 1.2. That may be a chance wobble or a small artefact of changing first units.
- **Y metrics on the EVAL half** (Bede and Dante laid on the Voynich skeleton, deviation D2): Voynich Y1 -0.02, Y2 +75; Bede Y1 +2.0; Dante Y1 +15.8; Timm Y1 -0.0; shuffled Y1 -0.39 ± 1.09.
- **Fingerprint negative controls on EVAL:**
  - Bede reproduces 1 of 23 (3 of 34), Dante 2 (3), Timm 2 (3).
  - The within-page shuffled Voynich reproduces 13 of 23 (17 of 34). It keeps Voynich's own vocabulary, so it matches h1, type/token, hapax, Zipf, word length and the twins. It fails every line metric except Y1 and Y7. Round 47 saw the same (13 of 23 on the full corpus).
  - So the 23-count rewards vocabulary; the line metrics are where simulators separate.
- **Planted-target positive control (EVAL): pass** (threshold ≥ 7 of 9). Own setting first in 7 of 9 targets, own setting reproducing ≥ 19 of 23 in 9 of 9, both in 7 of 9. Two targets rank their own setting third behind LG_gscL_noALT: LG_gscL's (own setting 23 of 23, ties broken by D) and LG_gscL_noTW's (own setting 21).
- **G3-style separability (EVAL, all 34 entries): pass** (threshold ≥ 0.80). Setting accuracy over the new settings is 0.926. The only errors are LG_gscL_noTW classified as LG_gscL (2 of 3). Voynich's nearest centroid is LG_gsc3; that is a resemblance, not a test.

## Limits

- The rule types, the prefix set, the stems and their order come from rounds 47 and 51 on the full corpus. Only the parameter values are blind to EVAL. "Reproduces" means "can be made to reproduce".
- M12 and M13 were calibration targets on FIT. Their EVAL results are out of sample but not independent of the fit. The twin calibration used one seed and a coarse grid. For the grille base the qo/o share jumps from 0.23 to 0.80 between p 0 and 0.05, so M12 overshoots.
- Halves have half the tokens. Enrichment counts (M10, M11) scale with size and differ strongly between the halves (M11 10 vs 4).
- Y4 is a ratio of shares. It is unstable when the mid-line share is near zero (simulators 8 to 138). Y3 is the stable form. With zero counts the +0.5 smoothing gives large ratios (Bede 19).
- The best of 9 settings is selected on FIT. The EVAL tie with round 47 (12 vs 12) is within seed noise. The 34-entry difference (21 vs 14) comes from the line metrics added in this round, which round 47's hybrids were not built to produce.
- The word sources keep their known failures: the grille vocabulary is too small, h2 is too high and the doubling ratio is wrong. The line rules cannot fix word-internal statistics.
- Ten seeds per setting. No meanings are assigned.

## Deviations (2026-11-21)

- **D1.** The preregistered SIGN positive control for Y4 failed (0.77 against the shuffle's 1.05). The cause is in the design: SIGN prefixes random words and turns existing prefix+stem words into something else. A planted prefix+stem scribe was added after the fact (PSTEM, `533_controls.py::pstem_scribe`, q 0.2) and passes. Y4 is reported as validated only by this added control.
- **D2.** The prereg did not say how controls without Voynich pages enter the quire halves. lib10 Bede and Dante use pseudo pages, so their EVAL subsets were empty and the first run errored. For the EVAL half (fingerprint and Y metrics), their running words were laid onto the Voynich 10b skeleton in order, cycling at the end (`common53.on_skeleton`). The full-corpus Y controls use the lib10 corpora, as in round 51.
- **D3.** Full-corpus scoring needed a Voynich split sd for Y1-Y7 and Y values for the comparison rows. Both were computed in `534_score.py` (20 halvings; seeds 0-9) and cached in `results53/full_y_extras.json`.
