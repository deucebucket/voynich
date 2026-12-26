# Round 58: does verbose-cipher Latin become Voynich-like when it is re-spaced?

Preregistration: `scripts58/PREREG58_VERBOSE_SPACING.md` (PR #255, merged before any measurement). Code: `scripts58/` (`common58.py`, `sim58.py`, `581_fit.py`, `582_run.py`, `583_score.py`). Outputs: `results58/` (`fit.json`, `fit_log.txt`, `fit_run_log.txt`, `selection_log.txt`, `fingerprints.jsonl`, `splits.jsonl`, `scores.json`, `tables.md`, `run_log.txt`, `run_log_sel.txt`). Refs #155, #188. Follows round 54.

No decipherment is claimed and no meanings are assigned. "Reproduces" means a simulator's mean over 30 seeds lands within 2 combined sd of the Voynich value (round-37 rule). It does not mean the manuscript was made that way.

## Verdict

1. **No setting matches word length, type/token and h2 together.** That holds across 25 settings: six spacing rules, five group-table sizes, three source texts and sequential reading, all inside the round-53/54 line grammar and scored on the held-out EVAL quires. The full word-level match (adding hapax, Zipf and doubling) is not reached either.
   - The closest is `SEL_seq` (verbose Italian, learned spacing, sequential reading): h2 2.89 (z -2.3), type/token 0.311 (-1.7), word length 5.23 (-2.1), against Voynich 2.62, 0.250 and 4.11. Max |z| over the three is 2.27.
   - Next is the setting selected on FIT, `I_learn`: h2 2.92 (-3.0), type/token 0.320 (-1.8), length 5.14 (-2.1).
2. **The rules that fix word length lose the vocabulary, and the rules that keep the vocabulary keep the words too long.** This trade-off is the main result.
   - **Syllable spacing (c) and every-2-groups (b)** reach Voynich word length:
     - V_syl 4.26, I_syl 4.36, A_syl 4.07, V_k2 3.85, against 4.11. Word-length sd is also reproduced by the syllable rules (1.72-1.81 vs 1.49).
     - But they collapse type/token to 0.12-0.16 (vs 0.25) and hapax to 0.49-0.52 (vs 0.69). A short syllable inventory gives too few word types. h2 stays near 2.85-2.91 (z about -2).
   - **Per-group spacing (a)** gives 2.0-unit words and type/token 0.03.
   - **Every 3 groups** gives 5.8 units.
   - **The learned space model (d)** keeps the verbose cipher's word-level statistics: hapax, Zipf and doubling are reproduced, and type/token comes down to 0.32-0.40. But on cipher streams it places fewer spaces than on Voynich, so words come out 5.1-5.6 units long, and h2 rises to 2.85-2.95.
   - **The plaintext spacing (orig)** is the only rule that keeps h2 down (V_orig 2.74, A_orig 2.82, I_orig 2.74), but its words are 8-11 units long.
3. **Smaller group tables (e) do not shorten the words enough, and merging letters raises h2.**
   - One-unit groups give Bede words of 6.0 units, Pliny-abbreviated 4.9 and Italian 4.6 (Voynich 4.1), with sd far too small (2.6-3.2 against 1.49 in absolute terms, z -34 to -58).
   - h2 goes up to 3.3-3.8 for tables with 8 to 23 classes. Only the 4-class table keeps h2 (2.63, z -0.2), at 6.0 units.
   - `I_T23u` matches type/token exactly (0.250) but has h2 3.73.
   - Learned spacing on the 8-class table (`V_T8u_learn`) reproduces length (4.32), hapax, Zipf and doubling, the best word shape of any cipher setting. But type/token is 0.43 and h2 3.48.
4. **Held-out totals do not improve on round 54.** The setting selected on FIT, `I_learn` (15 of 23 on FIT), reproduces **12 of 23** on EVAL (20 of 34). `V_orig` (round 54's verbLat rebuilt with 30 seeds) reproduces 15, as round 54 did. Seven settings tie at 15 of 23 on EVAL: V_T8u_learn, I_orig, V_T23s, V_orig, A_orig, V_T4u and V_T12u. V_T8u_learn has the lowest D (2.76). Re-spacing towards Voynich word length costs held-out metrics instead of adding them.
5. **The space model transfers to held-out Voynich, but not to the cipher.**
   - On Voynich it transfers as preregistered: gap AUC 0.990 on FIT and 0.987 on EVAL, against 0.803 for the units-since-last-space baseline. Sampled re-spacing of the EVAL lines gives words of 4.03 units (true 4.11), and word-token F1 is 0.665 (baseline 0.071).
   - Applied to the Bede cipher stream, it does not transfer ("transfers to the cipher": no). `V_learn` words are 5.63 units (z -2.7).
   - It reproduces word length only on abbreviated Pliny (`A_learn` 5.49, z -2.0, marginal) and on the 8-class one-unit table (`V_T8u_learn` 4.32).
   - What the model reads as a word boundary in Voynich's glyph context is rarer in a letter-by-letter cipher stream.
6. **Sequential reading matters for doubling.** With sequential reading (`V_orig_seq`, `V_learn_seq`, `SEL_seq`), the doubling ratio falls from about 1.0 to 0.49-0.58, against Voynich 1.23. The verbose cipher's doubling match in rounds 54 and 58 depends on the random-offset line mechanics: the repeated passages put the same words next to each other more often. h2, hapax and Zipf are much the same either way.

## Design in brief

- Round 54's G54 line grammar (J TW LS ALT LES PO) and tables are kept unchanged. FIT = quires D E G N O S T, EVAL = A B C F H I J M Q. The 34-entry fingerprint is the same, and all Voynich material comes from FIT. The five line-grammar parameters were recalibrated per setting on FIT with round 54's grids (`results58/fit.json`).
- Cipher stream:
  1. Plaintext letters are merged into G classes (or not merged).
  2. Each class gets a positional group (initial/medial/final) from the FIT chunk pools. Table F1 has groups of 1-3 units (round 37). Table s has 1-2 units. Table u has 1 unit.
  3. The groups are re-spaced and the stream is cut to the skeleton's word count.

  `V_orig`'s stream is identical to `sim37.f1` for the same seed (checked).
- Spacing rules:
  - orig: the plaintext's own spaces;
  - (a) group: a space after every group;
  - (b) k2/k3: a space after every 2nd or 3rd group;
  - (c) syl: a space at every syllable boundary, from a rule-based Latin/Italian syllabifier;
  - (d) learn: a logistic space model on FIT Voynich gaps. Its features are the left and right unit, the left pair, the left-right pair and the number of units since the last space. Spaces are sampled along the de-spaced stream.
- Sources: Bede (`V_*`), Boccaccio's Italian prose (`I_*`), and Gaskell-Bowern abbreviated Pliny (`A_*`).
- SEQ variants read the stream consecutively instead of from random offsets.
- `VOY_orig` and `VOY_learn` take FIT Voynich's own words, as written and re-spaced by the model. They are controls for the spacing step.
- 30 seeds per setting and half; seed 30 is the planted target.

## Results, EVAL half

| setting | rule / table | M1-M23 | X | Y | all 34 | D | M2 h2 | M3 type/token | M4 hapax | M5 length | M6 length sd | M7 Zipf | M8 doubling |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Voynich EVAL | | | | | | | 2.618 | 0.250 | 0.693 | 4.114 | 1.490 | -0.682 | 1.226 |
| V_orig | Bede, orig, F1 | 15 | 3 | 6 | 24 | 3.65 | **2.740** | 0.425 | **0.683** | 10.96 | 5.52 | **-0.719** | **1.028** |
| V_group | (a) | 10 | 1 | 6 | 17 | 5.19 | 2.924 | 0.034 | 0.448 | 1.99 | 0.79 | -1.404 | **1.028** |
| V_k2 | (b) k=2 | 11 | 3 | 6 | 20 | 4.14 | 2.865 | 0.123 | 0.494 | **3.85** | 1.05 | -0.486 | **0.939** |
| V_k3 | (b) k=3 | 12 | 2 | 5 | 19 | 4.38 | **2.789** | 0.340 | 0.548 | 5.78 | **1.30** | -0.354 | **1.234** |
| V_syl | (c) | 12 | 3 | 6 | 21 | 3.38 | 2.881 | 0.141 | 0.503 | **4.26** | **1.80** | -0.566 | **0.896** |
| V_learn | (d) | 10 | 2 | 6 | 18 | 2.51 | 2.854 | 0.370 | **0.680** | 5.63 | 3.51 | **-0.742** | **0.860** |
| V_T23s | (e) 23 classes, s | 15 | 3 | 6 | 24 | 3.64 | 2.950 | 0.415 | **0.676** | 9.23 | 4.60 | **-0.728** | **1.026** |
| V_T23u | (e) 23, u | 10 | 2 | 6 | 18 | 4.56 | 3.808 | 0.397 | 0.664 | 6.05 | 2.84 | **-0.710** | **1.105** |
| V_T12u | (e) 12, u | 15 | 2 | 6 | 23 | 4.32 | 3.596 | 0.403 | **0.670** | 6.01 | 2.87 | **-0.727** | **1.074** |
| V_T8u | (e) 8, u | 14 | 3 | 6 | 23 | 4.33 | 3.314 | 0.405 | **0.669** | 6.02 | 2.87 | **-0.725** | **0.994** |
| V_T4u | (e) 4, u | 15 | 3 | 6 | 24 | 3.91 | **2.630** | 0.379 | **0.662** | 6.01 | 2.88 | **-0.754** | **0.990** |
| V_T8u_learn | (e)+(d) 8, u | 15 | 3 | 6 | 24 | 2.76 | 3.476 | 0.431 | **0.702** | **4.32** | 2.48 | **-0.733** | **0.977** |
| I_orig | Italian, orig | 15 | 3 | 6 | 24 | 3.05 | **2.740** | **0.263** | 0.623 | 8.21 | 4.99 | -0.787 | **0.989** |
| I_syl | (c) | 10 | 2 | 7 | 19 | 3.44 | **2.850** | 0.129 | 0.510 | **4.36** | **1.72** | -0.612 | **0.931** |
| I_learn (selected) | (d) | 12 | 2 | 6 | 20 | 2.27 | 2.923 | **0.320** | **0.653** | 5.14 | 3.07 | **-0.737** | **0.943** |
| I_T23u | (e) 23, u | 13 | 2 | 6 | 21 | 3.92 | 3.726 | **0.250** | 0.605 | 4.59 | 2.64 | -0.791 | **1.118** |
| A_orig | abbr. Pliny, orig | 15 | 3 | 6 | 24 | 3.65 | **2.819** | 0.420 | **0.698** | 9.16 | 6.16 | -0.899 | **1.158** |
| A_syl | (c) | 12 | 2 | 6 | 20 | 3.11 | 2.912 | 0.158 | 0.515 | **4.07** | **1.81** | **-0.659** | **1.152** |
| A_learn | (d) | 11 | 2 | 6 | 19 | 2.53 | 2.951 | 0.402 | **0.693** | **5.49** | 3.51 | **-0.785** | **0.996** |
| A_T23u | (e) 23, u | 11 | 2 | 7 | 20 | 4.09 | 4.001 | 0.392 | **0.681** | 4.90 | 3.15 | -0.882 | **1.389** |
| V_orig_seq | SEQ | 13 | 3 | 7 | 23 | 3.72 | **2.743** | 0.419 | **0.669** | 11.26 | 5.67 | **-0.717** | 0.549 |
| V_learn_seq | (d) SEQ | 9 | 2 | 6 | 17 | 2.77 | 2.888 | 0.380 | **0.668** | 5.71 | 3.52 | **-0.723** | 0.487 |
| SEL_seq | I_learn SEQ | 8 | 2 | 6 | 16 | 2.55 | 2.885 | **0.311** | 0.640 | 5.23 | 3.23 | **-0.743** | 0.582 |
| VOY_orig | FIT Voynich words | 8 | 1 | 3 | 12 | 3.97 | **2.638** | **0.247** | 0.549 | 4.38 | 1.56 | -0.622 | 2.105 |
| VOY_learn | same, model re-spaced | 10 | 2 | 3 | 15 | 4.29 | **2.653** | **0.258** | 0.577 | 4.39 | 1.77 | -0.631 | 1.896 |
| W_verbLat (r54, 10 seeds) | | 15 | 3 | 7 | 25 | 4.08 | **2.700** | 0.430 | **0.691** | 11.24 | 5.65 | **-0.714** | **1.075** |
| W_grilleF_noPO (r54) | | 13 | 2 | 7 | 22 | 5.03 | 3.014 | 0.061 | 0.407 | **4.39** | **1.47** | -0.405 | 4.311 |

Bold = reproduced (|z| <= 2). z values for every metric and setting: `results58/tables.md`.

FIT half (selection), M1-M23: I_learn 15 (D 2.18), V_T8u_learn 15, A_syl 15, I_orig 14, then A_learn, V_T23s, V_orig, A_orig, I_syl 13. V_k2 is lowest with 9 (`results58/selection_log.txt`).

Metrics still failing in every learned-spacing cipher row: h1, h2, word-length sd, the near-copy ratio, the slot constraints P1/L1 and line-last distinctiveness. Line-first distinctiveness also fails in all of them except V_T8u_learn. The syllable rows also fail type/token, hapax and the paragraph-opener share M20. Every M1-M23 metric is reproduced by at least one cipher setting. h1 is reproduced by only one.

### The spacing-model controls

Laying FIT Voynich's own words into the grammar (`VOY_orig`) gives h2 and type/token right and the length nearly right (4.38, z -7.4 because seed sd is tiny). It reproduces only 8 of 23. Its stream is FIT only, half the skeleton, so the random-offset mechanics repeat passages about twice as often. That gives low hapax (0.55) and doubling 2.1.

The model re-spacing of the same units (`VOY_learn`) keeps h2 (2.65), type/token (0.26) and length (4.39). On Voynich material, then, the learned spacing step costs almost nothing. The gap between VOY_learn and V_learn comes from the cipher stream, not from the spacing model.

### Space model

| model | half | gap AUC | word-token F1 | mean word length sampled / true |
|---|---|---|---|---|
| learned | FIT | 0.990 | 0.675 | 4.32 / 4.35 |
| learned | EVAL | 0.987 | 0.665 | 4.03 / 4.11 |
| units-since-space only | FIT | 0.804 | 0.067 | 4.27 / 4.35 |
| units-since-space only | EVAL | 0.803 | 0.071 | 4.23 / 4.11 |

## Controls

- **Reproducibility.** The Voynich half values and halvings equal round 54's to 3e-12. `V_orig`'s stream equals `sim37.f1` for the same seed. `V_orig` reproduces 15 of 23 on EVAL, as round 54's W_verbLat did.
- **Negative controls (EVAL).** Bede 1 of 23 (3 of 34), Dante 2 (3), Timm 2 (3). Within-page shuffled Voynich: 13 of 23 with 30 seeds (16 of 34), and 13 with seeds 0-9. All four equal round 54. The shuffle keeps Voynich's vocabulary. Spacing rules (a)-(d) on the F1 table reproduce 9-12, fewer than the shuffle's 13.
- **Planted-target positive control: pass.** Own setting is in the top 3 for 25 of 25 targets and first for 23. Own setting reproduces at least 19 of 23 for 25 of 25 (threshold 20 of 25). The two non-first targets are V_learn (I_learn first) and A_syl (V_syl first).
- **G3 separability (EVAL, all 34 entries, test seeds 20-29): pass**, 0.824 (threshold 0.80). Errors cluster in the expected near-neighbour pairs:
  - SEL_seq and V_learn_seq;
  - V_syl and A_syl;
  - V_learn, A_learn and I_learn;
  - V_orig and V_T23s.

  Inside those groups no ranking is claimed. Voynich's nearest centroid is I_learn. That is a resemblance, not a test.
- **Stream sanity (FIT, before EVAL).** Every stream built; distinct groups per position equal the class count. Bede stream word lengths: orig 11.1, group 2.0, k2 3.4, k3 5.8, syl 4.3, learn 5.8. Table u: 4.6-6.1 (`results58/fit_log.txt`).

## Limits

- The line grammar and its tables come from rounds 53 and 54, whose design used full-corpus findings. Only parameter values, codebooks and the space model are blind to EVAL. "Reproduces" means "can be made to reproduce".
- The syllabifier is a simple rule set, and the space model sees only local unit context and the length so far. A spacing rule that knew the plaintext morphology might do differently; none was tried.
- Re-spacing keeps the letter-by-letter cipher. A positive result would only have shown that such a cipher can look like Voynich on these 34 numbers. The negative result says that none of these spacing rules, table sizes or source texts gives Voynich's word length, vocabulary size and h2 at once.
- The doubling match of the verbose source depends on the random-offset line mechanics (SEQ rows). The VOY_orig control is affected by the same mechanics: its stream is shorter.
- Seven settings tie at 15 of 23 on EVAL, and near-neighbour settings are not separable. Single-metric differences between them are noise.
- Full-corpus scoring was not run (preregistered). No meanings are assigned.

## Deviations (2026-11-21)

- **D1.** When a stream needs more plaintext than the codebook sample of n words, letters absent from that sample are dropped. In practice this is Italian `x`, which occurs once in the sample. The first calibration run stopped on the missing key; the fix was made before any fingerprint was computed. V_orig is unaffected, since it never extends past the sample.
- **D2.** Syllabifier detail: "qu" and consonantal "gu" stay together as an onset (ae-quus, san-gui-nem). This was fixed before any measurement and follows the prereg's "u after q is consonantal".
- The SEL_seq calibration and its fingerprints were run after the FIT selection (`results58/selection_log.txt`), as preregistered. The other EVAL fingerprints had already been computed by then but had not been scored.
