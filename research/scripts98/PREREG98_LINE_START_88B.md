# Round 98 preregistration: line-start forms with a corrected carving and prefix set (round 88b; issue #371, refs #327)

Written 2026-11-22 and merged before any round-98 statistic is computed on the Voynich text. Refs #371 (review 3 proposal 2, `review/REVIEW_80_94.md` section 1 and section 5 test 2; reference scripts `review/fixes80/r88_family_carving.py`, `r88_family_carving_D.py`) and #327 (round 88). Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Why

Round 88 (`scripts88/REPORT88_LINE_START_72B.md`) labelled the line-start s/d/t/o forms "neither a spelling rule nor a selected set as modelled (set side)": the spelling rule was rejected on prefix-specific selection, stem conservation and family-ratio dispersion, while a selected set fitted the first two. Review 3 found that this rests on the stem family:

1. **Carving.** lib10 writes d + ch, t + ch, s + ch as one unit (`dch`, `tch`, `sch`; `scripts10/lib10.py:76`), so `dchedy` is (dch, e, d, y) and is never counted in the chedy family. The "ch-/edy-families avoided at line start" were families whose prefixed forms were written as one unit.
2. **Prefix set.** y is not in round 88's set (s, d, t, o, sh) although it is 0.175 of line-start first units against 0.036 mid-line (full corpus); o and sh, which are in the set, are depleted at the line start.
3. **Narrow spelling model.** Round 88's spelling rule prefixed only words that were already one of ten bare stems, so its prefixed mass was bounded (R 0.03 to 0.05 against Voynich 0.18); its rejection on S was close to built in.

**Question (unchanged from round 88).** With the carving and prefix set corrected and a spelling model that may act on any word, is the line-start pattern (1) a stem-dependent **spelling rule** applied to whatever word starts the line, (2) a **selected line-start set**, or (3) a **layout / wrap** effect, or a combination?

**Known before this file (disclosure).** All round-72 and round-88 numbers. Review 3's reruns (EVAL, length-matched, prereg R, 30 nulls): with dch/tch/sch split and the set (s, d, t, y), chedy family ratio 0.11 to 0.92, chol 0.34 to 0.74, z_S 36.5, z_Cs 21.5 to 5.3, D 0.89 to 0.38, B18 11, R 0.385; full corpus z_Cs 26.7, D 0.69, B18 7; 10-seed re-calibrated round-88 models: 10-stem spelling rule z_Cs 0.8 ± 1.0, D 0.30 ± 0.06; set z_Cs 22.2 ± 5.1, D 0.63 ± 0.08 (and the per-stem tables in `review/fixes80/r88_family_carving*.log`). The full-corpus first-unit table (`review/checks80/check88_y_prefix.py`, round 86). The author of this round has computed only eligible-line counts by quire half and Currier language (FIT A 581, FIT B 1,116, EVAL A 696, EVAL B 854; metadata, not a statistic) and a run-time test on the Timm corpus. No round-98 statistic (FIT rule, calibration, any measure, any per-stem ratio under the new spelling model, any Currier stratum under the corrected family) has been computed on the Voynich text.

## Data and definitions

Everything is round 88's (`scripts88/PREREG88_LINE_START_72B.md`, code `scripts88/880_lib.py`, imported, not reimplemented) unless stated.

- **Voynich**: corpus 10b `voynich_running` (`scripts51/common51.py::voynich()`), round-51 eligible lines, LS = first token, MID = positions 2 to n-1.
- **Carving rule (new).** In every word, at every position (line start and mid-line alike), a **word-initial** lib10 unit `dch`, `tch` or `sch` is split into `d` + `ch`, `t` + `ch`, `s` + `ch`. Word-internal `dch` / `tch` / `sch` and the units `pch`, `fch`, `cth`, `ckh`, `cph`, `cfh` are left as they are (p and f are not candidate prefixes; a word-internal split cannot change a first unit). Splitting at every position, not only at the line start, keeps the mid-line reference and the line start on the same carving. Applied to the Voynich text, the Timm corpus and the shuffled controls; natural texts are letters and need no split.
- **Prefix sets (new).** **PFX4 = (s, d, t, y)** (primary) and **PFX6 = (s, d, t, y, o, sh)** (the set with o and sh; secondary but run in full). Letter corpora use the same letters: PFX4_P = (s, d, t, y), PFX6_P = (s, d, t, y, o, h). **FIT rule check** (#371): on Voynich FIT, re-carved, the first units of words of >= 2 units with at least 30 line-start occurrences whose line-start share / mid-line share exceeds 1.5. It is computed and reported first. If it returns a set other than PFX4, that set is additionally scored on Voynich (part A and M1-M5, EVAL and full) as a sensitivity row, without models; PFX4 stays primary.
- **Stems and families**: stem X = unit string whose first unit is not in the prefix set, no `@` unit; family F(X) = {X} + {u + X : u in PFX}. Length matching (LM) and R_prereg as round 88. Top 18 stems by N m_LM(F(X)).
- **FIT / EVAL**: round 53's quire split. EVAL primary, full secondary, FIT calibrates.
- **Base corpora per scope.** Every operation (shuffle, spelling, set, wrap, null operation) acts within a page, so a scope is scored on a corpus restricted to its pages (equivalent in distribution to filtering lines of the full corpus; faster). Currier strata use the scope's pages with a Currier line filter.

## Simulated scribes (calibrated on FIT, LM, per prefix set)

All start from the within-page shuffled corpus of the scored scope.

- **SPELL (new: any-word stem-dependent spelling rule).** For each of the FIT stems (`stems_lm`, up to 40 with N m_LM(F) >= 10) the rule converts a bare line-start X into u + X with probability a_X(u) = max(0, s_LS(u | F(X)) - s_MID(u | F(X))) / s_MID(X | F(X)), where s are the within-family shares at the line start and in the LM mid-line reference (rates normalised to sum 1 if they exceed it). Every other bare word gets a residual stem-independent rate r(u), fitted the same way from the pooled within-"other words" shares. Simulation: on every eligible line, a bare first word (not P-initial, no `@`) gets prefix u with its rate; prefixed words are left as they are. Every word stays in its own stem family, so stem mass is conserved by construction; the prefixed mass is not bounded by ten stems.
- **SET** (round 88): replace the line-start word with probability q by a draw from the FIT excess-weighted P-initial vocabulary.
- **WRAP** (round 88): greedy re-flow of each page's shuffled stream into the real line widths.
- **SPELL+WRAP, SET+WRAP**: wrap first, then the operation.
- **SPELL10** (planted positive control, round 88's 10-stem rule on bare stems, FIT-calibrated under the new carving and set).

Seeds: calibration 30 per model, 98200 + 100 k + j (k = 0..4 in the order SPELL, SET, WRAP, SPELL+WRAP, SET+WRAP), validation 30 per model, 98700 + 100 k + j; the same seeds for PFX4 and PFX6 (paired). Each simulated corpus has its own 30-replicate null (seed 1,000,000 + 100 x seed). Full scope: the calibration seeds rebuilt on the full skeleton. Currier A and B: models calibrated on FIT pages with that language's line filter and scored on EVAL pages with the same filter; seeds + 10,000 (A) and + 20,000 (B), 30 calibration and 30 validation each.

## Measures (as round 88; LM unless stated)

M1 length signature lambda; M2 z_S (S against own shuffle + operation null); M3 z_Cs (stem conservation over the top-18 families + remainder, against the own shuffle null without operation); M4 family-ratio dispersion D; M5 band share B18 (secondary, reported, not gated). Descriptive: Spearman(log family ratio, log mid-line frequency), share of the departure removed by LM, the #371 predictions (spelling: B18 >= 14 and z_Cs inside the SPELL spread; set: D > 0.6 and z_Cs far outside the SPELL spread).

## Classification (fixed before Voynich; per prefix set and per scope)

For each model j (5) and measure k in {M1, M2, M3, M4}: mean and sd over the 30 calibration seeds; Voynich z_jk; two-sided Gaussian p; **Holm over the 20 cells**; model j **fits** k if its Holm-adjusted p >= 0.05. Per-measure statement: the models that fit. Spelling vs set (on M3 and M4): "spelling rule" if SPELL or SPELL+WRAP fits both and SET and SET+WRAP are each rejected on at least one; "selected set" in the mirror case; "undecided (both fit)"; "neither as modelled". Layout component: a +WRAP model fits M1 and pure SPELL and pure SET are rejected on M1. Models fitting all four measures are listed. All as round 88.

**Headline.** PFX4 EVAL is primary. If PFX4 and PFX6 give the same spelling-vs-set statement on EVAL, that is the verdict; if they differ, the verdict is "prefix-set dependent" with both statements. Full corpus and Currier A / B are reported beside it with their own labels (not in the headline unless they agree).

## Gates (validation seeds, scored against the calibration distributions, before any Voynich number)

- **G-own**: each model fits its own validation seeds (Holm over its 4 measures) in >= 80% of 30.
- **G-ss**: in >= 80% of SPELL and SPELL+WRAP seeds the layout-matched SET model is rejected on M3 or M4, and the mirror (SET, SET+WRAP seeds reject the layout-matched SPELL model on M3 or M4).
- **G-lay**: in >= 80% of WRAP seeds pure SPELL and pure SET are each rejected on M1 or M2; in >= 80% of SPELL and SET seeds WRAP is rejected on M2.
- **G-pos (planted rule)**: in >= 80% of 30 SPELL10 seeds (99200 + j) the spelling-vs-set statement is "spelling rule". The planted set is SET's own validation seeds (G-own, G-ss).
- **Shuffled Voynich** (30 seeds 98600 + j, re-carved, EVAL): M2 and M3 not Holm-significant (over the two) in >= 90%. lambda is reported, not gated (round 88 D1: the shuffled base sits at about 0.985, not 1).
- **Timm** (re-carved; EVAL and full; own 30-replicate null): M2 and M3 not Holm-significant; reported; a failure is disclosed and does not change a model classification (the classification is calibrated on simulations).
- **Natural line-broken texts** (Herbarium 1485, Della Pittura full; Pliny first pages >= 1,600 eligible lines for M1-M5, full text for part A; letter prefix sets): layout references for every measure, nearest model reported; part A natural gate g_nat = max over the three (phi_ex_LM + 2 null sd), per prefix set, written to `results98/` before the Voynich script runs. Voynich EVAL phi_ex_LM > g_nat reads "beyond natural layout".
- Also reported: ADD (free prefix at FIT clipped rates, 98630 + j) and LEX-freq (98660 + j), 30 seeds each, nearest model.

Consequences: G-ss or G-pos fails -> spelling vs set "inconclusive (instrument)" for that prefix set and scope; G-lay fails -> layout "inconclusive (instrument)"; G-own fails for a model -> statements that need that model to fit are "inconclusive (instrument)"; shuffled gate fails -> M2 and M3 statements "inconclusive (instrument)". Per Currier language the gates are computed on that language's validation seeds and apply to that language's statements.

## Part A (reported)

The round-72/88 battery C, B, S, P, phi_ex (R_prereg) on Voynich EVAL, full and FIT (LM; EVAL also unmatched) and Currier A / B (full, LM), per prefix set, 200-replicate nulls (seeds 98000-98199), Holm over {C, B, S, P}. Per-stem family tables (top 18, LM) for EVAL and full, both prefix sets, beside round 88's.

## Outputs

`scripts98/980_lib.py` (carving, prefix sets, any-word spelling rule, base corpora), `981_rule_natural.py` (FIT rule check, natural gate), `982_models.py` (calibration and validation simulations, Currier models, planted rule, controls, natural references, Timm), `983_voynich.py` (Voynich part A and measures), `984_verdict.py` (gates, Holm, classification, tables). Results in `results98/` (new files only; `results88/` is not touched). CPU only, at most 2 processes, `nice -n 10`. No network calls. Order: 981 and 982 written before 983 runs.
