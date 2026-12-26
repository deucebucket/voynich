# Round 58 preregistration: does verbose-cipher Latin become Voynich-like when it is re-spaced?

Written 2026-11-21, before any round-58 measurement. Refs #155, #188. Follows round 54 (`scripts54/REPORT54_WORD_SOURCE.md`). Deviations go in a dated "Deviations" section at the end of the report, never silently.

No decipherment is claimed and no meanings are assigned. "Reproduces" keeps round 37's meaning: a simulator's mean lands within 2 combined sd of the Voynich value. It does not mean the manuscript was made that way.

## Why

In round 54, verbose-cipher Bede (round-37 F1: each Latin letter becomes a positional chunk of 1-3 Voynich units, FIT codebook) used as the word source inside round 53's line grammar (`W_verbLat`) reproduced the most held-out metrics: 15 of 23 and 25 of 34 on the EVAL quires. It was the only source to reproduce h2 (2.70 vs 2.62), hapax (0.691 vs 0.693), Zipf (-0.71 vs -0.68) and the doubling ratio (1.08 vs 1.23) together. But its words averaged 11.2 units against 4.1 (sd 5.6 vs 1.5), and type/token was 0.43 against 0.25. The grille sources had the right word shape but none of these word-level statistics. One open direction of the project is that the transcription's word spaces (the "carving") are a degree of freedom.

Question: verbose-cipher output re-spaced by some rule, inside the same line grammar: can any setting match word length (about 4.1), type/token (about 0.25) and h2 together, and keep hapax, Zipf and doubling? Which rule, and does a space model learned from Voynich transfer?

Already known before this file (not new measurements): every number in "Why"; the round-54 per-metric tables (`results54/tables.md`); plaintext word statistics of the source texts, looked at while planning (38,000-word samples): Bede 6.02 letters per word, type/token 0.27; Italian prose (Boccaccio, lib10) 4.57, 0.14; Gaskell-Bowern abbreviated Pliny 5.00, 0.36. No round-58 stream, space model or simulator has been built or run.

## Fixed from rounds 53 and 54 (unchanged)

- Voynich `voynich_running` 10b; quire split FIT = D E G N O S T, EVAL = A B C F H I J M Q (`common53.half_pages`).
- Fingerprint: M1-M23 + X1-X4 + Y1-Y7 = 34 entries, computed as in `scripts54/542_run.py::measure`. No new scored entries.
- Line grammar: round 54's G54 (`scripts54/sim54.py::generate`, rules J TW LS ALT LES PO) with the round-53 tables (`results53/fit.json`) and the round-54 FIT tables (`results54/fit.json`: LES maps, PO first units). Text-source mechanics as in round 54: each line takes a contiguous chunk of the stream from a random offset; with J on, the candidates are the next 8 words of the chunk, and the picked word is consumed.
- All Voynich material from the FIT pages (`common54.install_fit_pools`).
- Per setting, the five line-grammar parameters (lambda, p_qo/p_ch, a, p_po) are recalibrated on FIT with round 54's grids, order and one-pass rule (`scripts54/541_fit.py::calibrate`, no source parameter).
- Scoring as round 54 (`scripts54/543_score.py`): Voynich value per half, sd_V from 20 page halvings, z = (V - m) / sqrt(sd_seeds^2 + sd_V^2), reproduce if |z| <= 2, D = RMS |z| capped at 10 over M1-M23. Changed: **30 seeds** per setting and half (seeds 0-29) instead of 10.

## The cipher stream

A stream is built in three steps. The cipher step is round-37 F1, extended:

1. **Plaintext:** consecutive words of the source text from a random offset (`sim37.source_words`).
2. **Encipher:** every plaintext letter becomes one cipher group. Letters are first merged into G classes (G = all letters means no merging; otherwise round 37's frequency-balanced `t9_keys` partition). Each class gets three groups, for word-initial, word-medial and word-final position in the plaintext word (round-37 positional codebook). The groups are distinct chunks drawn from the FIT positional chunk pools, with chunk lengths 1/2/3 drawn with probabilities `lenp`. Table "F1" = all letters, lenp (0.5, 0.35, 0.15) (round 37/54). Table "s" = lenp (0.7, 0.3, 0). Table "u" = lenp (1, 0, 0): every group is one unit. When a pool has too few distinct chunks, the round-37 `draw_chunks` rule allows repeats after 20,000 tries; the number of distinct groups per position is logged.
3. **Re-space:** the group sequence is cut into words by one spacing rule (below). The output stream is truncated to n words, n = the number of tokens on the 10b skeleton, so every stream has as many words as round 54's verbLat stream (the random-offset duplication rate is the same). More plaintext is taken when needed.

With table F1 and plaintext spacing the stream is round 54's verbLat stream (same code path).

## Spacing rules

- **orig:** a space where the plaintext has one (round 54).
- **(a) group:** a space after every cipher group (each plaintext letter's group is its own word).
- **(b) k2, k3:** a space after every k-th group, counted along the stream, ignoring plaintext word boundaries.
- **(c) syl:** a space at every plaintext syllable boundary (and at plaintext word boundaries). Syllables by a fixed rule-based syllabifier written before any measurement: vowels a e i o u y (plus accented vowels for Italian); Latin diphthongs ae au oe (Italian also ai ei oi au eu and glides ia ie io iu ua ue ui uo) form one nucleus; u after q (and after g before a vowel) is consonantal; between two nuclei, 0 consonants: split between the vowels; 1: before it; 2: before the pair if it is a stop or f followed by l or r (Latin and Italian), or a digraph ch ph th gh gn (Italian also gl sc), otherwise between them; 3 or more: the last two go with the next syllable if they form such a pair, otherwise only the last one; Italian s + consonant goes with the next syllable. A word without a vowel is one syllable.
- **(d) learn:** a learned space model. Logistic regression (numpy, L2 0.01 per feature, 400 full-batch Adam steps) for P(space in the gap between two units) from one-hot features: left unit, right unit, left unit pair (u-2, u-1), the pair (u-1, u+1), units since the last space (1..7, 8+). Training data: every within-line gap of the FIT pages' running unit stream (rare-glyph words left out; line ends are not gaps). Features seen fewer than 5 times in FIT are dropped. Application: the cipher stream with all its spaces removed; walking left to right, a space is sampled at each gap with the model probability (units since the last space as sampled). Seeded per stream.
- **SEQ (sensitivity, not a spacing):** lines read the stream consecutively instead of from random offsets (no duplicated passages).

## Settings (25; seeds 0-29 scored on both halves, seed 30 = planted target; generator seed 58000 + 100 x index + seed)

Bede (lib10 `latin_bede`), table F1:
1 `V_orig`, 2 `V_group` (a), 3 `V_k2` (b), 4 `V_k3` (b), 5 `V_syl` (c), 6 `V_learn` (d).

Smaller group tables (e), Bede, plaintext spacing:
7 `V_T23s` (all letters, table s), 8 `V_T23u` (all letters, table u), 9 `V_T12u` (12 classes, u), 10 `V_T8u` (8 classes, u), 11 `V_T4u` (4 classes, u); and 12 `V_T8u_learn` (8 classes, u, learned spacing).

Italian prose (lib10 `italian_prose`, Boccaccio), table F1 unless named:
13 `I_orig`, 14 `I_syl`, 15 `I_learn`, 16 `I_T23u` (table u, plaintext spacing).

Abbreviated Latin (Gaskell-Bowern abbreviated Pliny, as round 37's `pliny_ab`), table F1 unless named:
17 `A_orig`, 18 `A_syl`, 19 `A_learn`, 20 `A_T23u` (table u, plaintext spacing).

Sequential reading: 21 `V_orig_seq`, 22 `V_learn_seq`, 23 `SEL_seq` = the setting selected on FIT (below) with SEQ, added after selection and before EVAL is scored.

Spacing-model controls (Voynich material, not cipher): 24 `VOY_orig` = the FIT pages' own words in their order as the stream; 25 `VOY_learn` = the same unit stream with its spaces removed and re-spaced by the learned model. Expected: `VOY_orig` reproduces most word-level metrics (it is Voynich vocabulary); the gap between 24 and 25 is what the learned spacing alone costs.

Comparison rows (not refitted, read from `results54`): `W_verbLat` (10 seeds, 15 of 23 EVAL) and `W_grilleF_noPO` (13 of 23).

## Scoring, selection and verdicts

- **Selection:** among settings 1-20, the one with most M1-M23 reproduced on FIT, ties by D on FIT. Headline: its EVAL M1-M23 count against `V_orig` (rebuilt, 30 seeds) and against round 54's `W_verbLat` (15).
- **Key question ("joint match"):** a setting matches if on EVAL it reproduces word length M5, type/token M3 and h2 M2 together. "Full word-level match" if it also reproduces hapax M4, Zipf M7 and doubling M8. All settings meeting either are listed; if none, the closest (smallest max |z| over M2, M3, M5) is named. Word-length sd M6 is reported beside it.
- **Per spacing rule and table:** EVAL counts (M1-M23, X, Y, all 34), D, and z for M2, M3, M4, M5, M6, M7, M8.
- **Space model transfer (d):**
  - to held-out Voynich: gap AUC on FIT and EVAL (teacher-forced: true units since the last space), against a baseline using only units since the last space; and sampled re-spacing of the EVAL lines: mean word length and word-token F1 (a predicted word is correct when both its edges match). Verdict "transfers to EVAL Voynich" if EVAL AUC >= FIT AUC - 0.02 and EVAL AUC >= baseline AUC + 0.05.
  - to the cipher: verdict "transfers to the cipher" if `V_learn` reproduces M5 on EVAL. Also reported for `I_learn`, `A_learn`, `V_T8u_learn`.
- Secondary, not run: full-corpus scoring (to save compute; every setting's parameters come from FIT anyway).

## Controls

- **Reproducibility:** the Voynich half values and halvings recomputed with round 54's code must equal `results54` (to rounding). `V_orig`'s stream must equal what `sim37.f1(seed, "latin_bede", "letters")` gives for the same seed (checked on one seed).
- **Negative controls (EVAL):** Bede, Dante (on the Voynich skeleton), Timm, within-page shuffled Voynich (30 seeds, round-53 code; seeds 0-9 must give round 54's counts), scored like a setting. Expected to reproduce few metrics, except the shuffle (round 54: 13 of 23).
- **Planted-target positive control:** for each of the 25 settings, seed 30 restricted to EVAL is the target, sd from 10 page halvings of it. Because several settings are near neighbours by design (the T-sweep, orig vs SEQ), the criterion is: own setting ranked in the top 3 (count, then D, over all 27 rows) and reproducing >= 19 of 23, in at least 80% of the targets (20 of 25).
- **G3-style separability:** nearest centroid on standardized EVAL vectors (all 34 entries), train seeds 0-19, test seeds 20-29, over the 25 settings. Criterion: setting accuracy >= 0.80. If it fails, settings confused with each other are reported as one group and no ranking is claimed between them.
- **Stream sanity (FIT, read before EVAL is scored):** per setting, the stream's mean word length (units), type/token and h2 on the FIT half of seed 0, the distinct groups per position, and the space model's training fit, printed in the fit log.

## Registry

One sentence added to `hypotheses/registry/verbose-cipher-naibbe.yaml` (verdict); SCOREBOARD regenerated with `hypotheses/scoreboard.py`.

## Limits stated in advance

- The line grammar and its tables come from rounds 53 and 54, whose design used full-corpus findings. Only parameter values, the codebooks and the space model are blind to EVAL. "Reproduces" means "can be made to reproduce".
- The syllabifier is a simple rule set, not a historical one; the learned space model sees only local unit context and the length so far.
- Re-spacing keeps the cipher's letter-by-letter structure; a match would show that a re-spaced letter cipher can look like Voynich on these 34 numbers, not that the manuscript is one.
- The random-offset line mechanics duplicate passages (as in round 54); SEQ rows show how much that matters.
- 25 settings, best selected on FIT; near-neighbour settings make single-metric differences noise. No meanings are assigned.
