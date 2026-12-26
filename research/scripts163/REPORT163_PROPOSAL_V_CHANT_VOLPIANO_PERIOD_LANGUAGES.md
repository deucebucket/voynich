> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 163 Report: Proposal V. Pre-1450 chant / Volpiano music test (#87) and period-matched languages / real code-switching (K15 / K16)

**Preregistration:** `scripts163/PREREG163_PROPOSAL_V_CHANT_VOLPIANO_PERIOD_LANGUAGES.md` (PR #589) and `PREREG163_ADDENDUM_A.md` (PR #595). Both were locked before any Voynich number for this round was computed. Addendum A was written after the controls-only run and before `eval`.
**Source:** Gemini's Proposal V (Wave 5h), with background in the deep-research findings folder ([removed]) (`DR-10_chant_music_corpora.md`, `DR-08_09_code_switched_period_corpora.md`, `Prompt24_iberian_occitan_corpora.md`, `Prompt28_global_nonlatin_corpora.md`).
**Scripts:** `1630_fetch_period_corpora.py` (fetch), `common163.py` (corpus builders), `1631_proposal_v.py` (`controls` → `results163/controls_163.json`, then `eval` → `results163/eval_163.json`), `1632_addendum_a_nc_melody_diag.py` (→ `results163/addendum_a_nc_melody_diag.json`). Block-level rows: `results163/blocks_163.json`, `results163/k16_controls_blocks_163.json`.

No meanings are assigned. Notes, syllables and words are symbols that get counted, and every result is a number set against controls.

Owner hypotheses. #87: [project hypothesis, see Research Questions in the ledger] #66: [project hypothesis, see Research Questions in the ledger]

## Verdict

| Part | Verdict |
|---|---|
| **Arm 1: chant and Volpiano (#87)** | **CHANT_MUSIC_FALSIFIED**, under Addendum A. All 4 chant representations sit at R107_v2 D 7.68–8.20, well above 6.0 (p_holm ≈ 0), and each diverges from Voynich on 2–3 of the 4 core axes |
| **Arm 2: K15 (period languages, R107_v2 D)** | **K15 holds.** All 5 pre-1450 / 15th-century corpora sit at D 7.59–7.90, well above 6.5 (p_holm ≤ 3e-128). None closes (D < 5.5: p_holm = 1.0) |
| **Arm 2: K16 (real code-switching)** | **INSTRUMENT_BLIND.** The round-13 detector cannot tell real 15th-century code-switched letters from monolingual ones (best power 0.17 against a 0.80 gate) |
| **Arm 2 overall** | **K15_HOLD_K16_BLIND** (`K15_K16_CERTIFIED` could not be reached: the Nahuatl leg is DEFERRED) |

## External data

| Used | Source / licence | What was built |
|---|---|---|
| CantusCorpus v1.0 (GitHub release v1.0; LINDAT 11234/1-6041; CC BY-NC-SA 4.0) | 888,010 chant records, 2,278 sources | Pre-1450 rule (num_century ≤ 14, or explicitly first-half 15th c.): 1,187 sources. 484,042 full-text occurrences (5.99 M words), 41,785 distinct cantus_id texts (0.71 M words), 36,726 melodies with ≥ 20 notes (1.35 M syllable tokens; 0.55 M word-melody tokens) |
| PCEEC2 (github.com/beatrice57/pceec2; terms of the 2006 OTA release) | parsed `.psd` | 1,025 letters ≤ 1500. 406 contain `(FOREIGN (FW …))` passages (197,591 words, 1.5% foreign tokens). 30 of those have ≥ 3% foreign tokens (11.2% foreign). 619 are monolingual (190,751 words) |
| ReM v2.1 (Zenodo 13982324; CC BY-SA 4.0) | TEI | Middle High German 1050–1350: 406 texts, 2.29 M words |
| DIAKORP v5 via HistCorp (Zenodo 10013189; CC BY-NC-SA 4.0) | dated txt | Old Czech, texts ending ≤ 1438: 10 texts, 0.55 M words |
| OSTA / HSMS (GitHub; CC BY-NC-SA 4.0) | transcriptions + codex tables | Castilian manuscripts with SPDT-fin ≤ 1450: 86 codices, 7.86 M words. Fueros include Latin preambles (limits) |

**Deferred, each with a data gate in the prereg:**
- **CMEPV.** HTTP 403 to scripted clients. Stand-in: PCEEC2 monolingual letters ≤ 1500.
- **Digital Florentine Codex.** No bulk licence stated, and the local extract is 2,105 tokens. Gate: ≥ 20,000 tokens under a stated licence. So the **Nahuatl positive control is DEFERRED**.
- **STB, CORDE, OVI, BFM, Gysseling.** Search-only.
- **Switch-tagged macaronic corpora** (Wenzel, Wright, Carmina Burana, Codex Cumanicus). None is downloadable.
- **GregoBase.** Optional in the proposal; not used.

## 1. Controls

All of these were computed before any Voynich value. The script gates evaluation on them.

| Control | Gate | Result |
|---|---|---|
| PC-VOLPIANO-REPEAT (R50 M3b; ratio ≥ 1.5 and p_holm < 0.01, 30 blocks) | power ≥ 0.85 each | **PASS.** `VOLP_SYL` 1.00 (mean ratio 3.30, z 63.6). `VOLP_WORD` 1.00 (89.2, z 83.2). `CHANT_TEXT_OCC` 1.00 (102.4, z 173.8) |
| NC-SHUF-TOKEN (30 seeds each) | FPR ≤ 0.05 | **PASS.** 0.000 / 0.033 / 0.033 |
| NC-SHUF-MELODY, preregistered variant A (lengths kept in place) | FPR ≤ 0.05 | **FAIL** on `VOLP_SYL` (0.167); `VOLP_WORD` 0.033 |
| NC-SHUF-MELODY, Addendum A variant B (lengths permuted within page) | FPR ≤ 0.05 | **PASS.** 0.000 / 0.000 |
| PC-LAG2 (planted lag-2 recurrence, 30 Bede blocks) | power ≥ 0.80 | **PASS.** 1.00 (mean z_lag2 90.3) |
| NC-LAG2 (within-page shuffled Bede, 30) | FPR ≤ 0.05 | **PASS.** 0.00 (mean z 0.06) |
| PC-KNOWN-FAR (Bede, Dante, 30 blocks each) | D > 6.5 in ≥ 90% | **PASS.** Bede 7.81 ± 0.09, Dante 7.79 ± 0.09, 100% |
| NC-FALSE-CLOSE | D < 5.5 in ≤ 5% | **PASS.** 0% |
| PC-D-CLOSE (Voynich FIT_s vs EVAL_s, 30 bifolium splits) | D < 5.5 in ≥ 90% | **PASS.** Mean D 1.006 [0.976, 1.061], 30/30 |
| PC-AXIS (Bede vs published Voynich h2 / slot balance) | \|z\| > 3 on both | **PASS.** z_h2 +277.9, z_slot −8.83 |
| PC-CODESWITCH (K16; 4 tier × metric cells) | power ≥ 0.80, p_holm < 0.01 | **FAIL.** Power 0.033 / 0.033 / 0.167 / 0.000. Best p_holm 0.047 (ANY, stick_ex) |
| NC-K16-SHUF | FPR ≤ 0.05 | **FAIL** (ANY stick_ex 0.533; the others 0.03–0.07) |

**Addendum A (disclosed).** Preregistered variant A of NC-SHUF-MELODY kept the in-place sequence of token lengths, so the R50 within-page null could not reproduce it. In syllabic chant, the runs of one-note syllables give re-dealt single notes extra 3-gram repeats. Variant B permutes the lengths within page and removes the false detections (diagnostic on the same 30 blocks: A 0.10 FPR with mean z +6.6, B 0.00 with mean z −0.07). Without Addendum A, Arm 1 would read INSTRUMENT_BLIND. With it, the gate passes. Caveat: the `VOLP_SYL` M3b value includes some token-length clustering.

**Caveat on M3b (as round 50 already found, amendment A1).** The first-written R50 rule (ratio ≥ 1.5, p < 0.01) also fires on ordinary prose laid on the skeleton: Bede 0.97, and 1.00 for every period language. The positive control shows that the detector sees chant repetition, not that the repetition is chant-specific. The M3b *ratio* is also badly conditioned: block sd reaches 98–311 for text, because the null coverage is tiny. So the repetition axis below rarely separates anything. Raw 3-gram coverage is reported descriptively.

## 2. Voynich reference values (EVAL half, 17,489 tokens; computed after the controls)

| Measure | Voynich EVAL | Voynich sd (sd_half or 30 bifolium splits) |
|---|---|---|
| h2 | 2.614 | 0.027 |
| wo_res1 (C10+) | 0.0176 | 0.0069 |
| slot balance (R144/R148 rule) | 0.776 (gains 0.127 / 0.099 / 0.108) | 0.025 |
| z_lag2, first-unit recurrence (z_lag1) | **4.81** (2.97); alternation index +1.84 | 0.83 |
| M3b 3-gram coverage | 0.00257 vs null 0.000475 ± 0.000343 (z +6.12, ratio 5.42) | ratio sd 1.52 |

- The EVAL battery matches the published round-119 target (maximum absolute difference 5e-6).
- Descriptive: the round-156 `qo`-marker lag profile on EVAL peaks at lags 2 (z 3.41), 7 (3.56) and 10 (3.63). Round 156 found z 6.24 at lag 2 on the full text.
- The slot balance on EVAL (0.776) is lower than round 152's full-text 0.930. Every corpus here is scored on the same 17,489-token skeleton.

## 3. Arm 1: chant and Volpiano against Voynich (30 blocks each; Holm over 16 axis tests and over 4 D tests)

| Representation | D (mean ± sd) | D > 6.0: t, p_holm | slot balance z (p_holm) | h2 z (p_holm) | wo_res1 z (p_holm) | z_lag2 z (p_holm) | Core axes divergent |
|---|---|---|---|---|---|---|---|
| `VOLP_SYL` | 8.20 ± 0.20 | 59.5, ≈0 | **−4.48** (6e-5) | **−4.99** (7e-6) | +2.01 (0.13) | **+4.74** (2e-5) | 3/4 |
| `VOLP_WORD` | 7.68 ± 0.16 | 59.2, ≈0 | **−3.90** (7e-4) | **−8.57** (1e-16) | +1.28 (0.40) | **+5.05** (5e-6) | 3/4 |
| `CHANT_TEXT_OCC` | 7.93 ± 0.20 | 52.3, ≈0 | **−10.49** (1e-24) | **+23.30** (7e-119) | +2.32 (0.08) | −2.49 (0.06) | 2/4 |
| `CHANT_TEXT_TYPE` | 7.86 ± 0.12 | 86.1, ≈0 | **−4.90** (1e-5) | **+27.14** (5e-161) | +0.82 (0.42) | **−3.31** (0.006) | 3/4 |

The raw values behind the z scores (block means):
- **Volpiano h2** 2.10 (SYL) and 2.13 (WORD): *below* Voynich's 2.61. Melody is more predictable glyph-to-glyph than Voynich.
- **Chant-text h2** 3.45 and 3.49: above Voynich, like every natural language.
- **Lag 2.** Volpiano z_lag2 is 47.2 and 30.3, against Voynich 4.81. Chant's stepwise melodic motion makes neighbouring syllables share first pitches far more than Voynich words share first glyphs. Chant texts sit at −1.9 and −0.3.
- **Slot balance** 0.45 / 0.61 (Volpiano) and 0.10 / 0.14 (chant text), against 0.78.
- **wo_res1** (C10+): no representation diverges after Holm. The block sd of chant is large.
- **3-gram coverage (descriptive):** Voynich 0.0026, against `VOLP_SYL` 0.42, `CHANT_TEXT_OCC` 0.116, `CHANT_TEXT_TYPE` 0.040 and `VOLP_WORD` 0.033. Chant repeats 3-grams on a page 13–160 times more than Voynich does.
- The M3b ratio axis is within ±3 SD for all four (z −1.17 to +1.30), because of the conditioning caveat above.

The `CHANT_MUSIC_COMPATIBLE` condition (D < 5.5 plus matches on repetition, slot balance and h2) fails for every representation. The `CHANT_MUSIC_FALSIFIED` condition (D > 6.0 at p_holm < 0.01 and ≥ 2 of 4 core axes divergent) holds for all four. **Verdict: CHANT_MUSIC_FALSIFIED.**

## 4. Arm 2: period languages and real code-switching

**K15 leg (R107_v2 D, the scale round 119 used to extend K15):**

| Corpus | D (mean ± sd, 30 blocks) | D > 6.5: t, p_holm | D < 5.5: p_holm | Constraints met (of 14) |
|---|---|---|---|---|
| `OLDCZECH_LE1438` | 7.59 ± 0.18 | 33.4, 2e-244 | 1.0 | 2.2 |
| `MHG_REM` | 7.72 ± 0.28 | 24.1, 3e-128 | 1.0 | 1.1 |
| `ME_LETTERS_MONO_LE1500` | 7.87 ± 0.16 | 46.7, ≈0 | 1.0 | 0.9 |
| `OLDSPANISH_LE1450` | 7.90 ± 0.20 | 38.8, ≈0 | 1.0 | 1.6 |
| `PCEEC2_CS_LE1500` (real code-switched letters) | 7.90 ± 0.23 | 33.3, 4e-243 | 1.0 | 1.2 |

Full D ranking for this round: Old Czech 7.59 < `VOLP_WORD` 7.68 < MHG 7.72 < Dante 7.79 < Bede 7.81 < `CHANT_TEXT_TYPE` 7.86 < ME letters 7.87 < Old Spanish 7.90 ≈ PCEEC2-CS 7.90 < `CHANT_TEXT_OCC` 7.93 < `VOLP_SYL` 8.20. The period-matched corpora land in the same band as the post-1500 proxies and the round-119 agglutinative set (Italian 7.51, Latin 7.91, agglutinative 8.05–8.24). Replacing the 1534 Luther / 1579 Kralice proxies with pre-1450 German and Czech does not bring Voynich closer.

**K16 leg (round-13 HMM detector; stick_ex and drun_ex = statistic minus its 30-seed within-letter / within-page shuffle mean):**

| Cell | CS mean | MONO mean | Power (CS > MONO q95) | p_holm | NC FPR |
|---|---|---|---|---|---|
| ANY 3k, stick_ex | −0.020 | −0.035 | 0.033 | 0.047 | 0.533 |
| ANY 3k, drun_ex | −0.0001 | +0.0019 | 0.033 | 1.0 | 0.033 |
| DENSE 2k, stick_ex | −0.005 | −0.012 | 0.167 | 0.81 | 0.067 |
| DENSE 2k, drun_ex | −0.00002 | +0.0017 | 0.000 | 1.0 | 0.033 |

PC-CODESWITCH fails, so the K16 leg is **INSTRUMENT_BLIND**. At the density real 15th-century letters show (1.5% foreign tokens overall, 11% in the densest 30 letters), the round-13 detector cannot separate code-switched letters from monolingual ones.

**Descriptive only (10 Voynich page-blocks per tier, Addendum A):** Voynich stick_ex is +0.033 ± 0.023 (3k), matching round 13 / 15d's 0.033, and +0.068 ± 0.044 (2k). That is *higher* than both real code-switched and monolingual letters, which sit near 0 or below. This is not a code-switching signal. The detector is uncertified on real switching, and Voynich's regimes are known to track Currier A/B and line position (round 13).

## 5. What this rules out, narrowly

- **Music, #87.** Voynich does not behave like **pre-1450 Gregorian chant as catalogued in CantusCorpus v1.0**, in any of four forms: Volpiano pitch strings tokenised by syllable, Volpiano tokenised by text word, the liturgical texts as sung occurrences, or the distinct texts. Each is about as far from Voynich on the R107_v2 scale as plain Latin or Italian (D 7.7–8.2 against Voynich's own-half 1.0).
  - Melody is *more* predictable than Voynich (h2 2.10–2.13 against 2.61). It is lopsided in the inside-word slot gains (balance 0.45–0.61 against 0.78). Its neighbouring tokens share first pitches far more strongly (lag-2 z 30–47 against 4.8).
  - Chant repeats 3-grams 13–160 times more often per page than Voynich does.
  - This closes the gap that round 50 (text-only refrains) and round 146 (neume shapes) left. The repetition the project owner noticed is not chant-like phrase or melody repetition.
- **K15.** Replacing the post-1500 Bible proxies with ReM MHG (1050–1350), DIAKORP Old Czech (≤ 1438), OSTA Castilian (≤ 1450) and 15th-century English letters leaves every language at D ≥ 7.59. The K15 / C7 picture holds on period-matched corpora at this scale.
- **K16.** Nothing is ruled out this round. Real letter code-switching is invisible to the detector, so K16's rejection still rests on the synthetic phrase and sentence mixtures (rounds 13 and 15d). This is a newly measured limit on K16.

## 6. Limits

- **Music.** Notations other than Volpiano are untested, and so are interval or contour tokenisations, neume-group tokens, polyphony, secular or vernacular song, and music under a further encoding. Volpiano exists in only 40 pre-1450 sources, and 30 contiguous blocks come from few manuscripts. The `VOLP_SYL` M3b value includes token-length clustering (Addendum A).
- **The R50 M3b first-written rule fires on prose too.** The PC shows sensitivity, not specificity, and the M3b ratio axis is ill-conditioned (round-50 A1 noted the same). Raw coverage is descriptive only.
- **Slot balance.** It is computed on the 17,489-token EVAL skeleton, so the Voynich value (0.776) differs from round 152's full-text value (0.930). PC-AXIS used the published 0.930 reference.
- **R107_v2 D for text corpora.** The two label metrics are NaN and capped, as in rounds 119 and 152. This puts a floor of about 2.8 under D for any unlabelled corpus. The 6.0 / 6.5 / 5.5 gates are above that floor.
- **Arm 2 data.**
  - Middle English is letters (PCEEC2 ≤ 1500), not CMEPV.
  - OSTA fueros contain Latin preambles.
  - DIAKORP's pre-1438 subset is 10 texts.
  - "Period-matched" for English means 15th century, not pre-1450 (only 46k monolingual words fall before 1450).
  - The Nahuatl / Florentine positive control is DEFERRED, so `K15_K16_CERTIFIED` was unreachable.
- **K16.** No dense macaronic (sermon / account) corpus was obtainable. The blind result applies to letter-density switching only. The Voynich K16 blocks are 10 per tier and descriptive.
- No decipherment is attempted and no meanings are assigned.

## 7. Not done

- GregoBase (optional) and CMEPV were not used.
- The Florentine Codex leg and the macaronic corpora are deferred behind their data gates.
- Interval / contour representations of the melodies were not in the prereg and were not run.
- The README, `CHANGELOG.md` and `hypotheses/convergence.md` were not edited here; another session reconciles them.
