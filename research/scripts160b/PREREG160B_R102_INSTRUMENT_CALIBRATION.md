> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration: Round 160b, Proposal Q arm 3 (Wave 5c, corrected)

**Ground-truth calibration of the six round-102 glyph-group instruments before any Voynich number**

Locked 2026-11-26, before any round-160b Voynich number was computed. Branch `prereg/160b-r102-calibration`.

Source: Gemini's corrected Proposal Q (wave 5, arm 3, R102). Its words: "Evaluate each of the six sub-instruments on synthetic ground-truth glyph-group benchmarks (planted distinct vs. allographic variants) before touching Voynich; repair only the instruments that pass >=80% positive-control power and <=5% false-positive rate on 1-type allograph nulls (dropping any instrument that fails calibration as UNTESTABLE_INSTRUMENT)."

R102 (`scripts102/REPORT102_GLYPH_GROUPS.md`) failed all six gates: A shape grouping, A2 behaviour grouping, B inventory code length (I1), I2 distinction information, PC-6 p/t modifier test, C slip calls. This round asks which of them, or a repaired version, can be trusted. Only the instruments that can be trusted are then run on Voynich.

The project owner's words, quoted in R102 and unchanged: [project hypothesis, see Research Questions in the ledger]

No glyph is given a sound or a meaning. Every result is a number against a planted ground truth or a null.

## Benchmarks (ground truth known by construction)

- **Texts.** Four real control texts: `latin_bede`, `latin_caesar`, `italian_dante` and `encrypted_bede` (`substitution_encrypt(latin_bede, seed=1)`). One Voynich-like synthetic: `timm` (the Timm-style generator on the voynich_running skeleton, seed 8). All are loaded with R102's `lib102.control` and `rare_map`, so units with fewer than 20 occurrences become RARE. Five page folds use seed 102. Voynich itself is **not** used as a benchmark substrate.
- **1-type allograph (one underlying letter).** A real unit x is relabelled into x and x§:
  - *free*: each occurrence with probability 0.5;
  - *positional*: word-final occurrences in words of two or more units;
  - *pf-modifier*: occurrences on a paragraph-first line with probability 0.5, elsewhere with probability 0.02 (the Voynich p/f situation);
  - *final-modifier*: word-final occurrences with probability 0.5;
  - *rare subset*: a uniform random 100-1,000 occurrences of a common unit (>= 2,000).
- **Distinct letters.** A pair of different real units (each with >= 200 occurrences, the second within a factor 2 of the first's frequency), given to the instrument as if they might be one unit.
- **Validity on the synthetic.** Timm's letters are generated as nearly exchangeable (R102: 29/30 random merges cost nothing). So on `timm` only the planted 1-type conditions count as ground truth. Its "distinct pairs" are reported but not gated.
- **Seeds.** 30 seeds per condition per text (seed `160200 + 100000*text_index + 1000*instrument_index + s`). Each trial draws its own letter or pair.

## Calibration rule (the same for every instrument)

Each instrument makes a binary call per trial. **Power** is the share of correct calls on the condition the instrument's Voynich signal claims. **FPR** is the share of signal calls on the condition where a signal would be false. Both are pooled over the 4 real texts (120 trials per condition), with Wilson 95% CIs and per-text rates reported.

**PASS** requires all three:
- power >= 0.80 in every PC kind listed for the instrument;
- FPR <= 0.05;
- on `timm`, every ground-truth-valid condition meets the same threshold.

A condition that cannot be built on `timm` is reported as n/a and not gated. Two such conditions are known: 6c has no rare/common band in Timm's 15 near-uniform letters, and C has no genuine rare letters there.

Otherwise the instrument is **UNTESTABLE_INSTRUMENT**. When an R102 original and a repair are both listed, the original decides if it passes, else the repair if it passes, else UNTESTABLE_INSTRUMENT. Both are always reported.

For instruments whose signal is "these are distinct" (A2, I2, 6b), the PC is distinct letters or a planted modifier, and the NC is exactly the spec's 1-type (free) allograph null. For instruments whose signal is "these are the same unit / a slip" (B, 6c, C), the planted 1-type allographs are the PC and real distinct letters are the NC. This is how the spec's "1-type allograph" condition maps onto a merge detector.

## Instruments

| # | Instrument (R102 code reused) | Variant | Call | PC kinds (power >= 0.80) | NC (FPR <= 0.05) |
|---|---|---|---|---|---|
| 1 | **A** shape grouping (`1022_partA_clusters`) | orig | | | |
| 2a | **A2** behaviour grouping (`1029_behaviour`) | orig | DISTINCT if a planted merge of a distinct pair is recovered by both token splitters (EM, k-means; ARI >= 0.5); on a planted free split, DISTINCT if x§ is *not* (x's nearest neighbour and in x's group under both methods) | distinct pair | free allograph (type level) |
| 2b | A2 | **A2-r** (repair) | R102 behaviour-profile JS distance between the two labels (same blocks and definition as `dist_matrix`) vs 30 label permutations of their pooled occurrences. DISTINCT iff p_norm < 0.05 **and** p_emp = 1/31 **and** ratio (JS / null mean) >= 2 | distinct pair | free allograph |
| 3a | **B** I1 code length (`lib102.code_length`) | orig | SAME (merge supported) iff Delta <= 0 bits/word **and** z <= -1.645 vs 30 frequency-matched random single-pair merges | free, positional, pf-modifier | distinct pair |
| 3b | B | **B-r** (repair) | the same rule, with the variant model's add-0.5 back-off replaced by Witten-Bell interpolation over the same four contexts down to uniform over the class members. This is the fix for the "smoothing overhead" the R102 report names | same | same |
| 4a | **I2** distinction information (`1025_distinctions`) | orig | DISTINCT iff "letter-like": IG_frame > 5th percentile of 30 frequency-matched random distinct pairs (R102 `references`/`classify`) | distinct pair, labels given back with 20% noise (R102 PC) | free allograph |
| 4b | I2 | **I2-r** (repair of the "undecided" calibration) | IG_frame vs 30 within-base label shuffles. DISTINCT iff IG > 0, p_norm < 0.05 and p_emp = 1/31 | same | same |
| 5a | **PC-6 6a** shape displacement | orig | | | |
| 5b | **PC-6 6b** modifier feature MI (`lib102.i2_report`) | orig | MI(label; feature \| base) vs 200 shuffles, Holm over features on the normal p of z (R102). MODIFIER iff the planted feature is significant and has the largest MI (pf-modifier: pf; final-modifier: pos or next). On NC, MODIFIER if any feature is significant | pf-modifier, final-modifier | free allograph |
| 5c | 6b | **6b-r** (repair) | the same, but Holm on the **empirical** p (MI nulls are chi-square-like and right-skewed, so the normal p is anti-conservative) | same | same |
| 5d | **PC-6 6c** same-word frames (`1023_pt_modifier.same_word`) | orig | SAME iff frame JS z <= -3 vs 30 random rare/common pairs, with R102's band (rare 100-1,000, common >= 2,000) | rare-subset allograph, pf-modifier | 30 real rare/common distinct pairs not in the null |
| 5e | 6c | **6c-r** (repair) | the same, with the null band widened to rare 100-2,500 and common >= 2,500, because R102's band leaves fewer than 60 pairs in most control alphabets. 6c needs applicability in >= 3 of the 4 real texts | same | same |
| 6a | **C** slip calls (`1024_slips`) | orig | "likely slip" iff LR >= tau (fixed at R102's calibrated 0 bits, not re-tuned), the proposed word is attested and margin >= 1 bit. Power counts a hit only when the slip call names the true letter | injected slips (15 per seed, R102 `inject`) | genuine rare letters: every occurrence of a unit with fewer than 200 occurrences in each real text, called "likely slip". A 30-seed subsample summary (15 instances each) is also reported |
| 6b | C | **C-r** (repair) | the same without the margin requirement (R102 named the dense one-edit neighbourhood as the cause of low recall) | same | same |

Notes on two of these instruments:
- **A (row 1):** the font-v3 crops (`results95/work/crops/*.pkl`) and the R102 part-A caches (`results102/work/partA_*`) are git-ignored. They are absent from this checkout, from the main checkout and from [removed] (checked 2026-11-26). A is therefore declared **UNTESTABLE_INSTRUMENT** with that reason, and the script records the check.
- **6a (row 5a):** it needs the same part-A crop features, so it is **UNTESTABLE_INSTRUMENT** for the same reason.

The script writes `results160b/controls_160b.json` (every trial, every rate, every gate and the decision per instrument) **before** any Voynich number is computed. Voynich is then evaluated only with the instruments that passed.

## Voynich questions and verdict rules (only for instruments that PASS)

Voynich text: corpus 10b running text, R102 carving C1 (C5 for M5), with `rare_map`, exactly as in R102. Every test has its null (>= 30 draws) with mean, sd, z and ratio, and p_holm over the instrument's family.

| Instrument | Voynich question | Family (Holm) | CERTIFIED_SIGNAL | CERTIFIED_NULL |
|---|---|---|---|---|
| A2 (A2-r) | Are the two units behaviourally distinguishable? Pairs p\|t, p\|k, f\|k, f\|t, p\|f, k\|t, ch\|sh, cth\|ckh, cph\|cfh, a\|o, r\|s, e\|c (with the hand and section blocks, as in R102) | 12 pairs | p_holm < 0.05, p_emp = 1/31 and ratio >= 2 | otherwise |
| B | Does the merge code the held-out text better than frequency-matched random merges and at least as well as the unmerged text? Sets M1-M14 and M5, with R102's null groups and seeds (100 rare/common nulls for M8-M12) | 15 sets | p_holm < 0.05, Delta <= 0 and Delta < 0 in hands 1, 2 and 3 (R102 rule) | otherwise |
| I2 | Does the distinction carry word-frame (lexical) information? The same 12 pairs, plus each v101 gallows distinction with >= 2 codes at >= 5% share (`results28/v101_pairs.json`) | all I2 tests | I2-r: p_holm < 0.05, p_emp = 1/31 and IG > 0 (orig: letter-like) | otherwise |
| 6b | Does the bent form (vs straight) carry the paragraph's first line as its largest significant feature? Pairings t-p, k-p, k-f, t-f, cth-cph, ckh-cfh, ckh-cph, cth-cfh | 8 pairings (pf p) | pf largest, Holm-within < 0.05, p_holm across < 0.05 and MI(pf) >= 0.01 bits | otherwise |
| 6c | Do de-modified bent words sit in the straight letter's word frames? The same 8 pairings; null = 30 rare/common pairs (band of the passing variant, p/t/k/f excluded, seed 7 as in R102) | 8 pairings | z <= -3 and p_holm < 0.05 | otherwise |
| C | Are Voynich rare-glyph instances (10b units with < 20 occurrences, voynich_all) called slips more often than genuine rare letters in the controls? | 1 test | binomial p < 0.05 against the passing variant's pooled control FPR p0, slip rate >= 2 p0, and a 1,000-draw binomial null with mean, sd and z reported | otherwise |

An instrument that fails calibration gets **UNTESTABLE_INSTRUMENT** for its whole Voynich question, with no Voynich number.

## What this would and would not show

- A certified signal says that an instrument, verified on planted ground truth, separates the Voynich pair from its null. It never says what a glyph means.
- A SAME call (B, 6c) says two units are interchangeable for prediction or frame use, not that the scribe thought of them as one letter.
- A2 and I2 also call *conditioned* allographs DISTINCT when the conditioning shows up in their features. Their reported positional-allograph rates make that limit visible.

## Pilot disclosure

Before locking, the full pipeline was smoke-run on `latin_caesar` and `timm` with 2 seeds (the same seed formula, so seeds 0-1 overlap with the main run). This was done to check that the code runs and to time it. It showed:
- the B variant-model overhead on positional allographs;
- the anti-conservative normal-p in 6b;
- the empty R102 6c band in Caesar.

These motivated the B-r, 6b-r and 6c-r repairs listed above. No Voynich number was computed.

## Files

- `scripts160b/lib160b.py`: plants, repairs and calls; imports `lib102` and the R102 scripts.
- `scripts160b/1601_r102_calibration.py`: `calibrate` writes `results160b/controls_160b.json`, then `voynich` writes `results160b/eval_160b.json` (passing instruments only).
- Report: `scripts160b/REPORT160B_R102_INSTRUMENT_CALIBRATION.md`.
- Compute: CPU only, 14 worker processes, nice 10.
