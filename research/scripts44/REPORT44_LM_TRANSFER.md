> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 44: small language models on Voynich, predictability and multilingual transfer (issue #154, parts 1 and 3)

Preregistration: `scripts44/PREREG44_LM_TRANSFER.md` (PR #227, merged before any Voynich number). Scripts `scripts44/440-443` (shared code `lm44.py`), outputs `results44/` (`summary.json`, `tables.md`, one JSON line per run). CPU only: no GPU, no model server. The CPU was shared with other jobs the whole time, so the design was cut back (Deviations D2-D7, all made before any transfer result was seen).

## Verdict

- **The project owner's question (faster processing, see the ledger): yes, a little, but not because it knows a related language.** With the glyphs handed over by frequency rank, a model pretrained on any of the 8 languages reaches lower held-out Voynich loss after the same small Voynich budget than a model trained from scratch: generic gain 0.104 bits/glyph [0.092, 0.116] (about 4% of the scratch loss of 2.48). Real enciphered languages gain about twice as much from the same pretraining (enc. Latin 0.192, enc. Nahuatl 0.235). Structureless noise also gains 0.043, and the Timm-style fake gains nothing (-0.009). With fresh glyph embeddings (reinit), the Voynich gain (0.044) is no larger than the gain on noise (0.063).
- **No language is certified as "closest in structure".** The rank variant passes both positive controls cleanly. Latin is the only language with a Holm advantage on encrypted Latin (+0.095 bits over the mean of the others), and Nahuatl the only one on encrypted Nahuatl (+0.450). But the variant fails its negative control: on the noise text, Hebrew, Arabic and Quechua also show a Holm-significant advantage. The language-advantage test therefore picks up properties of the source model that have nothing to do with structure in the target. The reinit variant fails both positive controls (no language passes Holm on either). By the preregistered rule, no language gets the label.
- **What the rank variant shows for Voynich (not certified):** Latin, Hebrew and Nahuatl pass Holm. The same three pass on the within-page shuffled Voynich, with nearly the same sizes, so whatever they share with Voynich lives inside words (glyph order within a word), not in word order. Hebrew, the largest (+0.048), also passes on noise. Nahuatl (+0.019) and Latin (+0.019) are the two that pass on Voynich and shuffled Voynich but not on noise or Timm. That is an observation for a follow-up, not a finding.
- **Predictability (Part 1).** The Voynich glyph stream is very predictable from one glyph back: KN-2 gives 2.34 bits/glyph, against 2.77-3.40 for the alphabetic languages (only Chinese pinyin is lower, 2.19). It gains almost nothing beyond three glyphs of context (best KN-4 2.148, KN-6 2.254), while every language keeps improving up to order 6. At the best order Voynich ends up among the least predictable texts (2.148; Latin Bede 2.159, Dante 2.230, the other languages 1.43-2.06). Word boundaries are easy to predict (boundary F1 0.891, above every alphabetic language at 0.68-0.87, below pinyin's 0.983). Bits per word (11.3) sits inside the language range (8.6-15.4). Word order carries some glyph-level information: KN-5 gains 0.060 bits/glyph over the text's own within-page shuffles (z -50, 30 seeds), more than Latin Bede (0.034) and less than Dante (0.162) or most pool languages. The transformer gives the same Voynich numbers (2.128 bits/glyph, shuffle gain 0.058 [0.040, 0.076]), but it is undertrained on Latin (gate C4 fails), so the Part 1 readouts rest on Kneser-Ney.

No translation, no reading and no meaning comes out of this round. No model output on Voynich was generated. Every number is a loss on held-out text, compared with controls.

## The project owner's words (verbatim, issue #154)

> [project hypothesis, see Research Questions in the ledger]

## What was run

- **Data.** Voynich = corpus 10b running text (35,070 words) with the round-1 glyph tokenizer (`cth ckh tch pch fch dch sch ch sh qo`; `cph`/`cfh` split; ZL `@nnn` codes and `'` kept as single units): 149,678 glyph units. Every other text is cut to the same number of units, so word counts differ (17,661 for Quechua up to 38,087 for Dante). Units are recoded by frequency rank (62 ranks, one id for all rarer units, and the word boundary), so a substitution cipher is invisible to every model here.
- **Part 1 (predictability).** Kneser-Ney n-grams of orders 1-6 (one model per order), and a 1.03 M-parameter transformer trained from scratch (4 layers, d 144, context 128, 1,000 steps, CPU), on 10 contiguous folds each. Own-shuffle null: every text shuffled within (pseudo-)pages, 30 seeds, scored with KN-5 on all 10 folds.
- **Part 2 (transfer).** The same transformer was pretrained on each of 8 languages for 600 steps (equal compute), then fine-tuned for 100 steps on a fixed 15% slice of each target. The baseline is the same model trained from scratch on the same slice. The pretrained model gets the target glyphs in one of two ways. **Rank:** the target glyph of frequency rank r takes the slot of the source glyph of rank r. **Reinit:** fresh glyph embeddings, with the boundary embedding and the rest of the network kept. 10 seeds, paired (the same slices for every source within a seed). Gain = scratch bits/glyph minus pretrained bits/glyph, on 25% held-out target text. Language advantage = a language's gain minus the mean gain of the other seven, one-sided exact sign-flip test over the 10 seeds (smallest possible p 1/1024), Holm over the 8 languages per target and variant.
- **Controls.** Positive controls for transfer: encrypted Latin (Bede, against the latin source Caesar) and encrypted Nahuatl (Guerrero NT, against the nahuatl source in a different variety). Negative controls: within-page shuffled Voynich, the round-1 Timm-style generator, and an i.i.d. noise text with Voynich word lengths and unit frequencies. Part 1 language controls: Latin Bede, Italian Dante and the 15b-pool texts (Hebrew, Arabic, Greek, German, Turkish, Nahuatl, Quechua, Chinese pinyin).
- **Round-37 simulators:** not on `main`, so not used.

## Part 1: predictability

### Controls first

| gate | result | required | status |
|---|---|---|---|
| C1 pipeline: encrypted Latin = Latin Bede at KN-5 | identical (2.1798 both) | to 1e-9 | pass (by construction) |
| C2 positive: cross-word order detected in Latin Bede and Dante | z -27.9 and -120.0 against own shuffles | z <= -3 | pass |
| C3 negative: noise, KN-6 not below KN-1; own shuffle | KN-1 3.949, KN-6 4.230; z +0.5 | KN-6 >= KN-1 - 0.02, abs(z) < 3 | pass |
| C4 neural adequacy: transformer on Latin Bede vs best KN + 0.10 | 2.873 vs 2.159 | <= 2.259 | **fail**: transformer undertrained on Latin, so Part 1 readouts use KN |

The transformer does reach Kneser-Ney level on Voynich (2.128 against 2.148) but not on Latin (2.873 against 2.159), and it does not detect Latin word order (shuffle gain 0.007 [-0.011, 0.025] while KN finds z -27.9). Its Voynich numbers are reported as secondary.

### Bits per glyph (10 folds, boundary symbol included; Kneser-Ney, one model per order)

| text | words | KN-1 | KN-2 | KN-3 | KN-4 | KN-5 | KN-6 | best (95% CI over folds) (order) | glyph PPL at best | bits/word at best | boundary F1 (KN-5) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Voynich** | 35,070 | 3.950 | **2.340** | 2.153 | **2.148** | 2.189 | 2.254 | 2.148 [2.019, 2.290] (4) | 4.43 | 11.32 | **0.891** [0.880, 0.902] |
| Voynich shuffled | 35,070 | 3.950 | 2.340 | 2.185 | 2.193 | 2.249 | 2.331 | 2.185 (3) | 4.55 | 11.51 | 0.891 |
| Timm-style fake | 35,070 | 4.022 | 4.000 | 4.154 | 4.820 | 4.926 | 4.785 | 4.000 (2) | 16.0 | 26.07 | 0.146 |
| noise | 35,070 | 3.949 | 3.890 | 3.890 | 4.035 | 4.218 | 4.230 | 3.890 (2) | 14.8 | 20.49 | 0.248 |
| Latin Bede (= encrypted) | 24,361 | 3.973 | 3.355 | 2.830 | 2.381 | 2.180 | 2.159 | 2.159 [2.086, 2.231] (6) | 4.47 | 15.43 | 0.772 |
| Italian Dante | 38,087 | 3.926 | 3.113 | 2.668 | 2.354 | 2.230 | 2.232 | 2.230 (5) | 4.69 | 11.00 | 0.778 |
| Hebrew (vocalised) | 23,752 | 4.574 | 3.266 | 2.585 | 2.238 | 2.056 | 2.014 | 2.014 (6) | 4.04 | 14.71 | 0.872 |
| Arabic (vocalised) | 20,020 | 4.178 | 3.130 | 2.508 | 2.013 | 1.768 | 1.651 | 1.651 (6) | 3.14 | 13.99 | 0.803 |
| Greek NT | 30,171 | 4.019 | 3.148 | 2.594 | 2.124 | 1.895 | 1.809 | 1.809 (6) | 3.50 | 10.78 | 0.829 |
| German Luther | 32,937 | 4.062 | 3.109 | 2.358 | 1.932 | 1.741 | 1.659 | 1.659 (6) | 3.16 | 9.20 | 0.835 |
| Turkish Bible | 24,483 | 4.331 | 3.396 | 2.651 | 2.094 | 1.852 | 1.722 | 1.722 (6) | 3.30 | 12.25 | 0.683 |
| Nahuatl NT | 22,348 | 4.043 | 2.768 | 2.192 | 1.766 | 1.535 | 1.433 | 1.433 (6) | 2.70 | 11.03 | 0.815 |
| Quechua NT | 17,661 | 4.073 | 2.900 | 2.295 | 1.886 | 1.669 | 1.587 | 1.587 (6) | 3.00 | 15.04 | 0.695 |
| Chinese pinyin | 37,422 | 4.213 | 2.190 | 1.817 | 1.740 | 1.717 | 1.745 | 1.717 (5) | 3.29 | 8.59 | 0.983 |

Transformer (secondary; undertrained on Latin), mean [95% CI] over 10 folds:

| text | bits/glyph | glyph PPL | bits/word | word PPL | boundary F1 |
|---|---|---|---|---|---|
| Voynich | 2.128 [2.023, 2.233] | 4.37 | 11.19 [10.74, 11.64] | 2,338 | 0.883 [0.872, 0.893] |
| Voynich shuffled | 2.187 [2.093, 2.281] | 4.55 | 11.50 [11.10, 11.90] | 2,895 | 0.875 [0.867, 0.884] |
| Latin Bede | 2.873 [2.830, 2.915] | 7.32 | 20.52 [19.94, 21.11] | about 1.5 M | 0.622 [0.604, 0.641] |

Reading: Voynich has the lowest KN-2 loss of the alphabetic texts and the flattest curve after order 3. Its best-order loss is at the high end of the language range, so it is not "more predictable than language" overall. Its glyphs are tightly constrained by the previous one or two glyphs, and longer contexts add little. Fold-to-fold spread is larger for Voynich (CI width 0.27) than for the languages (0.04-0.21), as expected when sections differ. The Timm fake behaves like no other text here. Its loss rises with order and is worse than noise, because its self-copying vocabulary drifts, so other folds do not predict the held-out fold.

### Word order: gain over the text's own within-page shuffles (KN-5, 30 seeds)

| text | real | shuffle mean | sd | z | ratio | gain (bits/glyph) | transformer gain [95% CI] |
|---|---|---|---|---|---|---|---|
| **Voynich** | 2.1888 | 2.2484 | 0.0012 | -50.0 | 0.974 | **0.060** | 0.058 [0.040, 0.076] |
| Voynich shuffled | 2.2488 | 2.2484 | 0.0012 | +0.3 | 1.000 | 0.000 | - |
| Timm-style fake | 4.9260 | 4.8700 | 0.0027 | +20.5 | 1.012 | -0.056 | - |
| noise | 4.2181 | 4.2173 | 0.0018 | +0.5 | 1.000 | -0.001 | - |
| Latin Bede | 2.1798 | 2.2135 | 0.0012 | -27.9 | 0.985 | 0.034 | 0.007 [-0.011, 0.025] |
| Italian Dante | 2.2303 | 2.3919 | 0.0013 | -120.0 | 0.932 | 0.162 | - |
| Hebrew | 2.0562 | 2.1331 | 0.0017 | -45.5 | 0.964 | 0.077 | - |
| Arabic | 1.7675 | 1.8939 | 0.0010 | -126.8 | 0.933 | 0.126 | - |
| Greek | 1.8950 | 2.0228 | 0.0012 | -103.6 | 0.937 | 0.128 | - |
| German | 1.7413 | 1.8927 | 0.0010 | -147.2 | 0.920 | 0.151 | - |
| Turkish | 1.8518 | 2.0268 | 0.0014 | -126.6 | 0.914 | 0.175 | - |
| Nahuatl | 1.5352 | 1.6185 | 0.0009 | -87.7 | 0.949 | 0.083 | - |
| Quechua | 1.6694 | 1.7156 | 0.0011 | -44.0 | 0.973 | 0.046 | - |
| Chinese pinyin | 1.7174 | 1.7306 | 0.0007 | -19.2 | 0.992 | 0.013 | - |

R2 holds: Voynich word order carries glyph-level predictive information (z -50). Its size (0.060) is inside the language range (0.013-0.175), below 7 of the 10 languages. The Timm fake's real order is *worse* than its shuffles (z +20.5): its local copying makes neighbouring words look alike, but the copies drift, so its own order does not generalise across folds. The shuffled Voynich and the noise sit at 0.

## Part 2: transfer (the project owner's idea)

### Controls first

| gate | rank variant | reinit variant |
|---|---|---|
| P+ encrypted Latin: top language in {latin, italian} and a member passes Holm | latin top (0.275), only latin passes (adv. +0.095, p 0.001): **pass** | hebrew top, none passes Holm: **fail** |
| P+ encrypted Nahuatl: top is nahuatl and it passes Holm | nahuatl 0.628 vs 0.12-0.23 for the rest, adv. +0.450, p 0.001: **pass** | hebrew top, none passes: **fail** |
| N noise: no language passes Holm | hebrew, arabic, quechua pass: **fail** | latin, hebrew, arabic, quechua pass: **fail** |
| Timm (expected: no language advantage) | none passes | arabic passes |
| Variant valid for a "closest in structure" label | no (noise gate) | no |

The positive controls show that with rank mapping this small model does carry over a language's glyph structure to an unseen alphabet: the right language wins clearly, and by a large margin for Nahuatl. The noise control shows the catch. Some source models (Hebrew, Arabic, Quechua, Latin) also help on a text with no structure beyond unigram frequencies and word lengths, and others (Italian, Greek, pinyin) help almost not at all (0.005-0.008). So a language's "advantage" on a target is partly a property of the source model and not of the target, and the advantage test cannot be read as structural closeness without that correction.

### Transfer gain per language (bits/glyph, scratch minus pretrained; mean [95% t-interval], 10 seeds; * = Holm-significant advantage over the other seven)

Rank variant:

| target | scratch | latin | italian | hebrew | arabic | greek | nahuatl | quechua | pinyin | generic |
|---|---|---|---|---|---|---|---|---|---|---|
| **Voynich** | 2.479 | 0.120 [0.104, 0.137]* | 0.102 [0.089, 0.114] | 0.145 [0.114, 0.176]* | 0.098 [0.085, 0.112] | 0.091 [0.079, 0.103] | 0.121 [0.104, 0.137]* | 0.094 [0.081, 0.107] | 0.060 [0.049, 0.071] | 0.104 [0.092, 0.116] |
| enc. Latin | 3.599 | 0.275 [0.252, 0.299]* | 0.170 [0.148, 0.192] | 0.191 [0.170, 0.212] | 0.201 [0.179, 0.223] | 0.169 [0.150, 0.188] | 0.195 [0.169, 0.220] | 0.196 [0.176, 0.216] | 0.138 [0.115, 0.161] | 0.192 [0.174, 0.210] |
| enc. Nahuatl | 3.007 | 0.205 [0.170, 0.240] | 0.143 [0.124, 0.162] | 0.228 [0.167, 0.290] | 0.212 [0.194, 0.230] | 0.144 [0.124, 0.164] | 0.628 [0.592, 0.665]* | 0.195 [0.176, 0.214] | 0.121 [0.105, 0.137] | 0.235 [0.214, 0.255] |
| Voynich shuffled | 2.481 | 0.116 [0.100, 0.131]* | 0.102 [0.089, 0.115] | 0.140 [0.114, 0.165]* | 0.096 [0.086, 0.105] | 0.089 [0.079, 0.099] | 0.115 [0.103, 0.127]* | 0.091 [0.080, 0.101] | 0.059 [0.050, 0.069] | 0.101 [0.092, 0.109] |
| Timm fake | 3.963 | -0.005 [-0.019, 0.010] | -0.008 [-0.024, 0.008] | -0.011 [-0.031, 0.009] | -0.000 [-0.018, 0.018] | -0.009 [-0.030, 0.012] | -0.019 [-0.033, -0.005] | -0.006 [-0.024, 0.011] | -0.015 [-0.034, 0.004] | -0.009 [-0.024, 0.006] |
| noise | 3.899 | 0.060 [0.035, 0.085] | 0.008 [0.007, 0.009] | 0.072 [0.052, 0.093]* | 0.080 [0.061, 0.099]* | 0.008 [0.007, 0.009] | 0.034 [0.020, 0.048] | 0.074 [0.054, 0.094]* | 0.005 [0.004, 0.006] | 0.043 [0.035, 0.050] |

Reinit variant (same scratch baselines):

| target | latin | italian | hebrew | arabic | greek | nahuatl | quechua | pinyin | generic |
|---|---|---|---|---|---|---|---|---|---|
| **Voynich** | 0.041 [0.028, 0.054] | 0.045 [0.034, 0.056] | 0.082 [0.052, 0.112]* | 0.034 [0.013, 0.054] | 0.038 [0.025, 0.052] | 0.041 [0.022, 0.061] | 0.031 [0.010, 0.053] | 0.038 [0.022, 0.054] | 0.044 [0.031, 0.056] |
| enc. Latin | 0.116 [0.086, 0.146] | 0.098 [0.064, 0.132] | 0.132 [0.109, 0.156] | 0.109 [0.080, 0.139] | 0.104 [0.079, 0.129] | 0.111 [0.079, 0.142] | 0.116 [0.087, 0.146] | 0.078 [0.042, 0.114] | 0.108 [0.084, 0.132] |
| enc. Nahuatl | 0.082 [0.053, 0.111] | 0.064 [0.038, 0.091] | 0.139 [0.082, 0.196] | 0.065 [0.045, 0.084] | 0.071 [0.043, 0.098] | 0.077 [0.052, 0.101] | 0.073 [0.045, 0.102] | 0.067 [0.044, 0.090] | 0.080 [0.057, 0.102] |
| Voynich shuffled | 0.041 [0.030, 0.052] | 0.041 [0.029, 0.052] | 0.084 [0.050, 0.118] | 0.035 [0.018, 0.052] | 0.040 [0.028, 0.053] | 0.041 [0.028, 0.054] | 0.035 [0.016, 0.053] | 0.034 [0.020, 0.049] | 0.044 [0.034, 0.053] |
| Timm fake | 0.021 [0.002, 0.040] | -0.003 [-0.022, 0.016] | 0.029 [0.014, 0.044] | 0.041 [0.023, 0.058]* | 0.004 [-0.014, 0.022] | 0.022 [0.005, 0.039] | 0.023 [0.006, 0.040] | -0.008 [-0.024, 0.009] | 0.016 [0.002, 0.030] |
| noise | 0.091 [0.069, 0.113]* | 0.011 [0.009, 0.013] | 0.106 [0.093, 0.119]* | 0.106 [0.081, 0.131]* | 0.013 [0.009, 0.017] | 0.075 [0.059, 0.092] | 0.094 [0.069, 0.118]* | 0.010 [0.008, 0.012] | 0.063 [0.054, 0.073] |

Percentile-bootstrap intervals (10,000 resamples) agree with the t-intervals to within about 0.01 and are in `results44/summary.json`.

### Language advantage on Voynich (gain minus mean gain of the other seven; one-sided sign-flip p; Holm over 8)

| language (family) | rank: Voynich | rank: shuffled | rank: noise | rank: Timm | reinit: Voynich |
|---|---|---|---|---|---|
| latin (Italic) | +0.019, p 0.001 * | +0.017, p 0.001 * | +0.020, p 0.037 | +0.005, p 0.17 | -0.003, p 0.63 |
| italian (Italic) | -0.002, p 0.84 | +0.001, p 0.35 | -0.040, p 1.00 | +0.001, p 0.39 | +0.001, p 0.39 |
| hebrew (Semitic) | +0.048, p 0.001 * | +0.044, p 0.002 * | +0.034, p 0.004 * | -0.002, p 0.67 | +0.044, p 0.003 * |
| arabic (Semitic) | -0.007, p 0.89 | -0.006, p 0.91 | +0.043, p 0.001 * | +0.010, p 0.015 | -0.011, p 0.95 |
| greek (Hellenic) | -0.015, p 1.00 | -0.014, p 1.00 | -0.039, p 1.00 | +0.000, p 0.49 | -0.006, p 0.87 |
| nahuatl (Uto-Aztecan) | +0.019, p 0.001 * | +0.016, p 0.002 * | -0.010, p 0.92 | -0.011, p 1.00 | -0.003, p 0.71 |
| quechua (Quechuan) | -0.011, p 1.00 | -0.011, p 1.00 | +0.036, p 0.002 * | +0.003, p 0.27 | -0.014, p 0.97 |
| pinyin (Sinitic) | -0.050, p 1.00 | -0.047, p 1.00 | -0.044, p 1.00 | -0.007, p 0.87 | -0.007, p 0.85 |

### Per-family gain on Voynich (mean of member languages, [95% CI])

| family | rank | reinit |
|---|---|---|
| Semitic (hebrew, arabic) | 0.122 [0.105, 0.139] | 0.058 [0.036, 0.080] |
| Uto-Aztecan (nahuatl) | 0.121 [0.104, 0.137] | 0.041 [0.022, 0.061] |
| Italic (latin, italian) | 0.111 [0.097, 0.125] | 0.043 [0.033, 0.053] |
| Quechuan (quechua) | 0.094 [0.081, 0.107] | 0.031 [0.010, 0.053] |
| Hellenic (greek) | 0.091 [0.079, 0.103] | 0.038 [0.025, 0.052] |
| Sinitic (pinyin) | 0.060 [0.049, 0.071] | 0.038 [0.022, 0.054] |

Per-family tables for every target are in `results44/tables.md`.

### Reading

1. **"Faster": yes, modestly.** With rank mapping, every pretrained language lowers held-out Voynich loss after 100 fine-tune steps (generic gain 0.104 [0.092, 0.116]; bootstrap [0.094, 0.113]). Real enciphered languages get about twice that from the same pretraining (0.19-0.24). Voynich starts lower from scratch (2.48 bits/glyph against 3.60 and 3.01), which leaves less room, so the generic gain alone says little about language-likeness. Noise gains 0.043 and Timm nothing.
2. **No certified "closest" language.** Rank mapping is the variant that works (both positive controls pass), and its Voynich result is Latin, Hebrew and Nahuatl. It fails its noise control, though, so by the preregistered rule none of the three is labelled. Hebrew is the largest on Voynich, but it is also significant on noise, which marks it as a generally useful source model for this pipeline, not a close one.
3. **Inside words, not between words.** Every Voynich transfer number is reproduced on the within-page shuffled Voynich (same Holm set, gains within 0.01). Whatever the pretrained models reuse is in the glyph order inside Voynich words, which the shuffle keeps. Word order adds nothing here, although Part 1 shows it carries about 0.06 bits/glyph of information for a model trained on enough Voynich.
4. **Exploratory, for follow-up:** Nahuatl and Latin pass on Voynich and on shuffled Voynich but not on noise or Timm. Correcting each language's Voynich advantage by its noise advantage (not preregistered) leaves Nahuatl (+0.029), Hebrew (+0.014) and Latin (about 0.000). This is one model class, 10 seeds and a post-hoc correction. It is a lead for a preregistered retest (for example with the noise advantage as a covariate and the other Nahuatl and Quechua varieties as sources), not a result.

## Deviations (dated 2026-11-21; all before any transfer number was seen)

- **D1 embedding init.** Embeddings and positions are initialised N(0, 0.02), not PyTorch's N(0, 1) default, which with tied output weights gives huge initial logits. Found on the Latin fold-0 pipeline check (3.30 to 2.85 bits) after the prereg was merged and before any Voynich model was trained. The reinit variant uses the same scale.
- **D2/D3 Part 1 transformer scope.** Transformer runs only on Voynich, shuffled Voynich, Latin Bede and Latin Bede's own shuffle (10 folds each; one extra Timm fold is in the jsonl and not used). Prereg: every Part-1 corpus plus a shuffle copy for every language. Reason: CPU shared with other jobs (8 cores, load 30-100). Every corpus has the 30-seed KN null.
- **D4 sources.** German and Turkish dropped as Part 2 sources (8 instead of 10); every language named in the issue is kept. They stay in Part 1.
- **D5 fine-tuning.** 100 steps, validation every 20, warmup 10 (prereg 200 / 25 / 20).
- **D6 pretraining.** 600 steps for every language (prereg 1,000). Six 1,000-step checkpoints from the first launch were set aside (`results44/cache/`, unused).
- **D7 targets.** Encrypted Quechua dropped as a target (quechua stays a source). The positive-control gate uses encrypted Latin and encrypted Nahuatl.
- **D8 n-gram bug, fixed before any number was reported.** The first Part 1 n-gram run took the lower interpolation levels of a 6-gram model as "order k". It was rerun with one Kneser-Ney model per order. The null always used a proper order-5 model.
- Duplicate fine-tune runs (51 lines, from parallel runners) are in `results44/transfer.jsonl`. The analysis keeps the last line per (target, source, variant, seed). The runs are deterministic up to CPU thread scheduling.

## Limits

- **Small models, small budgets.** About 1 M parameters, 600 pretraining and 100 fine-tuning steps, on CPU. Gains are measured early in training (every fine-tune was still improving at step 100), which is what the project owner's speed question asks about, but the ranking of languages could change with larger models or longer training. The Part 1 transformer is undertrained on Latin (C4 fails).
- **One model class.** "Closest in structure for this model class" is the strongest label available, and even that was not reached.
- **Rank mapping is a strong assumption.** It aligns glyphs by frequency only. The reinit variant, which makes no alignment assumption, failed its positive controls at this budget: 100 steps are not enough to relearn a glyph mapping.
- **Source texts differ in genre.** Most are Bible or Quran translations, Latin is Caesar, Italian is prose, pinyin is classical Chinese. Units differ (vocalised abjads, tone units for pinyin), and the alphabet size and unit-frequency shape of each source affect transfer independently of structure, which is what the noise control exposed.
- **Corpus and tokenization.** One transliteration (ZL, corpus 10b running text), round-1 glyph units. A different carving of the glyphs would change every number.
- **10 seeds** for the neural runs, not the issue's 30 (CPU budget); the n-gram nulls use 30.
- **No meanings.** Nothing here reads, translates or assigns a value to any Voynich glyph or word.

## Files

- `scripts44/lm44.py` (corpora, streams, Kneser-Ney, transformer, training), `440_ngram.py`, `441_neural_pred.py`, `442_transfer.py`, `443_analyze.py`, `444_progress.sh`.
- `results44/ngram_real.jsonl`, `ngram_null.jsonl`, `neural_pred.jsonl`, `pretrain.jsonl`, `transfer.jsonl`, `summary.json`, `tables.md`, run logs. `results44/cache/` (corpora, checkpoints) is not committed; rebuild with `python3 scripts44/440_ngram.py` (builds the corpora) and `442_transfer.py`.
