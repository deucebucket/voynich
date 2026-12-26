> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 28: gallows variants (hooked vs flat-bar vs looped)

Preregistration: `scripts28/PREREG28_GALLOWS_VARIANTS.md` (PR #179, merged before any variant statistic). Issues #169, #170.

## Verdict

**Undetermined.** The automatic image measure of the left stroke (none / straight bar / curved hook / loop) failed its preregistered validation against eye labels (held-out kappa 0.35, required 0.60; bar recall 1/13, hook 0/8), so the image tests cannot answer the question. Both synthetic controls passed, so the test machinery works; the measurement is what fails.

Glen Claston's v101 transliteration does encode the distinction the project owner saw: EVA `f` splits into v101 `f` / `u` (flat bar) / `w` (hook), and EVA `p` into `g` / `j`. The f66r pair (lines 30, 31) is v101 `u` and `w`. On v101 labels the preregistered rule still gives **undetermined** for `f` and `p`: page and hand explain the split strongly, and context adds gain pooled but not within at least two hands.

Post-hoc (not preregistered): v101's choice follows word position in every hand: word-initial P-type gallows are mostly `f`/`g`, word-medial mostly `u`/`j`, also after removing line-initial words. This fits either a scribal habit or two signs.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

## What EVA separates

From Davis's 2022 keynote: k = 2 legs, 1 loop; t = 2 legs, 2 loops; f = 1 leg, 1 loop; p = 1 leg, 2 loops. A left stroke that is not a closed loop (bar vs hook) has no EVA code.
- f66v line 1: the two one-loop flat-bar gallows are ZL `f` / v101 `u`; the two two-loop ones are ZL `p` / v101 `j`. There, what the project owner saw is the ordinary EVA f/p difference.
- f66r: the difference is inside EVA `f`, and only v101 encodes it.
- Prior views (not evidence): D'Imperio found single- and double-looped forms "functionally the same"; Davis uses bowed vs straight crossbar as a scribe marker.

## Data and feature

4,425 full-resolution crops; a stem was found in 4,186. 220 crops eye-labelled blind to the letter (96 unreadable).

| | Tuning (37 readable) | Held-out (91 readable) | Required |
|---|---|---|---|
| 4-way kappa | 0.66 | 0.35 | ≥ 0.60 |
| Accuracy | 0.78 | 0.57 | |
| Loop precision / recall | | 0.87 / 0.69 | ≥ 0.75 each |
| Left element present, precision / recall | | 0.92 / 0.69 | ≥ 0.75 each |
| Loop count accuracy | | 0.58 | |

## Controls (pooled k/t/p/f crops with a left stroke, 1,000 within-page permutations)

| Control | n (erased) | Pooled gain, p | Hands at p < 0.05 | Result |
|---|---|---|---|---|
| Context: erase mostly before `ch` | 1,553 (390) | +0.094, p 0.001 | 3 of 3 | PASS (called a variant) |
| Penmanship: erase at a random rate per page | 1,552 (462) | −0.012, p 0.30 | 1 of 3 | PASS (not called a variant) |

## Image tests (all "undetermined: feature not validated")

| Letter | Context gain over page + position | Hand / page effect |
|---|---|---|
| k | p 0.81 | page + position p 0.001 |
| t | p 0.016, no hand significant | page + position p 0.001 |
| p | p 0.89 | hand p 0.02 |
| f | p 0.46 | not significant |

Eye-labelled hookless rates (no curved hook, no left loop): k 30/32 (94%), t 4/40 (10%; 3 have a straight bar and one loop, the "missing top-left loop" forms of #169), p 8/44 (18%; 5 bar, 3 none), f 9/12 (75%; 8 bar, 1 none). All 5 bar-p and 6 of 8 bar-f are hand 2, consistent with Davis's straight-crossbar note for Scribe 2 (small counts).

## v101 tests (running text, 9,970 gallows paired between ZL and v101)

Book-wide ZL × v101: p → g 476, j 315; f → f 109, u 95, w 13; k → h 5,328; t → k 3,313; cph → J 63, G 50; cfh → U 22, F 20, r 5.

| Letter | Classes | Page + position | Context | Within hand | Verdict |
|---|---|---|---|---|---|
| p | g 439 / j 279 | +0.128, p 0.001, z 14.4 | p 0.001 | only hand 3 (hand 2 p 0.057) | undetermined |
| f | f 89 / u 73 / w 9 | hand p 0.001 | p 0.001 | only hand 3 has enough tokens, p 0.29 | undetermined |
| k, t | almost all one code | | | | not read as variants: the minority class is transcriber disagreement (79 EVA k read as t, 26 EVA t read as k) |

Image feature vs v101 code: Cramér's V not above its null for any letter.

## The f66r column

34 single symbols (lines 16-49). Gallows by eye:

| Line | ZL | v101 | Eye: left stroke, loops, legs |
|---|---|---|---|
| 23 | f | w | hook, 1, 1 |
| 30 | f | u | bar, 1, 1 |
| 31 | f | w | hook, 1, 1 |
| 36 | f | w | short detached bar, 1, 1 (v101 says hook) |
| 40 | t | k | loop, 2, 2 |
| 45 | t | k | loop, 2, 2 |
| 48 | p | j | loop, 2, 1 |

| Counted by | Distinct | Adjacent repeats |
|---|---|---|
| ZL letter | 14 | 1 (lines 30-31) |
| Shape class | 15 | 0 |
| v101 code | 17 | 1 (lines 38-39) |

Reading by shape removes the 30/31 repeat but does not make every form unique: hook and bar each occur twice by eye; o, y and d repeat 5, 4 and 4 times however the column is read. The hook/bar adjacency is recorded as context only. Crops: `results28/f66r_column_shapes.png`.

## Standalone symbols (sign inventory)

| Page | Standalone / tokens | Firm (both separators '.') |
|---|---|---|
| f57v | 107 / 198 | 101 |
| f66r | 35 / 348 | 31 |
| f49v | 26 / 169 | 23 |
| f76r | 30 / 570 | 14 |
| f75v | 13 / 360 | 6 |

Counted as one symbol under the round-1 tokenizer, tokens with '?' dropped: 24 distinct standalone symbols book-wide. Disagreements with the tokenizer: q stands alone once though the tokenizer only has qo (qo alone 49 times); c alone 5 times; ch 9, sh 22, cth 3, tch 2 stand alone, ckh/pch/fch/dch/sch never; i, in, iin never stand alone, n does 3 times. `results28/sign_inventory.json`.

## Limits

- The image feature failed validation; eye-labelling all ~400 p/f crops and testing those labels needs a new preregistration.
- f is too rare for the within-hand check in either route.
- v101 labels are one transcriber's judgement; only lines with equal word counts in ZL and v101 pair up (66%).
- About half the round-22 alignment crops are poor.
- The usual text controls do not apply to an image measurement.
- The v101, FSG and other transcription files are local in `ledger/sources/voynich_nu_transliterations/` (not in git); `results28/gallows_crops.npz` (23 MB) is gitignored.

No meaning is assigned to any glyph.
