# Round 54: which word source fills round 53's line grammar, fitted on half the quires

Preregistration: `scripts54/PREREG54_WORD_SOURCE.md` (PR #249, merged before any measurement). Code: `scripts54/` (`common54.py`, `sim54.py`, `541_fit.py`, `542_run.py`, `543_score.py`). Outputs: `results54/` (`fit.json`, `fit_log.txt`, `fit_run_log.txt`, `fingerprints.jsonl`, `splits.jsonl`, `scores.json`, `tables.md`, `run_log.txt`). Refs #155, #188, #44, #45. Follows round 53.

No decipherment is claimed and no meanings are assigned. "Reproduces" means a simulator's mean lands within 2 combined sd of the Voynich value (round-37 rule). It does not mean the manuscript was made that way.

## Verdict

1. **By the preregistered rule, round 54 improves on round 53 out of sample, by one metric.** The setting selected on the FIT quires is `W_grilleF_noPO`: round 53's grille, built from FIT-page material only, with the section-specific line end (LES) and no paragraph-opener rule. On the EVAL quires it reproduces **13 of 23** (M1-M23), against 12 for round 53's `LG_grille` and 12 for round 47's `grille_cell_EO`. All 34 entries: 22 against 21 and 14. One metric is within seed noise, so treat it as "at least equal", not a clear gain.
2. **The most held-out metrics come from the verbose-cipher source, but its words are far too long.** `W_verbLat` is round-37 F1 verbose Bede: each Latin letter becomes a 1-3 unit chunk, inside the full round-54 grammar. On EVAL it reproduces **15 of 23 and 25 of 34**, the most of any setting. On the full corpus it reproduces 13 of 23. It is the only source that reproduces h2 (2.70 vs 2.62), hapax (0.691 vs 0.693), Zipf (-0.71 vs -0.68) and doubling (1.08 vs 1.23) together. But its words average **11.2 units against 4.1** (sd 5.6 vs 1.5), and type/token (0.43 vs 0.25) and h1 (3.56 vs 4.01) fail. It was not selected: on FIT it reproduces 14, against 15 for `W_grilleF_noPO`. It matches the frequency statistics by spelling every letter, so its word shape is plainly not Voynich's.
3. **No word source fixes the word level and keeps the word shape.** Word-level metrics reproduced on EVAL (M2 h2, M3 type/token, M4 hapax, M7 Zipf, M8 doubling):
   - verbLat: h2, hapax, Zipf, doubling;
   - abbrLat: Zipf and doubling;
   - abbrIt: doubling;
   - slot: doubling;
   - grille, Rugg table and within-line self-citation: none.

   Type/token (M3) is reproduced by **no** setting. The closest is abbreviated Italian, 0.221 vs 0.250 (z 2.2). The other sources miss it in one direction or the other:
   - The Rugg table, calibrated on FIT type/token (R = 640 rows, 4 hole patterns), gets its type/token near FIT (0.27) but is 0.33 on EVAL. It loses h2 (3.30) and has a doubling ratio of 12.4.
   - The 12-slot grammar (fitted on FIT, 91% slot conformance) and line-bounded self-citation give too many types (0.54, 0.51) and too high h2 (3.40, 3.35).
   - Self-citation inside a line has adjacency of one-glyph variants 6.9 times the page shuffle, against 1.3 for Voynich.
4. **Rugg table, slot grammar and line-bounded Timm-Schinner copying do worse than the grille out of sample:** 10, 8 and 6 of 23 on EVAL. Abbreviated Italian reaches 12 and abbreviated Pliny 8. These sources are the Rugg-style, Stolfi/Zattera-style and Timm-Schinner-style versions described in the prereg, not the authors' own programs.
5. **The section-specific line end works where FIT has the section, and fails where it does not, as predicted.** On EVAL lines whose section x Currier cell (or section) has its own FIT estimate, the m/g line-end share is **0.174 in `W_grilleF` against Voynich 0.170**. The single round-53 map gives 0.248 there. On cells with no FIT estimate (biological, cosmological, astronomical, which fall back to the Currier-language or overall map), it gives 0.30 against Voynich 0.108. The overall X2 therefore still fails (0.228-0.240 vs 0.144). Preregistered verdict "LES transfers": **no**. LES (G53 → noPO) gains word length, the qo/o twin share M12 (0.667 → 0.677, with a smaller z because of seed sd) and M17 on EVAL.
6. **The paragraph-opener rule reproduces M20 in six of seven sources, but not in the grille.** The rule is: gallows-led first unit + source word, never written before, with p_po calibrated on FIT. Paragraph-opener once-only share M20 on EVAL against Voynich 0.591:
   - reproduced: verbLat 0.62, abbrLat 0.60, timmL 0.59, slot 0.56, rugg 0.53, abbrIt 0.51;
   - `W_grilleF` 0.47 (z 3.0), against 0.006 without the rule.

   On FIT, the 0.25-step grid put the grille's p_po at 0.5 (FIT 0.49 vs 0.59 target). Preregistered verdict "PO works" (on the grille): **no**, by z 3.0. With PO, the grille also gains P1 and line-last distinctiveness M22 (0.059 vs 0.045), and loses line-first distinctiveness M21. `W_grilleF` (full G54) reproduces 14 of 23 on EVAL but was ranked fourth on FIT.
7. **Still failing out of sample for the selected `W_grilleF_noPO`:**
   - word level: h2, type/token, hapax, Zipf, doubling;
   - line-final enriched words M10 (0.5 vs 6);
   - qo/o positional asymmetry M16 (0.035 vs 0.095);
   - slot constraint P1 M18 (1.011 vs 1.036, z 2.1);
   - M20;
   - line-last distinctiveness M22 (0.067 vs 0.045);
   - m/g share X2 and line-first length X4.

   Across all nine round-54 settings, the metrics reproduced by at most one setting on EVAL are type/token (none), h2, hapax, M10, X2 and X4. h2, hapax and X2 come only from verbLat; M10 and X4 only from abbreviated Italian. M16 is reproduced only by the two abbreviation sources, where qo/o comes from the source text; on grille, table, slot and copying words the position-free twin variation leaves the qo/o positional asymmetry at a third of Voynich's.

## Design in brief

- Fixed from round 53:
  - the quire split: FIT = D E G N O S T, EVAL = A B C F H I J M Q;
  - the 34-entry fingerprint;
  - the line-grammar rules and tables from `results53/fit.json`;
  - the scoring protocol.

  The four round-53 parameters were recalibrated per source with round 53's grids and order.
- All Voynich word material is taken from the FIT pages only. `sim37.pools()` is rebuilt on FIT, which covers the grille/Rugg tables, the self-citation fresh words and edits, and the F1/F2 codebooks. Round 53's grille drew on the whole corpus. Moving it to FIT pools alone (`LG_grille` → `W_grilleF_G53`) costs word length and M17 on EVAL (12 → 10).
- FIT estimates and calibration (`results54/fit.json`, `fit_log.txt`):
  - LES map levels: herbal A, herbal B, pharmaceutical A, stars B and text-only B have their own maps. Stars A and text-only A use the section map. Biological B and cosmological B use the Currier-B map. Astronomical and cosmological with no language fall back to round 53's map.
  - PO first units: p, pch, t, k, tch.
  - Slot grammar: 15 hard-EM iterations, 91% of FIT tokens slot-conformant.
  - Rugg R = 640 (FIT type/token 0.267 vs 0.250).
  - timmL p_fresh = 0.7. Type/token stays near 0.47-0.50 at every grid value, because fresh and edited words are almost all new.

| base | lambda | p_qo | p_ch | a | p_po | source parameter |
|---|---|---|---|---|---|---|
| grilleF | 1 | 0.05 | 0.05 | 0.5 | 0.5 | - |
| rugg | 1 | 0.1 | 0 | 0.5 | 0.5 | R 640 |
| slot | 1 | 0.5 | 0.4 | 0.5 | 0.25 | - |
| timmL | 1 | 0 | 0.3 | 0.5 | 0.5 | p_fresh 0.7 |
| abbrLat | 1 | 0.5 | 0.4 | 0.5 | 0.5 | - |
| abbrIt | 1 | 0.1 | 0.5 | 0.5 | 0.5 | - |
| verbLat | 1 | 0.5 | 0.5 | 0.5 | 0.5 | - |

## Results, EVAL half (headline)

| rank | setting | M1-M23 | X1-X4 | Y1-Y7 | all 34 | D | word-level reproduced |
|---|---|---|---|---|---|---|---|
| 1 | W_verbLat | **15** | 3 | 7 | **25** | 4.08 | h2, hapax, Zipf, doubling |
| 2 | W_grilleF | 14 | 2 | 7 | 23 | 4.32 | - |
| 3 | **W_grilleF_noPO** (selected on FIT) | **13** | 2 | 7 | 22 | 5.03 | - |
| 4 | W_abbrIt | 12 | 2 | 6 | 20 | 4.18 | doubling |
| 5 | grille_cell_EO (r47) | 12 | 1 | 1 | 14 | 4.61 | - |
| 6 | LG_grille (r53) | 12 | 2 | 7 | 21 | 5.41 | - |
| 7 | W_rugg | 10 | 2 | 6 | 18 | 5.10 | - |
| 8 | W_grilleF_G53 | 10 | 2 | 7 | 19 | 5.35 | - |
| 9 | W_abbrLat | 8 | 2 | 6 | 16 | 4.17 | Zipf, doubling |
| 10 | W_slot | 8 | 2 | 5 | 15 | 6.03 | doubling |
| 11 | W_timmL | 6 | 2 | 6 | 14 | 5.78 | - |

FIT half (selection), M1-M23: **W_grilleF_noPO 15**, W_verbLat 14, grille_cell_EO 14, W_grilleF 13, LG_grille 13, W_grilleF_G53 12, W_abbrIt 11, W_abbrLat 9, W_rugg 8, W_timmL 7, W_slot 5.

### Selected EVAL metrics, mean (z)

| metric | Voynich EVAL | W_grilleF_noPO | W_grilleF | W_verbLat | W_abbrIt | W_rugg | W_slot | W_timmL | LG_grille |
|---|---|---|---|---|---|---|---|---|---|
| M2 h2 | 2.618 | 3.014 (-6.6) | 3.066 (-6.4) | **2.700 (-0.8)** | 3.521 (-10.1) | 3.304 (-19.2) | 3.395 (-23.4) | 3.350 (-20.7) | 3.078 (-8.3) |
| M3 type/token | 0.250 | 0.061 (14.9) | 0.071 (14.2) | 0.430 (-7.8) | 0.221 (2.2) | 0.331 (-6.1) | 0.543 (-22.3) | 0.508 (-19.8) | 0.062 (14.9) |
| M4 hapax | 0.693 | 0.407 (16.7) | 0.479 (19.1) | **0.691 (0.2)** | 0.585 (9.4) | 0.483 (22.2) | 0.780 (-12.5) | 0.747 (-9.0) | 0.405 (32.3) |
| M5 word length | 4.114 | **4.385 (-1.9)** | **4.382 (-1.8)** | 11.236 (-16.3) | **3.970 (1.5)** | 4.361 (-5.5) | 4.341 (-6.4) | 4.402 (-8.1) | **4.285 (-1.8)** |
| M7 Zipf | -0.682 | -0.405 (-7.9) | -0.416 (-5.8) | **-0.714 (0.7)** | -0.805 (2.5) | -0.501 (-9.1) | -0.499 (-8.2) | -0.492 (-8.4) | -0.395 (-10.8) |
| M8 doubling | 1.226 | 4.311 (-13.6) | 4.264 (-10.3) | **1.075 (0.6)** | **1.468 (-1.0)** | 12.433 (-10.7) | **0.906 (0.8)** | 12.863 (-7.9) | 4.184 (-11.0) |
| M10 line-final enriched | 6.0 | 0.5 (6.3) | 0.6 (4.5) | 0.0 (8.7) | **4.3 (1.1)** | 0.4 (6.5) | 0.0 (8.7) | 0.5 (6.3) | 0.3 (5.9) |
| M12 qo/o twin share | 0.549 | **0.677 (-1.9)** | **0.622 (-1.9)** | 0.434 (3.0) | 0.338 (2.0) | **0.566 (-0.6)** | 0.325 (8.3) | 0.438 (3.7) | 0.779 (-4.7) |
| M16 qo/o position | 0.095 | 0.035 (3.4) | 0.043 (2.5) | 0.034 (3.7) | **0.076 (0.6)** | 0.033 (3.5) | 0.026 (4.3) | 0.031 (3.4) | 0.034 (3.9) |
| M18 slot P1 | 1.036 | 1.011 (2.1) | **1.023 (1.1)** | **1.030 (0.1)** | 0.980 (3.7) | 0.981 (6.6) | 0.962 (9.6) | 0.966 (8.0) | 1.001 (3.7) |
| M20 opener once-only | 0.591 | 0.006 (18.2) | 0.473 (3.0) | **0.620 (-0.6)** | **0.509 (1.8)** | **0.532 (1.5)** | **0.559 (0.9)** | **0.589 (0.0)** | 0.004 (18.4) |
| M22 line-last JS | 0.045 | 0.067 (-2.1) | **0.059 (-1.1)** | **0.083 (-1.0)** | 0.204 (-6.5) | 0.064 (-2.8) | 0.093 (-7.2) | 0.063 (-3.0) | 0.075 (-3.3) |
| X2 lines ending m/g | 0.144 | 0.240 (-3.7) | 0.228 (-4.1) | **0.263 (-2.0)** | 0.362 (-3.7) | 0.223 (-4.5) | 0.256 (-6.2) | 0.227 (-4.7) | 0.254 (-3.9) |

Bold = reproduced. Y1-Y7 (the line metrics) are reproduced by every grille setting and by verbLat. Y2 within-line dependence is too strong in abbrLat, abbrIt and slot (z +115 to +147 vs +75). The ratio Y4 fails for rugg, slot and timmL. All 34 metrics for all 11 settings: `results54/tables.md`.

### Rule effects on the grille (EVAL)

| step | gained | lost |
|---|---|---|
| LG_grille (r53, full-corpus pools) → W_grilleF_G53 (FIT pools) | - | word length, M17 |
| W_grilleF_G53 → W_grilleF_noPO (+ LES) | word length, M12, M17 | - |
| W_grilleF_noPO → W_grilleF (+ PO) | M18 P1, M22 | M21 |

LES diagnostic, EVAL m/g line-end share (own FIT map / fallback cells): Voynich 0.170 / 0.108. W_grilleF 0.174 / 0.302. W_grilleF_G53 (single map) 0.248 / 0.270. Text sources overshoot everywhere (abbrLat 0.27 / 0.44), because their own word ends add to the remap.

## Full corpus (secondary; parameters from FIT only)

| setting | M1-M23 | X1-X4 | Y1-Y7 | all 34 | D | 15b D |
|---|---|---|---|---|---|---|
| W_verbLat | **13** | 3 | 6 | **22** | 4.32 | 2.51 |
| W_grilleF | **13** | 2 | 6 | 21 | 4.97 | 4.75 |
| grille_cell_EO (r47) | 12 | 1 | 3 | 16 | 5.70 | 19.3 (r47) |
| W_abbrIt | 11 | 2 | 6 | 19 | 4.53 | 1.79 |
| LG_grille (r53) | 11 | 2 | 6 | 19 | 5.67 | 4.97 |
| W_abbrLat | 9 | 2 | 6 | 17 | 4.21 | 2.07 |
| W_rugg | 9 | 2 | 6 | 17 | 5.08 | 1.55 |
| W_timmL | 8 | 2 | 5 | 15 | 5.96 | 1.69 |
| W_slot | 6 | 1 | 4 | 11 | 6.44 | 1.70 |

Round 53's best full-corpus row was LG_gscL with 12 of 23 and a 15b distance of 1.73. On the full corpus W_verbLat fails h1, type/token, hapax, word length mean and sd, near-copy adjacency, M10, M11, M16 and M17.

## Controls

- **Reproducibility.** The Voynich half values and their 40 halvings, recomputed with round 53's code, equal `results53` to 3e-13.
- **Fingerprint negative controls on EVAL** (recomputed; counts equal round 53's):
  - Bede 1 of 23 (3 of 34), Dante 2 (3), Timm 2 (3).
  - Within-page shuffled Voynich 13 of 23 (17 of 34). It keeps Voynich's own vocabulary. The selected setting ties it on the 23-count and beats it on all 34 (22 vs 17).
- **Y-metric controls** (round 53, metrics unchanged, not rerun):
  - shuffled Voynich: Y1 -0.38 ± 1.23, Y6 1.00, Y7 1.02;
  - Bede Y1 +6.5, Dante +30.8, hyphenating scribe +24.2;
  - ALT control Y6 0.52, PSTEM Y3/Y4 pass.

  All preregistered checks pass (round 53's SIGN failure and its PSTEM replacement still apply).
- **Planted-target positive control (EVAL): pass** (threshold ≥ 7 of 9).
  - Own setting first in 7 of 9 targets, ≥ 19 of 23 in 9 of 9.
  - The two misses are the grille ablations. W_grilleF_G53's target ranks LG_grille first. W_grilleF_noPO's ranks W_grilleF_G53 first. These settings differ only in the line-end map or the source pools.
- **G3-style separability (EVAL, all 34 entries): pass**, 0.889 (threshold 0.80).
  - All four errors are among W_grilleF_G53, W_grilleF_noPO and LG_grille.
  - Every word source is classified correctly.
  - Voynich's nearest centroid is W_grilleF. That is a resemblance, not a test.
- **Word-source sanity (FIT, read before EVAL):** every source built.
  - FIT type/token: grilleF 0.04, rugg 0.27, slot 0.51, timmL 0.47, abbrLat 0.31, abbrIt 0.18, verbLat 0.35.
  - FIT h2: 2.99, 3.29, 3.41, 3.37, 3.70, 3.56, 2.74.
  - Voynich FIT: type/token 0.25, h2 2.57.

## Limits

- The line grammar, its tables and its rule set come from round 53, whose design used full-corpus findings. Only the parameter values and the word material are blind to EVAL. "Reproduces" means "can be made to reproduce".
- The margin of the headline is one metric (13 vs 12), within the seed noise of a 23-count. The best EVAL setting (verbLat, 15) was not the FIT choice. That shows selection on FIT is noisy at this resolution.
- verbLat's word-level success comes with words 2.7 times too long. Its h2 match is a property of letter-by-letter chunk encoding, not of a Voynich-like word.
- The slot grammar is a learned 12-slot automaton, not Stolfi's or Zattera's published tables. The Rugg table and the self-citation are "-style", not the authors' programs. #44 and #45 stay open for faithful versions.
- Type/token (Rugg R, timmL p_fresh) and M20 (p_po) are calibration targets on FIT. Their EVAL results are out of sample but not independent of the fit. The p_po grid is coarse (0.25 steps). timmL's type/token cannot be lowered by p_fresh within the prereg grid.
- Sections missing from FIT (biological, astronomical, most of cosmological) cannot get a section-specific line end. Their fallback is the main reason X2 still fails.
- Ten seeds per setting. No meanings are assigned.

## Deviations (2026-11-21)

- None in the measurements. The comparison rows' full-corpus 15b distance for grille_cell_EO is quoted from round 47 (not recomputed), as in round 53.
