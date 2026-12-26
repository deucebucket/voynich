# Round 54 preregistration: which word source fills round 53's line grammar, fitted on half the quires

Written 2026-11-21, before any round-54 measurement. Refs #155, #188, #44, #45. Follows round 53 (`scripts53/REPORT53_LINE_GRAMMAR.md`). Deviations go in a dated "Deviations" section at the end of the report, never silently.

No decipherment is claimed and no meanings are assigned. "Reproduces" keeps round 37's meaning: a simulator's mean lands within 2 combined sd of the Voynich value. It does not mean the manuscript was made that way.

## Why

Round 53's line grammar (each line generated on its own: within-line junction J, prefix+stem line start LS, first-glyph alternation ALT, line-end map LE, independent twin variation TW) on grille words (`LG_grille`) reproduces 12 of 23 held-out fingerprint metrics and all 7 line metrics Y1-Y7. What still fails is mostly word-level: h2 (3.08 vs 2.62), type/token and hapax (grille vocabulary far too small), Zipf slope, doubling ratio M8 (4.2 vs 1.2). Also failing: qo/o twin share M12 (overshoot), qo/o positional asymmetry M16, slot constraint P1 M18, paragraph-opener once-only share M20 (0.004 vs 0.59), line-last distinctiveness M22, and the m/g line-end share X2, whose rate differs between the halves (0.24 FIT vs 0.14 EVAL).

Question: keeping round 53's line grammar fixed and changing only where the words come from, which word source reproduces most held-out metrics? Do a section-specific line-end rate and a paragraph-opener rule fix X2/M22 and M20? Which metrics still fail?

Already known before this file (not new measurements): every number in "Why" (round 53, `results53/`), the section x Currier and hand breakdown of the m/g line-end share on the two halves (looked at while planning: FIT herbal A 0.13, herbal B 0.24, pharmaceutical A 0.17, stars B 0.30, text-only B 0.33, cosmological B 0.30 (57 lines); EVAL biological B 0.09, herbal A 0.13, herbal B 0.33, stars A 0.33, text-only 0.04-0.06; hand 2 FIT 0.28 vs EVAL 0.11), and the paragraph-first once-only share and first-unit counts per half (0.587 FIT, 0.589 EVAL; p, pch, t, k, tch lead). No round-54 simulator has been built or run.

## Fixed from round 53 (unchanged)

- Voynich `voynich_running` 10b; quire split FIT = D E G N O S T, EVAL = A B C F H I J M Q (`common53.half_pages`).
- Fingerprint: M1-M23 (round 37) + X1-X4 (round 47) + Y1-Y7 (round 53) = 34 entries, `common37.fingerprint(..., battery=False)` on halves, `common47.xmetrics`, `common53.ymetrics`. No new scored entries.
- Line grammar: the round-53 rules J, TW, LS, ALT, LE as coded in `scripts53/sim53.py::generate`, with the FIT tables in `results53/fit.json` (junction table, prefix+stem table q 0.171, bare-stem c 0.666, first-unit map, line-end map). Re-estimated: nothing. Per word source the four round-53 parameters (lambda, p_qo/p_ch, a) are recalibrated on FIT with round 53's grids, order and one-pass rule (`531_fit.py::calibrate`), because they depend on the source.
- Scoring: Voynich value on the half's pages; sd_V from 20 page halvings of the half; simulator mean and sd over seeds 0-9; z = (V - m) / sqrt(sd_seeds^2 + sd_V^2); reproduce if |z| <= 2; D = RMS |z| capped at 10 over M1-M23 (`534_score.py::score`).

## Word material from FIT only

Round 53's grille drew its prefix/core/suffix pools from the whole corpus, so EVAL vocabulary leaked into the tables. In round 54 every source that uses Voynich material (grille, Rugg table, slot model, self-citation, codebooks of the abbreviation and verbose sources) builds it from the FIT pages only: `sim37.pools()` is replaced by the same function computed on the FIT tokens. A `grilleF` setting (round 53's grille on FIT pools) shows what this changes.

## Word sources (round-54 bases)

Each base supplies `draw(k)`: k candidate words for the current slot (k = 8 when J is on, the J rule then picks one exactly as in round 53).
- **grilleF:** round 53's grille (40-row prefix/core/suffix table per section x Currier cell, stepping pointer, fixed offsets d1, d2), FIT pools.
- **(a) rugg:** a larger, structured Rugg-style 3-part table. Per section x Currier cell, R rows of (prefix, mid, suffix) sampled from the FIT pre/core/suf pools; a grille card with 4 hole patterns (pairs of row offsets d1, d2, drawn once per cell); each word takes the prefix of row r, the mid of row r + d1 and the suffix of row r + d2 for a hole pattern drawn at random; r steps through the table. R is calibrated on FIT type/token (M3) over R in {40, 80, 160, 320, 640, 1280} before the line-grammar parameters.
- **(b) slot:** a Stolfi/Zattera-style slot grammar fitted on FIT. Twelve ordered slots; each slot emits nothing or one unit (a run of 1-3 copies of the same unit, for runs like ii, iii, ee). Parameters: P(unit | slot), P(run length | slot), P(next filled slot | last filled slot) including END. Learned by hard EM on FIT word types (token-weighted): initial P(unit | slot) from each unit's mean relative position in the word; each word aligned to the slots monotonically by dynamic programming (Viterbi, strictly increasing slots); re-estimate; 15 iterations; add-0.1 smoothing over units seen in FIT. Words with rare glyphs (`@`, `'`) are left out. Generation: walk the slots by the transition table, emit units independently given the slot. Reported: share of FIT tokens whose best alignment uses only units with P(unit | slot) >= 0.01 ("slot conformance"). No free parameter beyond the slot count (fixed at 12, Zattera's number).
- **(c) timmL:** Timm-Schinner self-citation restricted to the line. The first word of a line is fresh (FIT pre + core + suf sample, `sim37.fresh_word`); each later word is fresh with probability p_fresh, else a copy of a word already written on the same line with 1-2 round-36 edits (`sim37.edit`, FIT pools). Copying never reaches outside the line. p_fresh is calibrated on FIT M3 over {0.1, 0.2, 0.3, 0.5, 0.7} before the line-grammar parameters.
- **(d) abbrLat / abbrIt:** round-37 F2 `abbr_heavy` (prefix/ending signs, contraction of the 40 most frequent long words, suspension), FIT codebook. abbrLat on Pliny (as round 37), abbrIt on the lib10 Italian prose (Boccaccio) with the same sign set. One text stream per corpus.
- **(e) verbLat:** round-37 F1 `verbose_bede` (each Latin letter of Bede becomes a positional chunk of 1-3 Voynich units: initial, medial, final codebooks), FIT codebook.
- Text sources (d, e): each line takes a contiguous chunk of the stream from a random offset (round 53). With J on, the candidates are the next 8 words of the chunk; the word J picks is consumed, so the text order is permuted only inside an 8-word window and the vocabulary and word frequencies are kept.

## Two added line rules (the "G54" grammar = round-53 rules + LES + PO)

- **LES section-specific line end:** the round-53 line-end excess map is estimated separately per section x Currier cell on FIT, for cells with at least 100 eligible FIT lines; otherwise per section (>= 100 lines); otherwise per Currier language; otherwise the round-53 map. Same deficit/excess remap rule as LE. No free parameter. Prediction stated now: EVAL sections absent from FIT (biological, astronomical) fall back to the Currier-language rate, so the EVAL m/g share is expected to stay too high there.
- **PO paragraph opener:** for the first word of a paragraph-initial line, with probability p_po the word is replaced by an opener: first unit drawn from the FIT paragraph-first first-unit distribution, followed by a source word (replace its first unit or prepend, probability 0.5 each, as round 37's opener rule); redrawn up to 20 times until the word has not been written before in the corpus. p_po is calibrated on FIT M20 over {0, 0.25, 0.5, 0.75, 1}, after the round-53 parameters.

## Settings (9; seeds 0-9 scored, seed 10 = planted target; generator seed 54000 + 100 x index + seed)

1 `W_grilleF`, 2 `W_rugg`, 3 `W_slot`, 4 `W_timmL`, 5 `W_abbrLat`, 6 `W_abbrIt`, 7 `W_verbLat` (all with G54);
8 `W_grilleF_G53` (round-53 rules only, no LES, no PO), 9 `W_grilleF_noPO` (G54 without PO). 8 vs 9 isolates LES; 9 vs 1 isolates PO.
Comparison rows, not refitted, fingerprints read from `results53/fingerprints.jsonl` (same protocol): round 53 `LG_grille` (12 of 23 EVAL) and round 47 `grille_cell_EO` (12 of 23 EVAL).

## Scoring and selection

- **Selection:** the round-54 setting with most M1-M23 reproduced on FIT, ties by D on FIT. **Headline:** its EVAL M1-M23 count against `LG_grille`'s 12 under the same protocol. Also reported: EVAL counts for every setting, X1-X4, Y1-Y7, all 34, per-metric z, and which metrics fail. The word-level group (M2 h2, M3 type/token, M4 hapax, M7 Zipf, M8 doubling) is reported per source.
- **Secondary, full corpus:** the seven G54 word-source settings scored on the full corpus against round 47's Voynich values (Y1-Y7 with round 53's split sd), parameters still from FIT, with the 15b distance.
- Diagnostic (not counted): X2 on the EVAL pages of the cells LES has a FIT estimate for, and on the fallback cells, for `W_grilleF` and `W_grilleF_G53`.

## Controls

- **Reproducibility of the fixed parts:** the Voynich half values and the 40 halvings are recomputed with round 53's code and must equal `results53` (to rounding).
- **Fingerprint negative controls on EVAL:** Bede, Dante (on the Voynich skeleton, round-53 D2), Timm, shuffled Voynich (10 seeds) scored like a setting; expected to reproduce few metrics, except that the shuffle keeps Voynich's vocabulary (round 53: 13 of 23). Recomputed with round 53's code; must equal round 53's counts.
- **Y-metric controls:** the Y metrics are unchanged; round 53's control checks (`results53/controls.json`: shuffled Y1 |z| < 2, Y6/Y7 near 1, Bede/Dante Y1 > 2, HYP/ALT/PSTEM pass) carry over and are restated, not rerun.
- **Planted-target positive control:** for each of the 9 settings, seed 10 restricted to EVAL is the target, sd from 10 page halvings of it; pass if own setting ranks first (count, then D, over the 11 settings) and reproduces >= 19 of 23 in at least 7 of 9 targets.
- **G3-style separability:** nearest centroid on standardized EVAL vectors (all 34 entries), train seeds 0-6, test 7-9, over the 11 settings. Criterion: setting accuracy >= 0.80 over the 9 new settings.
- **Word-source sanity (FIT, before EVAL is scored):** each source's FIT type/token and h2 are printed in the fit log, so a source that failed to build is caught before any held-out number is read.

## Verdict rules

- "A better word source improves on round 53 out of sample" if the selected setting's EVAL M1-M23 count exceeds `LG_grille`'s 12; "equal" or "worse" otherwise.
- Per source: which word-level metrics (M2, M3, M4, M7, M8) it reproduces on EVAL.
- "LES transfers" if `W_grilleF_noPO` reproduces X2 on EVAL and `W_grilleF_G53` does not; "PO works" if `W_grilleF` reproduces M20 on EVAL and `W_grilleF_noPO` does not.
- Registry: one sentence each for the contenders touched (rugg-table-grille, timm-schinner-generator, latin-scribal-abbreviation, verbose-cipher-naibbe); SCOREBOARD regenerated with `hypotheses/scoreboard.py`.

## Limits stated in advance

- The line grammar and its tables come from round 53, whose design used full-corpus findings (rounds 47, 51). Only parameter values and word material are blind to EVAL. "Reproduces" means "can be made to reproduce".
- The slot model is a learned 12-slot automaton in the spirit of Stolfi and Zattera, not their published tables; the Rugg table is Rugg-style, not Rugg's own; the self-citation is Timm-Schinner-style restricted to the line, not their program (#44, #45 stay open for faithful versions).
- M3 (Rugg R, timmL p_fresh) and M20 (PO) are calibration targets on FIT; their EVAL reproduction is out of sample but not independent of the fit.
- Ten seeds per setting; the best of 9 settings is selected on FIT, not on EVAL. No meanings are assigned.
