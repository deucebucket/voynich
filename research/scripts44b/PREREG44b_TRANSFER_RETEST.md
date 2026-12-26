> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 44b preregistration: transfer retest with calibrated gains (issue #154)

Written 2026-11-21, before any round-44b model was trained. Looked at before writing: the round-44 report and results, corpus sizes of the German and Czech pool texts, training speed on this machine, and a 4-step pipeline check on encrypted Latin (numbers meaningless at 4 steps). No round-44b number on Voynich, noise, Timm or the encrypted targets has been seen. Deviations go in a dated "Deviations" section of the report, never silently.

## Why a retest

Round 44 (`scripts44/REPORT44_LM_TRANSFER.md`) pretrained a small transformer on 8 languages and measured how much each one lowers held-out loss after a short fine-tune on a target. With rank mapping, Latin (+0.019 over the others), Hebrew (+0.048) and Nahuatl (+0.019) had a Holm-significant advantage on Voynich. The noise control failed: Hebrew, Arabic and Quechua also "transfer" to a structureless noise text, so the advantage test picks up properties of the source model, not of the target. Nothing was labelled. Nahuatl and Latin passed on Voynich but not on noise, and were flagged as a lead. The fresh-embedding (reinit) variant failed both positive controls at 100 fine-tune steps.

This round tests that lead with fresh seeds and three fixes: each source model's generic transfer is measured and subtracted; the fine-tune is three times longer; and there are 20 seeds instead of 10.

## The project owner's words (verbatim, issue #154, as quoted in round 44)

> [project hypothesis, see Research Questions in the ledger]

## A problem found in round 44's Nahuatl positive control

While building the 44b corpora: round 44's encrypted-Nahuatl target (the first U_v units of `nahuatl_guerrero_nt`) and its Nahuatl source (the first U_v units of `nahuatl_nt`) are almost the same text. They share 20,822 of the source's 21,540 distinct word 5-grams. Round 44's Nahuatl positive control therefore measured recovery of nearly the same text, not of a related language. 44b takes the target from the second half of the Guerrero NT (575 shared word 5-grams, 2.7%, formulaic phrases). The Latin control was already clean (source Caesar, target Bede).

## Data (fixed now)

Code: `scripts44b/lm44b.py` (imports the round-44 model, training, evaluation, tokenizer and corpus code from `scripts44/lm44.py` unchanged).

- **Voynich:** corpus 10b running text, round-1 glyph tokenizer, exactly as round 44: 35,070 words, U_v = 149,678 glyph units.
- **Noise (generic calibrator, negative control):** Voynich word lengths, units i.i.d. from the Voynich unit frequencies, fresh seed 4402.
- **Timm-style fake (second calibrator):** `sf23.nulls.timm_tokens(voynich, 9)` (round-1 generator, fresh seed 9).
- **Encrypted Latin (positive control):** Latin Bede, first U_v units, substitution key seed 2. True source: latin (Caesar).
- **Encrypted Nahuatl (positive control):** `nahuatl_guerrero_nt`, second half of the text, first U_v units from there, key seed 2. True source: nahuatl (`nahuatl_nt`).
- **Sources (10, each the first U_v units):** the 8 round-44 sources (latin = Caesar, italian prose, hebrew, arabic, greek, nahuatl, quechua, chinese pinyin) plus **german** (`german_luther`) and **czech** (`czech_kralice`, with diacritics). Both exist in the 15b pool with more than twice U_v units.
- **Not used:** within-page shuffled Voynich (see "Calibrators"); encrypted Quechua.

Every text is recoded by its own unit-frequency rank (64 ids, boundary = 0), as in round 44.

## Split (fixed now): one fixed held-out set per target, disjoint from every 44b fine-tune slice

A Voynich test set disjoint from all of round 44's test text does not exist: round 44's ten seeds drew their test blocks from 39 of the 40 blocks. 44b therefore fixes one held-out set and keeps it the same for every seed, source and target type:

- Each target is cut into 40 contiguous word blocks (as round 44). **Test = blocks 2, 6, 10, ..., 38** (10 blocks, 25%, spread over the whole text). This set is the same for every seed and never used for fine-tuning or validation in 44b. No round-44 seed used this test set (its overlap with each round-44 seed's test set is reported).
- From the other 30 blocks, seed s draws 6 fine-tune blocks (15%) and 2 validation blocks with `random.Random(44000 + s)`. Every source and scratch use the same split within a seed (paired design).
- Voynich, noise and Timm share the Voynich block grid (noise copies Voynich word lengths, Timm copies the word count). The encrypted targets use the same rule on their own text.

## Model and training (fixed now)

Same model class as round 44: 4-layer transformer, d 144, 4 heads, context 128, tied embeddings, dropout 0.1, about 1.03 M parameters, AdamW lr 1e-3, batch 16 x 128, warmup then cosine, CPU, one thread per run, at most 4 runs at a time.

- **Seeds:** s = 11..30 (20 fresh seeds; round 44 used 1..10). Pretraining init and batches 100+s, fine-tune init 300+s, fine-tune batches 200+s, reinit embeddings 400+s.
- **Pretraining:** each of the 10 sources, 600 steps (as round 44). 200 pretrained models.
- **Fine-tune:** **300 steps** (round 44: 100), validation every 50 steps, warmup 30; the lowest-validation state is scored on the test set.
- **Scratch baseline:** the same model from random init, same split, same 300 steps.
- **Variants:** rank (target glyph of rank r takes source rank r's embedding) and reinit (fresh glyph embeddings, boundary row and network kept), as round 44.

### Runs and staging

1. Pretraining: 10 sources x 20 seeds.
2. Rank: 5 targets (voynich, noise, timm, enc_latin, enc_nahuatl) x (10 sources + scratch) x 20 seeds = 1,100 fine-tunes.
3. Reinit stage 1 (positive controls only): enc_latin and enc_nahuatl x 10 sources x 20 seeds (scratch shared with rank).
   - **Futility stop:** once more than 4 complete seeds fail to put the true source on top (lowest test loss) for either encrypted target, stage 1 stops (16/20 can no longer be reached) and the reinit variant is reported as failed.
4. Reinit stage 2 (only if at least 16/20 seeds put the true source on top for both encrypted targets): voynich, noise, timm x 10 sources x 20 seeds. If stage 2 does not run, **only the rank variant is reported** for Voynich.

Jobs run in seed order, so a cut-short run still has complete seeds. Runs are resumable.

## Quantities

For target T, source L, seed s: **gain** g(L, T, s) = scratch bits/glyph minus pretrained bits/glyph on the test set.

### Calibrators

A language should count only if it helps on Voynich more than it helps on targets that carry no language structure. Two calibrators, both on the Voynich skeleton:

- **Noise** (unigram frequencies and word lengths only): DiD_noise(L, s) = g(L, voynich, s) - g(L, noise, s).
- **Timm** (Voynich-like words made by copy-and-edit, no language): DiD_timm(L, s) = g(L, voynich, s) - g(L, timm, s).

Shuffled Voynich is **not** used as a calibrator. It keeps every Voynich word intact, and round 44 showed the whole transfer effect lives inside words (Voynich and shuffled-Voynich gains agree within 0.01 for every language), so subtracting it would remove exactly the signal in question. This is a choice between the two options the issue gave ("SHUFFLED-Voynich/Timm"), made for that reason.

**Calibrated advantage:** CA_c(L, s) = DiD_c(L, s) - mean over the other 9 sources of DiD_c(M, s), for calibrator c in {noise, timm}.

Statistics: mean over 20 seeds with 95% t-interval and percentile bootstrap (10,000 resamples). One-sided exact sign-flip test over the 20 seeds (2^20 sign patterns) for "mean > 0". Holm at alpha 0.05.

## Gates (per variant, checked before any Voynich readout is quoted)

- **G1 positive controls.** For enc_latin (true source latin) and enc_nahuatl (true source nahuatl), both of:
  - (a) the true source has the largest gain of the 10 sources in at least 16 of 20 seeds;
  - (b) the true source's advantage on its target (gain minus the mean gain of the other 9) passes Holm over the 10 sources, one-sided sign-flip.
  - Also reported (not a gate): the same with each source's noise gain subtracted, to show the calibration does not remove a real relation.
- **G2 negative control.** Timm calibrated by noise, CA(L) on g(L, timm) - g(L, noise): no language may pass Holm over the 10. If one does, the calibrators disagree on the source models' generic transfer and every calibrated readout is labelled "not certified".
- A variant whose G1 fails gives no Voynich readout beyond descriptive gains. If reinit fails G1, only the rank variant is reported.

## Tests on Voynich

**Primary (the lead from round 44).** Family of 4 one-sided tests, Holm: CA_noise(latin), CA_noise(nahuatl), CA_timm(latin), CA_timm(nahuatl), in the rank variant (and the reinit variant if it passed G1 and ran stage 2, as its own family of 4). A lead **survives** in a variant if both its noise- and Timm-calibrated advantages pass Holm there.

**Secondary (reported, not used for labels):**
- CA_noise and CA_timm for all 10 languages, Holm over 10 per calibrator.
- Latin vs Nahuatl: DiD_noise(latin) - DiD_noise(nahuatl), two-sided sign-flip.
- Comparison set restricted to the round-44 sources (Latin or Nahuatl against the other 6), as a sensitivity check.
- DiD_noise(L) > 0 and DiD_timm(L) > 0 per language (does Voynich take more from language L than its structureless controls do; expected for every language and not language-specific).
- Raw advantage on Voynich without calibration (round-44 statistic) on the fresh seeds.

## Labels

- A language gets **"closest in structure for this model class"** only if: G1 and G2 pass for every variant that is reported, and it survives the primary test in every reported variant. That is the strongest label; it says nothing about meaning or decipherment.
- A lead that passes in one calibrator only, or in the secondary tests only, is reported as "not certified".
- If neither lead survives, the round-44 lead is reported as not replicated.

No translation, reading or meaning comes out of this round. No model output on Voynich is generated.

## Outputs

`scripts44b/44b1_transfer.py` (runs), `scripts44b/44b2_analyze.py` (analysis), `results44b/pretrain.jsonl`, `results44b/transfer.jsonl`, `results44b/reinit_gate_state.json`, `results44b/summary.json`, `results44b/tables.md`. `results44b/cache/` (corpora, checkpoints) is rebuildable and not committed. Report: `scripts44b/REPORT44b_TRANSFER_RETEST.md`.
