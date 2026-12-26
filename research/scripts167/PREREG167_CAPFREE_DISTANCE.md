> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration: Round 167. A cap-free replacement for the R107_v2 / R119 distance D

Locked 2026-11-26. No new-distance number has been computed on any corpus, simulator or Voynich half; this file is merged before the script runs. Methods round: no new corpora, no new simulator, no decipherment and no meanings. Words are symbol strings that get counted.

**Source.** Owner-suggested via the Wave-6 list (no Gemini proposal text exists for it; the parent agent wrote the proposal). Motivation: round 165 §5 and its post-hoc `scripts165/1652_cap_audit.py` (`results165/cap_audit_165.json`). For natural-language corpora 13.3–16.9 of the 26 R107_v2 metrics sit at the z cap (`lib107.ZCAP = 10`) or are undefined (treated as capped). That puts a floor of about 7.3–8.2 under D, so every language, Bede, Dante and the shuffled texts land at 7.5–8.4 and D cannot rank corpora. Round 163 reported the same compression for its period corpora.

## 1. The old distance (for reference, unchanged)

`lib107.zvec` gives `z_m = (x_m - target_m) / sd_half_m` for the 26 metrics of `lib107.METRICS` (`D_lang` one-sided: `z = min(0, z)`). `sd_half` is the round-119 bifolium-split scale (`results119/r107v2_wave3_ac.json` `split_design.sd_half`). `lib107.dist`: `D = sqrt(mean_m min(|z_m|, 10)^2)`, with an undefined `z_m` set to 10. All z vectors here come from `lib107.zvec` (imported, not reimplemented).

## 2. Candidate cap-free distances (all fixed now; no tuning afterwards)

Common rules:
- **Metric set M24** = `lib107.METRICS` minus the two label metrics `lab_o_ex` and `lab_att`. These are undefined for every corpus without Voynich-style labels, which is every language panel, so they only add a constant 10 to the old D. Simulators define them, and keeping them would score simulators and corpora on different metric sets.
- **Undefined values:** a metric undefined for an entry (NaN/None) is dropped from that entry's mean and counted, never filled with a constant. The NO-SATURATION gate (§3) limits how often this can happen.
- **Entry-level score:** for a corpus with blocks or a simulator with seeds, the distance is computed on the **mean battery vector** (nan-mean per metric over blocks/seeds). This is the convention of rounds 119/150/154/157a/161 for simulators. Per-block distances (mean ± sd) are reported beside it for corpora.
- The target for every "vs Voynich" number is the published round-119 Voynich EVAL battery (`voynich_eval_target`), the same target the earlier rounds used.

**PRIMARY: `D_A` (asinh-compressed z, no cap).** `D_A = sqrt( mean_{m in M24, defined} asinh(z_m)^2 )`. Near zero `asinh(z) ≈ z`, so Voynich own-half noise keeps its old scale (about 1). For large |z| the function grows like `ln(2|z|)`: `asinh(10) = 3.0`, `asinh(100) = 5.3`, `asinh(1000) = 7.6`. It is strictly monotone, has no bound, and needs no fitted parameter.

**Secondaries** (reported with the same gate computations; they decide nothing):
- `S1 D_A25`: the same as `D_A` on all 26 metrics, with the label metrics used when both sides define them.
- `S2 D_A(c)`: `sqrt(mean (c * asinh(z/c))^2)` for `c = 3` and `c = 0.3`. This checks sensitivity to the compression constant.
- `S3 D_raw`: `sqrt(mean z^2)` on M24 with no cap and no compression. Reported with log10.
- `S4 D_pct` (option d): for each metric, a reference ECDF built from all natural-corpus blocks (the round-165 RANKMAP blocks of all 26 corpora pooled; non-Voynich only). `D_pct = mean_m |F_m(x_m) - F_m(target_m)|`. This is bounded to [0, 1]. An ECDF value of 0 or 1 counts as "at a bound".
- `S5 D_mah`: Mahalanobis on the asinh-z vector. The correlation matrix R comes from the 30 Voynich own-half split z-vectors (§3 PC-OWN-HALF), with shrinkage `R* = 0.5 R + 0.5 I`. `D_mah = sqrt(a^T R*^-1 a / k)`, where `a` = asinh(z) over the metrics defined for the entry and `k` = their number.

## 3. Gates (all on the PRIMARY `D_A`; every gate must pass)

Calibration and gates use only non-Voynich data and Voynich own-half splits. The extra Voynich-relative numbers in a gate (Bede/Dante distances in G1 and the corpus ranking in G5) use known controls or exist only to test rank stability. They select nothing.

**G1 PC-OWN-HALF.** Voynich FIT vs EVAL on the canonical round-119 split (seed 11901), plus 30 new random equal-token stratified bifolium splits (`R119.build_equal_token_bifolium_split`, seeds 167200–167229). In each case FIT is scored against EVAL. Pass requires all three:
- canonical `D_A <= 1.5`;
- at least 90% of the splits have `D_A <= 1.5`;
- mean split `D_A <= 0.5 x min(D_A(Bede), D_A(Dante))`, where Bede and Dante are the round-165 RANKMAP mean vectors vs the EVAL target ("near the bottom of the scale").

**G2 PC-RANK-RECOVERY.** Known structure: graded corruptions of a language. Sources are `latin_bede` and `italian_dante` (`lib107.bede_words`). 30 seeds per language (seed `s = 167000 + k`, k = 0..29) each pick a random contiguous block of length L = |Voynich EVAL| (17,489 tokens). The block is relabelled with the round-165 RANKMAP (corpus unit frequency rank -> Voynich FIT unit rank; `1651_proposal_x.rank_map`, imported) and laid on the EVAL skeleton (`1631_proposal_v.lay`). Two corruption families, at levels p in {0, 0.10, 0.25, 0.50, 1.00}:
- **ORDER:** round(p·L) token positions are chosen at random and their words permuted among themselves (p = 1 is a full token shuffle).
- **GLYPH:** each unit is replaced independently with probability p by a unit drawn from the clean block's unit unigram distribution. An empty word stays non-empty.

Each corrupted block is scored with `D_A` against the clean block's battery as target; level 0 is the clean block, with D_A = 0. For each seed, Spearman rho is taken between level and `D_A` over the 5 levels. Pass requires the mean rho over the 30 seeds to be **>= 0.90 in each of the 4 cells** (2 languages × 2 families). The old capped D is computed on the same rows and reported.

**G3 PC-LANGUAGE-SEPARATION.** Round-165 RANKMAP blocks (`results165/blocks_165.json`), the 15 own-half-eligible primaries (same list as R165 PC-OWN-HALF-LANG). Block i (0..14, first half of the text) is scored against target block 15+i (second half) of the same text (own), and against block 15+i of every other source family (cross). Bede and Dante count as other families. A corpus passes if its mean `D_A_own < min over other families of mean D_A_cross`. Gate: **share of corpora passing >= 0.80**. Block-level identification accuracy is reported.

**G4 NO-SATURATION.** Natural-corpus panel: the round-165 RANKMAP blocks (26 corpora × 30) plus the round-165 NC-shuffle blocks (18 × 30). For `D_A`, a (block, metric) cell is "at a bound" if it is undefined (D_A has no other bound). Gate: **pooled share of M24 cells at a bound <= 10%**. For comparison, the same share is reported under the old rule (|z| >= 10 or undefined, all 26 metrics), and for S4 (ECDF at 0 or 1).

**G5 NC-STABILITY.** The 26 round-165 RANKMAP corpora (24 non-Latin + Bede + Dante) are ranked by `D_A` (mean vector) against the EVAL target in two ways, and both must hold:
- (a) blocks 0–14 vs blocks 15–29: **Kendall tau >= 0.80**;
- (b) 30 random halvings of the 30 block indices (seeds 167400–167429): **mean tau >= 0.80**.

The old capped D is reported on the same halvings.

**Verdict rule.** If any gate fails, the verdict is **`INSTRUMENT_BLIND`**. The script writes `results167/controls_167.json` first. In `eval` it then refuses to write any rescoring interpretation: it writes `eval_167.json` carrying only the verdict and the gates. If all gates pass, the verdict is chosen by §4.

## 4. Rescoring (only if G1–G5 pass) and the change rules

**Panels** (re-scored from stored battery vectors or stored uncapped z vectors; nothing is regenerated except the five standard controls):
- Round 165: 24 non-Latin representations plus Bede and Dante (RANKMAP mean vectors; NATIVE also reported).
- Round 163: the 11 corpora of `results163/blocks_163.json`. These are native letters, so `qo_o`, `ch_sh` and `later_rarer` are undefined and dropped. That makes them descriptive and flagged: they are not on the same metric set.
- Round 119: the simulators (`R1_v2_slot_table`, `R2_barcode`, `R2_barcode_2dom`, `R2_barcode_pos_ctrl`, `R2_prose_culpeper`, `R2_hom_prose`, `N2_cipher_negative`, `shuffled_voynich`) and the 9 world-typology languages (stored `z_scores`).
- Round 150: M0–M3. Round 154: M4a–M4c, plus the gate rows prose / shuffle / flat-bag NC. Round 157a: M5a–M5c, plus the same gate rows. Round 161: unmodified Timm & Schinner (`ts_battery_mean_vector` -> `lib107.zvec`).
- The five standard controls, computed fresh on the canonical split's EVAL skeleton: Bede, Dante, substitution-encrypted Bede (`lib107.control`), Timm-style fake (`lib107.control("timm")`), and Voynich EVAL shuffled within page (30 seeds, 167500–167529; mean, sd, z, ratio reported).

For stored z vectors, the old D is recomputed with `lib107.dist` and checked against the published D (it must agree within 0.01 or the entry is flagged).

**Change rules (fixed now).** Below, "natural language" means every round-165 representation, Bede, Dante, the round-119 world languages, and round-163's MHG/Old Czech/Old Spanish/ME letters/PCEEC/chant texts.
- **CH-K15:** some natural language has `D_A` <= the maximum `D_A` of the 30 Voynich own-half splits. If so, K15 changes.
- **CH-SIM-LANG:** some natural language has `D_A` < `D_A(M5c)`, the record simulator. If so, the conclusion "the best simulators are nearer Voynich than any plain language" changes.
- **CH-SIM-ORDER:** the simulator with the lowest `D_A` is not M5c, or Kendall tau between the old D and `D_A` across the simulator arms (R119 + R150 + R154 + R157a + R161 TS) is < 0.80. If so, the simulator ranking changes.
- **CH-NONLATIN-NEARER (R165 C7/K15 reading):** some non-Latin representation has a mean per-block `D_A` below min(Bede, Dante) by more than 2·sqrt(sd_x² + sd_ref²) (per-block sds). If so, "no non-Latin text is nearer than the European baselines" changes.

Verdicts:
- **`CAPFREE_CERTIFIED_NO_CHANGE`**: all gates pass and no change rule fires.
- **`CAPFREE_CERTIFIED_CONCLUSIONS_CHANGED`**: all gates pass and at least one fires (the firing rules are listed).
- **`INSTRUMENT_BLIND`**: any gate fails.

Reported only: the full new ranking vs the old D, the D_A own-shuffle null per primary (R165 NC blocks, 30 seeds: mean, sd, z, ratio), and all secondaries.

## 5. Fixed seeds and code

`scripts167/1671_capfree.py controls [workers]` -> `results167/controls_167.json`. `... eval [workers]` -> `results167/eval_167.json`; it refuses rescoring if any gate in `controls_167.json` is false. Imports: `lib107` (battery, zvec, dist, METRICS, control), `1191_r107v2_wave3_ac` (split builder, install_split, sd_half and target), `1631_proposal_v` (lay, run_pool), `1651_proposal_x` (rank_map, voynich_fit_rank). Seeds: those listed above. If a gate changes after a control fails, an addendum is merged before the changed gate is run, and the preregistered verdict stays the verdict.
