> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 167 Report: a cap-free replacement for the R107_v2 / R119 distance D

**Preregistration:** `scripts167/PREREG167_CAPFREE_DISTANCE.md` (PR #609), merged before any new-distance number was computed. **Addendum A:** `scripts167/PREREG167_ADDENDUM_A.md` (PR #610), merged after the controls run and before `eval`. It does not change the verdict.
**Source:** owner-suggested via the Wave-6 list. There is no Gemini proposal text; the parent agent wrote the proposal. The motivation is the round-165 cap audit (`scripts165/1652_cap_audit.py`).
**Scripts:**
- `1671_capfree.py`: `controls` writes `results167/controls_167.json`; `eval` writes `results167/eval_167.json`.
- `1672_split_diag.py`: exploratory, post hoc; writes `results167/split_diag_167.json`.

Block rows are in `results167/work/`. Methods round: no new corpus, no new simulator. No meanings are assigned anywhere.

## Verdict

**`INSTRUMENT_BLIND`** (the preregistered verdict). Four of the five gates pass. G5 NC-STABILITY fails on its first-half vs second-half arm: Kendall tau 0.649 < 0.80.

So the new distance `D_A` is not certified as a replacement for D, and no K15, C7 or simulator conclusion is changed by this round. The rescoring numbers below were written only under Addendum A. They are **descriptive and not certified**.

## Primary distance (fixed in the prereg)

`D_A = sqrt( mean_{m in M24, defined} asinh(z_m)^2 )`

- `z_m` comes from `lib107.zvec`: the round-119 `sd_half` scale against the published round-119 Voynich EVAL target, with `D_lang` one-sided as before.
- `M24` = the 26 R107_v2 metrics minus the two label metrics. These are undefined for every corpus without labels, so under the old D they only added a constant 10.
- An undefined metric is dropped from the mean and counted; it is never filled with a cap.
- There is no cap and no fitted parameter. `asinh(z) ≈ z` near 0, and `asinh(10) = 3.0`, `asinh(100) = 5.3`.
- Entries are scored on their mean battery vector over blocks or seeds.

**Secondaries** (reported only):
- `D_A25`: all 26 metrics;
- `D_A` with compression constant c = 3 and c = 0.3;
- `D_raw`: RMS z with no cap;
- `D_pct`: mean ECDF-percentile distance against the natural-corpus blocks;
- `D_mah`: Mahalanobis on asinh z, using the correlation from the own-half splits with 0.5 shrinkage.

## 1. Gates

| Gate (prereg) | Criterion | D_A result | Old capped D, same data | Pass |
|---|---|---|---|---|
| G1 PC-OWN-HALF | canonical ≤ 1.5; ≥ 90% of 30 splits ≤ 1.5; mean split ≤ 0.5 × min(Bede, Dante) | canonical 0.873; 30/30 ≤ 1.5 (mean 0.870, sd 0.002); ratio 0.870 / 3.097 = 0.28 | canonical 0.983; splits mean 1.010 | pass (**see §3: uninformative**) |
| G2 PC-RANK-RECOVERY | mean Spearman (level vs D) ≥ 0.90 in all 4 cells, 30 seeds each | Bede ORDER 0.980, Bede GLYPH 0.973, Dante ORDER 0.960, Dante GLYPH 0.937 | 0.923, 0.970, 0.947, 0.927 | pass |
| G3 PC-LANGUAGE-SEPARATION | ≥ 80% of 15 corpora have own other half nearest | 15/15 = 1.00; block identification accuracy 0.88; D_A own 1.41–2.24 vs nearest other 1.93–2.68 | 14/15 = 0.93 | pass |
| G4 NO-SATURATION | ≤ 10% of M24 cells at a bound (1,320 natural blocks) | 1.98% (undefined only) | **57.2%** of cells capped or undefined | pass |
| **G5 NC-STABILITY** | Kendall tau ≥ 0.80 for (a) blocks 0–14 vs 15–29 and (b) the mean over 30 random halvings (26 R165 corpora) | **(a) 0.649**; (b) 0.833 (sd 0.036, min 0.766) | (a) 0.551; (b) 0.751 | **FAIL** |

G2 detail, D_A mean by corruption level (0 / 10 / 25 / 50 / 100%):

| Cell | D_A by level |
|---|---|
| Bede ORDER | 0 / 0.95 / 1.20 / 1.42 / 1.57 |
| Bede GLYPH | 0 / 1.64 / 2.06 / 2.20 / 2.27 |
| Dante ORDER | 0 / 1.32 / 1.58 / 1.82 / 1.90 |
| Dante GLYPH | 0 / 1.98 / 2.26 / 2.41 / 2.43 |

Each step's sd over the 30 seeds is 0.07–0.14. The curve is monotone but flattens at high corruption, because asinh compresses large z.

**Why G5 fails.** Arm (a) compares the first and second halves of each text. These are different content, for example different books of a Bible. The 26 corpora sit inside a narrow D_A band, 3.10–3.79 on the mean vector, and moving from one part of a text to the other shifts a corpus by up to ±0.27. Armenian moves from rank 15 to rank 2, Syriac from 16 to 6, and Chinese hanzi from 3 to 11 (`g5_rank_displacement` in `eval_167.json`). D_A is more stable than the old D on both arms, but it does not reach the preregistered 0.80 on arm (a). So D_A still cannot rank natural languages by nearness to Voynich in a way that survives a change of text section.

## 2. Descriptive rescoring (Addendum A; NOT certified, no conclusion drawn)

The table shows 77 entries in total: every panel entry plus the fresh standard controls. These are the top 12 by D_A, with the old capped D on the same mean vectors (the published values are reproduced to within 0.01 for every stored-z entry).

| D_A rank | Entry | D_A | Old D (rank) |
|---|---|---|---|
| 1 | Voynich FIT vs EVAL (R154 gate-1 sanity row) | 0.873 | 0.983 (1) |
| 2 | M5c (R157a) | 1.829 | 4.059 (2) |
| 3 | M5b (R157a) | 1.966 | 4.684 (3) |
| 4 | M4c (R154) | 1.981 | 5.068 (5) |
| 5 | M5a (R157a) | 2.039 | 4.950 (4) |
| 6 | M3 markov leaf-turn (R150) | 2.099 | 5.433 (9) |
| 7 | M4b (R154) | 2.107 | 5.293 (6) |
| 8 | M4a (R154) | 2.186 | 5.709 (12) |
| 9 | M1 (R150) | 2.210 | 5.995 (17) |
| 10 | M2 (R150) | 2.215 | 5.936 (16) |
| 11 | shuffled Voynich EVAL (fresh, 30 seeds) | 2.258 | 5.381 (7) |
| 12 | R154 gate-2 shuffled control | 2.275 | 5.471 (10) |

Further down:
- R2_barcode_2dom 2.287, Timm & Schinner (R161) 2.465 and R1_v2 2.960.
- The nearest natural language is Dante (R119/CTL 2.900; R165 RANKMAP 3.097), then Old Czech (R163) 3.029 and MHG 3.070.
- The nearest non-Latin representations are Vedic akshara 3.180 and OCS 3.181, then Bede 3.183. The farthest is Akkadian 3.793.
- Kendall tau between old D and D_A over all 77 entries is 0.727. Over the 19 simulator arms it is 0.871.

What would have changed if the gates had passed: nothing. All four change rules evaluate to *not firing*:
- CH-K15: no natural language ≤ 0.873.
- CH-SIM-LANG: no natural language < M5c's 1.829.
- CH-SIM-ORDER: M5c is still the best simulator, with tau 0.871.
- CH-NONLATIN-NEARER: no non-Latin text sits below Dante's 3.108 by 2 pooled sd.

Under D_A the qualitative picture matches the old D: Voynich own half, then the barcode / M-series simulators, then shuffled Voynich, then prose encodings and languages.

There are two descriptive differences:
1. **Shuffled Voynich drops behind most simulators.** It is 11th under D_A, against 7th under the old D. The M3, M4a, M1 and M2 simulators move ahead of it.
2. **The natural-language block no longer piles up at the cap.** It spans 2.90–3.79, and the own-shuffle null of each R165 primary now resolves word order for some texts (z −0.98 to +4.82, ratio 0.99–1.10; Akkadian +4.8, Tibetan +4.8, Greek NT +3.1).

The R163 entries and the R119 world-language entries run on native letters. 3–4 of their M24 metrics are undefined and dropped, so they are not on the same metric set (flagged in the JSON).

Secondaries:
- `D_mah` and `D_raw` keep the same top order: own half, then M5c, then M5b/M4c.
- `D_pct` puts M5a and M3 below the Voynich own-half row (0.079 vs 0.085). Percentile distance against a natural-language reference cannot resolve the Voynich region, because every Voynich-like value sits at the edge of the reference distribution.

## 3. Post-hoc finding: the R119 "random" splits are not random (Addendum A §2; `1672_split_diag.py`)

`R119.build_equal_token_bifolium_split(seed)` assigns bifolia greedily in descending order of token count. The seed only breaks exact ties and places the label-only pages. The 30 R119 `sd_half` seeds and the 30 G1 seeds each give only **2 distinct running-text FIT page sets** (`split_diag_167.json`).

Three consequences:
- R119's `sd_half_m` is essentially one split's |FIT − EVAL| per metric. That makes every own-half |z| ≈ 1 by construction: D_A ≈ asinh(1) = 0.88 and the old D ≈ 1.0.
- The spread in old own-half D reported by rounds 119–165 (0.976–1.061) comes from the label-only pages, not from the running-text halves.
- G1 therefore passes formally but is uninformative. The same holds for the PC-OWN-HALF controls of rounds 119–165.

As a check, 30 genuinely random equal-token page halves (`lib107.page_split`, seeds 167600–167629) give:

| Distance | Mean ± sd | Range or share |
|---|---|---|
| D_A | 1.22 ± 0.17 | 0.72–1.51; 29/30 ≤ 1.5 |
| Old D | **2.58 ± 0.53** | (not ~1.0) |

Median |z| is 0.77, and 13.6% of |z| values are above 3. These page halves are not stratified, so they overstate the heterogeneity of a stratified split somewhat. Even so, the true own-half floor is well above 1. On D_A the gap between the Voynich own-half floor and the record simulator M5c is 1.22–1.51 vs 1.83, not 0.87 vs 1.83.

## 4. Limits

1. **The verdict is `INSTRUMENT_BLIND`.** Every number in §2 is descriptive. D_A is not certified as a replacement for D, and it cannot rank natural languages stably across text sections (G5a).
2. **`sd_half` is unchanged.** The prereg fixed the round-119 scale. §3 shows that this scale comes from essentially one split, so it is not a sampling sd. A cap-free distance built on it inherits that defect. Recalibrating `sd_half` on genuinely random stratified splits is the obvious next round, and it should come before any further distance redesign.
3. **The S5 Mahalanobis correlation** was estimated from the same 30 near-identical splits, so it is close to degenerate.
4. **Mixed bases.** Simulator entries are scored from stored mean-vector z (R119/R150/R154/R157a, rounded to 3 decimals) or from the stored mean battery vector (R161). Corpora are scored from block batteries. All of them use mean vectors.
5. **Native-letter panels (R163, R119 world languages)** drop `qo_o`, `ch_sh` and `later_rarer` as undefined, so they are not on the same metric set as the RANKMAP panel.
6. **Code note.** `eval` was edited after the controls run, as Addendum A specifies, so that it writes the descriptive rescoring under `addendum_a_descriptive` instead of refusing. No gate computation was changed.

## 5. Convergence summary (for `hypotheses/convergence.md`)

Round 167 tried to replace the cap-saturated R107_v2 D with a cap-free asinh-compressed distance, D_A. D_A passed own-half (formally), rank recovery on graded corruptions (Spearman 0.94–0.98), language separation (15/15) and no-saturation (2.0% of cells vs 57.2% capped under the old D). It failed rank stability across text halves (tau 0.649 < 0.80), so the verdict is `INSTRUMENT_BLIND` and no conclusion changes.

Descriptively, the D_A order matches the old D (own half 0.87 < M5c 1.83 < M-series < shuffled Voynich 2.26 < languages 2.90–3.79), and none of the four preregistered change rules would fire.

A post-hoc finding matters for all of rounds 119–166: the R119 bifolium "random" split builder is nearly deterministic (2 distinct running-text splits across 30 seeds). So `sd_half` is a single-split difference, and the own-half D ≈ 1 holds by construction. Genuinely random page halves give old D 2.58 ± 0.53 and D_A 1.22 ± 0.17.
