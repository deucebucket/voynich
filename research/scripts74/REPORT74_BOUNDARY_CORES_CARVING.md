# Round 74: one-glyph boundary F1 across contenders, core-only entropy, carving and transliteration robustness (issues #291, #34, #36)

Preregistered in `scripts74/PREREG74_BOUNDARY_CORES_CARVING.md` (PR #311, merged before any number was computed). Scripts `scripts74/741_boundary_f1.py` (A), `742_cores.py` (B), `743_carving.py` (C), `744_verdict.py` (tables), shared code `common74.py`. Results in `results74/` (`partA.json`, `partB.json`, `partC.json`, `verdict.json`, `tables.md`). CPU only, 3 processes, `nice -n 10`.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Verdict

- **A. The one-glyph boundary signal does not single out one family, but it splits the families into two groups.** Voynich F1 is 0.855 (10-fold mean; fold 0 0.856, which reproduces the review's 0.86). The instrument check passes: planted terminal class 1.000 / 0.919 / 0.667 at p = 1 / 0.85 / 0.5, pinyin 0.984, Bede 0.249, Dante 0.030, glyph-shuffle null 0.000. All 12 grille / table / slot settings reach Voynich (11 match within 0.05; all 6 line-grammar grilles match), and so do 22 of 23 self-citation settings. Only 3 of 29 verbose / squeezed settings reach it, and 0 of 12 abbreviation settings do (best 0.776). The F1 separates grille from verbose (AUC 0.91), grille from abbreviation (0.99) and self-citation from abbreviation (0.93). It does not separate grille from self-citation (0.80), self-citation from verbose (0.84) or verbose from abbreviation (0.81). The families that reach Voynich are the ones that build words from Voynich's own positional chunks, so they inherit its word ends by construction. The round-23 Timm generator, which does not, scores 0.000. Among 124 language corpora only Classical Chinese pinyin (0.984) and Vietnamese (0.847) come near. For European texts the measure behaves as a near-zero baseline.
- **B. By the preregistered rule: inconclusive.** Gate (a) of the positive control failed on Bede: the two rarest planted markers occur 86-88 times, under the rule's own n >= 100 floor, so the rule found them in 0/30 seeds. Gate (b) passed: stripping the planted markers puts h2 back within 0.008 bits for Bede and 0.000 for Dante. Dante passed both gates. **Exploratory reading (not the preregistered verdict):** the rule finds exactly the audit's ten edge units (initial ch, dch, q, qo, sh; final g, m, n, r, y). Stripping them raises h2_cat from 2.604 to 2.880 and closes 0.32 of the gap to Bede and 0.35 of the gap to Dante, which the prereg scale calls "partly an edge effect". But the within-word entropy of the cores falls (h2_in 2.282 to 2.100), and the cores sit 328 sd below their own glyph-shuffle (3.465). So the rise in h2_cat comes from junctions between words, not from disorder inside the cores. Inside the core the text is more ordered than at the edges.
- **C. C1 and C2 are robust.** Both hold in all five transliterations (ZL3b, RF1b, v101 GC2a, FSG FG2a, Currier CD2a, which covers only part of the book) and all six EVA carvings. C1: break G z ranges from -0.55 to +1.57, matched within-line z from +17.9 to +43.7, ratio at most 0.088. C2: F1 ranges from 0.853 to 0.864, with every glyph-shuffle null at 0.000-0.001. h2_cat moves with the alphabet (2.33 with every EVA letter its own unit, 2.91 in v101) but stays at least 0.56 bits below Bede in every case. So neither C1 nor C2 is an artefact of EVA's carving or of one transcriber. The parser check passes (ZL3b parsed here vs corpus 10b: dF1 +0.0003, dh2 -0.003).

## Definitions (as preregistered)

The one-glyph boundary F1 is round 44's: units are rank-coded per corpus, the stream is `w1 _ w2 _ ...`, there are 10 contiguous folds, an interpolated Kneser-Ney model of order 2 is fit on the training folds, and a boundary is predicted when P(boundary | previous unit) > 0.5. The F1 is computed over all test positions, and the primary number is the mean over the 10 folds. A vectorised version of the level-2 probability gives decisions and F1 identical to `lm44.KN(train, 2)` on Voynich, Bede and Dante, folds 0 and 5 (max abs difference 0.0; `partA.json: fast_check`). The fold slicing is identical to `lm44.fold_split`. Glyph-shuffle null: the units inside each word are permuted, 30 seeds.

## A. Boundary F1 across contenders

### Controls

| check | value | pass |
|---|---|---|
| planted terminal class on Bede, p = 1.0 / 0.85 / 0.5 (30 seeds) | 1.000 / 0.919 / 0.667 | yes (>= 0.95, >= 0.85) |
| chinese_pinyin | 0.984 | yes (>= 0.90) |
| latin_bede / italian_dante | 0.249 / 0.030 | yes (<= 0.40) |
| enc_latin = latin_bede | 0.249 = 0.249 | yes |
| Voynich glyph-shuffle null | 0.000 (z about 11,000) | yes |

### Voynich and halves

| corpus | F1 | fold 0 |
|---|---|---|
| voynich | 0.855 | 0.856 |
| Currier A / Currier B | 0.857 / 0.852 | |
| first half / second half | 0.857 / 0.855 | |
| words shuffled within pages | 0.855 | |

The signal is the same in both Currier languages and both halves of the book, and it lives inside words: shuffling the word order leaves it unchanged.

### Families (setting F1 = mean of seeds 0-2; Voynich 0.855)

| family | settings | reach (>= 0.805) | match (+-0.05) | min | median | max |
|---|---|---|---|---|---|---|
| grille / table / slot | 12 | 12 | 11 | 0.822 | 0.857 | 0.914 |
| line-grammar grille (subset) | 6 | 6 | 6 | 0.822 | 0.855 | 0.858 |
| self-citation / Timm | 23 | 22 | 22 | 0.000 | 0.836 | 0.856 |
| verbose / squeezed (incl. re-spaced) | 29 | 3 | 2 | 0.000 | 0.690 | 0.922 |
| abbreviation | 12 | 0 | 0 | 0.007 | 0.375 | 0.776 |
| negatives / spacing controls | 5 | 2 | 2 | 0.328 | 0.497 | 0.850 |

Separation (AUC over setting x seed values; "separates" means AUC >= 0.9): grille|verbose 0.91 yes; grille|abbreviation 0.99 yes; selfcite|abbreviation 0.93 yes; grille|selfcite 0.80 no; selfcite|verbose 0.84 no; verbose|abbreviation 0.81 no. The ranges of every pair overlap, because each family has a few outlying settings.

Notes on single settings (full table in `results74/tables.md`):
- **Self-citation:** the one setting that misses is round 37's `timm_r23` (the round-23 Timm reimplementation, 0.000, like round 44's Timm corpus). Every copy-and-vary setting that copies Voynich words reaches Voynich.
- **Verbose:** the three that reach are `t9_ital` 0.922, `V_T4u` 0.865 (seed sd 0.22) and `I_orig` 0.821. Re-spacing lowers F1 (`V_k2` 0.228, `V_k3` 0.106, `V_syl` 0.477, `V_learn` 0.659), and `flat_bede` (non-positional groups) gives 0.000.
- **Abbreviation:** best `A_orig` 0.776, and round 37's light abbreviation gives 0.018.
- **Spacing controls:** Voynich FIT words re-spaced by round 58 (`VOY_orig`, `VOY_learn`) give 0.850 and 0.848. The round-34 log (known negative) gives 0.33-0.50.

### Languages

Of 124 language corpora (round-44 set plus the 15b pool, size-matched), only Classical Chinese pinyin (0.984; tone digits are a terminal class) and Vietnamese (0.847, syllable-spaced) reach Voynich. Next come Secoya 0.62, Kannada 0.61 and Ka'apor 0.58. Greek scores 0.50, Arabic 0.12, Hebrew, Turkish and German about 0.0-0.03, Timm 0.000 and noise 0.000.

## B. Core-only entropy

Edge units derived from Voynich by the preregistered rule (share >= 0.70 over words of at least 2 units, n >= 100):

| unit | n | initial share | final share |
|---|---|---|---|
| qo | 5,180 | 0.994 | 0.001 |
| q | 130 | 0.977 | 0.000 |
| dch | 308 | 0.831 | 0.000 |
| sh | 4,247 | 0.717 | 0.004 |
| ch | 8,007 | 0.703 | 0.001 |
| n | 5,827 | 0.000 | 0.989 |
| m | 933 | 0.001 | 0.968 |
| g | 110 | 0.018 | 0.936 |
| y | 15,915 | 0.093 | 0.880 |
| r | 6,430 | 0.054 | 0.786 |

The set matches the audit's list exactly. ch and sh only just pass (0.70, 0.72). 83.6% of Voynich words lose at least one unit.

### Positive control (Bede and Dante with Voynich-rate synthetic edge markers, 30 seeds)

| text | all markers found | h2 native | h2 marked | h2 cores of marked | median abs diff | pass |
|---|---|---|---|---|---|---|
| latin_bede | 0/30 seeds | 3.470 | 3.680 | 3.478 | 0.008 | **no** (gate a) |
| italian_dante | 29/30 seeds | 3.384 | 3.615 | 3.384 | 0.000 | yes |

Why gate (a) fails on Bede: the planted copies of the two rarest Voynich edge units (q and g, planted at Voynich's rates of 127 and 103 per 35,070 words) land 86-88 times in the shorter Bede corpus (24,361 words), under the rule's n >= 100 floor. Every marker above the floor is found in every seed. The preregistered consequence is applied: **Part B gives no Voynich verdict beyond "inconclusive"**.

### Voynich and controls, raw vs cores (exploratory)

| corpus | h2_cat raw | h2_cat core | h2_in raw | h2_in core | mean len raw / core | F1 raw / core | gap closed vs Bede / Dante |
|---|---|---|---|---|---|---|---|
| voynich | 2.604 | 2.880 | 2.282 | 2.100 | 4.27 / 3.14 | 0.855 / 0.585 | 0.32 / 0.35 |
| Currier A | 2.720 | 2.936 | 2.360 | 2.132 | 4.01 / 2.78 | 0.857 / 0.329 | 0.29 / 0.32 |
| Currier B | 2.422 | 2.771 | 2.120 | 1.996 | 4.40 / 3.36 | 0.852 / 0.612 | 0.33 / 0.36 |
| latin_bede (no edge units found) | 3.470 | 3.470 | 3.219 | 3.219 | 6.14 / 6.14 | 0.249 / 0.249 | - |
| italian_dante (I = f, q) | 3.384 | 3.380 | 2.985 | 3.018 | 3.93 / 3.86 | 0.030 / 0.030 | - |
| chinese_pinyin (16 initials, 4 tones) | 2.675 | 2.646 | 2.227 | 1.738 | 4.00 / 2.15 | 0.984 / 0.656 | - |

Within-core glyph shuffle (30 seeds): h2_cat of the cores 2.880 vs 3.465 shuffled (z -328), and h2_in 2.100 vs 3.275 (z -386). Even with the edges removed, the order inside Voynich cores is far below its own shuffle and below Latin and Italian. Removing the edges raises the concatenated h2 because a core boundary joins less predictable neighbours than an edge glyph does. Removing them does not make the cores themselves disordered. A boundary signal of F1 0.585 remains on the cores (0.33 in Currier A, 0.61 in B), so the edge class is not the whole of the word-end marking.

Contenders (seed 0; `tables.md` "Contenders"): stripping changes h2 only a little in every family (median core minus raw: abbreviation -0.01, grille -0.12, self-citation -0.12, verbose -0.06). Their raw h2 sits mostly above Voynich (median 3.13 grille, 3.47 self-citation, 3.70 abbreviation, 2.77 verbose). The gap-closure fraction is not meaningful for them, because many are already near or above Latin's h2 (small or negative denominators). It is listed in the table but not used.

## C. Carving and transliteration robustness

| text | breaks | units | mean len | C1 break G z | within-line G z | ratio | C1 | F1 | null | C2 | h2_cat |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ZL3b (EVA) | 3,253 | 105 | 4.27 | -0.46 | +37.0 | -0.01 | holds | 0.855 | 0.000 | holds | 2.601 |
| RF1b (EVA) | 2,702 | 75 | 4.33 | -0.51 | +30.5 | -0.02 | holds | 0.853 | 0.000 | holds | 2.707 |
| GC2a (v101) | 3,091 | 157 | 3.87 | +0.32 | +29.9 | +0.01 | holds | 0.864 | 0.001 | holds | 2.907 |
| FG2a (FSG) | 3,097 | 23 | 4.29 | +0.23 | +33.4 | +0.01 | holds | 0.857 | 0.000 | holds | 2.587 |
| CD2a (Currier, partial) | 1,848 | 35 | 4.11 | +1.57 | +17.9 | +0.09 | holds | 0.859 | 0.000 | holds | 2.660 |
| E0 round-44 carving | 3,283 | 105 | 4.27 | +0.02 | +37.2 | +0.00 | holds | 0.855 | 0.000 | holds | 2.604 |
| E1 every letter a unit | 3,283 | 95 | 4.99 | +0.19 | +43.7 | +0.00 | holds | 0.854 | 0.000 | holds | 2.334 |
| E2 round-8 S1 | 3,283 | 101 | 4.46 | -0.55 | +39.9 | -0.01 | holds | 0.853 | 0.000 | holds | 2.514 |
| E3 qo split | 3,283 | 104 | 4.42 | -0.16 | +38.4 | -0.00 | holds | 0.855 | 0.000 | holds | 2.545 |
| E4 i-runs merged | 3,283 | 107 | 4.14 | +0.02 | +37.2 | +0.00 | holds | 0.855 | 0.000 | holds | 2.654 |
| E5 round-8 S3 | 3,283 | 105 | 3.88 | +0.21 | +34.6 | +0.01 | holds | 0.853 | 0.000 | holds | 2.825 |

P (penultimate -> second unit) and W (word pair) break z stay within -1.2 to +0.9 everywhere, against within-line +5.4 to +24.8 (`tables.md`). Reference values: Bede F1 0.249, h2 3.470; Dante 0.030, 3.384. Every row also passes "low h2" (h2_cat <= 2.97), v101 by the smallest margin (2.907).

## Limits

- **A measures inheritance as much as mechanism.** The grille, slot and self-citation simulators build words from Voynich's own positional chunks or copy Voynich words, so the high F1 comes with the material: reaching Voynich is necessary for these families but not evidence for them. The test is informative mainly against the verbose and abbreviation families. These start from Latin or Italian letters, and only the few settings with strongly positional, one-group-per-letter spacing (or tight letter classes) reach a terminal class as sharp as Voynich's.
- A family is a set of the project's own simulators, not the family as a whole. A verbose cipher or abbreviation scheme with a dedicated word-final group would reach Voynich by construction (compare the planted control).
- B: the preregistered verdict is "inconclusive". The exploratory reading rests on h2_cat and h2_in. Both are plug-in estimates that depend on the inventory and on word length, and the cores are 1.1 units shorter than the words.
- C: v101, FSG and Currier carve the glyph stream differently from EVA, and their units are not comparable one-to-one. CD2a covers about 46% of the text. Paragraph starts for RF1b were taken from ZL3b. FSG and Currier symbols were taken one character per unit, so FSG's `Z` modifier was not merged with its base letter.
- 28 of the 124 pool corpora are smaller than Voynich's 149,678 units and were used whole (`partA.json: pool_flags`).
- The h2 comparison in C crosses alphabets of different sizes and is descriptive.

## Deviations

- **D1 (code, no statistic affected).** `scripts70/701_edge_stripped.py::run_corpus` builds a Holm family over the five stripped operations even when only S0 is run, and it raised a KeyError. Part C sets `R70.STRIP_OPS = []` before calling it, which removes only that Holm step. The S0 statistics are computed by round 70's code unchanged.
- **D2 (null z undefined).** Where all 30 glyph-shuffle seeds give the same F1 (FSG: 0.000 every time), the null sd is 0 and z is undefined. Such a null is counted as passing "z >= 3" when the observed F1 exceeds the null value. This affects the FSG row of C2 only, and the decision would not change under any finite threshold.
- **D3 (Part B gate).** No deviation was taken. The failed gate is reported as the preregistration says, and the exploratory reading is labelled as such.

## What this changes

- **K43** gains robustness: the one-glyph boundary signal holds in Currier A and B, in both halves, in five transliterations and in six carvings (0.853-0.864). It is reached by every simulator that builds words from Voynich's own chunks, and by Classical Chinese pinyin and Vietnamese. It is reached by none of the project's abbreviation simulators and by 3 of 29 verbose ones.
- **K42** holds under every transliteration and carving (break z at most +1.57 against within-line z +17.9 to +43.7).
- The carving / transcription contender (#34, #36) is answered for C1 and C2: neither depends on the carving or on the transcriber. h2 moves by up to 0.57 bits with the alphabet but stays below Latin and Italian.
