> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 44b: transfer retest with calibrated gains (issue #154)

Preregistration: `scripts44b/PREREG44b_TRANSFER_RETEST.md` (PR #278, merged before any 44b model was trained). Scripts: `scripts44b/44b1_transfer.py` (runs), `44b2_analyze.py` (preregistered analysis), `44b3_interim.py` (interim core-block table), shared code `lm44b.py` (imports the round-44 model and training code unchanged). Outputs: `results44b/` (`summary.json`, `tables.md`, `interim_core.md`, `reinit_gate_state.json`, one JSON line per run). CPU only, at most 4 single-thread runs at a time, nice 10.

## Verdict

- **Both positive controls fail, so this round certifies nothing about Voynich. The round-44 Latin/Nahuatl lead is not replicated.** Under the preregistered rule, a variant that fails G1 gives no Voynich readout beyond descriptive gains, and no language can get the label "closest in structure for this model class".
  - **Reinit (fresh glyph embeddings) fails at 300 steps too.** The futility stop fired after 5 seeds. The true source came out on top for encrypted Latin in 1 of 5 seeds and for encrypted Nahuatl in 0 of 5; German or Hebrew came out on top instead. As preregistered, the reinit variant was not run on Voynich.
  - **Rank mapping also fails G1, on encrypted Latin.** Latin is the top source in only 4 of 20 seeds (German 7, Hebrew 7, Arabic 2), so criterion (a), at least 16/20, fails. Its Holm advantage still passes (+0.128, p 1e-6). Encrypted Nahuatl passes cleanly (Nahuatl on top 20/20, +0.327). In round 44 rank mapping passed both controls. The Nahuatl one there was nearly trivial: the target and the source were almost the same text (see "Controls").
  - **G2 (negative control) fails as well.** Calibrating the Timm fake by noise, four languages still show a Holm-significant advantage (pinyin, Czech, Greek, Italian). The two calibrators disagree about each source model's generic transfer.
- **What the failed controls void.** Every calibrated or raw "language advantage" on Voynich, in either variant, is void as evidence of structural closeness. That covers the primary Latin/Nahuatl family and every secondary advantage test, including Hebrew's. A model class that cannot pick Latin as the best source for enciphered Latin cannot say which language is closest to Voynich. Still valid as descriptive measurements: the raw gains themselves (how much each pretrained model lowers held-out loss on each target), and the observation that the gain profile across source models is the same on every target.
- **Primary family, reported for completeness (void under G1):** Latin noise-calibrated advantage -0.003 [-0.032, +0.026] (p 0.58); Nahuatl -0.004 [-0.020, +0.012] (p 0.68); Latin Timm-calibrated +0.019 [-0.009, +0.048] (p 0.088). Nahuatl's Timm-calibrated advantage, +0.032 [+0.017, +0.047] (p 1e-4), passes Holm. Neither lead passes on both calibrators. Latin vs Nahuatl: +0.001 [-0.032, +0.034], p 0.97. Even with valid controls, neither lead would survive. On noise calibration, Latin and Nahuatl gain no more on Voynich than on a structureless text with Voynich unigram frequencies (Voynich gain 0.094 and 0.093 against noise gain 0.103 and 0.102).
- **Main descriptive finding: the transfer ranking belongs to the source model, not to the target.** Across the 10 source models, the Voynich gain profile correlates with the encrypted-Latin gain profile at Pearson 0.95 (Spearman 0.93), with encrypted Nahuatl at 0.87, and with the noise profile at 0.84. Four source models (Italian, Greek, Czech, pinyin) give small gains on every target, including noise (0.00-0.09). Six (German, Hebrew, Latin, Arabic, Nahuatl, Quechua) give large gains on every target. "Which language helps on Voynich" mostly measures which pretrained models are good general starting points for this pipeline.
- **Hebrew (NOT preregistered as a lead; void under G1; reported as an observation only).** Hebrew has the largest Voynich gain (0.148 [0.126, 0.170]) and the only positive noise-calibrated gain that clears Holm (+0.049 [+0.024, +0.074]; calibrated advantage over the other 9 sources +0.062, p 8e-5; Timm-calibrated +0.097, p 3e-6). It was the largest in round 44 too, so this is two runs. But Hebrew is also one of the two sources that beat Latin on enciphered Latin (0.299 against 0.293), so its edge looks like a strong generic source model, not structural closeness to Voynich. No label.

No translation, reading or meaning comes out of this round. No model output on Voynich was generated. Every number is a held-out loss compared with controls.

## The project owner's words (verbatim, issue #154, as quoted in round 44)

> [project hypothesis, see Research Questions in the ledger]

The answer to his literal question is unchanged from round 44. Yes: a pretrained model gets lower Voynich loss after the same small budget (generic gain 0.064 [0.058, 0.070] bits/glyph over all 10 sources at 300 steps). But it gets about the same help on a structureless noise text (0.070), and which language it was pretrained on says more about the model than about Voynich.

## What was run

- **Data** (prereg, unchanged). Voynich = corpus 10b running text, round-1 glyph units (149,678 units, 35,070 words). Noise = Voynich word lengths with i.i.d. Voynich unit frequencies (seed 4402). Timm fake = round-1 generator on the Voynich skeleton (seed 9). Encrypted Latin = Bede (true source Caesar). Encrypted Nahuatl = second half of the Guerrero NT (true source `nahuatl_nt`). Sources (10, size-matched): the 8 round-44 sources plus German (Luther) and Czech (Kralice).
- **Split.** A fixed held-out set per target, the same for every seed: blocks 2, 6, ..., 38 of 40 (25%). Fine-tune (6 blocks) and validation (2 blocks) were drawn per seed from the other 30. Overlap of this test set with each round-44 seed's test set: 1-5 of 10 blocks (no round-44 seed used it). A test set disjoint from all of round 44's test text does not exist (round 44 tested 39 of 40 blocks).
- **Model.** Same as round 44: about 1.03 M parameters, 4-layer transformer, CPU. Pretraining 600 steps. Fine-tune **300 steps** (round 44: 100), validation every 50 steps, best state scored. 20 fresh seeds (11-30).
- **Runs.** 200 pretrained models; rank: 5 targets x 11 (10 sources + scratch) x 20 seeds = 1,100 fine-tunes; reinit stage 1: 2 targets x 10 sources x 5 seeds = 100 (futility stop). Reinit stage 2 (Voynich, noise, Timm) was not run.

## Controls first

| gate | rank | reinit |
|---|---|---|
| G1 enc_latin: Latin top in >= 16/20 seeds | 4/20 (German 7, Hebrew 7, Latin 4, Arabic 2): **fail** | 1/5 (German 2, Hebrew 2, Latin 1): **fail** (futility) |
| G1 enc_latin: Latin advantage passes Holm | +0.128 [+0.093, +0.163], p 1e-6: pass | +0.116, p 0.031 (5 seeds): fail |
| G1 enc_nahuatl: Nahuatl top in >= 16/20 | 20/20: pass | 0/5 (German 4, Hebrew 1): **fail** (futility) |
| G1 enc_nahuatl: Nahuatl advantage passes Holm | +0.327 [+0.311, +0.343], p 1e-6: pass | +0.050, p 0.062: fail |
| G2 Timm-minus-noise: no language passes Holm | pinyin, Czech, Greek, Italian pass: **fail** | not run |
| Variant gives a Voynich readout | **no** | **no** |

**About round 44's Nahuatl control.** Round 44's encrypted-Nahuatl target (first U_v units of `nahuatl_guerrero_nt`) and its Nahuatl source (first U_v units of `nahuatl_nt`) share 20,822 of the source's 21,540 distinct word 5-grams. They are close to the same text, so round 44's large Nahuatl recovery (+0.450) was mostly memorised text. With a content-disjoint target (575 shared 5-grams, 2.7%) Nahuatl still wins clearly under rank mapping (+0.327, 20/20). The Latin control, which was always content-disjoint, does not reliably recover Latin.

**About G2.** The four languages flagged by G2 are the four weak source models (Italian, Greek, Czech, pinyin). They gain almost nothing on noise, so their Timm-minus-noise difference is less negative than everyone else's. The noise calibrator therefore inflates their calibrated advantage on any target. This is the same source-model artefact the calibration was meant to remove, now appearing through the calibrator itself.

Gain per source on the encrypted targets, rank (bits/glyph, mean [95% CI], 20 seeds):

| target | latin | italian | hebrew | arabic | greek | nahuatl | quechua | pinyin | german | czech |
|---|---|---|---|---|---|---|---|---|---|---|
| enc. Latin | 0.293 [0.258, 0.328] | 0.063 | 0.299 [0.255, 0.342] | 0.247 | 0.045 | 0.231 | 0.192 | 0.056 | **0.312** [0.286, 0.337] | 0.038 |
| enc. Nahuatl | 0.364 | 0.076 | 0.391 | 0.397 | 0.041 | **0.566** [0.547, 0.585] | 0.305 | 0.093 | 0.443 | 0.039 |

## Gains on Voynich and its calibrators (rank, 20 seeds; descriptive, still valid)

| target | scratch | latin | italian | hebrew | arabic | greek | nahuatl | quechua | pinyin | german | czech | generic |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Voynich** | 2.316 | 0.094 [0.067, 0.121] | 0.021 [0.016, 0.026] | 0.148 [0.126, 0.170] | 0.092 [0.072, 0.112] | 0.010 [0.007, 0.014] | 0.093 [0.076, 0.110] | 0.049 [0.036, 0.061] | 0.008 [-0.003, 0.019] | 0.112 [0.089, 0.134] | 0.013 [0.010, 0.016] | 0.064 [0.058, 0.070] |
| noise | 3.864 | 0.103 [0.098, 0.107] | 0.046 [0.030, 0.061] | 0.099 [0.095, 0.103] | 0.105 [0.101, 0.109] | 0.038 [0.020, 0.056] | 0.102 [0.098, 0.106] | 0.101 [0.097, 0.106] | 0.003 [-0.013, 0.019] | 0.105 [0.100, 0.109] | 0.001 [-0.007, 0.009] | 0.070 [0.065, 0.075] |
| Timm | 3.929 | 0.010 [-0.002, 0.022] | -0.008 | -0.006 | 0.019 | -0.016 | -0.003 | -0.001 | -0.011 | 0.007 | -0.017 | -0.003 [-0.011, 0.006] |

At 300 steps the strong source models gain about 0.10 on noise, as much as on Voynich (round 44 at 100 steps: noise 0.043, Voynich 0.104). The Timm fake gains nothing, as in round 44.

## Calibrated gains per language (rank; void as evidence of closeness under G1, shown as measured)

DiD = Voynich gain minus calibrator gain; CA = DiD minus mean DiD of the other 9 sources. Mean [95% t-interval], 20 seeds; one-sided exact sign-flip p; * = Holm over 10.

| language | DiD noise | DiD Timm | CA noise | p | CA Timm | p | raw advantage on Voynich | p |
|---|---|---|---|---|---|---|---|---|
| **latin** | -0.009 [-0.038, +0.020] | +0.084 [+0.058, +0.110] | -0.003 [-0.032, +0.026] | 0.58 | +0.019 [-0.009, +0.048] | 0.088 | +0.033 [+0.005, +0.061] | 0.011 |
| italian | -0.025 [-0.040, -0.009] | +0.029 [+0.020, +0.039] | -0.020 | 0.99 | -0.041 | 1 | -0.048 | 1 |
| hebrew | +0.049 [+0.024, +0.074] | +0.154 [+0.131, +0.177] | +0.062 [+0.037, +0.086]* | 8e-5 | +0.097 [+0.070, +0.124]* | 3e-6 | +0.094 [+0.072, +0.115]* | 2e-6 |
| arabic | -0.013 [-0.032, +0.006] | +0.073 [+0.050, +0.096] | -0.007 | 0.74 | +0.007 | 0.25 | +0.031* | 0.004 |
| greek | -0.028 [-0.045, -0.010] | +0.026 [+0.015, +0.037] | -0.023 | 0.99 | -0.045 | 1 | -0.059 | 1 |
| **nahuatl** | -0.010 [-0.028, +0.008] | +0.095 [+0.076, +0.115] | -0.004 [-0.020, +0.012] | 0.68 | +0.032 [+0.017, +0.047]* | 1e-4 | +0.032 [+0.016, +0.048]* | 1e-4 |
| quechua | -0.053 [-0.066, -0.040] | +0.050 [+0.030, +0.070] | -0.052 | 1 | -0.019 | 0.98 | -0.017 | 0.99 |
| pinyin | +0.005 [-0.005, +0.015] | +0.019 [+0.007, +0.032] | +0.013 | 0.008 | -0.053 | 1 | -0.062 | 1 |
| german | +0.007 [-0.018, +0.032] | +0.105 [+0.074, +0.137] | +0.015 | 0.11 | +0.043* | 0.004 | +0.053* | 3e-5 |
| czech | +0.012 [+0.003, +0.020] | +0.030 [+0.017, +0.044] | +0.020* | 1e-4 | -0.040 | 1 | -0.057 | 1 |

Percentile-bootstrap intervals are in `results44b/summary.json` and agree with the t-intervals to within about 0.003.

### Primary family (Holm over 4; preregistered; void under G1)

| test | CA [95% CI] | p | Holm threshold | result |
|---|---|---|---|---|
| Latin, noise-calibrated | -0.003 [-0.032, +0.026] | 0.58 | 0.025 | fail |
| Nahuatl, noise-calibrated | -0.004 [-0.020, +0.012] | 0.68 | 0.05 | fail |
| Latin, Timm-calibrated | +0.019 [-0.009, +0.048] | 0.088 | 0.0167 | fail |
| Nahuatl, Timm-calibrated | +0.032 [+0.017, +0.047] | 1e-4 | 0.0125 | pass |

Survives on both calibrators: Latin no, Nahuatl no. Sensitivity with only the other 6 round-44 sources as the comparison set gives the same picture (Latin noise +0.002 p 0.46, Nahuatl noise +0.001 p 0.46, Latin Timm +0.020 p 0.086, Nahuatl Timm +0.033 p 2e-4).

The Timm calibrator barely calibrates: Timm gains are about 0 for every source, so DiD-Timm is close to the raw Voynich gain, and CA-Timm close to the raw advantage. That is why Nahuatl passes there and nowhere else.

## Reading

1. **The lead does not replicate.** On fresh seeds, a longer fine-tune and a fixed held-out split, neither Latin nor Nahuatl gains more on Voynich than it does on matched noise. Their raw advantage on Voynich (+0.03 each) is the same size as their advantage on noise.
2. **The pipeline cannot answer "closest language" at this scale.** With rank mapping, the strong source models (German, Hebrew) beat the true source on enciphered Latin. Fresh embeddings recover neither true source even at 300 steps. A 1 M-parameter model with 600 pretraining steps learns mostly generic habits (unigram skew, word length, boundary placement) that some source corpora teach better than others. Language-specific structure only shows when source and target are very close (Nahuatl NT to Nahuatl NT, another variety), and that is the one control that passes.
3. **Hebrew is the most consistent oddity.** It was the largest on Voynich in round 44 and again here, and it is above its own noise gain. It is also above Latin on enciphered Latin. Not preregistered, and void under G1. If anyone follows it up, the test needs a model class that first passes the enciphered-Latin control.

## Deviations (dated 2026-11-21/22)

- **D1 run order.** At the coordinator's request, after the first seed had started, the job queue was reordered so that a core block (rank; Voynich, noise, Timm; Latin, Nahuatl, Hebrew, Italian, German; all 20 seeds) ran first. An interim table (`results44b/interim_core.md`, labelled not-the-verdict, comparison set = the 4 other core sources) was posted before the rest ran. Order only: the design, seeds and analysis are as preregistered. The restart lost the in-flight jobs, which were rerun from scratch (deterministic seeds, no duplicate rows: 1,200 lines = 1,100 rank + 100 reinit).
- **D2 calibrator choice** (stated in the prereg, repeated here): shuffled Voynich was not run, because round 44 showed it carries the whole within-word transfer effect. The coordinator's interim request named shuffled Voynich. The prereg's Timm calibrator was kept instead.
- **D3 reinit stopped at 5 seeds** by the preregistered futility rule (more than 4 failures on encrypted Nahuatl, 4 on encrypted Latin). Reinit stage 2 was not run, as preregistered.

## Limits

- One small model class (about 1 M parameters, 600 pretraining and 300 fine-tune steps, CPU). A larger model or longer pretraining might pass the enciphered-Latin control. Until one does, this approach cannot rank languages.
- Rank mapping aligns glyphs by frequency only. Reinit, which makes no alignment assumption, needs more than 300 steps (or more fine-tune text) to relearn a 63-glyph alphabet.
- The source texts differ in genre and unit inventory (Bible/Quran translations, Caesar, Italian prose, classical pinyin, Czech with diacritics). These differences drive the generic-transfer differences that dominate every target.
- The noise calibrator is matched to Voynich, not to each encrypted target. The calibrated recovery on the encrypted targets (4/20 and 20/20) equals the raw recovery, but it is a weaker check than a target-matched noise would be.
- One transliteration (ZL, corpus 10b), round-1 glyph units.
- No meanings. Nothing here reads, translates or assigns a value to any Voynich glyph or word.

## Files

- `scripts44b/PREREG44b_TRANSFER_RETEST.md`, `lm44b.py`, `44b1_transfer.py`, `44b2_analyze.py`, `44b3_interim.py`.
- `results44b/pretrain.jsonl` (200), `transfer.jsonl` (1,200), `reinit_gate_state.json`, `summary.json`, `tables.md`, `interim_core.md`, `transfer_log.txt`. `results44b/cache/` (corpora, 200 checkpoints) is not committed; rebuild with `python3 scripts44b/44b1_transfer.py`.
