# Round 70r: closed lines after stripping the line edges (rule-10 rerun of round 70)

Prereg `rounds_rerun/R70r/PREREG70R_EDGE_STRIPPED_RERUN.md` (commit 4826c7da, pushed before any round-70r Voynich
number). Scripts `rounds_rerun/R70r/scripts/` (`70r0_build_scribal.py`, `common70r.py`, `70r1_voynich_grid.py`,
`70r2_seeded_controls.py`, `70r3_verdict.py`); results `results70r/` (`grid_<block>.json` in the lib_r10 schema
with every permutation draw, `prose_natural.json`, `seeded.json`, `eval_70r.json`, `tables.md`); scribal control
data `rounds_rerun/R70r/data/` (CC-BY 4.0, `NOTICE.md`). Round 70's own functions were imported
(`scripts70/701_edge_stripped.py`). No meanings are assigned; results are numbers against controls.

## Verdict

**BLIND under the preregistered rule**, because one gate family failed: the new second edge-rule model (C2b) on the
two new scribal-manuscript controls. Every other gate passed, and the Voynich side reproduces round 70 in every cell:

- **Voynich: closure holds everywhere tested.** None of the 90 primary tests (zl, strata all, hands 1-3, Currier A
  and B, x 15 stripped tests, 2,000 permutations each) is significant; smallest Holm p 1.000. The largest raw z is
  Sd W +2.38 in hand 1 (p 0.013), the word-2-from-the-edge pair round 70 already noted (+2.01). None of the 975
  robustness tests (it, rf, gc, cd, fg by stratum, zl sections, zl merge; Holm on p_z) is significant; smallest
  0.062 (text-only Sb G +3.83, 191 breaks). Pooled stripped z per transcription: zl -1.47 to +2.03, it -1.33 to
  +1.91, rf -1.90 to +0.83, gc -1.52 to +1.02, while inside the line the same operations give G +17 to +36, P +9 to
  +12, W +8 to +12 (zl; matching values in it, rf, gc). The break / within ratio is about 0 in every primary cell
  against 0.6 to 1.2 in running prose.
- **The instrument sees the effect on the Voynich itself (P1).** Making 5% of breaks continue the line (a real
  within-line successor of the previous word, plus the line-start prefix rule) is detected by the stripped tests
  in 30 of 30 seeds; 2% in 0 of 30; the unplanted false-positive rate is 0 of 30. W carries the detection (Sc W
  median +4.7 at 5%); G alone needs a planted share near 50%.
- **The closed-line negative control is no longer at its limit.** Over 200 seeds, closed-line Voynich gives a
  Holm-significant stripped test in 5.0% of seeds (Wilson 2.7-9.0%) on zl; 2.0 / 4.5 / 5.0% per hand 1-3, 1.5 / 6.5%
  in Currier A / B, 6.5 / 4.5 / 3.5% in it / rf / gc; every stripped median within +-0.9. Closed-line prose
  generators 5.0% (Bede) and 6.5% (scribal Latin); shuffled Voynich 2.5-6.0% over its six strata. Round 70's 3 of
  30 (10%) was the upper tail of a rate near 5%.
- **What failed.** Model A (round 70's decorating rule: half prepend, half overwrite, at the FIT-calibrated rates)
  masks the raw carry-over in all 10 prose texts, and stripping recovers it in 100 of 100 seeds for every one of
  them, including both scribal manuscripts. Model B (new: overwrite only, at twice the rates, line start 0.79 and
  line end 0.44) also masks in every text; stripping recovers it in 100% of seeds for Bede, Caesar, Dante,
  Decameron, Herbarium, Pittura and Pliny (Coloquios 86%), but only in **24% for the scribal Latin prose and 47% for
  the scribal Italian prose** (prereg: 80%). The prereg makes any C2b failure blind, so no verdict beyond "the
  instrument failed" is drawn from the rerun as a whole.

What this means for C1 / K42. The closure measurement keeps all of its own gates (instrument texts, 200-seed
negatives, planted continuation at 5% on the Voynich) and is reproduced per hand, per Currier language and in four
transcriptions, so **the closure itself (no dependence across the break) stands.** The convergence-map wording
"running prose with edge rules is excluded" needs a scope: it is excluded for decorating edge rules at the
Voynich's own rates (model A, every text) and for overwrite rules on printed or edited prose; it is **not shown**
for scribally written, abbreviated running prose whose edge glyphs are overwritten at twice the calibrated rate.
There the cross-break carry-over rests mainly on the edge glyphs (split words: line-end fragments that join the next
line's first word are attested 841 times against 65 shuffled) and on a W that is small to begin with (+9.5 against
+35 to +50 in the prints, because abbreviation multiplies word forms); overwriting the edge glyphs removes both.
Whether such a model fits the Voynich line edges was not tested here; model B's rates are a stress setting, not a fit.

## Controls

| gate | rule (prereg) | result |
|---|---|---|
| C1 instrument, each text on its own (2,000 permutations) | Holm-significant positive raw test (S0 x G P W) | pass for all 10 gated texts; S0 G z Bede +4.6, Caesar +7.5, Dante +28.5, Decameron +25.4, encrypted Bede +4.6, scribal Latin +9.7, scribal Italian +8.6, Herbarium +5.3, Pittura +5.8, Pliny +3.8 (Coloquios +4.4, reported); S0 W +9.5 to +49.7 |
| T1 Timm fake, zl pooled | S0 G z < 3 | +0.88 (pass); shuffled Voynich in the same cell +0.42 |
| C2 model A, 100 seeds per text | masking (median S0 G <= half natural) and recovery (>= 80% of seeds) | pass for all 10 texts: masking 1.2-10.2 vs 3.8-28.5 natural, recovery 1.00 everywhere (Coloquios 1.00) |
| C2b model B, 100 seeds per text | same | masking passes in all 10 (S0 G median -0.1 to +2.0); recovery 1.00 in 7 gated texts; **fails** scribal Latin prose 0.24, scribal Italian prose 0.47; Coloquios (reported) 0.86 |
| C3 closed-line Voynich, 200 seeds | <= 10% of seeds with a Holm-significant stripped test, every median within +-1 | pass in all 9 runs (1.5-6.5%; medians -0.61 to +0.88) |
| C4 closed-line prose + model A rules, 200 seeds | same | pass: Bede 5.0%, scribal Latin 6.5% |
| C5 shuffled Voynich, 200 seeds | same | pass in all 6 strata (2.5-6.0%) |
| P1 planted continuation on zl, 30 seeds per effect | rate >= 0.90 at e = 0.50, false-positive rate <= 0.10 | pass: 0/30 at 0 and 0.02, 30/30 at 0.05 and every larger effect |

Calibration (zl FIT half, round 70's `calibrate`): r_ls 0.395, r_le 0.219, prefix weights d 0.31, o 0.31, s 0.19,
sh (h) 0.11, t 0.09, m:g 0.86:0.14, a_alt 0.45 (round 70 on corpus 10b: 0.399 / 0.227). Edge sets for the non-EVA
files from the preregistered rule: gc PFX {g, s, 9, k, 8}, MRK {*, p}; cd {B, 2, 9, P, 8} / {6, J}; fg {2, G, P, 8, H}
/ {K, L}. The same rule on zl gives {p, dch, sch, pch, s} / {g, m}, which is not round 70's s/d/t/o/sh prefix set
(the EVA files keep the original sets).

## Voynich tables

zl / glyph, break z with the matched within-line z (30 draws) in brackets; full tables in `results70r/tables.md`.

| stratum | breaks | S0 G | Sa G | Sc G | Sc P | Sc W | Sd W | smallest Holm (15) |
|---|---|---|---|---|---|---|---|---|
| all | 3,282 | -0.31 (+35.4) | -0.29 (+17.6) | -0.00 (+17.4) | -1.37 (+9.2) | -0.03 (+8.4) | +2.03 (+1.1) | 1.000 |
| hand 1 | 1,195 | -2.28 (+10.9) | -0.44 (+5.2) | +0.75 (+5.1) | +0.90 (+1.9) | +0.64 (+3.7) | +2.38 (-0.3) | 1.000 |
| hand 2 | 1,036 | +0.79 (+25.1) | -0.68 (+13.5) | -1.10 (+13.5) | -1.18 (+7.0) | -0.95 (+6.7) | +1.95 (+1.0) | 1.000 |
| hand 3 | 881 | -0.27 (+19.7) | -0.07 (+11.5) | -0.21 (+11.5) | -0.93 (+5.7) | -0.76 (+4.5) | -0.91 (+0.5) | 1.000 |
| Currier A | 1,267 | -1.73 (+11.5) | -0.44 (+5.3) | +0.80 (+5.1) | +1.08 (+2.1) | +0.67 (+3.8) | +2.18 (-0.3) | 1.000 |
| Currier B | 1,957 | +0.81 (+37.5) | -0.92 (+20.2) | -1.56 (+20.2) | -1.93 (+10.6) | -0.67 (+7.8) | +1.18 (+1.5) | 1.000 |

Other transcriptions, pooled (within-line S0 G / Sa G in brackets): it 3,277 breaks, stripped z -1.33 to +1.91
(+33.5 / +16.4); rf 2,712, -1.90 to +0.83 (+30.7 / +15.6); gc 3,202, -1.52 to +1.02 (+30.2 / +20.3); cd 1,894, -1.45
to +2.55; fg 3,169, -0.98 to +1.65; zl merge 3,266, -1.73 to +1.64. No primary test reached Holm significance, so the
replication rule was never invoked.

Power (as preregistered): pooled G under Sa/Sc has 90% at the falsification threshold (break z >= 0.25 x
within-line); every primary stratum has >= 99% for G at prose-like carry-over (0.6 x within-line); P and W in single
strata are descriptive at the 0.25 threshold; hands 4 and 5 (60, 78 breaks) and sections under 150 breaks are pilots.

## Notes

- Sd W (word 2 from the line end vs word 2 of the next line) is the only recurring positive: +2.03 pooled, +2.38
  hand 1, +2.18 Currier A, +1.95 hand 2, never Holm-significant, and larger than the within-line value at the same
  lag (+1.1, -0.3), so it is not running-text dependence. Round 70 read it as lines knowing their neighbours
  (vertical copy effects); the 200-seed C3 shows the closed-line reordering gives Sd W medians near 0, so it is tied
  to the real line order.
- Text-only B (191 breaks) again has the largest stripped G (Sb G +3.83; it +3.47); not significant in the
  robustness family (Holm p_z 0.06); exploratory.
- The scribal controls are the first manuscript (not print) line breaks used for this question. With model A they
  behave like the prints. Their raw carry-over is G-heavy (S0 G +9.7 against a within-line +2.7: word splits make the
  break glyph pair more predictable than an in-line word boundary) and W-light.

## Limits

- The verdict is BLIND by the preregistered rule; the statements about the closure above come from gates that
  passed, not from a reinterpretation of the failed one.
- Model B is one more edge-rule model; neither model was fitted to the Voynich's own edge statistics beyond the
  calibrated rates.
- The scribal sets are HTR ground truth from 38 manuscripts (Latin 33, Italian 5; 12th-16th c.); the Italian set
  has 1,168 breaks. Equal-n truncation of the Latin set took pages round-robin over manuscripts.
- cd covers 41% and fg 75% of lines; gc / cd / fg edge sets come from a frequency rule, not from a reading of those
  alphabets.
- Labels excluded (running view only).

## Deviations

- The calibration used the ZL file (lib_r10) rather than corpus 10b (round 70), so the rates differ from round 70
  in the third decimal (noted before any statistic was read).
- None of the tests or criteria were changed.
